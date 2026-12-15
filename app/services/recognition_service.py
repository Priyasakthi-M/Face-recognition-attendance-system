
import cv2
import numpy as np

from pathlib import Path
from database.db import get_connection
from app.services.attendance_service import mark_attendance

BASE_DIR = Path(__file__).resolve().parents[2]

DETECTOR_MODEL = (
    BASE_DIR / "models" /
    "face_detection_yunet_2023mar.onnx"
)

RECOGNIZER_MODEL = (
    BASE_DIR / "models" /
    "face_recognition_sface_2021dec.onnx"
)

SIMILARITY_THRESHOLD = 0.363


class FaceRecognitionSystem:

    def __init__(self):

        self.detector = cv2.FaceDetectorYN.create(
            str(DETECTOR_MODEL),
            "",
            (320, 320),
            0.8,
            0.3,
            5000
        )

        self.recognizer = cv2.FaceRecognizerSF.create(
            str(RECOGNIZER_MODEL),
            ""
        )

        self.known_faces = []

        self.load_registered_faces()

    def load_registered_faces(self):

        connection = get_connection()

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    students.student_id,
                    students.name,
                    face_embeddings.embedding
                FROM students
                INNER JOIN face_embeddings
                ON students.student_id = face_embeddings.student_id
                WHERE students.is_active = 1
            """)

            records = cursor.fetchall()

            self.known_faces = []

            for record in records:

                embedding = np.frombuffer(
                    record["embedding"],
                    dtype=np.float32
                ).copy()

                self.known_faces.append({
                    "student_id": record["student_id"],
                    "name": record["name"],
                    "embedding": embedding
                })

            print(
                f"Loaded {len(self.known_faces)} registered faces."
            )

        finally:
            connection.close()

    def recognize_face(self, frame):

        height, width = frame.shape[:2]

        self.detector.setInputSize((width, height))

        _, faces = self.detector.detect(frame)

        results = []

        if faces is None:
            return results

        for face in faces:

            x, y, w, h = face[:4].astype(int)

            aligned_face = self.recognizer.alignCrop(
                frame,
                face
            )

            live_embedding = self.recognizer.feature(
                aligned_face
            )

            best_match = None
            best_similarity = -1.0
            live_embedding = np.asarray(
                self.recognizer.feature(aligned_face),
                dtype=np.float32
            ).reshape(1, -1)
            for student in self.known_faces:

                stored_embedding = np.frombuffer(
                    student["embedding"],
                    dtype=np.float32
                ).reshape(1, -1)


                similarity = self.recognizer.match(
                    stored_embedding,
                    live_embedding,
                    cv2.FaceRecognizerSF_FR_COSINE
                )

                if similarity > best_similarity:

                    best_similarity = similarity
                    best_match = student

            if (
                best_match is not None
                and best_similarity >= SIMILARITY_THRESHOLD
            ):

                results.append({
                    "student_id": best_match["student_id"],
                    "name": best_match["name"],
                    "similarity": best_similarity,
                    "box": (x, y, w, h),
                    "recognized": True
                })

            else:

                results.append({
                    "student_id": None,
                    "name": "UNKNOWN",
                    "similarity": best_similarity,
                    "box": (x, y, w, h),
                    "recognized": False
                })

        return results


if __name__ == "__main__":

    system = FaceRecognitionSystem()

    if not system.known_faces:
        print("No registered face embeddings found.")
        raise SystemExit

    camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)

    if not camera.isOpened():
        raise RuntimeError("Could not open webcam")

    try:

        while True:

            success, frame = camera.read()

            if not success:
                print("Unable to capture frame.")
                break

            results = system.recognize_face(frame)
            for result in results:

                if result["recognized"]:
                    success, message = mark_attendance(
                        result["student_id"]
                    )

                    if success:
                        print(message)

            for result in results:

                x, y, w, h = result["box"]

                if result["recognized"]:
                    label = (
                        f'{result["student_id"]} - '
                        f'{result["name"]}'
                    )
                    color = (0, 255, 0)

                else:
                    label = "UNKNOWN"
                    color = (0, 0, 255)

                cv2.rectangle(
                    frame,
                    (x, y),
                    (x + w, y + h),
                    color,
                    2
                )

                cv2.putText(
                    frame,
                    label,
                    (x, max(y - 10, 20)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    color,
                    2
                )

                cv2.putText(
                    frame,
                    f'Similarity: {result["similarity"]:.3f}',
                    (x, y + h + 25),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    color,
                    2
                )

            cv2.imshow(
                "Multi-Student Face Recognition",
                frame
            )

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:
        camera.release()
        cv2.destroyAllWindows()
