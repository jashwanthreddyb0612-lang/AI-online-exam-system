from django.urls import path
from .views import proctoring_reports_view

urlpatterns = [
    path('', proctoring_reports_view, name='proctoring_reports'),
]