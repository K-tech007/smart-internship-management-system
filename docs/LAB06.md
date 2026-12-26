# Lab 06 – RESTful API with Django REST Framework (DRF)

**Course:** DTI412 Special Topic in Application Development
**Project:** Smart Internship Management System (extends Lab 05)
**Stack:** Django 6.1.3 · Django REST Framework 3.18.3 · SQLite
**Team members:**

| Name | Student ID |
|---|---|
| Sai Thet Htut Lin | 240702404075 |
| Swe Yee Hnin | 240702403972 |
| Aung Min Khant | 240702403942 |

This document covers what we built in each part of Lab 06 and how to run and test it. It ends with the **Submission Requirements & Checklist** and the proof screenshots.

---

## 1. Summary

We added a JSON REST API on top of the Lab 05 `InternshipRequest` model:

| Method | Endpoint | Action | Success code |
|---|---|---|---|
| `GET` | `/api/v1/internships/` | List internship requests | `200 OK` |
| `POST` | `/api/v1/internships/` | Create a request | `201 Created` |
| `GET` | `/api/v1/internships/<id>/` | Retrieve one request | `200 OK` |
| `PUT` | `/api/v1/internships/<id>/` | Full update | `200 OK` |
| `PATCH` | `/api/v1/internships/<id>/` | Partial update | `200 OK` |
| `DELETE` | `/api/v1/internships/<id>/` | Delete | `204 No Content` |
| `GET` / `POST` | `/api/v1/apiview/internships/` | Same list/create, written with `APIView` (Part 3) | `200` / `201` |

Error codes: `400 Bad Request` (invalid JSON payload), `401 Unauthorized` (no login), `403 Forbidden` (wrong role), `404 Not Found` (missing item, or an item the user may not see).

> **Note on app name:** the lab sheet places the code in an `internships` app. In our Lab 05 project, the `InternshipRequest` model was already in the `accounts` app with data and migrations, so we put the API files in `accounts/` instead of moving the model. The URLs and behaviour are exactly as the lab specifies.

---

## 2. Part 1 – Environment & DRF integration

```powershell
venv\Scripts\activate
python -m pip install djangorestframework
python -m pip freeze > requirements.txt
```

`config/settings.py`:

```python
INSTALLED_APPS = [
    # ... django.contrib apps ...

    # 3rd Party Packages
    'rest_framework',

    # Local Applications
    'accounts',
]

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.BasicAuthentication',    # Postman
        'rest_framework.authentication.SessionAuthentication',  # Browsable API
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
}
```

`BasicAuthentication` lets Postman send the username and password with every request. `SessionAuthentication` powers the login of the Browsable API at `/api-auth/login/`.

---

## 3. Part 2 – Model & ModelSerializer

**Model** (`accounts/models.py`): we added `start_date` and `end_date` to `InternshipRequest` and increased `company_name` to `max_length=200`. Migration: `accounts/migrations/0003_internshiprequest_end_date_and_more.py`. The date columns are nullable in the database so that rows from Lab 05 stay valid.

**Serializer** (`accounts/serializers.py`) – `InternshipRequestSerializer(serializers.ModelSerializer)`:

- `student = StudentSummarySerializer(read_only=True)`: shows the student as a nested object (`id`, `username`, `email`, `role`) instead of a raw id. See Challenge A.
- `read_only_fields`: `id`, `student`, `status`, `reviewed_by`, `review_comment`, `created_at`, `updated_at`. A client cannot set its own status to `Approved`, and the student always comes from the logged-in user.
- `start_date` / `end_date` are **required** in API requests.
- `validate()` requires `start_date` to be strictly earlier than `end_date` (`400` otherwise). See Challenge C.

---

## 4. Part 3 – Explicit API with `APIView`

`accounts/views_apiview.py` → `InternshipRequestListAPIView`, routed at `/api/v1/apiview/internships/`.

```python
class InternshipRequestListAPIView(APIView):
    permission_classes = [InternshipAPIPermission]

    def get(self, request):
        requests = internship_queryset(request.user)
        serializer = InternshipRequestSerializer(requests, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = InternshipRequestSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(student=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
```

---

## 5. Part 4 – Refactoring to Generic Views

`accounts/views_api.py`:

```python
class InternshipRequestListCreateView(generics.ListCreateAPIView):      # GET list, POST
    serializer_class = InternshipRequestSerializer
    permission_classes = [InternshipAPIPermission]

    def get_queryset(self):
        return internship_queryset(self.request.user)

    def perform_create(self, serializer):
        serializer.save(student=self.request.user)


class InternshipRequestDetailView(generics.RetrieveUpdateDestroyAPIView):  # GET, PUT, PATCH, DELETE
    serializer_class = InternshipRequestSerializer
    permission_classes = [InternshipAPIPermission]

    def get_queryset(self):
        return internship_queryset(self.request.user)
```

