
"""Create role groups and demo accounts for testing and screenshots.

Usage: python manage.py seed_demo
"""

from datetime import date

from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand

from accounts.models import CustomUser, InternshipRequest


DEMO_PASSWORD = 'Demo@12345'

USERS = [
    # username, first, last, email, student_id, faculty, group, superuser
    ('student1', 'Anan', 'Suksawat', 'student1@example.com',
     '6511001', 'Information Technology', 'Student', False),

    ('student2', 'Mali', 'Chaiyo', 'student2@example.com',
     '6511002', 'Information Technology', 'Student', False),

    ('lecturer1', 'Dr. Somchai', 'Prasert', 'lecturer1@example.com',
     None, 'Information Technology', 'Lecturer', False),

    ('admin1', 'System', 'Admin', 'admin1@example.com',
     None, None, 'Admin', True),
]

REQUESTS = [
    ('student1', 'Agoda', 'Backend Developer Intern',
     'Django / REST API team.', 'Pending', '2027-01-10', '2027-05-10'),

    ('student1', 'SCB TechX', 'Data Analyst Intern',
     'Analytics team, 4 months.', 'Approved', '2027-02-01', '2027-06-01'),

    ('student2', 'LINE Thailand', 'Frontend Developer Intern',
     'React web team.', 'Pending', '2027-01-15', '2027-04-15'),

    ('student2', 'True Digital', 'QA Tester Intern',
     'Manual + automated tests.', 'Rejected', '2027-03-01', '2027-07-01'),
]


class Command(BaseCommand):
    help = 'Create role groups, demo users and sample internship requests.'

    def handle(self, *args, **options):

        # Create role groups
        for name in ('Student', 'Lecturer', 'Admin'):
            Group.objects.get_or_create(name=name)

        users = {}

        # Create or update demo users
        for (
            username, first, last, email, sid,
            faculty, group, superuser
        ) in USERS:

            user, created = CustomUser.objects.get_or_create(
                username=username
            )

            user.first_name = first
            user.last_name = last
            user.email = email
            user.student_id = sid
            user.faculty = faculty
            user.is_staff = superuser
            user.is_superuser = superuser

            user.set_password(DEMO_PASSWORD)
            user.save()

            user.groups.set([
                Group.objects.get(name=group)
            ])

            users[username] = user

            self.stdout.write(
                f"{'Created' if created else 'Updated'} "
                f"{username} ({group})"
            )

        lecturer = users['lecturer1']

        # Create or update sample internship requests
        for (
            username, company, position, desc,
            request_status, start, end
        ) in REQUESTS:

            req, _ = InternshipRequest.objects.get_or_create(
                student=users[username],
                company_name=company,
                position=position,
                defaults={'description': desc}
            )

            req.description = desc
            req.status = request_status
            req.start_date = date.fromisoformat(start)
            req.end_date = date.fromisoformat(end)

            if request_status != 'Pending':
                req.reviewed_by = lecturer
                req.review_comment = (
                    'Great company match, approved.'
                    if request_status == 'Approved'
                    else 'Please choose a role closer to your major.'
                )

            req.save()

        self.stdout.write(
            self.style.SUCCESS(
                'Demo data ready. '
                f'Password for all demo users: {DEMO_PASSWORD}'
            )
        )
