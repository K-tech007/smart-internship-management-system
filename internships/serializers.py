# File: internships/serializers.py
from django.db import transaction
from rest_framework import serializers
from rest_framework.exceptions import PermissionDenied

from .models import StudentProfile, InternshipRequest


class StudentProfileSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source='user.get_full_name', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)

    class Meta:
        model = StudentProfile
        fields = ['id', 'student_id', 'full_name', 'email', 'gpa', 'major']

    def validate_gpa(self, value):
        if value < 2.00:
            raise serializers.ValidationError("GPA must be at least 2.00 to apply for an internship.")
        return value


class NestedStudentProfileSerializer(StudentProfileSerializer):
    """
    Used only for writing a profile inside an internship request.

    The automatic "unique" check on student_id is turned off here. It does not
    know which profile is being updated, so it would reject a student who sends
    their own existing student_id. The parent serializer does the check instead.
    """
    class Meta(StudentProfileSerializer.Meta):
        extra_kwargs = {'student_id': {'validators': []}}


class InternshipRequestSerializer(serializers.ModelSerializer):
    # Challenge A: accepts nested data. The output is added in to_representation().
    student_detail = NestedStudentProfileSerializer(write_only=True, required=False)

    class Meta:
        model = InternshipRequest
        fields = [
            'id', 'student', 'student_detail', 'company_name',
            'position', 'start_date', 'end_date', 'status', 'created_at'
        ]
        read_only_fields = ['status', 'created_at']
        # Optional, because the student can come from student_detail or the login.
        extra_kwargs = {'student': {'required': False}}

    def _own_profile(self):
        return StudentProfile.objects.filter(user=self.context['request'].user).first()

    # ---------- Validation ----------
    def validate_student(self, student):
        # Challenge C: a student cannot create a request for somebody else.
        if student.user_id != self.context['request'].user.id:
            raise PermissionDenied("You can only use your own student profile.")
        return student

    def validate(self, data):
        # On PATCH, use the saved date when only one of the two dates is sent.
        start_date = data.get('start_date', getattr(self.instance, 'start_date', None))
        end_date = data.get('end_date', getattr(self.instance, 'end_date', None))
        if start_date and end_date and end_date <= start_date:
            raise serializers.ValidationError({
                "end_date": "End date must be strictly after the start date."
            })

        profile = self._own_profile()
        detail = data.get('student_detail')

        if detail and 'student_id' in detail:
            taken = StudentProfile.objects.filter(student_id=detail['student_id'])
            if profile:
                taken = taken.exclude(pk=profile.pk)
            if taken.exists():
                raise serializers.ValidationError({
                    "student_detail": {"student_id": ["This student ID is already in use."]}
                })

        if self.instance is None and profile is None and not detail:
            raise serializers.ValidationError({
                "student_detail": "You have no student profile yet, so student_detail is required."
            })
        return data

    # ---------- Challenge A: writable nested create / update ----------
    @transaction.atomic
    def create(self, validated_data):
        detail = validated_data.pop('student_detail', None)
        if detail:
            # Creates the profile the first time, updates it after that.
            student, _ = StudentProfile.objects.update_or_create(
                user=self.context['request'].user, defaults=detail
            )
        else:
            student = self._own_profile()
        validated_data['student'] = student
        return super().create(validated_data)

    @transaction.atomic
    def update(self, instance, validated_data):
        detail = validated_data.pop('student_detail', None)
        if detail:
            for field, value in detail.items():
                setattr(instance.student, field, value)
            instance.student.save()
        return super().update(instance, validated_data)

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['student_detail'] = StudentProfileSerializer(instance.student, context=self.context).data
        return data
