from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from apps.users.views import RegisterView, UserProfileView, UserAdminViewSet

# Register Admin CRUD routes
router = DefaultRouter()
router.register(r'admin/users', UserAdminViewSet, basename='admin-users')

urlpatterns = [
    # Authentication & JWT Endpoints
    path('auth/register/', RegisterView.as_view(), name='auth-register'),
    path('auth/token/', TokenObtainPairView.as_view(), name='token-obtain-pair'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token-refresh'),
    
    # Personal Profile Endpoint
    path('users/me/', UserProfileView.as_view(), name='user-profile'),
    
    # Administrative CRUD Endpoints
    path('', include(router.urls)),
]
