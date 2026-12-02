
from rest_framework import serializers
from .models import Question


class QuestionSerializer(serializers.ModelSerializer):
    correct_answer = serializers.CharField(write_only=True)

    class Meta:
        model = Question
        fields = [
            'id',
            'exam',
            'question_text',
            'question_type',
            'option_a',
            'option_b',
            'option_c',
            'option_d',
            'correct_answer',
            'marks',
        ]
        read_only_fields = ['id']
