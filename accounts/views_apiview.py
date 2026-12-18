"""Lab 06 Part 3: explicit API implementation with DRF APIView.

Each HTTP method is written by hand. Compare with views_api.py (Part 4),
where Generic Views give the same behaviour with far less code.
"""
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .api_permissions import InternshipAPIPermission, internship_queryset
from .serializers import InternshipRequestSerializer


class InternshipRequestListAPIView(APIView):
    permission_classes = [InternshipAPIPermission]

    def get(self, request):
        requests = internship_queryset(request.user)
        serializer = InternshipRequestSerializer(requests, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = InternshipRequestSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(student=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
