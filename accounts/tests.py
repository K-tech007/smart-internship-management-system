from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from .models import CustomUser, InternshipRequest


class BaseSetup(TestCase):
    def setUp(self):
        self.g_student = Group.objects.create(name='Student')
        self.g_lecturer = Group.objects.create(name='Lecturer')
        self.g_admin = Group.objects.create(name='Admin')
        self.student = CustomUser.objects.create_user(
            'stu', password='Pass12345!', faculty='IT', student_id='6500001')
        self.student.groups.add(self.g_student)
        self.lecturer = CustomUser.objects.create_user(
            'lec', password='Pass12345!', faculty='IT')
        self.lecturer.groups.add(self.g_lecturer)
        self.other_lecturer = CustomUser.objects.create_user(
            'lec2', password='Pass12345!', faculty='Business')
        self.other_lecturer.groups.add(self.g_lecturer)
        self.admin = CustomUser.objects.create_superuser(
            'boss', password='Pass12345!')


class ChallengeAProfileTests(BaseSetup):
    def test_anonymous_redirects_to_login(self):
        r = self.client.get(reverse('profile'))
        self.assertRedirects(r, '/login/?next=/profile/')

    def test_profile_shows_fields_and_role(self):
        self.client.login(username='stu', password='Pass12345!')
        r = self.client.get(reverse('profile'))
        self.assertContains(r, 'stu')
        self.assertContains(r, '6500001')
        self.assertContains(r, 'IT')
        self.assertContains(r, 'Student')


class ChallengeBRegisterTests(BaseSetup):
    def test_register_creates_student_who_can_log_in(self):
        r = self.client.post(reverse('register'), {
            'username': 'newbie', 'first_name': 'New', 'last_name': 'Bie',
            'email': 'newbie@example.com', 'student_id': '6600099',
            'faculty': 'Engineering',
            'password1': 'Str0ngPass!word', 'password2': 'Str0ngPass!word',
        })
        self.assertRedirects(r, reverse('login'))
        user = CustomUser.objects.get(username='newbie')
        self.assertEqual(user.student_id, '6600099')
        self.assertEqual(user.faculty, 'Engineering')
        self.assertTrue(user.groups.filter(name='Student').exists())
        self.assertTrue(self.client.login(username='newbie',
                                          password='Str0ngPass!word'))

    def test_password_mismatch_rejected(self):
        self.client.post(reverse('register'), {
            'username': 'bad', 'email': 'b@example.com', 'student_id': '1',
            'faculty': 'X', 'password1': 'Str0ngPass!word',
            'password2': 'different!word1'})
        self.assertFalse(CustomUser.objects.filter(username='bad').exists())


class ChallengeCDashboardTests(BaseSetup):
    def test_student_sees_my_requests(self):
        self.client.login(username='stu', password='Pass12345!')
        r = self.client.get(reverse('dashboard'))
        self.assertContains(r, 'My Requests')
        self.assertNotContains(r, 'Review Queue</h2>')
        self.assertNotContains(r, 'User Controls')

    def test_lecturer_sees_review_queue(self):
        self.client.login(username='lec', password='Pass12345!')
        r = self.client.get(reverse('dashboard'))
        self.assertContains(r, 'Review Queue')
        self.assertNotContains(r, 'User Controls')

    def test_admin_sees_user_controls(self):
        self.client.login(username='boss', password='Pass12345!')
        r = self.client.get(reverse('dashboard'))
        self.assertContains(r, 'User Controls')


