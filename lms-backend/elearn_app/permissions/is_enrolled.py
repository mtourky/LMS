from rest_framework import permissions

class IsEnrolled(permissions.BasePermission):
    """
    Permission to check if a user is enrolled in the course
    """
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False

        # For endpoints that use course_id in URL
        course_id = view.kwargs.get('course_id')
        if course_id:
            return request.user.enrollments.filter(course_id=course_id).exists()
            
        # For endpoints that use content_id in URL
        content_id = view.kwargs.get('content_id')
        if content_id:
            from ..models import Content
            try:
                content = Content.objects.get(id=content_id)
                return request.user.enrollments.filter(course=content.module.course).exists()
            except Content.DoesNotExist:
                return False
                
        # For endpoints that use quiz_id in URL
        quiz_id = view.kwargs.get('quiz_id')
        if quiz_id:
            from ..models import Content
            try:
                content = Content.objects.get(id=quiz_id)
                return request.user.enrollments.filter(course=content.module.course).exists()
            except Content.DoesNotExist:
                return False
        
        return False