### APIView vs Generic Views

| Feature | APIView | Generic Views |
|---|---|---|
| Abstraction level | Low-level: handler methods written by hand | High-level: pre-built mixins and workflows |
| Main attributes | `def get()`, `def post()`, `def put()` | `queryset` / `get_queryset()`, `serializer_class` |
| Code size in this project | ~15 lines for **2** methods | ~10 lines for **6** methods (GET list/detail, POST, PUT, PATCH, DELETE) |
| Best for | Custom business logic, non-ORM tasks | Standard database-backed CRUD |

### Role-based access (keeps the Lab 05 RBAC rules)

`accounts/api_permissions.py` defines `InternshipAPIPermission` and `internship_queryset()`:

| Role | Can see (GET) | POST | PUT / PATCH / DELETE |
|---|---|---|---|
| Student | Only **own** requests | ✅ | Own requests **while Pending** |
| Lecturer | Pending requests of **own faculty** | ❌ 403 | ❌ 403 |
| Admin | All requests | ❌ 403 | ✅ any request |
| Anonymous | – | 401 | 401 |

A request the user is not allowed to see returns **404**, not 403, so the API does not reveal that the request exists.

---

## 6. Part 5 – URL routing

`accounts/urls.py`:

```python
path('api/v1/internships/', InternshipRequestListCreateView.as_view(), name='internship-list-create'),
path('api/v1/internships/<int:pk>/', InternshipRequestDetailView.as_view(), name='internship-detail'),
path('api/v1/apiview/internships/', InternshipRequestListAPIView.as_view(), name='internship-apiview'),
```

`config/urls.py`:

```python
path('admin/', admin.site.urls),
path('', include('accounts.urls')),
path('api-auth/', include('rest_framework.urls')),  # DRF Browsable API login
```

---

## 7. How to run & test

```powershell
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo      # demo users, password Demo@12345
python manage.py runserver
```

- Browsable API: http://127.0.0.1:8000/api/v1/internships/ (log in as `student1` / `Demo@12345` at `/api-auth/login/`).
- Automated tests: `python manage.py test accounts` → **37 tests, all pass** (13 from Lab 05, 13 API tests in `Lab06APITests` and 11 challenge tests in `Lab06ChallengeTests`). Full output: [`lab06-test-results.txt`](lab06-test-results.txt).

### Postman

1. Open Postman → **Import** → select [`docs/postman/Lab06_Internship_API.postman_collection.json`](postman/Lab06_Internship_API.postman_collection.json).
2. The collection already sets up **Basic Auth** (`student1` / `Demo@12345`) and `base_url = http://127.0.0.1:8000`.
3. Run the requests **in order** (or click **Run collection**). The POST saves the new id in `{{internship_id}}`, and requests 3–7 use that id.

| # | Request | Expected |
|---|---|---|
| 1 | `GET /api/v1/internships/` | 200 + JSON array |
| 2 | `POST /api/v1/internships/` | 201 + new object |
| 3 | `GET /api/v1/internships/{{internship_id}}/` | 200 |
| 4 | `PUT /api/v1/internships/{{internship_id}}/` | 200 (company/position changed) |
| 5 | `PATCH /api/v1/internships/{{internship_id}}/` | 200 |
| 6 | `DELETE /api/v1/internships/{{internship_id}}/` | 204 No Content |
| 7 | `GET` the deleted id | 404 |
| 8 | `POST` with missing fields | 400 + error messages |
| 9 | `GET /api/v1/apiview/internships/` | 200 |

Every request has a Postman test script that checks the status code. All 9 pass against the local server.

> **Why the list is not `[]`:** the lab sheet expects an empty array `[]` on the first GET. `seed_demo` creates two sample requests for `student1`, so the list shows those two. To get `[]`, test with a new student account that has no requests (register one at `/register/`, then set the `username` and `password` variables in the collection).

> **Why the DELETE URL is not `/1/`:** the lab sheet uses id `1`. Our collection deletes the request that it just created, so the URL uses `{{internship_id}}` and Postman fills in the real id. With freshly seeded data, `DELETE /api/v1/internships/1/` as `student1` also returns 204, because request #1 (Agoda) belongs to `student1` and is still Pending.

### Sample responses

`POST /api/v1/internships/` → **201 Created**

