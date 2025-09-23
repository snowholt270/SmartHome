# -*- coding: utf-8 -*-
# Commentaires en français pour les futurs développeurs.
from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import UserProfile

@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_profile_for_user(sender, instance, created, **kwargs):
    """
    Crée automatiquement un profil lors de la création d'un utilisateur.
    """
    if created:
        UserProfile.objects.get_or_create(user=instance)
