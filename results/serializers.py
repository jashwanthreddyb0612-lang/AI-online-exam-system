
from rest_framework import serializers
from .models import ExamResult, ExamAttempt, AttemptAnswer


class ExamResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExamResult
        fields = '__all__'
        read_only_fields = [
            'id',
            'student',
            'exam',
            'score',
            'total_marks',
            'started_at',
            'submitted_at',
            'is_completed',
            'created_at',
        ]


class ExamAttemptSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExamAttempt
        fields = '__all__'
        read_only_fields = [
            'student',
            'started_at',
            'submitted_at',
            'is_submitted',
        ]


class AttemptAnswerSerializer(serializers.ModelSerializer):
    class Meta:
        model = AttemptAnswer
        fields = '__all__'
        read_only_fields = ['attempt']
