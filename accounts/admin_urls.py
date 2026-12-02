from django.urls import path
from .views import (
    admin_user_management_view,
    toggle_user_status_view,
)

urlpatterns = [
    path(
        '',
        admin_user_management_view,
        name='admin_user_management'
    ),
    path(
        'toggle/<int:user_id>/',
        toggle_user_status_view,
        name='toggle_user_status'
    ),
]