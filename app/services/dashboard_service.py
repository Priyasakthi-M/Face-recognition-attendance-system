
from database.db import get_connection


def get_dashboard_stats():

    conn = get_connection()
    cursor = conn.cursor()

    # Count registered students
    cursor.execute("SELECT COUNT(*) FROM students WHERE is_active = 1")
    total_students = cursor.fetchone()[0]

    # Count today's attendance
    cursor.execute("""
        SELECT COUNT(*)
        FROM attendance
        WHERE attendance_date = date('now', 'localtime')
    """)

    today_attendance = cursor.fetchone()[0]

    conn.close()

    return {
        "total_students": total_students,
        "today_attendance": today_attendance
    }
