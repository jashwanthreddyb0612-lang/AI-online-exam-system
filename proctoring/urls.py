from django.urls import path
from .views import ProctoringLogListView, webcam_monitor_view

urlpatterns = [
    path('', ProctoringLogListView.as_view(), name='proctoring-log-list'),
    path('monitor/', webcam_monitor_view, name='webcam-monitor'),
]