class ChallengeDRequestTests(BaseSetup):
    def test_student_creates_request(self):
        self.client.login(username='stu', password='Pass12345!')
        self.client.post(reverse('request_create'), {
            'company_name': 'Agoda', 'position': 'Backend Intern'})
        req = InternshipRequest.objects.get()
        self.assertEqual(req.student, self.student)
        self.assertEqual(req.status, 'Pending')

    def test_lecturer_cannot_create_request(self):
        self.client.login(username='lec', password='Pass12345!')
        r = self.client.get(reverse('request_create'))
        self.assertEqual(r.status_code, 403)

    def test_lecturer_approves_request(self):
        req = InternshipRequest.objects.create(
            student=self.student, company_name='SCB', position='Data Intern')
        self.client.login(username='lec', password='Pass12345!')
        self.client.post(reverse('request_review', args=[req.pk]),
                         {'decision': 'Approved', 'review_comment': 'Good'})
        req.refresh_from_db()
        self.assertEqual(req.status, 'Approved')
        self.assertEqual(req.reviewed_by, self.lecturer)

    def test_lecturer_from_other_faculty_cannot_review(self):
        req = InternshipRequest.objects.create(
            student=self.student, company_name='SCB', position='Data Intern')
        self.client.login(username='lec2', password='Pass12345!')
        r = self.client.post(reverse('request_review', args=[req.pk]),
                             {'decision': 'Approved'})
        self.assertEqual(r.status_code, 403)
        req.refresh_from_db()
        self.assertEqual(req.status, 'Pending')

    def test_student_cannot_review(self):
        req = InternshipRequest.objects.create(
            student=self.student, company_name='SCB', position='Data Intern')
        self.client.login(username='stu', password='Pass12345!')
        r = self.client.post(reverse('request_review', args=[req.pk]),
                             {'decision': 'Approved'})
        self.assertEqual(r.status_code, 403)

    def test_student_blocked_from_lecturer_dashboard(self):
        self.client.login(username='stu', password='Pass12345!')
        r = self.client.get(reverse('lecturer_dashboard'))
        self.assertEqual(r.status_code, 403)
        self.assertContains(r, 'Access Denied', status_code=403)

    def test_admin_can_open_request_admin(self):
        self.client.login(username='boss', password='Pass12345!')
        r = self.client.get('/admin/accounts/internshiprequest/')
        self.assertEqual(r.status_code, 200)
<<<<<<< HEAD
=======


# ---------------------------------------------------------------------------
# Lab 06: REST API (DRF)
# ---------------------------------------------------------------------------
from rest_framework import status  # noqa: E402
from rest_framework.test import APIClient  # noqa: E402

LIST_URL = '/api/v1/internships/'
APIVIEW_URL = '/api/v1/apiview/internships/'
PAYLOAD = {
    'company_name': 'Agoda',
    'position': 'Backend Developer Intern',
    'start_date': '2027-01-10',
    'end_date': '2027-05-10',
}


class Lab06APITests(BaseSetup):
    def setUp(self):
        super().setUp()
        self.api = APIClient()

    def as_user(self, username):
        self.api.force_authenticate(CustomUser.objects.get(username=username))

    def test_anonymous_is_rejected(self):
        r = self.api.get(LIST_URL)
        self.assertIn(r.status_code, (401, 403))

    def test_get_list_empty_returns_200(self):
        self.as_user('stu')
        r = self.api.get(LIST_URL)
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(r.json(), [])

    def test_post_creates_201_with_logged_in_student(self):
        self.as_user('stu')
        r = self.api.post(LIST_URL, PAYLOAD, format='json')
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)
        body = r.json()
        self.assertEqual(body['student']['username'], 'stu')
        self.assertEqual(body['status'], 'Pending')

    def test_post_ignores_read_only_status(self):
        self.as_user('stu')
        r = self.api.post(LIST_URL, {**PAYLOAD, 'status': 'Approved'},
                          format='json')
        self.assertEqual(r.json()['status'], 'Pending')

    def test_post_invalid_returns_400(self):
        self.as_user('stu')
        r = self.api.post(LIST_URL, {'company_name': 'X'}, format='json')
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('position', r.json())
        self.assertIn('start_date', r.json())

    def test_post_end_before_start_returns_400(self):
        self.as_user('stu')
        r = self.api.post(LIST_URL, {**PAYLOAD, 'end_date': '2026-01-01'},
                          format='json')
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('end_date', r.json())

    def test_full_crud_cycle(self):
        self.as_user('stu')
        pk = self.api.post(LIST_URL, PAYLOAD, format='json').json()['id']
        url = f'{LIST_URL}{pk}/'

        r = self.api.get(url)
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(r.json()['company_name'], 'Agoda')

        r = self.api.put(url, {**PAYLOAD, 'company_name': 'LINE Thailand',
                               'position': 'Frontend Intern'}, format='json')
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(r.json()['company_name'], 'LINE Thailand')

        r = self.api.patch(url, {'position': 'Fullstack Intern'}, format='json')
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(r.json()['position'], 'Fullstack Intern')

        r = self.api.delete(url)
        self.assertEqual(r.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(self.api.get(url).status_code,
                         status.HTTP_404_NOT_FOUND)

    def test_missing_item_returns_404(self):
        self.as_user('stu')
        self.assertEqual(self.api.get(f'{LIST_URL}9999/').status_code,
                         status.HTTP_404_NOT_FOUND)

    def test_student_cannot_see_other_students_request(self):
        other = CustomUser.objects.create_user('stu2', password='Pass12345!')
        other.groups.add(self.g_student)
        req = InternshipRequest.objects.create(
            student=other, company_name='A', position='B')
        self.as_user('stu')
        self.assertEqual(self.api.get(f'{LIST_URL}{req.pk}/').status_code,
                         status.HTTP_404_NOT_FOUND)

    def test_lecturer_cannot_post(self):
        self.as_user('lec')
        r = self.api.post(LIST_URL, PAYLOAD, format='json')
        self.assertEqual(r.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_sees_all(self):
        InternshipRequest.objects.create(
            student=self.student, company_name='A', position='B')
        self.as_user('boss')
        self.assertEqual(len(self.api.get(LIST_URL).json()), 1)

    def test_apiview_get_and_post(self):
        self.as_user('stu')
        r = self.api.post(APIVIEW_URL, PAYLOAD, format='json')
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)
        r = self.api.get(APIVIEW_URL)
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(len(r.json()), 1)
        r = self.api.post(APIVIEW_URL, {}, format='json')
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)


