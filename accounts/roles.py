"""Small helpers for Role-Based Access Control (RBAC) using Django Groups."""

ADMIN = 'Admin'
LECTURER = 'Lecturer'
STUDENT = 'Student'


def get_role(user):
    """Return the main role name of a user."""
    if not user.is_authenticated:
        return None
    if user.is_superuser or user.groups.filter(name=ADMIN).exists():
        return ADMIN
    if user.groups.filter(name=LECTURER).exists():
        return LECTURER
    if user.groups.filter(name=STUDENT).exists():
        return STUDENT
    return 'Not Assigned'


def is_admin(user):
    return get_role(user) == ADMIN


def is_lecturer(user):
    return get_role(user) == LECTURER


def is_student(user):
    return get_role(user) == STUDENT
