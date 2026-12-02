# AI-Based Online Examination and Proctoring System

An online examination platform built using Python and Django that allows administrators and faculty to manage examinations while students can attend exams online. The system includes AI-based webcam monitoring to identify suspicious activities during examinations.

## Features

### Admin
- Manage registered users.
- Manage system access.
- View system information.

### Faculty
- Create and manage examinations.
- Add and manage questions.
- View student examination results.
- View AI proctoring violation reports.

### Student
- Register and log in.
- View available examinations.
- Attend online examinations.
- Automatic timer and answer saving.
- Automatic result calculation.
- View examination results.

### AI Proctoring
- Webcam monitoring.
- Face detection using OpenCV.
- Multiple-face detection.
- No-face detection.
- Face-position monitoring.
- Browser tab-switch detection.
- Proctoring activity logging.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Django | Web framework |
| Django REST Framework | REST APIs |
| Oracle Database | Database |
| HTML5 | Frontend |
| CSS3 | Styling |
| JavaScript | Client-side functionality |
| Bootstrap 5 | Responsive UI |
| OpenCV | Face detection |
| NumPy | Image processing |
| Git & GitHub | Version control |

## Project Structure

```text
AI-online-exam-system/
│
├── accounts/
├── students/
├── exams/
├── questions/
├── results/
├── proctoring/
├── config/
├── templates/
├── static/
├── manage.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/jashwanthreddyb0612-lang/AI-online-exam-system.git
cd AI-online-exam-system
```

### 2. Create virtual environment

```bash
python -m venv venv
```

Activate it:

```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root and configure your database credentials.

Never upload `.env` or database passwords to GitHub.

### 5. Configure Oracle Database

Start and configure Oracle Database Free with the required database service and user credentials.

### 6. Apply migrations

```bash
python manage.py migrate
```

### 7. Create administrator account

```bash
python manage.py createsuperuser
```

### 8. Run the application

```bash
python manage.py runserver
```

Open:

http://127.0.0.1:8000/

## Security

- Role-based access control.
- Authenticated user access.
- CSRF protection.
- Student-specific examination results.
- Protected examination submissions.

## Project Status

Development version. Deployment and final integration testing are in progress.

## Author

**Jashwanth Reddy**

B.Tech – Computer Science and Engineering, 2026

GitHub: https://github.com/jashwanthreddyb0612-lang

---

This project was developed as a B.Tech final-year major project.
# AI-online-exam-system