# ---------------------------------------------------------------------------
# Lab 06: Advanced Challenges A-C
# ---------------------------------------------------------------------------
class Lab06ChallengeTests(BaseSetup):
    def setUp(self):
        super().setUp()
        self.api = APIClient()
        self.student.email = 'stu@example.com'
        self.student.save()
        for status_value in ('Pending', 'Approved', 'Rejected'):
            InternshipRequest.objects.create(
                student=self.student, company_name=f'Co {status_value}',
                position='Intern', status=status_value)
        self.api.force_authenticate(self.student)

    # Challenge A: nested serializer output
    def test_student_is_nested_object(self):
        item = self.api.get(LIST_URL).json()[0]
        self.assertEqual(item['student'], {
            'id': self.student.id,
            'username': 'stu',
            'email': 'stu@example.com',
            'role': 'Student',
        })

    def test_student_in_payload_is_ignored(self):
        r = self.api.post(LIST_URL, {**PAYLOAD, 'student': self.admin.id},
                          format='json')
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)
        self.assertEqual(r.json()['student']['username'], 'stu')

    # Challenge B: query parameter filtering
    def test_filter_by_status_uppercase(self):
        r = self.api.get(LIST_URL, {'status': 'APPROVED'})
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual([i['status'] for i in r.json()], ['Approved'])

    def test_filter_is_case_insensitive(self):
        for value in ('pending', 'Pending', 'PENDING'):
            r = self.api.get(LIST_URL, {'status': value})
            self.assertEqual([i['status'] for i in r.json()], ['Pending'])

    def test_no_filter_returns_all(self):
        self.assertEqual(len(self.api.get(LIST_URL).json()), 3)

    def test_invalid_status_returns_400(self):
        r = self.api.get(LIST_URL, {'status': 'DONE'})
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('status', r.json())

    def test_filter_keeps_role_rules(self):
        other = CustomUser.objects.create_user('stu2', password='Pass12345!')
        other.groups.add(self.g_student)
        InternshipRequest.objects.create(
            student=other, company_name='X', position='Y', status='Approved')
        r = self.api.get(LIST_URL, {'status': 'APPROVED'})
        self.assertEqual(len(r.json()), 1)

    # Challenge C: start_date strictly earlier than end_date
    def test_same_start_and_end_date_rejected(self):
        r = self.api.post(LIST_URL, {**PAYLOAD, 'end_date': PAYLOAD['start_date']},
                          format='json')
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('end_date', r.json())

    def test_end_before_start_rejected(self):
        r = self.api.post(LIST_URL, {**PAYLOAD, 'start_date': '2027-06-01'},
                          format='json')
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)

    def test_valid_dates_accepted(self):
        r = self.api.post(LIST_URL, PAYLOAD, format='json')
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)

    def test_patch_one_date_checked_against_saved_value(self):
        pk = self.api.post(LIST_URL, PAYLOAD, format='json').json()['id']
        r = self.api.patch(f'{LIST_URL}{pk}/', {'end_date': '2027-01-01'},
                           format='json')
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)
        r = self.api.patch(f'{LIST_URL}{pk}/', {'end_date': '2027-08-01'},
                           format='json')
        self.assertEqual(r.status_code, status.HTTP_200_OK)
>>>>>>> origin/main
