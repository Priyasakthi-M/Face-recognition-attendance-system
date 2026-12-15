from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    Response
)

from app.services.dashboard_service import get_dashboard_stats
from app.services.attendance_service import get_all_attendance
from app.services.student_service import (
    register_student,
    get_all_students,
    update_student,
    delete_student
)
from pathlib import Path
from uuid import uuid4
from app.services.face_service import register_student_face
from app.services.attendance_service import get_all_attendance
from app.services.camera_service import CameraService

main = Blueprint("main", __name__)
camera_service = None

@main.route("/")
def home():

    # Get dashboard statistics
    stats = get_dashboard_stats()

    # Get attendance records
    attendance = get_all_attendance()

    # Pass both variables to HTML
    return render_template(
        "index.html",
        stats=stats,
        attendance=attendance
    )

@main.route("/students", methods=["GET", "POST"])
def students():

    if request.method == "POST":

        student_id = request.form.get("student_id")
        name = request.form.get("name")

        success, message = register_student(student_id, name)

        flash(message)

        return redirect(url_for("main.students"))

    all_students = get_all_students()

    return render_template(
        "students.html",
        students=all_students
    )

@main.route("/students/<student_id>/register-face", methods=["POST"])
def register_face(student_id):

    uploaded_file = request.files.get("face_image")

    if not uploaded_file or uploaded_file.filename == "":
        flash("Please select a face photograph.")
        return redirect(url_for("main.students"))

    # Allow only common image formats
    extension = Path(uploaded_file.filename).suffix.lower()

    if extension not in [".jpg", ".jpeg", ".png"]:
        flash("Only JPG, JPEG, and PNG images are allowed.")
        return redirect(url_for("main.students"))

    # Create a temporary upload directory
    upload_directory = (
        Path(__file__).resolve().parents[2]
        / "data"
        / "temp_face_uploads"
    )

    upload_directory.mkdir(parents=True, exist_ok=True)

    # Generate a safe, unique filename
    image_path = upload_directory / f"{uuid4().hex}{extension}"

    try:
        uploaded_file.save(image_path)

        success, message = register_student_face(
            student_id,
            image_path
        )

        flash(message)

    except Exception as error:
        flash(f"Face upload failed: {error}")

    finally:
        # Delete the original uploaded photo after processing
        if image_path.exists():
            image_path.unlink()

    return redirect(url_for("main.students"))


@main.route("/students/<student_id>/edit", methods=["POST"])
def edit_student(student_id):

    name = request.form.get("name", "")

    success, message = update_student(student_id, name)

    flash(message)

    return redirect(url_for("main.students"))


@main.route("/attendance")
def attendance():

    attendance_records = get_all_attendance()

    selected_date = request.args.get("date", "")
    selected_student = request.args.get("student_id", "")

    if selected_date:
        attendance_records = [
            record for record in attendance_records
            if record["attendance_date"] == selected_date
        ]

    if selected_student:
        attendance_records = [
            record for record in attendance_records
            if record["student_id"] == selected_student
        ]

    all_students = get_all_students()

    return render_template(
        "attendance.html",
        attendance=attendance_records,
        students=all_students,
        selected_date=selected_date,
        selected_student=selected_student
    )


@main.route("/camera")
def camera():

    return render_template(
        "camera.html",
        camera_running=(
            camera_service is not None
            and camera_service.camera is not None
            and camera_service.camera.isOpened()
        )
    )


@main.route("/start-camera", methods=["POST"])
def start_camera():

    global camera_service

    print("START CAMERA ROUTE CALLED")

    if camera_service is None:
        camera_service = CameraService()

    success, message = camera_service.start_camera()

    print("Camera success:", success)
    print("Camera message:", message)
    print("Camera object:", camera_service.camera)

    if camera_service.camera is not None:
        print("Camera opened:", camera_service.camera.isOpened())

    flash(message)

    return redirect(url_for("main.camera"))

@main.route("/video-feed")
def video_feed():

    if camera_service is None or camera_service.camera is None:
        return "Camera is not running.", 400

    return Response(
        camera_service.generate_frames(),
        mimetype="multipart/x-mixed-replace; boundary=frame"
    )


@main.route("/stop-camera", methods=["POST"])
def stop_camera():

    global camera_service

    if camera_service is not None:
        camera_service.stop_camera()
        camera_service = None

    flash("Camera stopped successfully.")

    return redirect(url_for("main.camera"))

@main.route("/students/<student_id>/delete", methods=["POST"])
def remove_student(student_id):
    success, message = delete_student(student_id)
    flash(message)
    return redirect(url_for("main.students"))