## Face Recognition-Based Smart Attendance Management System

A web-based attendance management system that uses real-time face recognition to automatically identify registered students and record their attendance.

## Features

- Real-time face detection and recognition.
- Student registration and profile management.
- Face registration and embedding storage.
- Automatic attendance marking.
- Duplicate attendance prevention.
- Attendance history with date and student filters.
- Dashboard with attendance statistics.
- Student editing and soft deletion.
- Automated testing using Pytest.

## 📸 Application Screenshots

### Dashboard
![Dashboard](screenshots/dashboard.png)

### Student Management
![Students](screenshots/students.png)

### Attendance
![Attendance](screenshots/attendance.png)

### Face Recognition
![Camera](screenshots/camera.png)

## Technologies Used

- **Programming Language:** Python
- **Backend:** Flask
- **Computer Vision:** OpenCV, YuNet, SFace
- **Database:** SQLite
- **Libraries:** NumPy, Pandas
- **Frontend:** HTML, CSS, JavaScript
- **Testing:** Pytest

## Project Structure

```text
face-attendance-system/
│
├── app/
│   ├── routes/
│   ├── services/
│   ├── templates/
│   └── static/
│       ├── css/
│       └── js/
│
├── database/
├── models/
├── data/
├── tests/
├── run.py
├── requirements.txt
├── .env
└── README.md
```

## Installation and Setup

1. Clone the repository:

   ```bash
   git clone YOUR_GITHUB_REPOSITORY_URL
   cd face-attendance-system
   ```

2. Create a virtual environment:

   ```bash
   python -m venv venv
   ```

3. Activate it on Windows:

   ```powershell
   venv\Scripts\Activate.ps1
   ```

4. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

5. Download the required YuNet and SFace ONNX models and place them inside the `models/` directory.

6. Configure your environment variables in `.env`.

7. Initialize the database:

   ```bash
   python -c "from database.db import create_tables; create_tables()"
   ```

8. Run the application:

   ```bash
   python run.py
   ```

## Running Tests

```bash
python -m pytest -v
```

**Current test result:** 13 tests passed.

## Recognition Workflow

1. Register a student.
2. Capture or upload the student's face image.
3. Detect and align the face using YuNet.
4. Extract the face embedding using SFace.
5. Store the embedding in SQLite.
6. Recognize students through the webcam.
7. Automatically record attendance for recognized students.

## Privacy and Limitations

- Face embeddings are biometric data and must be handled securely.
- Recognition accuracy depends on image quality, lighting, and the configured similarity threshold.
- The current system does not implement liveness detection.
- This project is a prototype and should be further secured before production deployment.

## Author

Developed as a Python and Computer Vision portfolio project.
