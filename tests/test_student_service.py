
import sqlite3
import pytest

from app.services import student_service


@pytest.fixture
def test_db(tmp_path, monkeypatch):
    db_path = tmp_path / "test.db"

    def get_test_connection():
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        return conn

    monkeypatch.setattr(
        student_service,
        "get_connection",
        get_test_connection
    )

    conn = get_test_connection()

    conn.execute("""
        CREATE TABLE students (
            student_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_active INTEGER NOT NULL DEFAULT 1
        )
    """)

    conn.execute("""
        CREATE TABLE face_embeddings (
            student_id TEXT PRIMARY KEY,
            embedding BLOB NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(student_id)
        )
    """)

    conn.commit()
    conn.close()


def test_register_student(test_db):
    success, message = student_service.register_student(
        "TEST001", "Test Student"
    )

    assert success is True


def test_duplicate_student_registration(test_db):
    student_service.register_student("TEST002", "Test Student")

    success, message = student_service.register_student(
        "TEST002", "Another Student"
    )

    assert success is False


def test_get_student_by_id(test_db):
    student_service.register_student("TEST003", "Rahul")

    student = student_service.get_student_by_id("TEST003")

    assert student is not None
    assert student["name"] == "Rahul"


def test_get_all_students(test_db):
    student_service.register_student("TEST004", "Rahul")
    student_service.register_student("TEST005", "Priya")

    students = student_service.get_all_students()

    assert len(students) == 2
