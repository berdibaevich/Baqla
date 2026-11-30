from django.urls import path
from ..views import invite_renew

urlpatterns = [
    path("renew/", invite_renew, name="invite_renew"),
]