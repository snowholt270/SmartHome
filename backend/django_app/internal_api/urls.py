"""
Internal API URL Configuration

URL patterns for internal API endpoints that enable secure communication
between the AI Engine and Django backend.
"""

from django.urls import path, include
from internal_api import views 
from internal_api.views import SearchHistoryListCreateView

app_name = "internal_api"

# Main internal API patterns
urlpatterns = [
    # Health and monitoring endpoints
    path("health/", views.HealthCheckView.as_view(), name="health_check"),
    path("ping/", views.ping_view, name="ping"),
    path("version/", views.version_view, name="version"),
    path("stats/", views.ServiceStatsView.as_view(), name="service_stats"),
    # User data endpoints for AI Engine
    path("users/<int:user_id>/", views.UserDataView.as_view(), name="user_data"),

     path("search-histories/<int:user_id>/", 
         SearchHistoryListCreateView.as_view(),
         name="user-searchhistory-list-create"),



    # path("search-history/", views.SearchHistoryView.as_view(), name="search_history"),
    # Future endpoint groups can be added here
    # path('ai/', include('internal_api.ai_urls')),
    # path('analytics/', include('internal_api.analytics_urls')),
    # path('notifications/', include('internal_api.notification_urls')),
]
