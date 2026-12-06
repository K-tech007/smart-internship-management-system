from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import CustomUser, InternshipRequest


# Challenge B: Registration form (subclass of UserCreationForm)
class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    student_id = forms.CharField(max_length=10, required=True, label='Student ID')
    faculty = forms.CharField(max_length=100, required=True)

    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = (
            'username', 'first_name', 'last_name', 'email',
            'student_id', 'faculty',
        )


# Challenge D: Student creates an internship request
class InternshipRequestForm(forms.ModelForm):
    class Meta:
        model = InternshipRequest
        fields = ('company_name', 'position', 'description')
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }


# Challenge D: Lecturer approves / rejects a request
class ReviewForm(forms.Form):
    DECISIONS = [
        (InternshipRequest.STATUS_APPROVED, 'Approve'),
        (InternshipRequest.STATUS_REJECTED, 'Reject'),
    ]
    decision = forms.ChoiceField(choices=DECISIONS)
    review_comment = forms.CharField(
        required=False, widget=forms.Textarea(attrs={'rows': 2})
    )
