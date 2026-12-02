
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseForbidden

from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied

from .models import Question
from .serializers import QuestionSerializer
from .forms import QuestionForm

from django.shortcuts import get_object_or_404
from exams.models import Exam


# EXISTING REST API
class QuestionListView(generics.ListCreateAPIView):
    serializer_class = QuestionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Question.objects.all()

    def perform_create(self, serializer):
        user_profile = self.request.user.userprofile

        if user_profile.role not in ['ADMIN', 'FACULTY']:
            raise PermissionDenied(
                "Only Admin and Faculty can create questions."
            )

        exam = serializer.validated_data['exam']

        if (
            user_profile.role == 'FACULTY'
            and exam.created_by != self.request.user
        ):
            raise PermissionDenied(
                "You can add questions only to your own exams."
            )

        serializer.save()


# FRONTEND QUESTION CREATION
@login_required
def question_create_view(request):

    role = request.user.userprofile.role

    if role not in ['ADMIN', 'FACULTY']:
        return HttpResponseForbidden("Access denied.")

    if request.method == 'POST':
        form = QuestionForm(request.POST, user=request.user)

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Question added successfully!'
            )

            return redirect('question_create')

    else:
        form = QuestionForm(user=request.user)

    return render(
        request,
        'question_create.html',
        {'form': form}
    )

@login_required
def question_list_view(request, exam_id):

    role = request.user.userprofile.role

    if role not in ['ADMIN', 'FACULTY']:
        return HttpResponseForbidden("Access denied.")

    exam = get_object_or_404(Exam, id=exam_id)

    if role == 'FACULTY' and exam.created_by != request.user:
        return HttpResponseForbidden("Access denied.")

    questions = Question.objects.filter(
        exam=exam
    ).order_by('id')

    return render(request, 'question_list.html', {
        'exam': exam,
        'questions': questions
    })
