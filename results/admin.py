from django.contrib import admin

from .models import ExamResult
admin.site.register(ExamResult)

from .models import ExamAttempt
admin.site.register(ExamAttempt)

from .models import AttemptAnswer
admin.site.register(AttemptAnswer)