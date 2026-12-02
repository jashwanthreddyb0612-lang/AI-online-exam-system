from django.urls import path

from .views import (
    ExamResultListView,
    ExamAttemptListView,
    AttemptAnswerListView,
    SubmitExamView,
    faculty_results_view,
)

urlpatterns = [
    # Existing API routes
    path('', ExamResultListView.as_view(), name='exam-result-list'),
    path('attempts/', ExamAttemptListView.as_view(), name='exam-attempt-list'),
    path('answers/', AttemptAnswerListView.as_view(), name='attempt-answer-list'),
    path('submit/<int:attempt_id>/', SubmitExamView.as_view(), name='submit-exam'),

    # Faculty and Admin frontend
    path('faculty-results/', faculty_results_view, name='faculty-results'),
]