```json
{
  "id": 5,
  "student": {
    "id": 1,
    "username": "student1",
    "email": "student1@example.com",
    "role": "Student"
  },
  "company_name": "Agoda",
  "position": "Backend Developer Intern",
  "description": "",
  "start_date": "2027-01-10",
  "end_date": "2027-05-10",
  "status": "Pending",
  "reviewed_by": null,
  "reviewed_by_username": null,
  "review_comment": "",
  "created_at": "2026-12-18T06:34:58.289902Z",
  "updated_at": "2026-12-18T06:34:58.289902Z"
}
```

`POST` with only `company_name` → **400 Bad Request**

```json
{
  "position": ["This field is required."],
  "start_date": ["This field is required."],
  "end_date": ["This field is required."]
}
```

---

## 8. Submission Requirements & Checklist

| # | Requirement | Status | Evidence |
|---|---|---|---|
| 1 | GitHub repository URL with clean Lab 06 commits | ✅ | https://github.com/K-tech007/smart-internship-management-system (branch `lab06`) |
| 2 | Screenshot #1: DRF Browsable API at `/api/v1/internships/` | ✅ | [`screenshots/lab06/01_browsable_api.png`](screenshots/lab06/01_browsable_api.png) |
| 3 | Screenshot #2: Postman `GET /api/v1/internships/` → **200 OK** + JSON | ✅ | [`screenshots/lab06/02_postman_get_200.jpg`](screenshots/lab06/02_postman_get_200.jpg) |
| 4 | Screenshot #3: Postman `POST /api/v1/internships/` → **201 Created** | ✅ | [`screenshots/lab06/03_postman_post_201.jpg`](screenshots/lab06/03_postman_post_201.jpg) |
| 5 | Screenshot #4: Postman `DELETE /api/v1/internships/7/` → **204 No Content** | ✅ | [`screenshots/lab06/04_postman_delete_204.jpg`](screenshots/lab06/04_postman_delete_204.jpg) |
| + | Postman collection export | ✅ | [`postman/Lab06_Internship_API.postman_collection.json`](postman/Lab06_Internship_API.postman_collection.json) |
| + | Automated API tests | ✅ | 37/37 pass – [`lab06-test-results.txt`](lab06-test-results.txt) |

### Verification checklist

- [x] `djangorestframework` installed and listed in `requirements.txt`
- [x] `'rest_framework'` registered in `INSTALLED_APPS`
- [x] `InternshipRequest` has `company_name`, `position`, `start_date`, `end_date`, `status`, `created_at`
- [x] `InternshipRequestSerializer` (ModelSerializer) with nested `student` and read-only fields
- [x] `APIView` with `get()` and `post()` (`views_apiview.py`)
- [x] `ListCreateAPIView` + `RetrieveUpdateDestroyAPIView` (`views_api.py`)
- [x] Routes in `accounts/urls.py`, with `api-auth/` in `config/urls.py`
- [x] CRUD tested: 200, 201, 200, 200, 204, plus 400 and 404
- [x] Lab 05 features and tests still work
- [x] Postman screenshots #2–#4 added to `docs/screenshots/lab06/`
- [ ] `lab06` branch pushed to GitHub and merged into `main`

### Screenshot #1 – DRF Browsable API

![DRF Browsable API](screenshots/lab06/01_browsable_api.png)

### Screenshot #2 – Postman GET → 200 OK

![Postman GET 200](screenshots/lab06/02_postman_get_200.jpg)

### Screenshot #3 – Postman POST → 201 Created

![Postman POST 201](screenshots/lab06/03_postman_post_201.jpg)

### Screenshot #4 – Postman DELETE → 204 No Content

![Postman DELETE 204](screenshots/lab06/04_postman_delete_204.jpg)

Screenshots #2–#4 were taken in Postman with Basic Auth as `student1`. The POST created request **id 7**, and the DELETE removed that same request (`/api/v1/internships/7/`).

---

## 9. Advanced Challenges (Homework / Extra Credit)

| Challenge | Status | Where | Tests |
|---|---|---|---|
| A – Nested serializer output | ✅ | `accounts/serializers.py` → `StudentSummarySerializer` | 2 |
| B – Query parameter filtering | ✅ | `accounts/views_api.py` → `InternshipRequestListCreateView.get_queryset()` | 5 |
| C – Serializer field validation | ✅ | `accounts/serializers.py` → `InternshipRequestSerializer.validate()` | 4 |

### Challenge A – Nested serializer output

```python
class StudentSummarySerializer(serializers.ModelSerializer):
    role = serializers.SerializerMethodField()

    class Meta:
        model = get_user_model()
        fields = ['id', 'username', 'email', 'role']
        read_only_fields = fields

    def get_role(self, obj):
        return get_role(obj)          # Student / Lecturer / Admin from Lab 05 RBAC


class InternshipRequestSerializer(serializers.ModelSerializer):
    student = StudentSummarySerializer(read_only=True)
    ...
```

Before (raw id):

