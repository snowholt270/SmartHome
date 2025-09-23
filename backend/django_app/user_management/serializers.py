from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from .models import User, UserProfile, EmailVerification, TwoFactorAuth, LoginAttempt
import pyotp
import qrcode
from io import BytesIO
import base64
import re


def validate_strong_password(password):
    """
    Validate password strength requirements:
    - At least 8 characters
    - No spaces
    - Must contain uppercase letter
    - Must contain lowercase letter
    - Must contain number
    - Must contain special character
    """
    errors = []
    
    if len(password) < 8:
        errors.append("Password must be at least 8 characters long.")
    
    if ' ' in password:
        errors.append("Password cannot contain spaces.")
    
    if not re.search(r'[A-Z]', password):
        errors.append("Password must contain at least one uppercase letter.")
    
    if not re.search(r'[a-z]', password):
        errors.append("Password must contain at least one lowercase letter.")
    
    if not re.search(r'\d', password):
        errors.append("Password must contain at least one number.")
    
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        errors.append("Password must contain at least one special character (!@#$%^&*(),.?\":{}|<>)")
    
    if errors:
        raise ValidationError(errors)
    
    return password


class UserRegistrationSerializer(serializers.ModelSerializer):
    """
    Serializer for user registration
    """
    password = serializers.CharField(write_only=True, validators=[validate_strong_password])
    password_confirm = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'user_type', 'password', 'password_confirm')
        extra_kwargs = {
            'email': {'required': True},
            'first_name': {'required': True},
            'last_name': {'required': True},
        }
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("Passwords don't match.")
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        password = validated_data.pop('password')
        user = User.objects.create_user(**validated_data)
        user.set_password(password)
        user.save()
        
        # Create user profile
        UserProfile.objects.create(user=user)
        
        return user


class UserLoginSerializer(serializers.Serializer):
    """
    Serializer for user login
    """
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    remember_me = serializers.BooleanField(default=False)
    
    def validate(self, attrs):
        email = attrs.get('email')
        password = attrs.get('password')
        
        if email and password:
            user = authenticate(username=email, password=password)
            if not user:
                raise serializers.ValidationError('Invalid email or password.')
            if not user.is_active:
                raise serializers.ValidationError('User account is disabled.')
            if not user.is_email_verified:
                raise serializers.ValidationError('Please verify your email before logging in.')
            
            attrs['user'] = user
            return attrs
        else:
            raise serializers.ValidationError('Must include email and password.')


class UserSerializer(serializers.ModelSerializer):
    """
    Serializer for User model
    """
    full_name = serializers.SerializerMethodField()
    user_type_display = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = (
            'id', 'username', 'email', 'first_name', 'last_name', 'full_name',
            'user_type', 'user_type_display', 'is_email_verified', 'is_phone_verified',
            'is_2fa_enabled', 'created_at', 'last_login'
        )
        read_only_fields = ('id', 'created_at', 'last_login', 'is_email_verified')
    
    def get_full_name(self, obj):
        return obj.get_full_name()
    
    def get_user_type_display(self, obj):
        return obj.get_user_type_display()


class UserProfileSerializer(serializers.ModelSerializer):
    """
    Serializer for UserProfile model
    """
    class Meta:
        model = UserProfile
        fields = (
            'phone_number', 'date_of_birth', 'gender', 'address', 'city', 'state',
            'country', 'postal_code', 'license_number', 'company_name',
            'years_of_experience', 'preferred_language', 'notification_preferences',
            'profile_image', 'created_at', 'updated_at'
        )
        read_only_fields = ('created_at', 'updated_at')


class UserWithProfileSerializer(serializers.ModelSerializer):
    """
    Serializer for User with Profile information
    """
    profile = UserProfileSerializer(read_only=True)
    
    class Meta:
        model = User
        fields = (
            'id', 'username', 'email', 'first_name', 'last_name', 'user_type',
            'is_email_verified', 'is_phone_verified', 'is_2fa_enabled', 'profile'
        )


class ChangePasswordSerializer(serializers.Serializer):
    """
    Serializer for changing password
    """
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, validators=[validate_password])
    new_password_confirm = serializers.CharField(write_only=True)
    
    def validate_old_password(self, value):
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError('Old password is incorrect.')
        return value
    
    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError("New passwords don't match.")
        return attrs


class EmailVerificationSerializer(serializers.ModelSerializer):
    """
    Serializer for email verification
    """
    class Meta:
        model = EmailVerification
        fields = ('token', 'created_at', 'expires_at', 'is_used')


class TwoFactorAuthSetupSerializer(serializers.Serializer):
    """
    Serializer for setting up 2FA
    """
    qr_code = serializers.SerializerMethodField()
    backup_codes = serializers.SerializerMethodField()
    secret_key = serializers.CharField(read_only=True)
    
    def get_qr_code(self, obj):
        user = self.context['request'].user
        if not hasattr(user, 'two_factor_auth'):
            # Create 2FA setup
            secret_key = pyotp.random_base32()
            totp = pyotp.TOTP(secret_key)
            provisioning_uri = totp.provisioning_uri(
                name=user.email,
                issuer_name="Smart Home"
            )
            
            # Generate QR code
            qr = qrcode.QRCode(version=1, box_size=10, border=5)
            qr.add_data(provisioning_uri)
            qr.make(fit=True)
            
            img = qr.make_image(fill_color="black", back_color="white")
            buffer = BytesIO()
            img.save(buffer, format='PNG')
            buffer.seek(0)
            
            return base64.b64encode(buffer.getvalue()).decode()
        
        return None
    
    def get_backup_codes(self, obj):
        user = self.context['request'].user
        if hasattr(user, 'two_factor_auth'):
            return user.two_factor_auth.backup_codes
        return []


class TwoFactorAuthVerifySerializer(serializers.Serializer):
    """
    Serializer for verifying 2FA token
    """
    token = serializers.CharField(max_length=6)
    
    def validate_token(self, value):
        if not value.isdigit() or len(value) != 6:
            raise serializers.ValidationError('Token must be a 6-digit number.')
        return value


class SocialLoginSerializer(serializers.Serializer):
    """
    Serializer for social login
    """
    access_token = serializers.CharField()
    provider = serializers.ChoiceField(choices=['google', 'apple'])


class LoginAttemptSerializer(serializers.ModelSerializer):
    """
    Serializer for login attempts
    """
    class Meta:
        model = LoginAttempt
        fields = ('email', 'ip_address', 'user_agent', 'success', 'created_at')
        read_only_fields = ('created_at',)
