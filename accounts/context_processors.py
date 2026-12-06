from .roles import get_role


def user_role(request):
    """Make the current user's role available as {{ role }} in every template."""
    return {'role': get_role(request.user) if hasattr(request, 'user') else None}
