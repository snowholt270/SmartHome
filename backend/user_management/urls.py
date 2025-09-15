from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

app_name = 'user_management'

urlpatterns = [
    # Authentication URLs
    path('register/', views.UserRegistrationView.as_view(), name='user-register'),
    path('login/', views.UserLoginView.as_view(), name='user-login'),
    path('logout/', views.user_logout, name='user-logout'),
    
    # Email verification URLs
    path('verify-email/<str:token>/', views.verify_email, name='verify-email'),
    path('resend-verification/', views.resend_verification_email, name='resend-verification'),
    
    # Profile URLs
    path('profile/', views.UserProfileView.as_view(), name='user-profile'),
    path('change-password/', views.ChangePasswordView.as_view(), name='change-password'),
    
    # 2FA URLs
    path('2fa/setup/', views.TwoFactorAuthSetupView.as_view(), name='2fa-setup'),
    path('2fa/verify/', views.TwoFactorAuthVerifyView.as_view(), name='2fa-verify'),
    path('2fa/disable/', views.disable_2fa, name='2fa-disable'),
    
    # Social login URLs
    path('social-login/', views.social_login, name='social-login'),
    
    # Security URLs
    path('login-attempts/', views.LoginAttemptListView.as_view(), name='login-attempts'),
    
    # Django Allauth URLs (commented out until allauth is installed)
    # path('auth/', include('allauth.urls')),
]
