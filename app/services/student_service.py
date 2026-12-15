from database.db import get_connection

def register_student(student_id,name):

    """
    register a new student in the database.
    """
    # remove unneccesary spaces
    student_id=student_id.strip()
    name=name.strip()

    if not student_id or not name:
        return False, "student ID and name are required."
    connection=get_connection()

    try:
        cursor = connection.cursor()

        #sql QUERY to insert student
        cursor.execute(
            """
            INSERT INTO students(student_id, name)
            VALUES (?, ?)
            """,
            (student_id, name)
        )
        connection.commit()

        return True, "Student registered successfully!"

    except Exception as error:
        if "UNIQUE constraint failed" in str(error):
            return False, "Student ID already exists."

        return False, f"Registration failed: {error}"

    finally:
        connection.close()



def get_all_students():

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                students.student_id,
                students.name,
                CASE
                    WHEN face_embeddings.student_id IS NOT NULL
                    THEN 1
                    ELSE 0
                END AS face_registered

            FROM students

            LEFT JOIN face_embeddings
            ON students.student_id = face_embeddings.student_id
            WHERE students.is_active = 1
            ORDER BY students.student_id
        """)

        students = cursor.fetchall()

        return students

    finally:
        connection.close()



def get_student_by_id(student_id):
    """
    Find a student using their student ID.
    """

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT * FROM students WHERE student_id = ?",
            (student_id,)
        )

        student = cursor.fetchone()

        return student

    finally:
        connection.close()


def update_student(student_id, name):
    """
    Update an existing student's name.
    """

    student_id = student_id.strip()
    name = name.strip()

    if not student_id or not name:
        return False, "Student ID and name are required."

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            UPDATE students
            SET name = ?
            WHERE student_id = ?
            """,
            (name, student_id)
        )

        connection.commit()

        if cursor.rowcount == 0:
            return False, "Student not found."

        return True, "Student details updated successfully!"

    except Exception as error:
        return False, f"Update failed: {error}"

    finally:
        connection.close()

def delete_student(student_id):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        # Check whether the student exists
        cursor.execute(
            "SELECT student_id FROM students WHERE student_id = ?",
            (student_id,)
        )

        if cursor.fetchone() is None:
            return False, "Student not found."

        # Remove the student's face embedding
        cursor.execute(
            "DELETE FROM face_embeddings WHERE student_id = ?",
            (student_id,)
        )

        # Soft-delete: preserve student and attendance history
        cursor.execute("""
            UPDATE students
            SET is_active = 0
            WHERE student_id = ?
        """, (student_id,))

        connection.commit()
        return True, "Student deleted successfully."

    except Exception as error:
        connection.rollback()
        return False, f"Delete failed: {error}"

    finally:
        connection.close()