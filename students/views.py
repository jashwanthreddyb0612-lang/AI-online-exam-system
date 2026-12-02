
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.http import HttpResponseForbidden, JsonResponse
from django.utils import timezone

from .models import Student
from .serializers import StudentSerializer
from exams.models import Exam

from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from django.utils import timezone
from django.views.decorators.http import require_POST
from exams.models import Exam
from results.models import ExamAttempt

from questions.models import Question

from django.db import transaction
from results.models import ExamResult, AttemptAnswer


class StudentListView(generics.ListAPIView):
    queryset = Student.objects.all()
    serializer_class = StudentSerializer
    permission_classes = [IsAuthenticated]


@login_required
def student_exam_list_view(request):
    if request.user.userprofile.role != 'STUDENT':
        return HttpResponseForbidden("Access denied.")

    exams = Exam.objects.filter(
        is_active=True,
        end_time__gte=timezone.now()
    ).select_related('created_by').order_by('start_time')

    return render(
        request,
        'student_exam_list.html',
        {'exams': exams}
    )
@login_required
@require_POST
def start_exam_view(request, exam_id):
    if request.user.userprofile.role != 'STUDENT':
        return HttpResponseForbidden("Access denied.")

    exam = get_object_or_404(Exam, id=exam_id, is_active=True)
    now = timezone.now()

    if now < exam.start_time:
        messages.error(request, "This examination has not started yet.")
        return redirect('student_exam_list')

    if now > exam.end_time:
        messages.error(request, "The examination deadline has passed.")
        return redirect('student_exam_list')

    if ExamAttempt.objects.filter(
        student=request.user,
        exam=exam
    ).exists():
        messages.error(request, "You have already attempted this examination.")
        return redirect('student_exam_list')

    attempt = ExamAttempt.objects.create(
        student=request.user,
        exam=exam
    )

    return redirect('student_take_exam', attempt_id=attempt.id)


@login_required
def student_take_exam_view(request, attempt_id):
    if request.user.userprofile.role != 'STUDENT':
        return HttpResponseForbidden("Access denied.")

    attempt = get_object_or_404(
        ExamAttempt,
        id=attempt_id,
        student=request.user,
        is_submitted=False
    )

    exam = attempt.exam
    now = timezone.now()

    if now < exam.start_time:
        messages.error(request, "This examination has not started yet.")
        return redirect('student_exam_list')

    questions = Question.objects.filter(
        exam=exam
    ).order_by('id')

    elapsed = (now - attempt.started_at).total_seconds()

    duration_remaining = (
        exam.duration_minutes * 60 - elapsed
    )

    deadline_remaining = (
        exam.end_time - now
    ).total_seconds()

    remaining_seconds = max(
        0,
        int(min(duration_remaining, deadline_remaining))
    )

    
    if request.method == 'POST':
        with transaction.atomic():

            # Accept new answers only before the time limit expires.
            if remaining_seconds > 0:
                for question in questions:
                    selected = request.POST.get(
                        f'question_{question.id}', ''
                    ).strip().upper()

                    if question.question_type == 'TRUE_FALSE':
                        allowed = ['TRUE', 'FALSE']
                    else:
                        allowed = ['A', 'B', 'C', 'D']

                    if selected in allowed:
                        AttemptAnswer.objects.update_or_create(
                            attempt=attempt,
                            question=question,
                            defaults={'selected_answer': selected}
                        )

            score = 0

            for answer in attempt.answers.select_related('question').all():
                if (
                    answer.selected_answer.strip().upper()
                    == answer.question.correct_answer.strip().upper()
                ):
                    score += answer.question.marks

            submitted_at = timezone.now()

            attempt.is_submitted = True
            attempt.submitted_at = submitted_at
            attempt.save(
                update_fields=['is_submitted', 'submitted_at']
            )

            result = ExamResult.objects.create(
                student=request.user,
                exam=exam,
                score=score,
                total_marks=exam.total_marks,
                started_at=attempt.started_at,
                submitted_at=submitted_at,
                is_completed=True
            )

        return render(
            request,
            'student_exam_result.html',
            {'result': result}
        )


    saved_answers = {
        answer.question_id: answer.selected_answer
        for answer in attempt.answers.all()
    }

    return render(
        request,
        'student_take_exam.html',
        {
            'attempt': attempt,
            'exam': exam,
            'questions': questions,
            'saved_answers': saved_answers,
            'remaining_seconds': remaining_seconds,
        }
    )
@login_required
@require_POST
def save_exam_answer_view(request, attempt_id):
    if request.user.userprofile.role != 'STUDENT':
        return JsonResponse({'error': 'Access denied'}, status=403)

    attempt = get_object_or_404(
        ExamAttempt,
        id=attempt_id,
        student=request.user,
        is_submitted=False
    )

    remaining = min(
        attempt.exam.duration_minutes * 60 -
        (timezone.now() - attempt.started_at).total_seconds(),
        (attempt.exam.end_time - timezone.now()).total_seconds()
    )

    if remaining <= 0:
        return JsonResponse({'error': 'Time expired'}, status=400)

    question_id = request.POST.get('question_id')
    selected = request.POST.get('selected_answer', '').strip().upper()

    question = get_object_or_404(
        Question,
        id=question_id,
        exam=attempt.exam
    )

    allowed = (
        ['TRUE', 'FALSE']
        if question.question_type == 'TRUE_FALSE'
        else ['A', 'B', 'C', 'D']
    )

    if selected not in allowed:
        return JsonResponse({'error': 'Invalid answer'}, status=400)

    AttemptAnswer.objects.update_or_create(
        attempt=attempt,
        question=question,
        defaults={'selected_answer': selected}
    )

    return JsonResponse({'success': True})
