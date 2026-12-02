from django.db import models
from django.contrib.auth.models import User


class Exam(models.Model):

    title = models.CharField(max_length=200)

    description = models.TextField(blank=True)

    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    duration_minutes = models.PositiveIntegerField()

    total_marks = models.PositiveIntegerField()

    start_time = models.DateTimeField()

    end_time = models.DateTimeField()

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title