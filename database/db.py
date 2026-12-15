
import sqlite3
from pathlib import Path

# Project database location
BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = BASE_DIR / "database" / "attendance.db"


def get_connection():
    """Create a connection to the SQLite database."""
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def create_tables():
    """Create student and attendance tables."""

    connection = get_connection()
    cursor = connection.cursor()

    # Student information
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            student_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_active INTEGER NOT NULL DEFAULT 1
        )
    """)
        # Add is_active column to existing databases if missing
    cursor.execute("PRAGMA table_info(students)")
    columns = [column["name"] for column in cursor.fetchall()]

    if "is_active" not in columns:
        cursor.execute("""
            ALTER TABLE students
            ADD COLUMN is_active INTEGER NOT NULL DEFAULT 1
        """)

    # Attendance information
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL,
            attendance_date TEXT NOT NULL,
            attendance_time TEXT NOT NULL,
            status TEXT DEFAULT 'Present',
            FOREIGN KEY (student_id) REFERENCES students(student_id),
            UNIQUE(student_id, attendance_date)
        )
    """)


    cursor.execute("""
        CREATE TABLE IF NOT EXISTS face_embeddings (
            student_id TEXT PRIMARY KEY,
            embedding BLOB NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id)
                REFERENCES students(student_id)
        )

    """)


    connection.commit()
    connection.close()

    print("Database tables created successfully!")


if __name__ == "__main__":
    create_tables()
