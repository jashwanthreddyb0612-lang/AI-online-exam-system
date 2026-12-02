from django.urls import path
from .views import student_results_view

urlpatterns = [
    path('', student_results_view, name='student_results'),
]