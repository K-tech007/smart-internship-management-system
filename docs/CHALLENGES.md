# Lab 05 – Challenges A–D Documentation

**Course:** DTI412 Special Topic in Application Development
**Project:** Smart Internship Management System (Django 6.1, Custom User Model, RBAC, python-dotenv)
**Team members:**

| Name | Student ID |
|---|---|
| Sai Thet Htut Lin | 240702404075 |
| Swe Yee Hnin | 240702403972 |
| Aung Min Khant | 240702403942 |

This document explains what was built for each challenge, which files were changed, how to test it, and the proof screenshots (all in [`docs/screenshots/`](screenshots/)). Each screenshot has a dark strip at the top that shows the exact URL and the time it was taken.

---

## Demo accounts (local development only)

Run `python manage.py seed_demo` to create the role groups, these accounts and sample requests.
All demo accounts use the password **`Demo@12345`**.

| Username | Role (Group) | Faculty |
|---|---|---|
| `student1`, `student2` | Student | Information Technology |
| `lecturer1` | Lecturer | Information Technology |
| `admin1` | Admin (superuser) | – |

---

## Challenge A – Profile Page (`/profile/`)

**Requirement:** show username, email, student_id, faculty and assigned role. Only logged-in users can view it; anonymous users are redirected to login.

**Implementation**
- `accounts/views.py` → `profile()` is protected by `@login_required`.
- `accounts/roles.py` → `get_role(user)` works out the role from Django Groups (superuser or `Admin` group means Admin, then Lecturer, then Student, otherwise "Not Assigned").
- `config/settings.py` → `LOGIN_URL = 'login'`, so `@login_required` redirects to `/login/?next=/profile/`.
- Template: `accounts/templates/accounts/profile.html`.

**Proof**
| Screenshot | Shows |
|---|---|
| ![A1](screenshots/A1_profile_page.png) | `A1_profile_page.png`: profile of the logged-in user with all 5 fields and the role badge |
| ![A2](screenshots/A2_profile_requires_login.png) | `A2_profile_requires_login.png`: an anonymous visit to `/profile/` is redirected to `/login/?next=/profile/` |

---

## Challenge B – Registration Page (`/register/`)

**Requirement:** a `/register/` view using a `UserCreationForm` subclass that saves `student_id` and `faculty`. New users can register, are saved in the database, and can log in.

**Implementation**
- `accounts/forms.py` → `CustomUserCreationForm(UserCreationForm)` with `Meta.model = CustomUser` and the extra fields `email`, `student_id`, `faculty` (all required).
- `accounts/views.py` → `register()` validates the form, saves the user, **adds the user to the `Student` group automatically**, shows a success message and redirects to login.
- Django's password validators still apply (length, similarity, common passwords, numeric only).
- Template: `accounts/templates/accounts/register.html`.

**Proof**
| Screenshot | Shows |
|---|---|
| ![B1](screenshots/B1_register_form.png) | `B1_register_form.png`: registration form filled in for `student3` |
| ![B2](screenshots/B2_register_success.png) | `B2_register_success.png`: account created, redirected to login with a success message |
| ![B3](screenshots/B3_new_user_logged_in.png) | `B3_new_user_logged_in.png`: the new user logs in and lands on the Student dashboard |
| ![D6](screenshots/D6_admin_customuser_table.png) | `D6_admin_customuser_table.png`: the new user is stored in the CustomUser table (Django admin) |

---

## Challenge C – Dynamic Dashboard (`/dashboard/`)

**Requirement:** the dashboard shows different widgets for each role: Student → *My Requests*, Lecturer → *Review Queue*, Admin → *User Controls*.

**Implementation**
- `accounts/views.py` → `dashboard()` calls `get_role()` and only loads the data that role needs.
- `accounts/templates/accounts/dashboard.html` uses `{% if role == 'Student' %} … {% elif role == 'Lecturer' %} … {% elif role == 'Admin' %}` blocks.
- `accounts/context_processors.py` → `user_role` puts `{{ role }}` in every template, so the navigation bar also changes per role (e.g. only students see *My Requests*, only lecturers see *Review Queue*, only staff see *Admin*).

| Role | Widgets |
|---|---|
| Student | Request counters (total / pending / approved / rejected), *My Requests* table, "New Internship Request" button |
| Lecturer | *Review Queue* with Approve / Reject buttons, plus "Recently Reviewed" |
| Admin | System statistics, *User Controls* (Manage Users / Roles / All Requests links into Django admin), newest users, all requests |

