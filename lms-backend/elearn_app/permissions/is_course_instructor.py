from rest_framework import permissions

class IsCourseInstructor(permissions.BasePermission):
    """
    Permission to check if a user is the instructor of a course
    """
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
            
        # Staff and admins can do anything
        if request.user.is_staff or request.user.role == 'admin':
            return True
            
        # Only instructors can create modules
        if request.method == 'POST' and request.user.role != 'instructor':
            return False
            
        return True  # Detailed check will be in has_object_permission
    
    def has_object_permission(self, request, view, obj):
        user = request.user
        
        # Staff and admins can do anything
        if user.is_staff or user.role == 'admin':
            return True
            
        # Instructors can only modify their own course modules
        if user.role == 'instructor':
            return obj.course.instructor == user
            
        return False
