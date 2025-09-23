from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from django.db import transaction
import pyotp
import secrets
import string
from datetime import timedelta
from .models import User, UserProfile, EmailVerification, TwoFactorAuth, LoginAttempt
from .serializers import (
    UserRegistrationSerializer, UserLoginSerializer, UserSerializer,
    UserProfileSerializer, UserWithProfileSerializer, ChangePasswordSerializer,
    EmailVerificationSerializer, TwoFactorAuthSetupSerializer,
    TwoFactorAuthVerifySerializer, SocialLoginSerializer, LoginAttemptSerializer
)


def get_client_ip(request):
    """Get client IP address from request"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


def generate_verification_token():
    """Generate a secure verification token"""
    return secrets.token_urlsafe(32)


def generate_backup_codes(count=10):
    """Generate backup codes for 2FA"""
    return [''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(8)) for _ in range(count)]


class UserRegistrationView(generics.CreateAPIView):
    """
    User registration endpoint
    """
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]
    
    def create(self, request, *args, **kwargs):
        # Check if user already exists with this email
        email = request.data.get('email')
        if email and User.objects.filter(email=email).exists():
            return Response({
                'message': 'User with this email already exists'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        with transaction.atomic():
            user = serializer.save()
            
            # Generate email verification token
            token = generate_verification_token()
            expires_at = timezone.now() + timedelta(days=7)
            
            EmailVerification.objects.create(
                user=user,
                token=token,
                expires_at=expires_at
            )
            
            # Send verification email
            verification_url = f"{request.scheme}://{request.get_host()}/api/user/verify-email/{token}/"
            
            send_mail(
                'Verify Your Email - Smart Home',
                f'Please click the following link to verify your email: {verification_url}',
                settings.DEFAULT_FROM_EMAIL,
                [user.email],
                fail_silently=False,
            )
        
        return Response({
            'message': 'User created successfully. Please check your email for verification.',
            'user_id': user.id
        }, status=status.HTTP_201_CREATED)


class UserLoginView(generics.GenericAPIView):
    """
    User login endpoint
    """
    serializer_class = UserLoginSerializer
    permission_classes = [permissions.AllowAny]
    
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = serializer.validated_data['user']
        
        # Track login attempt
        LoginAttempt.objects.create(
            user=user,
            email=user.email,
            ip_address=get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            success=True
        )
        
        # Login user
        login(request, user)
        
        # Create or get token
        token, created = Token.objects.get_or_create(user=user)
        
        return Response({
            'message': 'Login successful',
            'token': token.key,
            'user': UserWithProfileSerializer(user).data
        }, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def verify_email(request, token):
    """
    Email verification endpoint
    """
    try:
        verification = EmailVerification.objects.get(token=token, is_used=False)
        
        if verification.is_expired():
            return Response({
                'error': 'Verification token has expired'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Mark email as verified
        verification.user.is_email_verified = True
        verification.user.save()
        
        # Mark token as used
        verification.is_used = True
        verification.save()
        
        return Response({
            'message': 'Email verified successfully'
        }, status=status.HTTP_200_OK)
        
    except EmailVerification.DoesNotExist:
        return Response({
            'error': 'Invalid verification token'
        }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def resend_verification_email(request):
    """
    Resend verification email
    """
    user = request.user
    
    if user.is_email_verified:
        return Response({
            'error': 'Email is already verified'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # Generate new verification token
    token = generate_verification_token()
    expires_at = timezone.now() + timedelta(days=7)
    
    EmailVerification.objects.create(
        user=user,
        token=token,
        expires_at=expires_at
    )
    
    # Send verification email
    verification_url = f"{request.scheme}://{request.get_host()}/api/user/verify-email/{token}/"
    
    send_mail(
        'Verify Your Email - Smart Home',
        f'Please click the following link to verify your email: {verification_url}',
        settings.DEFAULT_FROM_EMAIL,
        [user.email],
        fail_silently=False,
    )
    
    return Response({
        'message': 'Verification email sent successfully'
    }, status=status.HTTP_200_OK)


class UserProfileView(generics.RetrieveUpdateAPIView):
    """
    User profile view and update
    """
    serializer_class = UserWithProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        return self.request.user


class ChangePasswordView(generics.GenericAPIView):
    """
    Change password endpoint
    """
    serializer_class = ChangePasswordSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = request.user
        new_password = serializer.validated_data['new_password']
        
        user.set_password(new_password)
        user.save()
        
        return Response({
            'message': 'Password changed successfully'
        }, status=status.HTTP_200_OK)


class TwoFactorAuthSetupView(generics.GenericAPIView):
    """
    2FA setup endpoint
    """
    serializer_class = TwoFactorAuthSetupSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request, *args, **kwargs):
        user = request.user
        
        if user.is_2fa_enabled:
            return Response({
                'error': '2FA is already enabled'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = self.get_serializer({})
        return Response(serializer.data, status=status.HTTP_200_OK)


class TwoFactorAuthVerifyView(generics.GenericAPIView):
    """
    2FA verification endpoint
    """
    serializer_class = TwoFactorAuthVerifySerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = request.user
        token = serializer.validated_data['token']
        
        if not hasattr(user, 'two_factor_auth'):
            return Response({
                'error': '2FA is not set up'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        totp = pyotp.TOTP(user.two_factor_auth.secret_key)
        
        if totp.verify(token):
            user.is_2fa_enabled = True
            user.save()
            
            return Response({
                'message': '2FA verified and enabled successfully'
            }, status=status.HTTP_200_OK)
        else:
            return Response({
                'error': 'Invalid 2FA token'
            }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def disable_2fa(request):
    """
    Disable 2FA endpoint
    """
    user = request.user
    
    if not user.is_2fa_enabled:
        return Response({
            'error': '2FA is not enabled'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    user.is_2fa_enabled = False
    user.save()
    
    if hasattr(user, 'two_factor_auth'):
        user.two_factor_auth.delete()
    
    return Response({
        'message': '2FA disabled successfully'
    }, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def social_login(request):
    """
    Social login endpoint (Google, Apple)
    """
    serializer = SocialLoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    provider = serializer.validated_data['provider']
    access_token = serializer.validated_data['access_token']
    
    # Here you would implement the actual social login logic
    # For now, this is a placeholder
    
    return Response({
        'error': f'{provider} login not implemented yet'
    }, status=status.HTTP_501_NOT_IMPLEMENTED)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def user_logout(request):
    """
    User logout endpoint
    """
    try:
        # Delete the token
        request.user.auth_token.delete()
    except:
        pass
    
    logout(request)
    
    return Response({
        'message': 'Logged out successfully'
    }, status=status.HTTP_200_OK)


class LoginAttemptListView(generics.ListAPIView):
    """
    List login attempts for the authenticated user
    """
    serializer_class = LoginAttemptSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return LoginAttempt.objects.filter(user=self.request.user).order_by('-created_at')