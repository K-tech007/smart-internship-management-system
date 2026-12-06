from django.contrib import messages
from django.contrib.auth import get_user_model, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import Group
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import CustomUserCreationForm, InternshipRequestForm, ReviewForm
from .models import InternshipRequest
from .roles import ADMIN, LECTURER, STUDENT, get_role


def _safe_next(request, default):
    """Only follow ?next= / next= values that stay on this site."""
    nxt = request.POST.get('next') or request.GET.get('next')
    if nxt and url_has_allowed_host_and_scheme(
            nxt, allowed_hosts={request.get_host()}):
        return nxt
    return default


# ---------------------------------------------------------------------------
# Part 4: Session authentication
# ---------------------------------------------------------------------------
def user_login(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect(_safe_next(request, 'dashboard'))
        messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()

    return render(request, 'accounts/login.html', {'form': form})


def user_logout(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('login')


# ---------------------------------------------------------------------------
# Challenge B: Registration page
# ---------------------------------------------------------------------------
def register(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Every self-registered account is a Student by default.
            student_group, _ = Group.objects.get_or_create(name=STUDENT)
            user.groups.add(student_group)
            messages.success(
                request,
                f"Account '{user.username}' created successfully. Please log in.",
            )
            return redirect('login')
        messages.error(request, "Please correct the errors below.")
    else:
        form = CustomUserCreationForm()

    return render(request, 'accounts/register.html', {'form': form})


# ---------------------------------------------------------------------------
# Challenge A: Profile page
# ---------------------------------------------------------------------------
@login_required
def profile(request):
    context = {
        'profile_user': request.user,
        'role': get_role(request.user),
    }
    return render(request, 'accounts/profile.html', context)


# ---------------------------------------------------------------------------
# Challenge C: Dynamic dashboard
# ---------------------------------------------------------------------------
def _review_queue_for(user):
    """Pending requests a lecturer may review (same faculty when set)."""
    queue = InternshipRequest.objects.filter(
        status=InternshipRequest.STATUS_PENDING
    ).select_related('student')
    if get_role(user) == LECTURER and user.faculty:
        queue = queue.filter(student__faculty__iexact=user.faculty)
    return queue


@login_required
def dashboard(request):
    user = request.user
    role = get_role(user)
    context = {'user': user, 'role': role}

    if role == STUDENT:
        my_requests = InternshipRequest.objects.filter(student=user)
        context.update({
            'my_requests': my_requests,
            'count_pending': my_requests.filter(status='Pending').count(),
            'count_approved': my_requests.filter(status='Approved').count(),
            'count_rejected': my_requests.filter(status='Rejected').count(),
        })
    elif role == LECTURER:
        context['review_queue'] = _review_queue_for(user)
        context['recently_reviewed'] = InternshipRequest.objects.filter(
            reviewed_by=user
        ).select_related('student')[:5]
    elif role == ADMIN:
        User = get_user_model()
        context.update({
            'total_users': User.objects.count(),
            'total_students': User.objects.filter(groups__name=STUDENT).count(),
            'total_lecturers': User.objects.filter(groups__name=LECTURER).count(),
            'total_requests': InternshipRequest.objects.count(),
            'pending_requests': InternshipRequest.objects.filter(
                status='Pending').count(),
            'recent_users': User.objects.order_by('-date_joined')[:5],
            'all_requests': InternshipRequest.objects.select_related(
                'student', 'reviewed_by')[:10],
        })

    return render(request, 'accounts/dashboard.html', context)


# ---------------------------------------------------------------------------
# Part 5: RBAC protected lecturer dashboard
# ---------------------------------------------------------------------------
@login_required
def lecturer_dashboard(request):
    if not (request.user.groups.filter(name=LECTURER).exists()
            or request.user.is_superuser):
        raise PermissionDenied  # 403 Forbidden

    return render(request, 'accounts/lecturer_dashboard.html', {
        'user': request.user,
        'review_queue': _review_queue_for(request.user),
        'review_form': ReviewForm(),
    })


# ---------------------------------------------------------------------------
# Challenge D: Internship request module
# ---------------------------------------------------------------------------
@login_required
def request_create(request):
    if get_role(request.user) != STUDENT:
        raise PermissionDenied  # only students submit requests

    if request.method == 'POST':
        form = InternshipRequestForm(request.POST)
        if form.is_valid():
            internship = form.save(commit=False)
            internship.student = request.user
            internship.save()
            messages.success(request, "Internship request submitted.")
            return redirect('my_requests')
    else:
        form = InternshipRequestForm()

    return render(request, 'accounts/request_form.html', {'form': form})


@login_required
def my_requests(request):
    if get_role(request.user) != STUDENT:
        raise PermissionDenied

    return render(request, 'accounts/my_requests.html', {
        'requests': InternshipRequest.objects.filter(student=request.user),
    })


@login_required
@require_POST
def request_review(request, pk):
    role = get_role(request.user)
    if role not in (LECTURER, ADMIN):
        raise PermissionDenied

    internship = get_object_or_404(InternshipRequest, pk=pk)

    # Lecturers can only review requests from their own queue.
    if role == LECTURER and not _review_queue_for(request.user).filter(
            pk=pk).exists():
        raise PermissionDenied

    form = ReviewForm(request.POST)
    if form.is_valid():
        internship.status = form.cleaned_data['decision']
        internship.review_comment = form.cleaned_data['review_comment']
        internship.reviewed_by = request.user
        internship.save()
        messages.success(
            request,
            f"Request from {internship.student.username} marked as "
            f"{internship.status}.",
        )
    else:
        messages.error(request, "Invalid decision.")

    return redirect(_safe_next(request, 'lecturer_dashboard'))
