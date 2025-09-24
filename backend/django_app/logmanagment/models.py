from django.db import models
from user_management.models import User
from django.core.validators import MaxLengthValidator

class UserSearchHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="search_histories", verbose_name="User")
    search_query = models.TextField(validators=[MaxLengthValidator(2000)])
    search_filters = models.JSONField(blank=True, null=True)
    results_count = models.IntegerField()
    platform_used = models.CharField(max_length=100)
    session_id = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.search_query} at {self.timestamp}"


class SearchResponse(models.Model):
    search_history = models.ForeignKey(UserSearchHistory, on_delete=models.CASCADE, related_name='responses')
    response_data = models.JSONField()
    message = models.TextField(validators=[MaxLengthValidator(2000)])
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Response for {self.search_history.search_query} at {self.timestamp}"