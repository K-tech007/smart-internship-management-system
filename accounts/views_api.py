"""Lab 06 Part 4: the same endpoints refactored to DRF Generic Views."""
from rest_framework import generics
from rest_framework.exceptions import ValidationError

from .api_permissions import InternshipAPIPermission, internship_queryset
from .models import InternshipRequest
from .serializers import InternshipRequestSerializer

VALID_STATUSES = [value for value, _label in InternshipRequest.STATUS_CHOICES]


# GET list of requests & POST new request
class InternshipRequestListCreateView(generics.ListCreateAPIView):
    serializer_class = InternshipRequestSerializer
    permission_classes = [InternshipAPIPermission]

    def get_queryset(self):
        # Role-aware: students see their own requests, lecturers see their
        # faculty's pending queue, admins see everything (same rules as Lab 05).
        queryset = internship_queryset(self.request.user)

        # Challenge B: optional ?status= filter, e.g. ?status=APPROVED.
        # Case-insensitive, so APPROVED, approved and Approved all work.
        status = self.request.query_params.get('status')
        if status:
            match = next((s for s in VALID_STATUSES
                          if s.lower() == status.strip().lower()), None)
            if match is None:
                raise ValidationError({
                    'status': f"Invalid status '{status}'. "
                              f"Use one of: {', '.join(s.upper() for s in VALID_STATUSES)}."
                })
            queryset = queryset.filter(status=match)
        return queryset

    def perform_create(self, serializer):
        serializer.save(student=self.request.user)


# GET detail, PUT full update, PATCH partial update, DELETE item
class InternshipRequestDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = InternshipRequestSerializer
    permission_classes = [InternshipAPIPermission]

    def get_queryset(self):
        return internship_queryset(self.request.user)
