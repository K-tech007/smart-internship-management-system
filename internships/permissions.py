# File: internships/permissions.py
from rest_framework import permissions

from .models import StudentProfile


class IsStudentOrReadOnly(permissions.BasePermission):
    """
    Challenge C.
    - Not logged in: no access.
    - Logged in: can read everything.
    - Owner: can also edit or delete their own objects.

    On create there is no object to check yet, so the serializer makes sure
    that a new request belongs to the logged-in student.
    """
    message = "You can only modify your own records."

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        profile = obj if isinstance(obj, StudentProfile) else obj.student
        return profile.user_id == request.user.id
