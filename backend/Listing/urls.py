from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ListingViewSet
# Create a router and register our viewset with it.
router = DefaultRouter()
router.register(r'listings', ListingViewSet, basename='listing')
urlpatterns = router.urls
