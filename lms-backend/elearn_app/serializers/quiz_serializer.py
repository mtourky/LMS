from rest_framework import serializers
from ..models import Quiz, Question

class QuizSerializer(serializers.ModelSerializer):
    questions = serializers.SerializerMethodField()

    class Meta:
        model = Quiz
        fields = [
            'id', 'content', 'passing_score', 'time_limit',
            'max_attempts', 'questions'
        ]
    
    def get_questions(self, obj):
        questions = Question.objects.filter(quiz=obj)
        return [
            {
                'id': question.id,
                'text': question.question_text,
                'type': question.question_type,
                'points': question.points,
                'order': question.order,
                'options': [
                    {
                        'id': option.id,
                        'text': option.option_text,
                        'is_correct': option.is_correct
                    }
                    for option in question.options.all()
                ] if question.question_type == 'multiple_choice' else []
            }
            for question in questions
        ]