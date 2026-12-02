
from django.utils import timezone
from django.shortcuts import get_object_or_404
from django.db import transaction

from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError

from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import render
from exams.models import Exam

from .models import ExamResult, ExamAttempt, AttemptAnswer
from .serializers import (
    ExamResultSerializer,
    ExamAttemptSerializer,
    AttemptAnswerSerializer,
)


# 1. Students can view only their own results
class ExamResultListView(generics.ListAPIView):
    serializer_class = ExamResultSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ExamResult.objects.filter(student=self.request.user)


# 2. Create and list exam attempts
class ExamAttemptListView(generics.ListCreateAPIView):
    serializer_class = ExamAttemptSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ExamAttempt.objects.filter(student=self.request.user)

    def perform_create(self, serializer):
        exam = serializer.validated_data['exam']
        now = timezone.now()

        if not exam.is_active:
            raise ValidationError("This exam is not active.")

        if now < exam.start_time:
            raise ValidationError("The exam has not started yet.")

        if now > exam.end_time:
            raise ValidationError("The exam deadline has passed.")

        if ExamAttempt.objects.filter(
            student=self.request.user,
            exam=exam
        ).exists():
            raise ValidationError("You have already attempted this exam.")

        serializer.save(
            student=self.request.user,
            is_submitted=False
        )


# 3. Save student answers
class AttemptAnswerListView(generics.ListCreateAPIView):
    serializer_class = AttemptAnswerSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return AttemptAnswer.objects.filter(
            attempt__student=self.request.user
        )

    def perform_create(self, serializer):
        attempt_id = self.request.data.get('attempt')

        attempt = get_object_or_404(
            ExamAttempt,
            id=attempt_id,
            student=self.request.user,
            is_submitted=False
        )

        now = timezone.now()
        exam = attempt.exam

        if now < exam.start_time:
            raise ValidationError("The exam has not started yet.")

        if now > exam.end_time:
            raise ValidationError("The exam deadline has passed.")

        elapsed = (now - attempt.started_at).total_seconds()

        if elapsed >= exam.duration_minutes * 60:
            raise ValidationError("Your exam time has expired.")

        question = serializer.validated_data['question']

        if question.exam_id != exam.id:
            raise ValidationError(
                "This question does not belong to your exam."
            )

        serializer.save(attempt=attempt)


# 4. Submit exam and calculate marks automatically
class SubmitExamView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, attempt_id):

        attempt = get_object_or_404(
            ExamAttempt,
            id=attempt_id,
            student=request.user,
            is_submitted=False
        )

        now = timezone.now()
        exam = attempt.exam

        if now < exam.start_time:
            return Response(
                {'error': 'The exam has not started yet.'},
                status=400
            )

        elapsed = (now - attempt.started_at).total_seconds()

        time_expired = (
            elapsed >= exam.duration_minutes * 60
        )

        exam_ended = now > exam.end_time

        # Calculate marks from saved answers
        answers = AttemptAnswer.objects.filter(attempt=attempt)

        score = 0

        for answer in answers:
            question = answer.question

            if (
                (answer.selected_answer or '').strip().upper()
                == question.correct_answer.strip().upper()
            ):
                score += question.marks

        # Submit even if the exam time has expired
        attempt.is_submitted = True
        attempt.submitted_at = now
        attempt.save()

        result = ExamResult.objects.create(
            student=request.user,
            exam=exam,
            score=score,
            total_marks=exam.total_marks,
            started_at=attempt.started_at,
            submitted_at=now,
            is_completed=True
        )

        return Response({
            'message': 'Exam submitted successfully',
            'score': result.score,
            'total_marks': result.total_marks,
            'time_expired': time_expired,
            'exam_ended': exam_ended
        }, status=200)

# 5. Faculty and Admin Results Page
@login_required
def faculty_results_view(request):

    role = request.user.userprofile.role

    if role not in ['ADMIN', 'FACULTY']:
        return HttpResponseForbidden("Access denied.")

    results = ExamResult.objects.select_related(
        'student',
        'exam'
    ).order_by('-submitted_at')

    if role == 'FACULTY':
        results = results.filter(
            exam__created_by=request.user
        )

    return render(request, 'faculty_results.html', {
        'results': results
    })

@login_required
def student_results_view(request):
    if request.user.userprofile.role != 'STUDENT':
        return HttpResponseForbidden("Access denied.")

    results = ExamResult.objects.filter(
        student=request.user
    ).select_related('exam').order_by('-submitted_at')

    return render(
        request,
        'student_results.html',
        {'results': results}
    )