```json
"student": 1,
"student_username": "student1",
```

After (nested object):

```json
"student": {
  "id": 1,
  "username": "student1",
  "email": "student1@example.com",
  "role": "Student"
}
```

* `role` is not a database column. We compute it with `SerializerMethodField`, using the same `get_role()` helper as the Lab 05 dashboards.
* The nested field is `read_only=True`. The owner is always the logged-in user (`perform_create`), so a client that sends `"student": 5` in a POST cannot create a request for another user. A test checks this.
* The `student_username` field is gone because the nested object already contains the username. Screenshots #1–#4 in section 8 were taken before this challenge, so they still show the old `"student": 1` format.

![Challenge A – nested student](screenshots/lab06/05_challenge_a_nested_student.png)

### Challenge B – Query parameter filtering

```python
def get_queryset(self):
    queryset = internship_queryset(self.request.user)   # role rules first

    status = self.request.query_params.get('status')
    if status:
        match = next((s for s in VALID_STATUSES
                      if s.lower() == status.strip().lower()), None)
        if match is None:
            raise ValidationError({'status': f"Invalid status '{status}'. "
                                             "Use one of: PENDING, APPROVED, REJECTED."})
        queryset = queryset.filter(status=match)
    return queryset
```

| Request | Result |
|---|---|
| `GET /api/v1/internships/` | All requests the user may see |
| `GET /api/v1/internships/?status=APPROVED` | Only approved requests (200) |
| `GET /api/v1/internships/?status=pending` | Only pending requests; case does not matter |
| `GET /api/v1/internships/?status=DONE` | **400** `{"status": "Invalid status 'DONE'. Use one of: PENDING, APPROVED, REJECTED."}` |

* The database stores the values as `Pending`, `Approved` and `Rejected`. The lab sheet's example uses `APPROVED`, so the filter matches case-insensitively.
* The filter runs **after** the role rules. A student who asks for `?status=APPROVED` sees only their **own** approved requests, never other students' requests.
* An unknown status returns a clear 400 error instead of an empty list, so typos are easy to spot.

![Challenge B – filter by status](screenshots/lab06/06_challenge_b_status_filter.png)

![Challenge B – invalid status](screenshots/lab06/07_challenge_b_invalid_status.png)

### Challenge C – Serializer field validation

```python
def validate(self, attrs):
    # On PATCH only one date may be sent, so fall back to the saved value.
    start = attrs.get('start_date', getattr(self.instance, 'start_date', None))
    end = attrs.get('end_date', getattr(self.instance, 'end_date', None))
    if start and end and start >= end:
        raise serializers.ValidationError(
            {'end_date': 'start_date must be strictly earlier than end_date.'})
    return attrs
```

| Payload | Result |
|---|---|
| `start_date: 2027-01-10`, `end_date: 2027-05-10` | **201 Created** |
| `start_date: 2027-01-10`, `end_date: 2027-01-10` (same day) | **400** – not *strictly* earlier |
| `start_date: 2027-06-01`, `end_date: 2027-05-10` | **400** |
| `PATCH {"end_date": "2027-01-01"}` on a request starting 2027-01-10 | **400** – compared with the saved `start_date` |

Error response:

```json
{
  "end_date": ["start_date must be strictly earlier than end_date."]
}
```

We use the object-level `validate()` rather than `validate_end_date()`, because the rule compares **two** fields. The `getattr(self.instance, ...)` fallback makes the rule work for partial updates (PATCH) as well.

---

## 10. Files changed in Lab 06

| File | Change |
|---|---|
| `requirements.txt` | + `djangorestframework==3.18.3` |
| `config/settings.py` | `rest_framework` in `INSTALLED_APPS`, `REST_FRAMEWORK` settings |
| `config/urls.py` | `api-auth/` Browsable API login |
| `accounts/models.py` | `start_date`, `end_date`, `company_name` length 200 |
| `accounts/migrations/0003_…py` | Migration for the model change |
| `accounts/serializers.py` | **new** – `InternshipRequestSerializer`, `StudentSummarySerializer` (Challenges A, C) |
| `accounts/views_apiview.py` | **new** – Part 3 `APIView` |
| `accounts/views_api.py` | **new** – Part 4 Generic Views, `?status=` filter (Challenge B) |
| `accounts/api_permissions.py` | **new** – role-based API permission + queryset |
| `accounts/urls.py` | API routes |
| `accounts/tests.py` | + 13 API tests (`Lab06APITests`) and 11 challenge tests (`Lab06ChallengeTests`) |
| `accounts/management/commands/seed_demo.py` | Sample requests now have start/end dates |
| `docs/LAB06.md`, `docs/postman/`, `docs/screenshots/lab06/` | Documentation and evidence |
