from django.urls import path
from .views import UserProfileListView, FacultyListView

urlpatterns = [
    path('profiles/', UserProfileListView.as_view(), name='user-profiles'),
    path('faculty/', FacultyListView.as_view(), name='faculty-list'),
]