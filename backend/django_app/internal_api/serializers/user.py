
# Commentaires en français pour les futurs développeurs.
from django.conf import settings
from rest_framework import serializers
from .profile import UserProfileSerializer
from user_management.models import User


class UserSerializer(serializers.ModelSerializer):
    """
    Sérialiseur principal retournant un sous-ensemble des champs de l'utilisateur
    + le profil imbriqué.
    """
    full_name = serializers.SerializerMethodField()
    profile = UserProfileSerializer(read_only=True)

    class Meta:
        model = User
        fields = [
            "id", "email", "first_name", "last_name", "full_name",
            "user_type", "is_email_verified", "is_phone_verified",
            "is_2fa_enabled", "last_login", "last_login_ip",
            "created_at", "updated_at",
            "profile",
        ]
        read_only_fields = fields

    def get_full_name(self, obj):
        # Utilise la méthode du modèle si dispo
        try:
            return obj.get_full_name()
        except Exception:
            return f"{obj.first_name} {obj.last_name}".strip()
