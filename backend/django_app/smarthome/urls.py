
# from django.contrib import admin
# from django.urls import include, path

# urlpatterns = [
#     path('admin/', admin.site.urls),
#     path('user/', include('user_management.urls')),
#     path('listing/', include('Listing.urls')),
#     path('accounts/', include('django.contrib.auth.urls')),
# ]
from django.contrib import admin
from django.urls import include, path, re_path
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.generic import RedirectView

try:
    from drf_spectacular.views import (
        SpectacularAPIView,
        SpectacularSwaggerView,
        SpectacularRedocView,
    )

    _SPECTACULAR_AVAILABLE = True
except ImportError:  # pragma: no cover
    _SPECTACULAR_AVAILABLE = False


def health_check(request):
    """
    Simple health check endpoint for monitoring server status.
    Returns basic system information and timestamp.
    """
    import datetime

    return JsonResponse(
        {
            "status": "healthy",
            "message": "SmartHome API is running! 🏠",
            "timestamp": datetime.datetime.now().isoformat(),
            "services": {
                "django": "running",
                "database": "connected",
                "jwt_auth": "enabled",
            },
        }
    )


urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/", health_check, name="health_check"),  # ✅ Health check endpoint
    path("listing/", include("Listing.urls")),
    path("users/", include('user_management.urls')),  # Users app URLs
    path("internal-api/", include("internal_api.urls")),  # Internal API for AI Engine
    path("chat/", include("chat.urls")),  # User-facing Chat API
    path('debug/', include('debug_toolbar.urls')),
    
]

if _SPECTACULAR_AVAILABLE:
    # Core schema endpoint
    urlpatterns += [
        path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
        # Modern API docs endpoint (best practice) ✨
        path(
            "api/docs/",
            SpectacularSwaggerView.as_view(url_name="schema"),
            name="api-docs",
        ),
        # Legacy Swagger UI endpoint (for backward compatibility)
        path(
            "api/schema/swagger-ui/",
            RedirectView.as_view(url="/api/docs/", permanent=False),
            name="swagger-ui-redirect",
        ),
        # ReDoc UI at modern endpoint
        path(
            "api/redoc/",
            SpectacularRedocView.as_view(url_name="schema"),
            name="redoc",
        ),
        # Legacy ReDoc endpoint (for backward compatibility)
        path(
            "api/schema/redoc/",
            RedirectView.as_view(url="/api/redoc/", permanent=False),
            name="redoc-redirect",
        ),
        # Friendly /docs redirect -> modern API docs
        path(
            "docs/",
            RedirectView.as_view(url="/api/docs/", permanent=False),
            name="docs-redirect",
        ),
    ]
