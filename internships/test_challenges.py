# File: internships/test_challenges.py
# Run with: python manage.py test internships
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from .models import InternshipRequest, StudentProfile

URL = '/api/v1/requests/'
JOB = {'company_name': 'TechCorp', 'position': 'Backend Intern',
       'start_date': '2027-02-01', 'end_date': '2027-05-31'}
DETAIL = {'student_id': 'S100', 'gpa': '3.50', 'major': 'IT'}


class Base(APITestCase):
    def setUp(self):
        User = get_user_model()
        self.alice = User.objects.create_user('alice')
        self.bob = User.objects.create_user('bob')
        self.new = User.objects.create_user('new')
        self.staff = User.objects.create_user('staff', is_staff=True)
        self.alice_p = StudentProfile.objects.create(user=self.alice, student_id='S1', gpa='3.00', major='IT')
        self.bob_p = StudentProfile.objects.create(user=self.bob, student_id='S2', gpa='3.00', major='CS')
        self.req = InternshipRequest.objects.create(student=self.alice_p, **JOB)
        self.one = f'{URL}{self.req.pk}/'

    def login(self, user):
        self.client.force_authenticate(user)


class ChallengeANested(Base):
    def test_create_makes_new_profile(self):
        self.login(self.new)
        r = self.client.post(URL, {**JOB, 'student_detail': DETAIL}, format='json')
        self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual(r.data['student_detail']['student_id'], 'S100')
        self.assertEqual(self.new.student_profile.major, 'IT')

    def test_create_updates_existing_profile_with_same_student_id(self):
        self.login(self.alice)
        r = self.client.post(URL, {**JOB, 'student_detail': {**DETAIL, 'student_id': 'S1'}}, format='json')
        self.assertEqual(r.status_code, 201, r.data)
        self.alice_p.refresh_from_db()
        self.assertEqual(str(self.alice_p.gpa), '3.50')
        self.assertEqual(StudentProfile.objects.count(), 2)

    def test_patch_one_nested_field(self):
        self.login(self.alice)
        r = self.client.patch(self.one, {'student_detail': {'major': 'Data Science'}}, format='json')
        self.assertEqual(r.status_code, 200, r.data)
        self.alice_p.refresh_from_db()
        self.assertEqual((self.alice_p.major, self.alice_p.student_id), ('Data Science', 'S1'))

    def test_put_nested(self):
        self.login(self.alice)
        r = self.client.put(self.one, {**JOB, 'position': 'QA', 'student_detail': DETAIL}, format='json')
        self.assertEqual(r.status_code, 200, r.data)
        self.assertEqual(r.data['student_detail']['student_id'], 'S100')

    def test_nested_errors(self):
        self.login(self.new)
        for bad in ({'student_id': 'S1'}, {'gpa': '1.50'}, {'student_id': 'x' * 21}):
            r = self.client.post(URL, {**JOB, 'student_detail': {**DETAIL, **bad}}, format='json')
            self.assertEqual(r.status_code, 400)
            self.assertIn(list(bad)[0], r.data['student_detail'])
        self.assertFalse(StudentProfile.objects.filter(user=self.new).exists())

    def test_no_profile_and_no_detail(self):
        self.login(self.new)
        self.assertEqual(self.client.post(URL, JOB, format='json').status_code, 400)

    def test_plain_id_still_works(self):
        self.login(self.alice)
        r = self.client.post(URL, {**JOB, 'student': self.alice_p.pk}, format='json')
        self.assertEqual(r.status_code, 201, r.data)

    def test_dates(self):
        self.login(self.alice)
        r = self.client.post(URL, {**JOB, 'end_date': '2027-01-01'}, format='json')
        self.assertEqual(r.status_code, 400)
        r = self.client.patch(self.one, {'end_date': '2027-01-01'}, format='json')
        self.assertEqual(r.status_code, 400)


class ChallengeBFilter(Base):
    def test_filter_and_search(self):
        InternshipRequest.objects.create(student=self.bob_p, status='APPROVED', **{**JOB, 'company_name': 'DataSoft'})
        self.login(self.alice)
        names = lambda q: [x['company_name'] for x in self.client.get(URL + q).data]
        self.assertEqual(names('?status=APPROVED'), ['DataSoft'])
        self.assertEqual(names('?search=techcorp'), ['TechCorp'])
        self.assertEqual(names('?status=APPROVED&search=TechCorp'), [])
        self.assertEqual(self.client.get(URL + '?status=WRONG').status_code, 400)

    def test_list_has_no_n_plus_1(self):
        for _ in range(5):
            InternshipRequest.objects.create(student=self.bob_p, **JOB)
        self.login(self.alice)
        with self.assertNumQueries(1):
            self.client.get(URL)


class ChallengeCPermissions(Base):
    def test_anonymous_blocked(self):
        self.assertIn(self.client.get(URL).status_code, (401, 403))

    def test_other_student_is_read_only(self):
        self.login(self.bob)
        self.assertEqual(self.client.get(self.one).status_code, 200)
        self.assertEqual(self.client.patch(self.one, {'position': 'x'}, format='json').status_code, 403)
        self.assertEqual(self.client.put(self.one, JOB, format='json').status_code, 403)
        self.assertEqual(self.client.delete(self.one).status_code, 403)

    def test_cannot_create_for_someone_else(self):
        self.login(self.bob)
        r = self.client.post(URL, {**JOB, 'student': self.alice_p.pk}, format='json')
        self.assertEqual(r.status_code, 403)

    def test_owner_can_edit_and_delete(self):
        self.login(self.alice)
        self.assertEqual(self.client.patch(self.one, {'position': 'x'}, format='json').status_code, 200)
        self.assertEqual(self.client.delete(self.one).status_code, 204)

    def test_only_staff_approve_or_reject(self):
        self.login(self.alice)
        self.assertEqual(self.client.post(self.one + 'approve/').status_code, 403)
        self.login(self.staff)
        self.assertEqual(self.client.post(self.one + 'approve/').data['data']['status'], 'APPROVED')
        self.assertEqual(self.client.post(self.one + 'reject/').data['data']['status'], 'REJECTED')

    def test_profiles(self):
        url = '/api/v1/students/'
        self.login(self.new)
        self.assertEqual(self.client.post(url, DETAIL, format='json').status_code, 201)
        self.assertEqual(self.client.post(url, {**DETAIL, 'student_id': 'S9'}, format='json').status_code, 400)
        self.assertEqual(self.client.patch(f'{url}{self.alice_p.pk}/', {'major': 'x'}, format='json').status_code, 403)
