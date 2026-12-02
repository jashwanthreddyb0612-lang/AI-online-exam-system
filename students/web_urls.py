from django.urls import path
from .views import save_exam_answer_view
from .views import (
    student_exam_list_view,
    start_exam_view,
    student_take_exam_view,
)

urlpatterns = [
    path('exams/', student_exam_list_view, name='student_exam_list'),
    path(
        'exams/start/<int:exam_id>/',
        start_exam_view,
        name='start_exam'
    ),
    path(
        'exams/attempt/<int:attempt_id>/',
        student_take_exam_view,
        name='student_take_exam'
    ),
    path(
    'exams/attempt/<int:attempt_id>/save-answer/',
    save_exam_answer_view,
    name='save_exam_answer'
),
]