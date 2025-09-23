from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ListingViewSet, ServiceSearchViewSet
# Create a router and register our viewset with it.
router = DefaultRouter()
router.register(r'listings', ListingViewSet, basename='listing')
router.register(r'services', ServiceSearchViewSet, basename='service')
urlpatterns = router.urls
