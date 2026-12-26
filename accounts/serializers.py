from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework import serializers

from .models import InternshipRequest
from .roles import get_role, STUDENT
from internships.models import StudentProfile


class StudentSummarySerializer(serializers.ModelSerializer):

    role = serializers.SerializerMethodField()

    class Meta:
        model = get_user_model()
        fields = ['id', 'username', 'email', 'role']
        read_only_fields = fields

    def get_role(self, obj):
        return get_role(obj)


# Challenge A: Writable Nested Student Profile
class StudentProfileSerializer(serializers.ModelSerializer):

    class Meta:
        model = StudentProfile

        fields = [
            'id',
            'student_id',
            'gpa',
            'major',
        ]

        read_only_fields = ['id']

        extra_kwargs = {
            'student_id': {
                'validators': []
            }
        }

    def validate_student_id(self, value):

        request = self.context.get('request')

        queryset = StudentProfile.objects.filter(
            student_id=value
        )

        if request and request.user.is_authenticated:
            queryset = queryset.exclude(
                user=request.user
            )

        if queryset.exists():
            raise serializers.ValidationError(
                'This student ID is already registered.'
            )

        return value


class InternshipRequestSerializer(serializers.ModelSerializer):

    student = StudentSummarySerializer(read_only=True)

    student_profile = StudentProfileSerializer(
        required=False
    )

    reviewed_by_username = serializers.ReadOnlyField(
        source='reviewed_by.username',
        default=None
    )

    class Meta:
        model = InternshipRequest

        fields = [
            'id',
            'student',
            'student_profile',
            'company_name',
            'position',
            'description',
            'start_date',
            'end_date',
            'status',
            'reviewed_by',
            'reviewed_by_username',
            'review_comment',
            'created_at',
            'updated_at',
        ]

        read_only_fields = [
            'id',
            'status',
            'reviewed_by',
            'review_comment',
            'created_at',
            'updated_at',
        ]

        extra_kwargs = {
            'start_date': {
                'required': True,
                'allow_null': False,
            },
            'end_date': {
                'required': True,
                'allow_null': False,
            },
        }

    # Internship date validation
    def validate(self, attrs):

        start = attrs.get(
            'start_date',
            getattr(self.instance, 'start_date', None)
        )

        end = attrs.get(
            'end_date',
            getattr(self.instance, 'end_date', None)
        )

        if start and end and start >= end:
            raise serializers.ValidationError({
                'end_date': (
                    'start_date must be strictly earlier than end_date.'
                )
            })

        return attrs

    # Create or update the authenticated student's profile
    def save_student_profile(self, student, profile_data):

        request = self.context.get('request')

        if (
            request is None
            or not request.user.is_authenticated
            or request.user != student
            or get_role(request.user) != STUDENT
        ):
            raise serializers.ValidationError({
                'student_profile': (
                    'You can only modify your own profile.'
                )
            })

        profile_exists = StudentProfile.objects.filter(
            user=student
        ).exists()

        # A new profile requires all mandatory fields
        if not profile_exists:

            required_fields = [
                'student_id',
                'gpa',
                'major',
            ]

            missing_fields = [
                field for field in required_fields
                if field not in profile_data
            ]

            if missing_fields:
                raise serializers.ValidationError({
                    'student_profile': {
                        field: 'This field is required.'
                        for field in missing_fields
                    }
                })

        StudentProfile.objects.update_or_create(
            user=student,
            defaults=profile_data,
        )

    # Challenge A: Override create()
    @transaction.atomic
    def create(self, validated_data):

        profile_data = validated_data.pop(
            'student_profile', None
        )

        internship = super().create(validated_data)

        if profile_data is not None:
            self.save_student_profile(
                internship.student,
                profile_data
            )

        return internship

    # Challenge A: Override update()
    @transaction.atomic
    def update(self, instance, validated_data):

        profile_data = validated_data.pop(
            'student_profile', None
        )

        internship = super().update(
            instance,
            validated_data
        )

        if profile_data is not None:
            self.save_student_profile(
                internship.student,
                profile_data
            )

        return internship