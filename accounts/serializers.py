"""Lab 06 Part 2: ModelSerializer for InternshipRequest.

Serialization:   InternshipRequest instance  -> JSON (GET responses)
Deserialization: JSON request payload         -> validated data -> model (POST/PUT/PATCH)
"""
from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import InternshipRequest
from .roles import get_role


# Challenge A: nested student output
class StudentSummarySerializer(serializers.ModelSerializer):
    """Small read-only view of the user who owns a request."""
    role = serializers.SerializerMethodField()

    class Meta:
        model = get_user_model()
        fields = ['id', 'username', 'email', 'role']
        read_only_fields = fields

    def get_role(self, obj):
        return get_role(obj)


class InternshipRequestSerializer(serializers.ModelSerializer):
    # Challenge A: render the student as a nested object instead of a raw id.
    # read_only=True: the student is always the logged-in user (perform_create).
    student = StudentSummarySerializer(read_only=True)
    reviewed_by_username = serializers.ReadOnlyField(
        source='reviewed_by.username', default=None)

    class Meta:
        model = InternshipRequest
        fields = [
            'id',
            'student',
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
        # Status and review fields are only changed by lecturers in the web UI.
        read_only_fields = [
            'id',
            'status',
            'reviewed_by',
            'review_comment',
            'created_at',
            'updated_at',
        ]
        # The model allows NULL dates for rows created before Lab 06,
        # but every request made through the API must include both dates.
        extra_kwargs = {
            'start_date': {'required': True, 'allow_null': False},
            'end_date': {'required': True, 'allow_null': False},
        }

    # Challenge C: start_date must be strictly earlier than end_date.
    def validate(self, attrs):
        # On PATCH only one date may be sent, so fall back to the saved value.
        start = attrs.get('start_date', getattr(self.instance, 'start_date', None))
        end = attrs.get('end_date', getattr(self.instance, 'end_date', None))
        if start and end and start >= end:
            raise serializers.ValidationError(
                {'end_date': 'start_date must be strictly earlier than end_date.'})
        return attrs
