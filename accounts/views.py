from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth import logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.http import HttpResponseForbidden
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from .models import UserProfile, Faculty
from .serializers import UserProfileSerializer, FacultySerializer


# -------------------------------
# EXISTING REST API VIEWS
# -------------------------------

class UserProfileListView(generics.ListAPIView):
    queryset = UserProfile.objects.all()
    serializer_class = UserProfileSerializer
    permission_classes = [IsAuthenticated]


class FacultyListView(generics.ListAPIView):
    queryset = Faculty.objects.all()
    serializer_class = FacultySerializer
    permission_classes = [IsAuthenticated]


# -------------------------------
# FRONTEND AUTHENTICATION
# -------------------------------

def get_user_role(user):
    profile, created = UserProfile.objects.get_or_create(
        user=user,
        defaults={
            'role': 'ADMIN' if user.is_superuser else 'STUDENT'
        }
    )
    return profile.role


def redirect_to_dashboard(user):
    role = get_user_role(user)

    if role == 'ADMIN':
        return redirect('admin_dashboard')

    elif role == 'FACULTY':
        return redirect('faculty_dashboard')

    elif role == 'STUDENT':
        return redirect('student_dashboard')

    return HttpResponseForbidden("Invalid user role.")


def login_view(request):

    if request.user.is_authenticated:
        return redirect_to_dashboard(request.user)

    error = None

    if request.method == 'POST':

        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            if not user.is_active:
                error = "Your account is inactive."
            else:
                auth_login(request, user)
                return redirect_to_dashboard(user)

        else:
            error = "Invalid username or password."

    return render(request, 'login.html', {'error': error})


# -------------------------------
# ADMIN DASHBOARD
# -------------------------------

@login_required
def admin_dashboard(request):

    if get_user_role(request.user) != 'ADMIN':
        return redirect_to_dashboard(request.user)

    return render(request, 'admin_dashboard.html')


# -------------------------------
# FACULTY DASHBOARD
# -------------------------------

@login_required
def faculty_dashboard(request):

    if get_user_role(request.user) != 'FACULTY':
        return redirect_to_dashboard(request.user)

    return render(request, 'faculty_dashboard.html')


# -------------------------------
# STUDENT DASHBOARD
# -------------------------------

@login_required
def student_dashboard(request):

    if get_user_role(request.user) != 'STUDENT':
        return redirect_to_dashboard(request.user)

    return render(request, 'student_dashboard.html')


# -------------------------------
# LOGOUT
# -------------------------------

@login_required
@require_POST
def logout_view(request):

    auth_logout(request)

    return redirect('login')

from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect, render
from django.http import HttpResponseForbidden
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from .models import UserProfile


@login_required
def admin_user_management_view(request):
    if request.user.userprofile.role != 'ADMIN':
        return HttpResponseForbidden("Access denied.")

    user_list = []

    for user in User.objects.all().order_by('username'):
        try:
            role = user.userprofile.role
        except UserProfile.DoesNotExist:
            role = 'NOT ASSIGNED'

        user_list.append({
            'user': user,
            'role': role
        })

    return render(
        request,
        'admin_user_management.html',
        {'user_list': user_list}
    )


@login_required
@require_POST
def toggle_user_status_view(request, user_id):
    if request.user.userprofile.role != 'ADMIN':
        return HttpResponseForbidden("Access denied.")

    target = get_object_or_404(User, id=user_id)

    if target.id == request.user.id:
        messages.error(request, "You cannot deactivate your own account.")
        return redirect('admin_user_management')

    target.is_active = not target.is_active
    target.save(update_fields=['is_active'])

    messages.success(request, "User status updated.")
    return redirect('admin_user_management')