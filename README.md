# Smart Internship Management System

A Django-based Smart Internship Management System with a Custom User Model, session authentication, role-based access control (Student / Lecturer / Admin), and an internship request workflow.

<<<<<<< HEAD
DTI412 Special Topic in Application Development – Lab 05 (Parts 1–7 + Challenges A–D).

**Team:** Sai Thet Htut Lin (240702404075) · Swe Yee Hnin (240702403972) · Aung Min Khant (240702403942)

📄 **Challenge documentation and screenshots:** [docs/CHALLENGES.md](docs/CHALLENGES.md)
=======
DTI412 Special Topic in Application Development – Lab 05 (Parts 1–7 + Challenges A–D) and Lab 06 (REST API with Django REST Framework).

**Team:** Sai Thet Htut Lin (240702404075) · Swe Yee Hnin (240702403972) · Aung Min Khant (240702403942)

📄 **Lab 05 challenge documentation:** [docs/CHALLENGES.md](docs/CHALLENGES.md)
📄 **Lab 06 REST API documentation & submission checklist:** [docs/LAB06.md](docs/LAB06.md)
>>>>>>> origin/main

## Features

| Area | What it does |
|---|---|
| Authentication | Login, logout, protected views (`@login_required`) |
| Custom User | `CustomUser(AbstractUser)` with `student_id` and `faculty` |
| RBAC | Django Groups `Student`, `Lecturer`, `Admin`; unauthorized access returns 403 |
| Challenge A | `/profile/`: username, email, student ID, faculty, role |
| Challenge B | `/register/`: sign-up form (UserCreationForm subclass); new users join the Student group |
| Challenge C | `/dashboard/`: different widgets per role |
| Challenge D | `InternshipRequest`: students submit, lecturers approve/reject, admin manages all |
<<<<<<< HEAD
=======
| Lab 06 REST API | DRF `ModelSerializer`, `APIView` and Generic Views at `/api/v1/internships/` (full CRUD, role-aware) |
>>>>>>> origin/main
| Secrets | `SECRET_KEY` / `DEBUG` loaded from `.env` with python-dotenv |

## Setup

```powershell
git clone https://github.com/K-tech007/smart-internship-management-system.git
cd smart-internship-management-system
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env      # then put your own SECRET_KEY in .env
python manage.py migrate
python manage.py seed_demo  # optional: groups + demo users (password Demo@12345)
python manage.py runserver
```

Open http://127.0.0.1:8000/ and log in as `student1`, `lecturer1` or `admin1`.

## Main URLs

| URL | Description |
|---|---|
| `/login/`, `/logout/`, `/register/` | Authentication |
| `/dashboard/` | Role-based dashboard |
| `/profile/` | My profile |
| `/requests/`, `/requests/new/` | Student: my requests / new request |
| `/lecturer/` | Lecturer review queue (403 for others) |
| `/admin/` | Django admin |
<<<<<<< HEAD
=======
| `/api/v1/internships/` | REST API: list (GET) / create (POST) |
| `/api/v1/internships/<id>/` | REST API: retrieve / update (PUT, PATCH) / delete |
| `/api/v1/apiview/internships/` | Same list/create written with `APIView` |
| `/api-auth/login/` | DRF Browsable API login |
>>>>>>> origin/main

## Tests

```powershell
python manage.py test accounts
```
