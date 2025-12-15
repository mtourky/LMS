from django.shortcuts import get_object_or_404
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from ..models import Course, Module, Enrollment
from ..serializers import CourseSerializer, ModuleSerializer
from ..permissions import IsInstructor
from .mixins import SecurityMixin
from django.db.models import Q
from .module_view import ModuleViewSet

class CourseViewSet(SecurityMixin, viewsets.ModelViewSet):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Course.objects.none()

        user = self.request.user
        # print("Request Headers:", self.request.headers) 
        # print("User:", user, "Is Authenticated:", user.is_authenticated)

        if user.is_staff or getattr(user, 'role', None) == 'admin':
            return Course.objects.all()

        if getattr(user, 'role', None) == 'instructor':
            return Course.objects.filter(instructor=user)

        if user.is_authenticated:
            enrolled_courses = user.enrollments.values_list('course_id', flat=True)
            return Course.objects.filter(
                Q(status='published', access_level='public') | 
                Q(status='published', access_level='registered') |  
                Q(status='published', access_level='paid') |  
                Q(id__in=enrolled_courses)  
            ).distinct()

        return Course.objects.filter(status='published', access_level='public')

    def get_permissions(self):
        if self.action in ['list', 'retrieve', 'modules']:  
            return [AllowAny()]
        elif self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAuthenticated(), IsInstructor()]
        return [IsAuthenticated()]
    
    @action(detail=True, methods=['get'])
    def modules(self, request, pk=None):
 
        course = self.get_object()  

        module_viewset = ModuleViewSet()
        module_viewset.request = request 
        modules = module_viewset.get_queryset().filter(course=course).prefetch_related('contents')

        serializer = ModuleSerializer(modules, many=True, context={'request': request})
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'])
    def enroll(self, request, pk=None):
        course = self.get_object()
        user = request.user
        if not user.is_authenticated:
            return Response({"detail": "Authentication required"}, status=status.HTTP_401_UNAUTHORIZED)
        if Enrollment.objects.filter(student=user, course=course).exists():
            return Response({"detail": "Already enrolled in this course"}, status=status.HTTP_400_BAD_REQUEST)
        if course.enrollment_limit:
            current_enrollments = Enrollment.objects.filter(course=course).count()
            if current_enrollments >= course.enrollment_limit:
                return Response({"detail": "Course enrollment limit reached"}, status=status.HTTP_400_BAD_REQUEST)
        if course.price > 0 and course.access_level == 'paid':
            return Response({"detail": "Payment required", "price": course.price}, status=status.HTTP_402_PAYMENT_REQUIRED)
        enrollment = Enrollment.objects.create(student=user, course=course, status='active')
        return Response({"detail": "Successfully enrolled", "enrollment_id": enrollment.id})

