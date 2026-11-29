from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include

from src.apps.bot import webhook
from src.apps.accounts.views import (
    webapp_auth, 
    register_page,
    check_github,
    pending_page,
    rejected_page
)


urlpatterns = [
    path('admin/', admin.site.urls),
    path(settings.WEBHOOK_PATH, webhook.telegram, name="tg_webhook"),
    path('webapp/auth/', webapp_auth, name='webapp_auth'),
    path('webapp/register/', register_page, name='register'),
    path('webapp/pending/', pending_page, name='pending'),
    path('webapp/rejected/', rejected_page, name='rejected'),
    path('webapp/check-github/', check_github, name='check_github'),

    path("", include("src.apps.academy.urls"), name="academy"),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)