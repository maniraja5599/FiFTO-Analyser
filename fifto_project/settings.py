from pathlib import Path
import os
import secrets

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    # python-dotenv not installed, skip loading .env file
    pass

BASE_DIR = Path(__file__).resolve().parent.parent

# Security Configuration
SECRET_KEY = os.environ.get('SECRET_KEY', secrets.token_urlsafe(50))
DEBUG = os.environ.get('DEBUG', 'False').lower() == 'true'
ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS', '127.0.0.1,localhost').split(',')

# Security Headers
SECURE_HSTS_SECONDS = 31536000 if not DEBUG else 0
SECURE_HSTS_INCLUDE_SUBDOMAINS = not DEBUG
SECURE_HSTS_PRELOAD = not DEBUG
SECURE_SSL_REDIRECT = not DEBUG
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = 'DENY'

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'analyzer',
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "fifto_project.urls"

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [os.path.join(BASE_DIR, 'templates')],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = "fifto_project.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

AUTH_PASSWORD_VALIDATORS = [{"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",}, {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",}, {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",}, {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",},]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Kolkata"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [
    os.path.join(BASE_DIR, 'static'),
]
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')

# Media files configuration
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# =============================================================================
# DhanHQ API Configuration (DATA ONLY - NOT FOR TRADING)
# =============================================================================
# 
# IMPORTANT DISCLAIMER:
# This application uses DhanHQ API ONLY for accessing market data including:
# - Real-time quotes for NIFTY, BANKNIFTY, SENSEX
# - Historical price data for technical analysis
# - Option chain data for zones calculation
# - Market status and timing information
#
# NO TRADING OPERATIONS are performed through this API
# NO BUY/SELL orders are placed
# NO FUNDS are accessed or transferred
# This is purely for DATA RETRIEVAL and ANALYSIS purposes only
#
# DhanHQ API Access Token and Client ID are required for data access
# =============================================================================

# Your DhanHQ API Credentials (Data API Access Only) - Use Environment Variables
DHAN_CLIENT_ID = os.environ.get('DHAN_CLIENT_ID', '1000491652')
DHAN_ACCESS_TOKEN = os.environ.get('DHAN_ACCESS_TOKEN', '')

# Telegram Configuration - Use Environment Variables
TELEGRAM_BOT_TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN', '')
TELEGRAM_CHAT_ID = os.environ.get('TELEGRAM_CHAT_ID', '')

# Market Data Source Configuration
USE_DHAN_API = False  # Disabled to run without DhanHQ
FALLBACK_TO_NSE = True  # Fallback to static data if DhanHQ fails

# API Usage Limits and Best Practices
DHAN_API_RATE_LIMIT = 1  # Max 1 request per second as per DhanHQ guidelines
DHAN_API_TIMEOUT = 10  # 10 seconds timeout for API requests
DHAN_MAX_RETRIES = 3  # Maximum retry attempts for failed requests

# Dashboard Refresh Settings (Conservative to avoid API limits)
DEFAULT_REFRESH_INTERVAL = 300000  # 5 minutes (300000ms) - Conservative default
MIN_REFRESH_INTERVAL = 120000  # 2 minutes minimum (120000ms) - Prevent too frequent calls
MARKET_HOURS_REFRESH = 180000  # 3 minutes during market hours (180000ms)
MARKET_CLOSED_REFRESH = 600000  # 10 minutes when market closed (600000ms)

# Smart Auto-Update Behavior
SKIP_API_CALLS_WHEN_MARKET_CLOSED = True  # Skip DhanHQ API calls during auto-updates when market is closed
ALLOW_MANUAL_REFRESH_WHEN_CLOSED = True   # Allow manual refresh even when market is closed

# =============================================================================
# END DhanHQ Configuration
# =============================================================================

# Celery Configuration
CELERY_BROKER_URL = 'redis://localhost:6379/0'
CELERY_RESULT_BACKEND = 'redis://localhost:6379/0'
CELERY_ACCEPT_CONTENT = ['application/json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'
CELERY_TIMEZONE = 'Asia/Kolkata'

# Logging Configuration
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '[{levelname}] {asctime} {name} {process:d} {thread:d} {message}',
            'style': '{',
        },
        'simple': {
            'format': '[{levelname}] {asctime} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': os.path.join(BASE_DIR, 'logs', 'django.log'),
            'formatter': 'verbose',
        },
        'console': {
            'level': 'INFO',
            'class': 'logging.StreamHandler',
            'formatter': 'simple',
        },
    },
    'root': {
        'handlers': ['console', 'file'],
        'level': 'INFO',
    },
    'loggers': {
        'django': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
            'propagate': False,
        },
        'analyzer': {
            'handlers': ['console', 'file'],
            'level': 'DEBUG',
            'propagate': False,
        },
    },
}