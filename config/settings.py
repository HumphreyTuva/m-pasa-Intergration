"""
Django settings for the M-Pesa payment module demo project.
"""
import os
from datetime import timedelta
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

# Load local environment variables from .env
load_dotenv(BASE_DIR / ".env")

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "dev-secret-key-change-me")

DEBUG = os.environ.get("DJANGO_DEBUG", "True") == "True"

# Dynamically splits the environment variable or falls back to standard defaults
ALLOWED_HOSTS = os.environ.get(
    "DJANGO_ALLOWED_HOSTS", 
    "localhost,127.0.0.1,refresh-rumble-remover.ngrok-free.dev"
).split(",")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "corsheaders",
    "payment",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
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

WSGI_APPLICATION = "config.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Africa/Nairobi"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# --- CORS / CSRF ---
CORS_ALLOWED_ORIGINS = os.environ.get(
    "CORS_ALLOWED_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
).split(",")

# Added Ngrok to CSRF trusted origins to prevent 403 errors on callbacks
CSRF_TRUSTED_ORIGINS = os.environ.get(
    "CSRF_TRUSTED_ORIGINS", 
    "http://localhost:5173,http://127.0.0.1:5173,https://refresh-rumble-remover.ngrok-free.dev,https://*.ngrok-free.app"
).split(",")

CORS_ALLOW_CREDENTIALS = True

# --- DRF ---
REST_FRAMEWORK = {
    "DEFAULT_THROTTLE_RATES": {
        "payment_confirm": "10/min",
    },
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
}

# ==============================================================================
# M-PESA DARAJA API CONFIGURATION
# ==============================================================================

# Evaluates MPESA_ENVIRONMENT or MPESA_ENV from .env (defaults to production)
MPESA_ENV = os.environ.get("MPESA_ENVIRONMENT", os.environ.get("MPESA_ENV", "production"))

# Dynamic Base URL resolution
MPESA_BASE_URL = (
    "https://api.safaricom.co.ke" 
    if MPESA_ENV.lower() == "production" 
    else "https://sandbox.safaricom.co.ke"
)

# Unique credentials loaded securely via the environment (.env)
MPESA_CONSUMER_KEY = os.environ.get("MPESA_CONSUMER_KEY")
MPESA_CONSUMER_SECRET = os.environ.get("MPESA_CONSUMER_SECRET")

# Live Tuva Labs credentials
MPESA_SHORTCODE = os.environ.get("MPESA_SHORTCODE", "4501989")
MPESA_TILL_NUMBER = os.environ.get("MPESA_TILL_NUMBER", "1545717")
MPESA_PASSKEY = os.environ.get(
    "MPESA_PASSKEY", 
    "b565c1aa38a5f710003d7f2d9705770d716a9fe75dbd9ae4f472c4eda2c87645"
)

# Active tunnel domain where Safaricom sends webhook payloads
MPESA_CALLBACK_URL = os.environ.get(
    "MPESA_CALLBACK_URL", 
    "https://refresh-rumble-remover.ngrok-free.dev/api/payments/callback/"
)

# ------------------------------------------------------------------------------
# DYNAMIC ALLOWED HOSTS FOR TESTING TUNNELS (e.g., Ngrok)
# ------------------------------------------------------------------------------
# Automatically white-lists ephemeral ngrok subdomains to keep debug environments pain-free
if DEBUG:
    ALLOWED_HOSTS.extend([".ngrok-free.app", ".ngrok.io", "localhost", "127.0.0.1"])