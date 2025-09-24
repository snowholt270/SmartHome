from django.urls import path, include

urlpatterns = [

    path("api/", include("internal_api.urls")),
]