from rest_framework import permissions

class CanAccessContent(permissions.BasePermission):
    """
    Permission to check if a user can access specific content
    """
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
            
        # Staff and admins can access everything
        if request.user.is_staff or request.user.role == 'admin':
            return True
            
        return True  # Detailed check will be in has_object_permission
    
    def has_object_permission(self, request, view, obj):
        user = request.user
        
        # Staff and admins can access everything
        if user.is_staff or user.role == 'admin':
            return True
            
        # Instructors can access their own course content
        if user.role == 'instructor' and obj.module.course.instructor == user:
            return True
            
        # Anyone can access preview content
        if obj.is_preview:
            return True
            
        # Enrolled students can access content
        course = obj.module.course
        return user.enrollments.filter(course=course).exists()
