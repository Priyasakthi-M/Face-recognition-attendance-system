
import cv2
import numpy as np
import sqlite3

from pathlib import Path
from database.db import get_connection


BASE_DIR = Path(__file__).resolve().parents[2]

DETECTOR_MODEL = (
    BASE_DIR / "models" /
    "face_detection_yunet_2023mar.onnx"
)

RECOGNIZER_MODEL = (
    BASE_DIR / "models" /
    "face_recognition_sface_2021dec.onnx"
)


def register_student_face(student_id, image_path):

    # Check that the student exists
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT student_id FROM students WHERE student_id = ?",
            (student_id,)
        )

        student = cursor.fetchone()

        if student is None:
            return False, "Student ID is not registered."

        # Load models
        detector = cv2.FaceDetectorYN.create(
            str(DETECTOR_MODEL),
            "",
            (320, 320),
            0.8,
            0.3,
            5000
        )

        recognizer = cv2.FaceRecognizerSF.create(
            str(RECOGNIZER_MODEL),
            ""
        )

        # Read student photograph
        image = cv2.imread(str(image_path))

        if image is None:
            return False, "Could not read the face image."

        height, width = image.shape[:2]
        detector.setInputSize((width, height))

        # Detect faces
        _, faces = detector.detect(image)

        if faces is None or len(faces) == 0:
            return False, "No face detected."

        if len(faces) != 1:
            return False, "Image must contain exactly one face."

        # Align face
        aligned_face = recognizer.alignCrop(
            image,
            faces[0]
        )

        # Extract embedding
        embedding = recognizer.feature(
            aligned_face
        )

        # Convert embedding into database-compatible bytes
        embedding_bytes = sqlite3.Binary(
            embedding.astype(np.float32).tobytes()
        )

        # Save or update student's embedding
        cursor.execute(
            """
            INSERT INTO face_embeddings (student_id, embedding)
            VALUES (?, ?)
            ON CONFLICT(student_id)
            DO UPDATE SET embedding = excluded.embedding,
                          created_at = CURRENT_TIMESTAMP
            """,
            (student_id, embedding_bytes)
        )

        connection.commit()

        return True, "Student face registered successfully!"

    except Exception as error:
        return False, f"Face registration failed: {error}"

    finally:
        connection.close()
