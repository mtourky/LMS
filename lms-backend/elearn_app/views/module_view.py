from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.decorators import action
from django.db.models import Q
from ..models import Module, Content, Course, Enrollment
from ..serializers import ModuleSerializer, ContentSerializer
from ..permissions import IsCourseInstructor
from .mixins import SecurityMixin
from .content_view import ContentViewSet

class ModuleViewSet(SecurityMixin, viewsets.ModelViewSet):
    queryset = Module.objects.all().prefetch_related('contents')
    serializer_class = ModuleSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # Bypass logic during schema generation for Swagger
        if getattr(self, 'swagger_fake_view', False):
            return Module.objects.none()

        user = self.request.user
        # Safely access user.role using getattr
        if user.is_staff or getattr(user, 'role', None) == 'admin':
            return Module.objects.all()
        if getattr(user, 'role', None) == 'instructor':  # Fix: Use getattr
            return Module.objects.filter(course__instructor=user)
        # Only access enrollments if user is authenticated
        enrolled_courses = user.enrollments.values_list('course_id', flat=True) if user.is_authenticated else []
        return Module.objects.filter(
            Q(course__status='published', course__access_level='public') |
            Q(course__status='published', course__access_level='registered') |  
            Q(course__status='published', course__access_level='paid') |  

            Q(course_id__in=enrolled_courses)
        ).distinct()

    def get_permissions(self):
        if self.action in ['list', 'retrieve','contents']:
           return [AllowAny()]
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAuthenticated(), IsCourseInstructor()]
        return [IsAuthenticated()]
    
    @action(detail=True, methods=['get'])
    def contents(self, request, pk=None):
        module = self.get_object()
        user = request.user

        enrolled_courses = user.enrollments.values_list('course_id', flat=True) if user.is_authenticated else []

        visible_contents = Content.objects.filter(
            Q(module=module) & (
                Q(is_preview=True) |
                Q(module__course__status='published', module__course__access_level='public') |
                Q(module__course_id__in=enrolled_courses)
            )
        ).distinct()
        total_contents = Content.objects.filter(module=module).count()
        serializer = ContentSerializer(visible_contents, many=True, context={'request': request})
        if not visible_contents and total_contents > 0:
            return Response(
                {"error_code":"-63", "detail": "You must enroll in this course to access the content."},
                status=status.HTTP_403_FORBIDDEN
            )

        return Response(serializer.data, status=status.HTTP_200_OK)
    