**Proof**
| Screenshot | Shows |
|---|---|
| ![C1](screenshots/C1_student_dashboard.png) | `C1_student_dashboard.png`: Student dashboard (My Requests) |
| ![C2](screenshots/C2_lecturer_dashboard.png) | `C2_lecturer_dashboard.png`: Lecturer dashboard (Review Queue) |
| ![C3](screenshots/C3_admin_dashboard.png) | `C3_admin_dashboard.png`: Admin dashboard (User Controls) |

---

## Challenge D – Internship Request Module

**Requirement:** an `InternshipRequest` model (student, company_name, position, status). Students create requests, Lecturers approve or reject them, Admin manages all records.

**Model** (`accounts/models.py`, migration `0002_internshiprequest.py`)

| Field | Type | Notes |
|---|---|---|
| `student` | FK → CustomUser | owner of the request |
| `company_name` | CharField(150) | |
| `position` | CharField(100) | |
| `description` | TextField | optional |
| `status` | CharField | `Pending` (default) / `Approved` / `Rejected` |
| `reviewed_by` | FK → CustomUser | lecturer who decided |
| `review_comment` | TextField | optional lecturer feedback |
| `created_at`, `updated_at` | DateTime | automatic |

**URLs & access rules**

| URL | View | Who can use it |
|---|---|---|
| `/requests/` | `my_requests` | Student only (sees **only their own** requests) |
| `/requests/new/` | `request_create` | Student only; `student` is set from `request.user`, never from the form |
| `/requests/<id>/review/` | `request_review` (POST only) | Lecturer (only requests from students in **their own faculty**) or Admin |
| `/lecturer/` | `lecturer_dashboard` | Lecturer group or superuser (Part 5 RBAC) |
| `/admin/accounts/internshiprequest/` | Django admin | Admin: list, filter, search, edit status inline, delete |

Anyone else gets **403 Forbidden** (`raise PermissionDenied`, custom page in `templates/403.html`).

**Proof**
| Screenshot | Shows |
|---|---|
| ![D1](screenshots/D1_student_new_request.png) | `D1_student_new_request.png`: student fills in a new request |
| ![D2](screenshots/D2_student_request_submitted.png) | `D2_student_request_submitted.png`: request saved with status **Pending** |
| ![D3](screenshots/D3_lecturer_approved_request.png) | `D3_lecturer_approved_request.png`: lecturer approves it with a comment |
| ![D4](screenshots/D4_student_sees_approval.png) | `D4_student_sees_approval.png`: student sees **Approved** plus the lecturer's comment |
| ![D5](screenshots/D5_admin_manages_requests.png) | `D5_admin_manages_requests.png`: Admin manages all requests in Django admin |

---

## RBAC / Security checks

| Screenshot | Shows |
|---|---|
| ![R1](screenshots/R1_student_403_lecturer_page.png) | `R1_student_403_lecturer_page.png`: a Student opening `/lecturer/` gets **403 Access Denied** |
| ![R2](screenshots/R2_lecturer_403_create_request.png) | `R2_lecturer_403_create_request.png`: a Lecturer opening `/requests/new/` gets **403** |

Other security points:
- `SECRET_KEY` and `DEBUG` are loaded from `.env` (project root) with python-dotenv. `.env` is in `.gitignore`, and `.env.example` shows the keys needed.
- Approve/reject only accepts **POST** with a CSRF token (`@require_POST`, `{% csrf_token %}`).
- The `?next=` redirect after login is checked with `url_has_allowed_host_and_scheme` (no open redirect).

---

## Automated tests

`accounts/tests.py` has **14 tests** covering Challenges A–D and the RBAC rules. Run them with:

```powershell
python manage.py test accounts
```

Result: **Ran 14 tests … OK** (full output in [`test-results.txt`](test-results.txt)).

![T1](screenshots/T1_automated_tests_pass.png)

---

## Files added / changed

| File | Purpose |
|---|---|
| `accounts/models.py` | + `InternshipRequest` model |
| `accounts/migrations/0002_internshiprequest.py` | new table |
| `accounts/forms.py` | `CustomUserCreationForm`, `InternshipRequestForm`, `ReviewForm` |
| `accounts/roles.py` | `get_role()` helper for RBAC |
| `accounts/context_processors.py` | `{{ role }}` available in all templates |
| `accounts/views.py` | register, profile, dynamic dashboard, request create/list/review |
| `accounts/urls.py` | new routes |
| `accounts/admin.py` | CustomUser admin with extra fields, InternshipRequest admin |
| `accounts/templates/accounts/*.html` | shared `base.html` layout plus all pages |
| `templates/403.html` | custom Access Denied page |
| `accounts/management/commands/seed_demo.py` | demo groups, users and requests |
| `accounts/tests.py` | 14 automated tests |
| `config/settings.py` | `LOGIN_URL`, redirects, context processor |
| `requirements.txt` | re-saved as UTF-8 so `pip install -r` works |
