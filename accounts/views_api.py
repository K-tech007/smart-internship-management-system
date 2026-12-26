"""Lab 06 Part 4: the same endpoints refactored to DRF Generic Views."""
import django_filters
from .api_permissions import IsStudentOrReadOnly
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, viewsets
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

    
class InternshipRequestFilter(django_filters.FilterSet):
    """Filter internship requests by status."""

    status = django_filters.CharFilter(method='filter_status')

    class Meta:
        model = InternshipRequest
        fields = ['status']

    def filter_status(self, queryset, name, value):
        match = next(
            (
                status
                for status, label in InternshipRequest.STATUS_CHOICES
                if status.lower() == value.strip().lower()
            ),
            None,
        )

        if match is None:
            raise ValidationError({
                'status': (
                    f"Invalid status '{value}'. "
                    "Use Pending, Approved, or Rejected."
                )
            })

        return queryset.filter(status=match)


class InternshipRequestViewSet(viewsets.ModelViewSet):
    """ViewSet for internship request CRUD operations."""

    serializer_class = InternshipRequestSerializer
    permission_classes = [IsStudentOrReadOnly]

    queryset = InternshipRequest.objects.all()

    # Challenge B: Search and filtering
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
    ]

    filterset_class = InternshipRequestFilter

    search_fields = ['company_name']

    def get_queryset(self):
        return InternshipRequest.objects.select_related(
            'student',
            'reviewed_by',
        ).all()

    # Challenge C: Assign ownership to authenticated student
    def perform_create(self, serializer):
        serializer.save(student=self.request.user)
