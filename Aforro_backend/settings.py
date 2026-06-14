import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()  

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.environ.get("SECRET_KEY", "django-insecure-default-key-for-dev-only")

DEBUG = True

ALLOWED_HOSTS = ['*']

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'apps.products',
    'apps.stores',
    'apps.orders',
    'apps.search',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'Aforro_backend.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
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

WSGI_APPLICATION = 'Aforro_backend.wsgi.application'

DATABASE_URL = os.environ.get("DATABASE_URL")

if DATABASE_URL:
    try:
        from urllib.parse import urlparse
        parsed = urlparse(DATABASE_URL)
        DATABASES = {
            'default': {
                'ENGINE': 'django.db.backends.postgresql',
                'NAME': parsed.path.lstrip('/'),
                'USER': parsed.username,
                'PASSWORD': parsed.password,
                'HOST': parsed.hostname,
                'PORT': parsed.port or 5432,
            }
        }
    except Exception:
        DATABASES = {
            'default': {
                'ENGINE': 'django.db.backends.sqlite3',
                'NAME': BASE_DIR / 'db.sqlite3',
            }
        }
else:
    DB_NAME = os.environ.get("POSTGRES_DB")
    DB_USER = os.environ.get("POSTGRES_USER")
    DB_PASSWORD = os.environ.get("POSTGRES_PASSWORD")
    DB_HOST = os.environ.get("POSTGRES_HOST", "db")
    DB_PORT = os.environ.get("POSTGRES_PORT", "5432")

    if DB_NAME and DB_USER and DB_PASSWORD:
        DATABASES = {
            'default': {
                'ENGINE': 'django.db.backends.postgresql',
                'NAME': DB_NAME,
                'USER': DB_USER,
                'PASSWORD': DB_PASSWORD,
                'HOST': DB_HOST,
                'PORT': DB_PORT,
            }
        }
    else:
        DATABASES = {
            'default': {
                'ENGINE': 'django.db.backends.sqlite3',
                'NAME': BASE_DIR / 'db.sqlite3',
            }
        }

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

LANGUAGE_CODE = 'en-us'

TIME_ZONE = 'UTC'

USE_I18N = True

USE_TZ = True

STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

REST_FRAMEWORK = {
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,
}

# ---------------------------------------------------------------------------
# Cache Redis — uses REDIS_URL
# ---------------------------------------------------------------------------
REDIS_URL = os.environ.get("REDIS_URL")

def check_redis_connection(url_str):
    if not url_str:
        return False
    try:
        import socket
        from urllib.parse import urlparse
        parsed = urlparse(url_str)
        host = parsed.hostname or '127.0.0.1'
        port = parsed.port or 6379
        with socket.create_connection((host, port), timeout=0.8) as s:
            return True
    except Exception:
        return False

active_redis_url = None
if check_redis_connection(REDIS_URL):
    active_redis_url = REDIS_URL
elif check_redis_connection("redis://127.0.0.1:6379"):
    active_redis_url = "redis://127.0.0.1:6379"

if active_redis_url:
    cache_location = active_redis_url
    if not (cache_location.endswith("/0") or cache_location.endswith("/1") or cache_location.endswith("/2")):
        if "?" in cache_location:
            parts = cache_location.split("?", 1)
            cache_location = f"{parts[0]}/1?{parts[1]}"
        else:
            cache_location = f"{cache_location}/1"

    if cache_location.startswith("rediss://") and "ssl_cert_reqs" not in cache_location:
        if "?" in cache_location:
            cache_location = f"{cache_location}&ssl_cert_reqs=none"
        else:
            cache_location = f"{cache_location}?ssl_cert_reqs=none"

    CACHES = {
        "default": {
            "BACKEND": "django_redis.cache.RedisCache",
            "LOCATION": cache_location,
            "OPTIONS": {
                "CLIENT_CLASS": "django_redis.client.DefaultClient",
                "IGNORE_EXCEPTIONS": True,
                "CONNECTION_POOL_KWARGS": {
                    "max_connections": 2,
                }
            }
        }
    }
else:
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
            "LOCATION": "aforro-local-cache",
        }
    }

REDIS_QUEUE_URL = os.environ.get("REDIS_QUEUE_URL")

active_queue_url = None
if check_redis_connection(REDIS_QUEUE_URL):
    active_queue_url = REDIS_QUEUE_URL
elif check_redis_connection("redis://127.0.0.1:6379"):
    active_queue_url = "redis://127.0.0.1:6379"

if active_queue_url:
    broker_location = active_queue_url
    if not (broker_location.endswith("/0") or broker_location.endswith("/1") or broker_location.endswith("/2")):
        if "?" in broker_location:
            parts = broker_location.split("?", 1)
            broker_location = f"{parts[0]}/0?{parts[1]}"
        else:
            broker_location = f"{broker_location}/0"

    if broker_location.startswith("rediss://") and "ssl_cert_reqs" not in broker_location:
        if "?" in broker_location:
            broker_location = f"{broker_location}&ssl_cert_reqs=CERT_NONE"
        else:
            broker_location = f"{broker_location}?ssl_cert_reqs=CERT_NONE"

    CELERY_BROKER_URL = broker_location
    CELERY_RESULT_BACKEND = broker_location
else:
    CELERY_BROKER_URL = "redis://127.0.0.1:6379/0"
    CELERY_RESULT_BACKEND = "redis://127.0.0.1:6379/0"

CELERY_WORKER_GOSSIP = False
CELERY_WORKER_MINGLE = False
CELERY_WORKER_ENABLE_REMOTE_CONTROL = False
CELERY_WORKER_SEND_TASK_EVENTS = False
CELERY_BROKER_POOL_LIMIT = 1
CELERY_REDIS_MAX_CONNECTIONS = 2

CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True
CELERY_BROKER_CONNECTION_MAX_RETRIES = 10

CELERY_WORKER_CANCEL_LONG_RUNNING_TASKS_ON_CONNECTION_LOSS = True

import socket as _socket
_keepalive_opts = {}
if hasattr(_socket, 'TCP_KEEPIDLE'):
    _keepalive_opts[_socket.TCP_KEEPIDLE] = 10   # first probe after 10 s idle
if hasattr(_socket, 'TCP_KEEPINTVL'):
    _keepalive_opts[_socket.TCP_KEEPINTVL] = 5   # retransmit every 5 s
if hasattr(_socket, 'TCP_KEEPCNT'):
    _keepalive_opts[_socket.TCP_KEEPCNT] = 3     # drop after 3 failed probes

CELERY_BROKER_TRANSPORT_OPTIONS = {
    'socket_keepalive': True,
    'socket_keepalive_options': _keepalive_opts,
    'socket_connect_timeout': 10,
    'socket_timeout': 30,
    'retry_on_timeout': True,
}


CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'
CELERY_TIMEZONE = 'UTC'