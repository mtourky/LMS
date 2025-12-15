from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.decorators import action
from ..models import Content, ContentView, SecurityPolicy, Course, Enrollment
from ..serializers import ContentSerializer
from ..permissions import CanAccessContent, IsContentOwner
from .mixins import SecurityMixin
from django.db.models import Q

class ContentViewSet(SecurityMixin, viewsets.ModelViewSet):
    queryset = Content.objects.all()
    serializer_class = ContentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Content.objects.none()

        user = self.request.user
        if user.is_staff or getattr(user, 'role', None) == 'admin':
            return Content.objects.all()
        if getattr(user, 'role', None) == 'instructor':
            return Content.objects.filter(module__course__instructor=user)

 
        enrolled_courses = user.enrollments.values_list('course_id', flat=True) if user.is_authenticated else []
        return Content.objects.filter(
            Q(is_preview=True) |
            Q(module__course__status='published', module__course__access_level='public')
      )

    def get_permissions(self):
        
        if self.action in ['list', 'retrieve']:
            return [AllowAny()]  
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAuthenticated(), IsContentOwner()]
        return [IsAuthenticated()]

    @action(detail=True, methods=['get'])
    def token(self, request, pk=None):
        content = self.get_object()
        user = request.user
        course = content.module.course

        # Allow unauthenticated access for public or preview content
        if course.access_level == 'public' or content.is_preview:
            security_policy = SecurityPolicy.objects.filter(Q(courses=course) | Q(is_global=True)).first()
            expiry_minutes = security_policy.access_token_expiry if security_policy else 30
            token = self.generate_content_token(None, content, expiry_minutes)  # Pass None for unauthenticated user
            self.log_content_view(None, content, request, token)
            protection_settings = {
                'prevent_screen_capture': security_policy.prevent_screen_capture if security_policy else False,
                'prevent_right_click': security_policy.prevent_right_click if security_policy else False,
                'prevent_dev_tools': security_policy.prevent_dev_tools if security_policy else False,
                'watermark_text': security_policy.watermark_text or 'Anonymous',
                'drm_level': security_policy.drm_level if security_policy else 'none'
            }
            return Response({
                'token': token,
                'expires_in': expiry_minutes * 60,
                'protection': protection_settings
            })

        # Access check for authenticated users
        is_enrolled = user.is_authenticated and Enrollment.objects.filter(student=user, course=course).exists()
        if not (
            user.is_staff or 
            getattr(user, 'role', None) == 'admin' or 
            (getattr(user, 'role', None) == 'instructor' and course.instructor == user) or 
            content.is_preview or 
            course.access_level == 'public' or
            is_enrolled
        ):
            return Response({"detail": "You do not have access to this content"}, status=status.HTTP_403_FORBIDDEN)

        # Security checks for authenticated users
        security_policy = SecurityPolicy.objects.filter(Q(courses=course) | Q(is_global=True)).first()
        if security_policy:
            if not self.check_device_authorization(request):
                return Response({"detail": "Unauthorized device. Please register this device first."}, status=status.HTTP_403_FORBIDDEN)
            if not self.check_geo_restrictions(request, security_policy):
                return Response({"detail": "Access not allowed from your location"}, status=status.HTTP_403_FORBIDDEN)
            if not self.check_ip_restrictions(request, security_policy):
                return Response({"detail": "Access not allowed from your IP address"}, status=status.HTTP_403_FORBIDDEN)
            if security_policy.max_views_per_content and user.is_authenticated:
                view_count = ContentView.objects.filter(student=user, content=content).count()
                if view_count >= security_policy.max_views_per_content:
                    return Response({"detail": "Maximum view count reached"}, status=status.HTTP_403_FORBIDDEN)
            expiry_minutes = security_policy.access_token_expiry
        else:
            expiry_minutes = 30

        token = self.generate_content_token(user, content, expiry_minutes)
        self.log_content_view(user, content, request, token)
        protection_settings = {
            'prevent_screen_capture': security_policy.prevent_screen_capture,
            'prevent_right_click': security_policy.prevent_right_click,
            'prevent_dev_tools': security_policy.prevent_dev_tools,
            'watermark_text': security_policy.watermark_text or (user.username if user.is_authenticated else 'Anonymous'),
            'drm_level': security_policy.drm_level
        }
        return Response({
            'token': token,
            'expires_in': expiry_minutes * 60,
            'protection': protection_settings
        })