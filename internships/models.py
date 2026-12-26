
from django.db import models
from django.conf import settings


class StudentProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='student_profile'
    )

    student_id = models.CharField(max_length=20, unique=True)
    gpa = models.DecimalField(max_digits=3, decimal_places=2)
    major = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.student_id} - {self.user.get_full_name()}"


class InternshipRequest(models.Model):

    STATUS_CHOICES = [
        ('PENDING', 'Pending Approval'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    ]

    student = models.ForeignKey(
        StudentProfile,
        on_delete=models.CASCADE,
        related_name='internship_requests'
    )

    company_name = models.CharField(max_length=150)
    position = models.CharField(max_length=100)
    start_date = models.DateField()
    end_date = models.DateField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='PENDING'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.company_name} ({self.position}) - {self.student.student_id}"
