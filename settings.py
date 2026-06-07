from pathlib import Path
import os

# =========================================================
# BASE DEL PROYECTO
# =========================================================

BASE_DIR = Path(__file__).resolve().parent.parent

# =========================================================
# SEGURIDAD
# =========================================================

SECRET_KEY = os.environ.get(
    "DJANGO_SECRET_KEY",
    "CAMBIA-ESTA-KEY-POR-UNA-MUY-LARGA-Y-SECRETA",
)

DEBUG = os.environ.get("DEBUG", "True") == "True"

ALLOWED_HOSTS = ["*"]

CSRF_TRUSTED_ORIGINS = [
    "http://127.0.0.1:8000",
    "http://localhost:8000",
    "https://retrace-upwind-senator.ngrok-free.dev",
]

# =========================================================
# SEGURIDAD EXTRA
# =========================================================

SECURE_BROWSER_XSS_FILTER = True

SECURE_CONTENT_TYPE_NOSNIFF = True

X_FRAME_OPTIONS = "DENY"

CSRF_COOKIE_HTTPONLY = True

SESSION_COOKIE_HTTPONLY = True

SESSION_EXPIRE_AT_BROWSER_CLOSE = True

SECURE_REFERRER_POLICY = "same-origin"

SECURE_PROXY_SSL_HEADER = (
    "HTTP_X_FORWARDED_PROTO",
    "https",
)

# =========================================================
# HTTPS PRODUCCION
# =========================================================

SECURE_SSL_REDIRECT = False

SESSION_COOKIE_SECURE = False

CSRF_COOKIE_SECURE = False

# =========================================================
# APLICACIONES
# =========================================================

INSTALLED_APPS = [
    # DJANGO
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # TERCEROS
    "captcha",
    "django_ratelimit",
    # APPS
    "documentos",
]

# =========================================================
# MIDDLEWARE
# =========================================================

MIDDLEWARE = [
    # SEGURIDAD
    "django.middleware.security.SecurityMiddleware",
    # STATIC FILES
    "whitenoise.middleware.WhiteNoiseMiddleware",
    # COMPRESION
    "django.middleware.gzip.GZipMiddleware",
    # SESIONES
    "django.contrib.sessions.middleware.SessionMiddleware",
    # COMUN
    "django.middleware.common.CommonMiddleware",
    # CSRF
    "django.middleware.csrf.CsrfViewMiddleware",
    # AUTH
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    # MENSAJES
    "django.contrib.messages.middleware.MessageMiddleware",
    # CLICKJACKING
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

# =========================================================
# URLS
# =========================================================

ROOT_URLCONF = "proyecto_empresarial_sas.urls"

# =========================================================
# TEMPLATES
# =========================================================

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [
            BASE_DIR / "templates",
        ],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

# =========================================================
# WSGI
# =========================================================

WSGI_APPLICATION = "proyecto_empresarial_sas.wsgi.application"

# =========================================================
# BASE DE DATOS
# =========================================================

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": "drivepro_db",
        "USER": "postgres",
        "PASSWORD": "C0wb0y.2311*",
        "HOST": "db",
        "PORT": "5432",
    }
}
# =========================================================
# VALIDADORES PASSWORD
# =========================================================

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "UserAttributeSimilarityValidator"
        )
    },
    {
        "NAME": ("django.contrib.auth.password_validation." "MinimumLengthValidator"),
        "OPTIONS": {
            "min_length": 6,
        },
    },
    {"NAME": ("django.contrib.auth.password_validation." "CommonPasswordValidator")},
    {"NAME": ("django.contrib.auth.password_validation." "NumericPasswordValidator")},
]

# =========================================================
# INTERNACIONALIZACION
# =========================================================

LANGUAGE_CODE = "es-co"

TIME_ZONE = "America/Bogota"

USE_I18N = True

USE_TZ = True

# =========================================================
# ARCHIVOS ESTATICOS
# =========================================================

STATIC_URL = "/static/"

STATICFILES_DIRS = [
    BASE_DIR / "static",
]

STATIC_ROOT = BASE_DIR / "staticfiles"

STATICFILES_STORAGE = "whitenoise.storage.CompressedManifestStaticFilesStorage"

# =========================================================
# MEDIA
# =========================================================

MEDIA_URL = "/media/"

MEDIA_ROOT = BASE_DIR / "media"

# =========================================================
# LOGIN
# =========================================================

LOGIN_URL = "documentos:login"

LOGIN_REDIRECT_URL = "documentos:dashboard"

LOGOUT_REDIRECT_URL = "documentos:login"

# =========================================================
# DEFAULT PK
# =========================================================

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# =========================================================
# DJANGO RATELIMIT
# =========================================================

RATELIMIT_ENABLE = True

RATELIMIT_USE_CACHE = "default"

# =========================================================
# CAPTCHA
# =========================================================

CAPTCHA_FONT_SIZE = 40

CAPTCHA_LENGTH = 5

CAPTCHA_TIMEOUT = 300

CAPTCHA_IMAGE_SIZE = (150, 50)

CAPTCHA_NOISE_FUNCTIONS = ("captcha.helpers.noise_dots",)

CAPTCHA_CHALLENGE_FUNCT = "captcha.helpers.random_char_challenge"

# =========================================================
# CACHE
# =========================================================

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.db.DatabaseCache",
        "LOCATION": "django_cache_table",
        "TIMEOUT": 300,
    }
}
# =========================================================
# RATELIMIT
# =========================================================

RATELIMIT_ENABLE = True

RATELIMIT_USE_CACHE = "default"

SILENCED_SYSTEM_CHECKS = [
    "django_ratelimit.E003",
    "django_ratelimit.W001",
]

# =========================================================
# SESIONES
# =========================================================

SESSION_ENGINE = "django.contrib.sessions.backends.cached_db"

SESSION_CACHE_ALIAS = "default"

# =========================================================
# EMAIL
# =========================================================

EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# =========================================================
# LOGGING
# =========================================================

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
}

# =========================================================
# DEBUG / PRODUCCION
# =========================================================

if DEBUG:

    SECURE_SSL_REDIRECT = False

    SESSION_COOKIE_SECURE = False

    CSRF_COOKIE_SECURE = False

else:

    SECURE_SSL_REDIRECT = True

    SESSION_COOKIE_SECURE = True

    CSRF_COOKIE_SECURE = True
