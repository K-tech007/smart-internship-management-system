from rest_framework.permissions import (
    BasePermission,
    SAFE_METHODS,
)

from .models import InternshipRequest
from .roles import get_role, ADMIN, LECTURER, STUDENT


class InternshipAPIPermission(BasePermission):

    def has_permission(self, request, view):

        if not request.user.is_authenticated:
            return False

        role = get_role(request.user)

        if request.method == 'POST':
            return role == STUDENT

        if request.method in SAFE_METHODS:
            return role in (STUDENT, LECTURER, ADMIN)

        return role in (STUDENT, ADMIN)

    def has_object_permission(self, request, view, obj):

        if request.method in SAFE_METHODS:
            return True

        if get_role(request.user) == ADMIN:
            return True

        return (
            obj.student == request.user
            and obj.status == InternshipRequest.STATUS_PENDING
        )


def internship_queryset(user):

    queryset = InternshipRequest.objects.select_related('student')

    role = get_role(user)

    if role == ADMIN:
        return queryset

    if role == LECTURER:
        queryset = queryset.filter(
            status=InternshipRequest.STATUS_PENDING
        )

        if user.faculty:
            queryset = queryset.filter(
                student__faculty__iexact=user.faculty
            )

        return queryset

    if role == STUDENT:
        return queryset.filter(student=user)

    return queryset.none()


class IsStudentOrReadOnly(BasePermission):

    def has_permission(self, request, view):

        if not request.user or not request.user.is_authenticated:
            return False

        if request.method in SAFE_METHODS:
            return True

        return get_role(request.user) == STUDENT

    def has_object_permission(self, request, view, obj):

        if request.method in SAFE_METHODS:
            return True

        return (
            get_role(request.user) == STUDENT
            and obj.student == request.user
        )