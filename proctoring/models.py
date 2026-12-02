from django.db import models
from django.contrib.auth.models import User
from exams.models import Exam


class ProctoringLog(models.Model):

    ACTIVITY_TYPES = [
        ('MULTIPLE_FACES', 'Multiple Faces'),
        ('LOOKING_AWAY', 'Looking Away'),
        ('TAB_SWITCH', 'Tab Switching'),
        ('NO_FACE', 'No Face Detected'),
    ]

    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    exam = models.ForeignKey(
        Exam,
        on_delete=models.CASCADE
    )

    activity_type = models.CharField(
        max_length=30,
        choices=ACTIVITY_TYPES
    )

    description = models.TextField(blank=True)

    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.username} - {self.activity_type}"