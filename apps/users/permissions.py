from rest_framework import permissions
from apps.users.models import UserRole

class IsAdminRole(permissions.BasePermission):
    """
    Allows access only to users who have the ADMIN role or are Django superusers.
    """
    def has_permission(self, request, view):
        return bool(
            request.user and 
            request.user.is_authenticated and 
            (request.user.role == UserRole.ADMIN or request.user.is_superuser)
        )

class IsOwnerOrAdmin(permissions.BasePermission):
    """
    Object-level permission:
    - Allows ADMINs full access.
    - Allows standard members to retrieve/modify only their own user instances.
    """
    def has_object_permission(self, request, view, obj):
        if not request.user or not request.user.is_authenticated:
            return False
            
        # Admin / Superuser has full access
        if request.user.role == UserRole.ADMIN or request.user.is_superuser:
            return True
            
        # Standard users are restricted to their own profile
        return obj == request.user
