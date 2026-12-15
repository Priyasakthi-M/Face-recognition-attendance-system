
import cv2
import time

from app.services.recognition_service import FaceRecognitionSystem
from app.services.attendance_service import mark_attendance


class CameraService:

    def __init__(self):

        self.system = FaceRecognitionSystem()

        self.camera = None

        # Avoid repeatedly marking attendance for the same
        # student during one camera session.
        self.processed_students = set()

        self.last_attendance_time = {}

        self.attendance_cooldown = 5

        self.attendance_status = {}

    def start_camera(self):

        if self.camera is not None and self.camera.isOpened():
            return True, "Camera is already running."

        self.camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)

        if not self.camera.isOpened():

            self.camera.release()
            self.camera = None

            return False, "Could not open webcam."

        return True, "Camera started successfully."

    def generate_frames(self):

        if self.camera is None or not self.camera.isOpened():
            return

        try:

            while True:

                success, frame = self.camera.read()

                if not success:
                    break

                results = self.system.recognize_face(frame)

                for result in results:

                    x, y, w, h = result["box"]

                    if result["recognized"]:

                        student_id = result["student_id"]
                        name = result["name"]

                        status = self.attendance_status.get(
                            student_id,
                            "Processing..."
                        )

                        label = f"{name} - {status}"
                        color = (0, 255, 0)

                        # Mark attendance only once per session.
                        if student_id not in self.processed_students:

                            current_time = time.time()

                            previous_time = (
                                self.last_attendance_time.get(
                                    student_id, 0
                                )
                            )

                            if (
                                current_time - previous_time
                                >= self.attendance_cooldown
                            ):

                                marked, message = mark_attendance(
                                    student_id
                                )

                                print(message)
                                self.attendance_status[student_id] = message

                                # Do not retry if already marked today.
                                if marked or "already marked" in message.lower():
                                    self.processed_students.add(
                                        student_id
                                    )

                                self.last_attendance_time[student_id] = (
                                    current_time
                                )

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

                # Encode the processed frame as JPEG.
                success, buffer = cv2.imencode(".jpg", frame)

                if not success:
                    continue

                frame_bytes = buffer.tobytes()

                yield (
                    b"--frame\r\n"
                    b"Content-Type: image/jpeg\r\n\r\n"
                    + frame_bytes
                    + b"\r\n"
                )

        finally:
            self.stop_camera()

    def stop_camera(self):

        if self.camera is not None:

            self.camera.release()
            self.camera = None

        self.processed_students.clear()
        self.last_attendance_time.clear()
        self.attendance_status.clear()

        print("Camera stopped.")
