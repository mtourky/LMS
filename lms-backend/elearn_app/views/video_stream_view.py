from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from ..models import Content, Video, Enrollment, ContentProgress,SecurityPolicy
from .mixins import SecurityMixin
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.db.models import Q


class VideoStreamView(SecurityMixin, APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, content_id):
        content = get_object_or_404(Content, pk=content_id, content_type='video')
        user = request.user
        token = request.GET.get('token')
        if not token or not self.verify_content_token(token, content_id):
            return Response({"detail": "Invalid or expired token"}, status=403)
        try:
            video = Video.objects.get(content=content)
        except Video.DoesNotExist:
            return Response({"detail": "Video not found"}, status=404)
        if video.encoding_status != 'completed':
            return Response({"detail": "Video is being processed", "status": video.encoding_status}, status=400)
        streaming_url = None
        if content.drm_enabled:
            if video.hls_url:
                streaming_url = video.hls_url
            elif video.dash_url:
                streaming_url = video.dash_url
        else:
            if video.hls_url:
                streaming_url = video.hls_url
            elif video.dash_url:
                streaming_url = video.dash_url
            elif video.file:
                streaming_url = video.file.url
            elif video.external_url:
                streaming_url = video.external_url
        if not streaming_url:
            return Response({"detail": "No streaming URL available"}, status=404)
        enrollment = get_object_or_404(Enrollment, student=user, course=content.module.course)
        content_progress, created = ContentProgress.objects.get_or_create(
            enrollment=enrollment,
            content=content,
            defaults={'last_accessed': timezone.now()}
        )
        if not created:
            content_progress.last_accessed = timezone.now()
            content_progress.save()
        watermark = None
        security_policy = SecurityPolicy.objects.filter(Q(courses=content.module.course) | Q(is_global=True)).first()
        if security_policy and security_policy.watermark_text and content.watermark_enabled:
            watermark = security_policy.watermark_text.replace('{username}', user.username)
        return Response({
            'url': streaming_url,
            'token': token,
            'watermark': watermark,
            'drm_enabled': content.drm_enabled,
            'thumbnail': video.thumbnail.url if video.thumbnail else None,
            'duration': content.duration
        })
