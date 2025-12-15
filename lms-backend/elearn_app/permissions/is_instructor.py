from rest_framework import permissions

class IsInstructor(permissions.BasePermission):
    """
    Permission to check if a user is an instructor
    """
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'instructor'
