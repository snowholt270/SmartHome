from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from .models import User, UserProfile, EmailVerification, TwoFactorAuth, LoginAttempt


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """
    Custom User admin interface
    """
    list_display = ('email', 'first_name', 'last_name', 'user_type', 'is_email_verified', 'is_active', 'created_at')
    list_filter = ('user_type', 'is_email_verified', 'is_phone_verified', 'is_2fa_enabled', 'is_active', 'created_at')
    search_fields = ('email', 'first_name', 'last_name', 'username')
    ordering = ('-created_at',)
    
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'last_name', 'email', 'user_type')}),
        ('Verification Status', {'fields': ('is_email_verified', 'is_phone_verified', 'is_2fa_enabled')}),
        ('Social Login', {'fields': ('google_id', 'apple_id')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important Dates', {'fields': ('last_login', 'date_joined', 'created_at', 'updated_at')}),
        ('Security', {'fields': ('last_login_ip',)}),
    )
    
    readonly_fields = ('created_at', 'updated_at', 'last_login')
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'first_name', 'last_name', 'user_type', 'password1', 'password2'),
        }),
    )
    
    def get_full_name(self, obj):
        return obj.get_full_name()
    get_full_name.short_description = 'Full Name'


class UserProfileInline(admin.StackedInline):
    """
    Inline admin for UserProfile
    """
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profile'
    fieldsets = (
        ('Personal Information', {
            'fields': ('phone_number', 'date_of_birth', 'gender', 'profile_image')
        }),
        ('Address', {
            'fields': ('address', 'city', 'state', 'country', 'postal_code')
        }),
        ('Professional Information', {
            'fields': ('license_number', 'company_name', 'years_of_experience')
        }),
        ('Preferences', {
            'fields': ('preferred_language', 'notification_preferences')
        }),
    )


# Add the inline to UserAdmin
UserAdmin.inlines = [UserProfileInline]


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    """
    UserProfile admin interface
    """
    list_display = ('user', 'phone_number', 'city', 'country', 'preferred_language', 'created_at')
    list_filter = ('country', 'preferred_language', 'gender', 'created_at')
    search_fields = ('user__email', 'user__first_name', 'user__last_name', 'phone_number', 'city')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('User', {'fields': ('user',)}),
        ('Personal Information', {'fields': ('phone_number', 'date_of_birth', 'gender', 'profile_image')}),
        ('Address', {'fields': ('address', 'city', 'state', 'country', 'postal_code')}),
        ('Professional Information', {'fields': ('license_number', 'company_name', 'years_of_experience')}),
        ('Preferences', {'fields': ('preferred_language', 'notification_preferences')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at')}),
    )


@admin.register(EmailVerification)
class EmailVerificationAdmin(admin.ModelAdmin):
    """
    EmailVerification admin interface
    """
    list_display = ('user', 'token', 'created_at', 'expires_at', 'is_used', 'is_expired')
    list_filter = ('is_used', 'created_at', 'expires_at')
    search_fields = ('user__email', 'token')
    readonly_fields = ('token', 'created_at')
    
    def is_expired(self, obj):
        return obj.is_expired()
    is_expired.boolean = True
    is_expired.short_description = 'Expired'


@admin.register(TwoFactorAuth)
class TwoFactorAuthAdmin(admin.ModelAdmin):
    """
    TwoFactorAuth admin interface
    """
    list_display = ('user', 'created_at', 'backup_codes_count')
    search_fields = ('user__email',)
    readonly_fields = ('secret_key', 'created_at')
    
    def backup_codes_count(self, obj):
        return len(obj.backup_codes) if obj.backup_codes else 0
    backup_codes_count.short_description = 'Backup Codes Count'


@admin.register(LoginAttempt)
class LoginAttemptAdmin(admin.ModelAdmin):
    """
    LoginAttempt admin interface
    """
    list_display = ('email', 'ip_address', 'success', 'created_at')
    list_filter = ('success', 'created_at')
    search_fields = ('email', 'ip_address')
    readonly_fields = ('created_at',)
    
    def has_add_permission(self, request):
        return False  # Login attempts are created automatically
    
    def has_change_permission(self, request, obj=None):
        return False  # Login attempts should not be modified