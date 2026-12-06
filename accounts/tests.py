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
