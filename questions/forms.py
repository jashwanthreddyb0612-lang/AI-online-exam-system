from django import forms
from .models import Question
from exams.models import Exam


class QuestionForm(forms.ModelForm):

    exam = forms.ModelChoiceField(
        queryset=Exam.objects.none(),
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    correct_answer = forms.ChoiceField(
        choices=[
            ('A', 'Option A'),
            ('B', 'Option B'),
            ('C', 'Option C'),
            ('D', 'Option D'),
            ('True', 'True'),
            ('False', 'False'),
        ],
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    class Meta:
        model = Question
        fields = [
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

        widgets = {
            'question_text': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),
            'question_type': forms.Select(attrs={
                'class': 'form-select'
            }),
            'option_a': forms.TextInput(attrs={
                'class': 'form-control'
            }),
            'option_b': forms.TextInput(attrs={
                'class': 'form-control'
            }),
            'option_c': forms.TextInput(attrs={
                'class': 'form-control'
            }),
            'option_d': forms.TextInput(attrs={
                'class': 'form-control'
            }),
            'marks': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1
            }),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)

        if user is not None:
            if user.userprofile.role == 'FACULTY':
                self.fields['exam'].queryset = Exam.objects.filter(
                    created_by=user
                )
            elif user.userprofile.role == 'ADMIN':
                self.fields['exam'].queryset = Exam.objects.all()

    def clean(self):
        cleaned_data = super().clean()

        question_type = cleaned_data.get('question_type')
        correct_answer = cleaned_data.get('correct_answer')

        if question_type == 'MCQ':
            for field in ['option_a', 'option_b', 'option_c', 'option_d']:
                if not cleaned_data.get(field):
                    self.add_error(field, 'This option is required for MCQ.')

            if correct_answer not in ['A', 'B', 'C', 'D']:
                self.add_error(
                    'correct_answer',
                    'Select A, B, C, or D for an MCQ.'
                )

        elif question_type == 'TRUE_FALSE':
            if correct_answer not in ['True', 'False']:
                self.add_error(
                    'correct_answer',
                    'Select True or False.'
                )

        return cleaned_data
