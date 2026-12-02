from django.urls import path
from .views import exam_create_view, exam_list_view

urlpatterns = [
    path('create/', exam_create_view, name='exam_create'),
    path('list/', exam_list_view, name='exam_list'),
]