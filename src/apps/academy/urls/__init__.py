from django.urls import path, include

urlpatterns = [
    path("", include("src.apps.academy.urls.webapp")),
    path("invite/", include("src.apps.academy.urls.invite")),
]