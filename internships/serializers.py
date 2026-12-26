
from rest_framework import serializers
from .models import StudentProfile, InternshipRequest


class StudentProfileSerializer(serializers.ModelSerializer):

    full_name = serializers.CharField(
        source='user.get_full_name',
        read_only=True
    )

    email = serializers.EmailField(
        source='user.email',
        read_only=True
    )

    class Meta:
        model = StudentProfile

        fields = [
            'id',
            'student_id',
            'full_name',
            'email',
            'gpa',
            'major'
        ]

    def validate_gpa(self, value):
        if value < 2.00:
            raise serializers.ValidationError(
                "GPA must be at least 2.00 to apply for an internship."
            )

        return value


class InternshipRequestSerializer(serializers.ModelSerializer):

    student_detail = StudentProfileSerializer(
        source='student',
        read_only=True
    )

    class Meta:
        model = InternshipRequest

        fields = [
            'id',
            'student',
            'student_detail',
            'company_name',
            'position',
            'start_date',
            'end_date',
            'status',
            'created_at'
        ]

        read_only_fields = [
            'status',
            'created_at'
        ]

    def validate(self, data):

        start_date = data.get('start_date')
        end_date = data.get('end_date')

        if start_date and end_date and end_date <= start_date:
            raise serializers.ValidationError({
                "end_date": "End date must be strictly after the start date."
            })

        return data
