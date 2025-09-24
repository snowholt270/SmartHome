from user_management.models import User
from rest_framework import serializers
from logmanagment.models import UserSearchHistory as SearchHistory



class SearchHistorySerializer(serializers.ModelSerializer):
    """
    Sérialiseur de création: prend user_id et search_query.
    """
   
    class Meta:
        model = SearchHistory
        fields = ["id", "user", "search_query", "search_filters",'results_count', 'platform_used', 'session_id',   "created_at"]
        read_only_fields = ["id", "created_at"]

    

