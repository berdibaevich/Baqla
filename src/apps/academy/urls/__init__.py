from django.urls import path, include

urlpatterns = [
    path("", include("src.apps.academy.urls.webapp")),
    path("student/", include("src.apps.academy.urls.student")),
    path("invite/", include("src.apps.academy.urls.invite")),
]