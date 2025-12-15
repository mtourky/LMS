from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from ..permissions import IsEnrolled
from ..models import Content, Quiz, Question
from .mixins import SecurityMixin
from django.shortcuts import get_object_or_404
from django.utils import timezone
from ..models import Enrollment

class QuizAttemptView(SecurityMixin, APIView):
    permission_classes = [IsAuthenticated, IsEnrolled]

    def get(self, request, quiz_id):
        content = get_object_or_404(Content, pk=quiz_id, content_type='quiz')
        user = request.user
        enrollment = get_object_or_404(Enrollment, student=user, course=content.module.course)
        try:
            quiz = Quiz.objects.get(content=content)
            questions = Question.objects.filter(quiz=quiz)
        except Quiz.DoesNotExist:
            return Response({"detail": "Quiz not found"}, status=404)
        self.log_content_view(user, content, request)
        return Response({
            'quiz_id': quiz.id,
            'title': content.title,
            'description': content.description,
            'time_limit': quiz.time_limit,
            'passing_score': quiz.passing_score,
            'max_attempts': quiz.max_attempts,
            'questions': [
                {
                    'id': question.id,
                    'text': question.question_text,
                    'type': question.question_type,
                    'points': question.points,
                    'options': [
                        {'id': option.id, 'text': option.option_text}
                         for option in question.options.all()
                    ] 
                    
                    if question.question_type == 'multiple_choice' else []
                }
                for question in questions
            ]
        })
