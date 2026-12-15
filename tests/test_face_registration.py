
import sqlite3
import numpy as np
import pytest

from types import SimpleNamespace
from unittest.mock import Mock, patch

from app.services import face_service


@pytest.fixture
def test_db(tmp_path, monkeypatch):
    db_path = tmp_path / "test_faces.db"

    def get_test_connection():
        conn = sqlite3.connect(db_path)
        return conn

    monkeypatch.setattr(
        face_service,
        "get_connection",
        get_test_connection
    )

    conn = get_test_connection()

    conn.execute("""
        CREATE TABLE students (
            student_id TEXT PRIMARY KEY,
            name TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE face_embeddings (
            student_id TEXT PRIMARY KEY,
            embedding BLOB NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.execute(
        "INSERT INTO students (student_id, name) VALUES (?, ?)",
        ("TEST001", "Rahul")
    )

    conn.commit()
    conn.close()


def setup_mocks(monkeypatch, faces, image):
    detector = Mock()
    detector.detect.return_value = (None, faces)

    recognizer = Mock()
    recognizer.alignCrop.return_value = image
    recognizer.feature.return_value = np.ones(
        (1, 128), dtype=np.float32
    )

    monkeypatch.setattr(
        face_service.cv2,
        "FaceDetectorYN",
        SimpleNamespace(create=Mock(return_value=detector))
    )

    monkeypatch.setattr(
        face_service.cv2,
        "FaceRecognizerSF",
        SimpleNamespace(create=Mock(return_value=recognizer))
    )

    monkeypatch.setattr(
        face_service.cv2,
        "imread",
        Mock(return_value=image)
    )


def test_register_face_success(test_db, monkeypatch):
    image = np.zeros((100, 100, 3), dtype=np.uint8)
    faces = np.ones((1, 15), dtype=np.float32)

    setup_mocks(monkeypatch, faces, image)

    success, message = face_service.register_student_face(
        "TEST001", "fake.jpg"
    )

    assert success is True

    conn = face_service.get_connection()
    row = conn.execute(
        "SELECT embedding FROM face_embeddings WHERE student_id = ?",
        ("TEST001",)
    ).fetchone()
    conn.close()

    assert row is not None
    assert len(row[0]) == 128 * 4


def test_register_face_invalid_student(test_db):
    success, message = face_service.register_student_face(
        "INVALID", "fake.jpg"
    )

    assert success is False
    assert "not registered" in message.lower()


def test_register_face_missing_image(test_db, monkeypatch):
    setup_mocks(monkeypatch, None, None)

    success, message = face_service.register_student_face(
        "TEST001", "missing.jpg"
    )

    assert success is False
    assert "could not read" in message.lower()


def test_register_face_no_face(test_db, monkeypatch):
    image = np.zeros((100, 100, 3), dtype=np.uint8)

    setup_mocks(monkeypatch, None, image)

    success, message = face_service.register_student_face(
        "TEST001", "fake.jpg"
    )

    assert success is False
    assert "no face detected" in message.lower()


def test_register_face_multiple_faces(test_db, monkeypatch):
    image = np.zeros((100, 100, 3), dtype=np.uint8)
    faces = np.ones((2, 15), dtype=np.float32)

    setup_mocks(monkeypatch, faces, image)

    success, message = face_service.register_student_face(
        "TEST001", "fake.jpg"
    )

    assert success is False
    assert "exactly one face" in message.lower()
