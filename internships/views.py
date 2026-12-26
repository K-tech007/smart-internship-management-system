# File: internships/views.py
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response

from .models import StudentProfile, InternshipRequest
from .permissions import IsStudentOrReadOnly
from .serializers import StudentProfileSerializer, InternshipRequestSerializer


class StudentProfileViewSet(viewsets.ModelViewSet):
    queryset = StudentProfile.objects.select_related('user').all()
    serializer_class = StudentProfileSerializer
    permission_classes = [IsStudentOrReadOnly]

    def perform_create(self, serializer):
        # The model needs a user, so link the new profile to the logged-in user.
        if StudentProfile.objects.filter(user=self.request.user).exists():
            raise ValidationError("You already have a student profile.")
        serializer.save(user=self.request.user)


class InternshipRequestViewSet(viewsets.ModelViewSet):
    queryset = InternshipRequest.objects.select_related('student__user').all()
    serializer_class = InternshipRequestSerializer
    permission_classes = [IsStudentOrReadOnly]          # Challenge C

    # Challenge B: ?status=APPROVED and ?search=TechCorp
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['status']
    search_fields = ['company_name']

    def _set_status(self, new_status, message):
        internship_req = self.get_object()
        internship_req.status = new_status
        internship_req.save()
        serializer = self.get_serializer(internship_req)
        return Response({"message": message, "data": serializer.data}, status=status.HTTP_200_OK)

    # Staff only. Otherwise students could approve their own requests.
    @action(detail=True, methods=['post'], url_path='approve', permission_classes=[IsAdminUser])
    def approve_request(self, request, pk=None):
        return self._set_status('APPROVED', "Internship request successfully approved.")

    @action(detail=True, methods=['post'], url_path='reject', permission_classes=[IsAdminUser])
    def reject_request(self, request, pk=None):
        return self._set_status('REJECTED', "Internship request rejected.")
