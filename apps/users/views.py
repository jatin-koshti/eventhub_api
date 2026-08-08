from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import get_user_model
from drf_spectacular.utils import extend_schema, extend_schema_view

from .serializers import (
    UserRegistrationSerializer,
    UserProfileSerializer,
    CustomTokenObtainPairSerializer
)

User = get_user_model()


@extend_schema(tags=['Authentication & User'])
class CustomTokenObtainPairView(TokenObtainPairView):
    """
    Authenticate user with credentials and return JWT access and refresh tokens.
    """
    serializer_class = CustomTokenObtainPairSerializer


@extend_schema(tags=['Authentication & User'])
class UserRegistrationView(generics.CreateAPIView):
    """
    Register a new user account and obtain initial JWT tokens.
    """
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        # Generate JWT tokens for auto-login after register
        refresh = RefreshToken.for_user(user)
        
        return Response({
            "message": "User registered successfully.",
            "tokens": {
                "refresh": str(refresh),
                "access": str(refresh.access_token),
            },
            "user": UserProfileSerializer(user).data
        }, status=status.HTTP_201_CREATED)


@extend_schema(tags=['Authentication & User'])
class UserProfileView(generics.RetrieveUpdateAPIView):
    """
    Retrieve or update the authenticated user's profile details.
    """
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user
