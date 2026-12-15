
import sqlite3

from datetime import datetime
from database.db import get_connection


def mark_attendance(student_id):
    """
    Mark attendance for a registered student.
    A student can only be marked once per day.
    """

    connection = get_connection()

    try:
        cursor = connection.cursor()

        # Check whether student exists
        cursor.execute(
            "SELECT student_id, name FROM students WHERE student_id = ? AND is_active = 1",
            (student_id,)
        )
        student = cursor.fetchone()

        if student is None:
            return False, "Student not found."

        # Get current date and time
        now = datetime.now()

        attendance_date = now.strftime("%Y-%m-%d")
        attendance_time = now.strftime("%H:%M:%S")

        # Insert attendance record
        cursor.execute(
            """
            INSERT INTO attendance (
                student_id,
                attendance_date,
                attendance_time,
                status
            )
            VALUES (?, ?, ?, 'Present')
            ON CONFLICT(student_id, attendance_date)
            DO NOTHING
            """,
            (
                student_id,
                attendance_date,
                attendance_time
            )
        )

        connection.commit()

        if cursor.rowcount == 1:
            return True, f"Attendance marked for {student['name']}!"

        return False, f"{student['name']} is already marked present today."

    except sqlite3.Error as error:
        return False, f"Database error: {error}"

    finally:
        connection.close()


def get_all_attendance():

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                attendance.student_id,
                students.name,
                attendance.attendance_date,
                attendance.attendance_time,
                attendance.status
            FROM attendance
            INNER JOIN students
            ON attendance.student_id = students.student_id
            ORDER BY attendance.attendance_date DESC,
                     attendance.attendance_time DESC
        """)

        return cursor.fetchall()

    finally:
        connection.close()
