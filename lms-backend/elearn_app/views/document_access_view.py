from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from ..models import Content, Document, Enrollment, ContentProgress
from .mixins import SecurityMixin
from django.shortcuts import get_object_or_404
from django.utils import timezone


class DocumentAccessView(SecurityMixin, APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, content_id):
        content = get_object_or_404(Content, pk=content_id, content_type='document')
        user = request.user
        token = request.GET.get('token')
        if not token or not self.verify_content_token(token, content_id):
            return Response({"detail": "Invalid or expired token"}, status=403)
        try:
            document = Document.objects.get(content=content)
        except Document.DoesNotExist:
            return Response({"detail": "Document not found"}, status=404)
        downloadable = content.is_downloadable
        if content.drm_enabled and document.encrypted_version:
            document_url = document.encrypted_version.url
            needs_viewer = True
        else:
            document_url = document.file.url
            needs_viewer = document.file_type in ['pdf']
        enrollment = get_object_or_404(Enrollment, student=user, course=content.module.course)
        content_progress, created = ContentProgress.objects.get_or_create(
            enrollment=enrollment,
            content=content,
            defaults={'last_accessed': timezone.now()}
        )
        if not created:
            content_progress.last_accessed = timezone.now()
            content_progress.save()
        self.log_content_view(user, content, request, token)
        return Response({
            'url': document_url,
            'token': token,
            'file_type': document.file_type,
            'downloadable': downloadable,
            'needs_viewer': needs_viewer
        })
