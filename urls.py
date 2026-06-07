from django.contrib import admin
from django.urls import path, include

from django.conf import settings
from django.conf.urls.static import static

# =========================================================
# URLS PRINCIPALES DEL PROYECTO
# =========================================================

urlpatterns = [
    # =====================================================
    # PANEL ADMIN DJANGO
    # =====================================================
    path(
        "admin/",
        admin.site.urls,
    ),
    # =====================================================
    # CAPTCHA
    # =====================================================
    path(
        "captcha/",
        include("captcha.urls"),
    ),
    # =====================================================
    # APP PRINCIPAL
    # =====================================================
    path(
        "",
        include("documentos.urls"),
    ),
]

# =========================================================
# MEDIA Y STATIC EN DESARROLLO
# =========================================================

if settings.DEBUG:

    # MEDIA FILES
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT,
    )

    # STATIC FILES
    urlpatterns += static(
        settings.STATIC_URL,
        document_root=settings.STATIC_ROOT,
    )
