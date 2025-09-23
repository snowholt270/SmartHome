from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class User(AbstractUser):
    """
    Custom User model extending Django's AbstractUser
    Contains basic user information for authentication
    """
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'first_name', 'last_name']
    
    USER_TYPE_CHOICES = [
        ('buyer', 'Buyer'),
        ('seller', 'Seller'),
        ('agent', 'Real Estate Agent'),
    ]
    
    # Basic user information
    first_name = models.CharField(max_length=30, verbose_name='First Name')
    last_name = models.CharField(max_length=30, verbose_name='Last Name')
    email = models.EmailField(unique=True, verbose_name='Email Address')
    user_type = models.CharField(
        max_length=10, 
        choices=USER_TYPE_CHOICES, 
        default='buyer',
        verbose_name='User Type'
    )
    
    # Account status
    is_email_verified = models.BooleanField(default=True, verbose_name='Email Verified')
    is_phone_verified = models.BooleanField(default=False, verbose_name='Phone Verified')
    is_2fa_enabled = models.BooleanField(default=False, verbose_name='2FA Enabled')
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Created At')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Updated At')
    last_login_ip = models.GenericIPAddressField(null=True, blank=True, verbose_name='Last Login IP')
    
    # Social login fields
    google_id = models.CharField(max_length=100, blank=True, null=True, verbose_name='Google ID')
    apple_id = models.CharField(max_length=100, blank=True, null=True, verbose_name='Apple ID')
    
    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        db_table = 'user_management_user'
    
    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.email})"
    
    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"
    
    def get_user_type_display(self):
        return dict(self.USER_TYPE_CHOICES)[self.user_type]


class UserProfile(models.Model):
    """
    Extended user profile information
    Contains additional details not needed for authentication
    """
    user = models.OneToOneField(
        User, 
        on_delete=models.CASCADE, 
        related_name='profile',
        verbose_name='User'
    )
    
    # Personal Information
    phone_number = models.CharField(
        max_length=15, 
        blank=True, 
        null=True, 
        verbose_name='Phone Number'
    )
    date_of_birth = models.DateField(blank=True, null=True, verbose_name='Date of Birth')
    gender = models.CharField(
        max_length=10,
        choices=[
            ('male', 'Male'),
            ('female', 'Female'),
            ('other', 'Other'),
        ],
        blank=True,
        null=True,
        verbose_name='Gender'
    )
    
    # Address Information
    address = models.TextField(blank=True, null=True, verbose_name='Address')
    city = models.CharField(max_length=100, blank=True, null=True, verbose_name='City')
    state = models.CharField(max_length=100, blank=True, null=True, verbose_name='State')
    country = models.CharField(max_length=100, blank=True, null=True, verbose_name='Country')
    postal_code = models.CharField(max_length=20, blank=True, null=True, verbose_name='Postal Code')
    
    # Professional Information (for agents)
    license_number = models.CharField(
        max_length=50, 
        blank=True, 
        null=True, 
        verbose_name='Real Estate License Number'
    )
    company_name = models.CharField(
        max_length=200, 
        blank=True, 
        null=True, 
        verbose_name='Company Name'
    )
    years_of_experience = models.PositiveIntegerField(
        blank=True, 
        null=True, 
        verbose_name='Years of Experience'
    )
    
    # Preferences
    preferred_language = models.CharField(
        max_length=10,
        choices=[
            ('en', 'English'),
            ('fa', 'Persian'),
        ],
        default='en',
        verbose_name='Preferred Language'
    )
    notification_preferences = models.JSONField(
        default=dict,
        verbose_name='Notification Preferences',null=True,blank=True
    )
    
    # Profile Image
    profile_image = models.ImageField(
        upload_to='profile_images/',
        blank=True,
        null=True,
        verbose_name='Profile Image'
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Created At')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Updated At')
    
    class Meta:
        verbose_name = 'User Profile'
        verbose_name_plural = 'User Profiles'
        db_table = 'user_management_userprofile'
    
    def __str__(self):
        return f"{self.user.get_full_name()}'s Profile"


class EmailVerification(models.Model):
    """
    Email verification tokens for account activation
    """
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='email_verifications',
        verbose_name='User'
    )
    token = models.CharField(max_length=100, unique=True, verbose_name='Verification Token')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Created At')
    expires_at = models.DateTimeField(verbose_name='Expires At')
    is_used = models.BooleanField(default=False, verbose_name='Is Used')
    
    class Meta:
        verbose_name = 'Email Verification'
        verbose_name_plural = 'Email Verifications'
        db_table = 'user_management_emailverification'
    
    def __str__(self):
        return f"Email verification for {self.user.email}"
    
    def is_expired(self):
        return timezone.now() > self.expires_at


class TwoFactorAuth(models.Model):
    """
    Two-factor authentication settings and backup codes
    """
    user = models.OneToOneField(
        User, 
        on_delete=models.CASCADE, 
        related_name='two_factor_auth',
        verbose_name='User'
    )
    secret_key = models.CharField(max_length=100, verbose_name='Secret Key')
    backup_codes = models.JSONField(default=list, verbose_name='Backup Codes')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Created At')
    
    class Meta:
        verbose_name = 'Two Factor Authentication'
        verbose_name_plural = 'Two Factor Authentications'
        db_table = 'user_management_twofactorauth'
    
    def __str__(self):
        return f"2FA for {self.user.email}"


class LoginAttempt(models.Model):
    """
    Track login attempts for security
    """
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='login_attempts',
        verbose_name='User',
        null=True,
        blank=True
    )
    email = models.EmailField(verbose_name='Email')
    ip_address = models.GenericIPAddressField(verbose_name='IP Address')
    user_agent = models.TextField(verbose_name='User Agent')
    success = models.BooleanField(verbose_name='Login Success')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Created At')
    
    class Meta:
        verbose_name = 'Login Attempt'
        verbose_name_plural = 'Login Attempts'
        db_table = 'user_management_loginattempt'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Login attempt for {self.email} from {self.ip_address}"