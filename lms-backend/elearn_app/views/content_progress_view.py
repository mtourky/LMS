from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from ..models import Content, ContentProgress, Enrollment
from django.shortcuts import get_object_or_404
from django.utils import timezone

class ContentProgressView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, content_id):
        content = get_object_or_404(Content, pk=content_id)
        user = request.user
        enrollment = get_object_or_404(Enrollment, student=user, course=content.module.course)
        progress_percentage = request.data.get('progress', 0)
        position = request.data.get('position', 0)
        completed = request.data.get('completed', False)
        content_progress, created = ContentProgress.objects.get_or_create(
            enrollment=enrollment,
            content=content,
            defaults={
                'progress_percentage': progress_percentage,
                'last_position': position,
                'is_completed': completed,
                'last_accessed': timezone.now()
            }
        )
        if not created:
            content_progress.progress_percentage = progress_percentage
            content_progress.last_position = position
            content_progress.is_completed = completed
            content_progress.last_accessed = timezone.now()
            content_progress.save()
        self.update_course_progress(enrollment)
        return Response({
            'content_id': content_id,
            'progress': progress_percentage,
            'completed': completed
        })

    def update_course_progress(self, enrollment):
        course = enrollment.course
        total_content = Content.objects.filter(module__course=course).count()
        if total_content == 0:
            enrollment.progress = 0
            enrollment.save()
            return
        completed_content = ContentProgress.objects.filter(enrollment=enrollment, is_completed=True).count()
        progress_percentage = (completed_content / total_content) * 100
        enrollment.progress = min(round(progress_percentage), 100)
        enrollment.save()
