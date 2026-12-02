
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseForbidden
from django.db.models import Count, OuterRef, Subquery, IntegerField
from questions.models import Question

from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied

from .models import Exam
from .serializers import ExamSerializer
from .forms import ExamForm


# EXISTING REST API
class ExamListView(generics.ListCreateAPIView):
    queryset = Exam.objects.all()
    serializer_class = ExamSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        user_profile = self.request.user.userprofile

        if user_profile.role not in ['ADMIN', 'FACULTY']:
            raise PermissionDenied(
                "Only Admin and Faculty can create exams."
            )

        serializer.save(created_by=self.request.user)


# CREATE EXAMINATION
@login_required
def exam_create_view(request):

    if request.user.userprofile.role not in ['ADMIN', 'FACULTY']:
        return HttpResponseForbidden("Access denied.")

    if request.method == 'POST':
        form = ExamForm(request.POST)

        if form.is_valid():
            exam = form.save(commit=False)
            exam.created_by = request.user
            exam.save()

            messages.success(
                request,
                'Examination created successfully!'
            )

            return redirect('exam_create')

    else:
        form = ExamForm()

    return render(request, 'exam_create.html', {'form': form})


# VIEW EXAMINATIONS
@login_required
def exam_list_view(request):

    role = request.user.userprofile.role

    if role not in ['ADMIN', 'FACULTY']:
        return HttpResponseForbidden("Access denied.")

    question_count_query = (
        Question.objects
        .filter(exam_id=OuterRef('pk'))
        .order_by()
        .values('exam_id')
        .annotate(total=Count('id'))
        .values('total')[:1]
    )

    exams = Exam.objects.annotate(
        question_count=Subquery(
            question_count_query,
            output_field=IntegerField()
        )
    ).select_related('created_by').order_by('-created_at')

    if role == 'FACULTY':
        exams = exams.filter(created_by=request.user)

    return render(request, 'exam_list.html', {'exams': exams})
