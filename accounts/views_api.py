"""Lab 06 Part 4: the same endpoints refactored to DRF Generic Views."""
from rest_framework import generics

from .api_permissions import InternshipAPIPermission, internship_queryset
from .serializers import InternshipRequestSerializer


# GET list of requests & POST new request
class InternshipRequestListCreateView(generics.ListCreateAPIView):
    serializer_class = InternshipRequestSerializer
    permission_classes = [InternshipAPIPermission]

    def get_queryset(self):
        # Role-aware: students see their own requests, lecturers see their
        # faculty's pending queue, admins see everything (same rules as Lab 05).
        return internship_queryset(self.request.user)

    def perform_create(self, serializer):
        serializer.save(student=self.request.user)


# GET detail, PUT full update, PATCH partial update, DELETE item
class InternshipRequestDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = InternshipRequestSerializer
    permission_classes = [InternshipAPIPermission]

    def get_queryset(self):
        return internship_queryset(self.request.user)
