# -*- coding: utf-8 -*-
# Commentaires en français pour les futurs développeurs.
from rest_framework import serializers
from user_management.models import UserProfile

class UserProfileSerializer(serializers.ModelSerializer):
    """
    Sérialiseur pour les informations de profil (lecture seule ici).
    """
    

    class Meta:
        model = UserProfile
        fields = [
            "phone_number", "date_of_birth", "gender",
            "address", "city", "state", "country", "postal_code",
            "license_number", "company_name", "years_of_experience",
            "preferred_language", "notification_preferences",
            
        ]
        read_only_fields = fields

    