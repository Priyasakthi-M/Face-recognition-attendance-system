
import sqlite3
import pytest

from app.services import attendance_service


@pytest.fixture
def test_db(tmp_path, monkeypatch):
    db_path = tmp_path / "test_attendance.db"

    def get_test_connection():
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        return conn

    monkeypatch.setattr(
        attendance_service,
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
        CREATE TABLE attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL,
            attendance_date TEXT NOT NULL,
            attendance_time TEXT NOT NULL,
            status TEXT DEFAULT 'Present',
            FOREIGN KEY (student_id) REFERENCES students(student_id),
            UNIQUE(student_id, attendance_date)
        )
    """)

    conn.execute(
        "INSERT INTO students (student_id, name) VALUES (?, ?)",
        ("TEST001", "Rahul")
    )

    conn.commit()
    conn.close()


def test_mark_attendance(test_db):
    success, message = attendance_service.mark_attendance("TEST001")

    assert success is True


def test_duplicate_attendance(test_db):
    attendance_service.mark_attendance("TEST001")

    success, message = attendance_service.mark_attendance("TEST001")

    assert success is False


def test_attendance_for_invalid_student(test_db):
    success, message = attendance_service.mark_attendance("INVALID")

    assert success is False


def test_get_all_attendance(test_db):
    attendance_service.mark_attendance("TEST001")

    records = attendance_service.get_all_attendance()

    assert len(records) == 1
    assert records[0]["student_id"] == "TEST001"
    assert records[0]["name"] == "Rahul"
