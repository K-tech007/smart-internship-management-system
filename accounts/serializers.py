"""Lab 06 Part 2: ModelSerializer for InternshipRequest.

Serialization:   InternshipRequest instance  -> JSON (GET responses)
Deserialization: JSON request payload         -> validated data -> model (POST/PUT/PATCH)
"""
from rest_framework import serializers

from .models import InternshipRequest


class InternshipRequestSerializer(serializers.ModelSerializer):
    student_username = serializers.ReadOnlyField(source='student.username')
    reviewed_by_username = serializers.ReadOnlyField(
        source='reviewed_by.username', default=None)

    class Meta:
        model = InternshipRequest
        fields = [
            'id',
            'student',
            'student_username',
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
        # The student is taken from the logged-in user (perform_create), and
        # status / review fields are only changed by lecturers in the web UI.
        read_only_fields = [
            'id',
            'student',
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

    def validate(self, attrs):
        start = attrs.get('start_date', getattr(self.instance, 'start_date', None))
        end = attrs.get('end_date', getattr(self.instance, 'end_date', None))
        if start and end and end < start:
            raise serializers.ValidationError(
                {'end_date': 'End date must be on or after the start date.'})
        return attrs
