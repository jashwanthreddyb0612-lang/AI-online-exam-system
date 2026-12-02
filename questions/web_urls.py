from django.urls import path
from .views import question_create_view, question_list_view

urlpatterns = [
    path('create/', question_create_view, name='question_create'),
    path('<int:exam_id>/', question_list_view, name='question_list'),
]