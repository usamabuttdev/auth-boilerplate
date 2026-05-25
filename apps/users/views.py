from rest_framework import viewsets, permissions, generics
from django.contrib.auth import get_user_model
from apps.users.permissions import IsAdminRole
from apps.users.serializers import (
    UserRegistrationSerializer,
    UserProfileSerializer,
    UserAdminSerializer
)

User = get_user_model()

class RegisterView(generics.CreateAPIView):
    """
    API endpoint for public member registration.
    Allows any unauthenticated user to register a standard account.
    """
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]


class UserProfileView(generics.RetrieveUpdateAPIView):
    """
    API endpoint allowing authenticated users to retrieve and update their own profile details.
    Uses 'UserProfileSerializer' to lock email and roles from modification.
    """
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        # Always return the logged-in user instance
        return self.request.user


class UserAdminViewSet(viewsets.ModelViewSet):
    """
    Full CRUD API ViewSet for users with ADMIN roles to manage all system users.
    Enforces Role-Based Access Control via IsAdminRole.
    """
    queryset = User.objects.all()
    serializer_class = UserAdminSerializer
    permission_classes = [IsAdminRole]
    
    # Enables standard DRF search and ordering filters
    filterset_fields = ['role', 'is_active', 'is_staff']
    search_fields = ['email', 'first_name', 'last_name']
    ordering_fields = ['date_joined', 'email']
