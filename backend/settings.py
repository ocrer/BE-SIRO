"""
Django settings for backend project.
"""

from datetime import timedelta
import os
from pathlib import Path

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = 'django-insecure-*46r29wa(e$s1jyabzu+amt7-hgpgd*yat*0$oeg(uf*x(m4^d'

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

# ✅ CORREGIDO: ALLOWED_HOSTS único y completo
ALLOWED_HOSTS = [
    '38.246.76.83',
    '192.168.89.8',     
    '192.168.192.70', 
    '192.168.89.9',
    'siro.ocret.gob.gt',
    'localhost',
    '127.0.0.1',
    '0.0.0.0'
]

# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'corsheaders',
    'users',
    'sit',
    'ocret',
    'rest_framework',
    'rest_framework_simplejwt',
    'drf_yasg',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'corsheaders.middleware.CorsMiddleware',  # ✅ IMPORTANTE: Debe estar antes de CommonMiddleware
    'django.middleware.common.CommonMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'backend.urls'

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

WSGI_APPLICATION = 'backend.wsgi.application'

# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'siro',
        'USER': 'siro',
        'PASSWORD': 'Ocr3t2025#$',
        'HOST': '192.168.89.9',
        'PORT': '5432',
        'OPTIONS': {
            'options': '-c search_path=novo'
        },
    }
}

# ✅ CORREGIDO: Configuración de URLs base
BASE_URL = 'http://38.246.76.83'
USE_X_FORWARDED_HOST = True
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

# Password validation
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

# Internationalization
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# Static files
STATIC_URL = '/static/'
STATICFILES_DIRS = [
    os.path.join(BASE_DIR, 'static'),
]
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')

# Media files
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Authentication
AUTHENTICATION_BACKENDS = [
    'django.contrib.auth.backends.ModelBackend',
]

AUTH_USER_MODEL = "users.CustomUser"

LOGIN_URL = 'login'
LOGIN_REDIRECT_URL = '/'
LOGOUT_REDIRECT_URL = 'login'
FRONTEND_URL = 'https://sigo.ocret.inap.gob.gt'

# Si usas django-cors-headers
CORS_ALLOWED_ORIGINS = [
    'http://38.246.76.83:7165',
    'http://192.168.89.8',
    'http://192.168.192.70',
    'https://siro.ocret.gob.gt',
    'http://siro.ocret.gob.gt'
]

# ✅ CORREGIDO: Configuración CORS simplificada y correcta
CORS_ALLOW_ALL_ORIGINS = True  # ✅ Solo esto es necesario para desarrollo
CORS_ALLOW_CREDENTIALS = True

# ✅ CORREGIDO: CSRF configurado correctamente
CSRF_TRUSTED_ORIGINS = [
    'http://38.246.76.83:7165',
    'http://192.168.89.9',
    'http://192.168.89.9:7165',
    'https://siro.ocret.gob.gt',
    'http://siro.ocret.gob.gt'
]

CSRF_COOKIE_NAME = "csrftoken"
CSRF_HEADER_NAME = "X-CSRFToken"
CSRF_COOKIE_HTTPONLY = False
CSRF_USE_SESSIONS = False
CSRF_COOKIE_SECURE = False
CSRF_COOKIE_SAMESITE = 'Lax'

# ✅ JWT Configuration
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=600),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=1),
    'ROTATE_REFRESH_TOKENS': False,
    'BLACKLIST_AFTER_ROTATION': True,
    'ALGORITHM': 'HS256',
    'SIGNING_KEY': SECRET_KEY,
    'VERIFYING_KEY': None,
    'AUTH_HEADER_TYPES': ('Bearer',),
    'AUTH_HEADER_NAME': 'HTTP_AUTHORIZATION',
    'USER_ID_FIELD': 'id',
    'USER_ID_CLAIM': 'user_id',
    'AUTH_TOKEN_CLASSES': ('rest_framework_simplejwt.tokens.AccessToken',),
    'TOKEN_TYPE_CLAIM': 'token_type',
    'JTI_CLAIM': 'jti',
}

DATA_UPLOAD_MAX_MEMORY_SIZE = 104857600  # 100MB
FILE_UPLOAD_MAX_MEMORY_SIZE = 104857600
MAX_UPLOAD_SIZE = 104857600

# ✅ REST Framework Configuration
REST_FRAMEWORK = {
    'DEFAULT_RENDERER_CLASSES': [
        'rest_framework.renderers.JSONRenderer',
        'rest_framework.renderers.BrowsableAPIRenderer',
    ],
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.AllowAny',
    ]
}

ALLOWED_TOKEN_HEADERS = ['X-Auth-Token']

# Email Configuration
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'mail.ocret.gob.gt'
EMAIL_PORT = '465'
EMAIL_HOST_USER = 'noresponder@ocret.gob.gt'
EMAIL_HOST_PASSWORD = '0cr3t-adminSir0'
EMAIL_USE_TLS = False
EMAIL_USE_SSL = True

# ✅ REMOVIDO: Líneas conflictivas
# ABSOLUTE_URL_OVERRIDES = {}  # Esto causa problemas
# CORS_ORIGIN_WHITELIST = []   # Redundante con CORS_ALLOW_ALL_ORIGINS
# CORS_ALLOWED_ORIGINS = []    # Redundante con CORS_ALLOW_ALL_ORIGINS
# CORS_ALLOWED_ORIGIN_REGEXES = []  # Redundante
# CORS_ORIGIN_ALLOW_ALL = True  # Obsoleto, usar CORS_ALLOW_ALL_ORIGINS
# CORS_ENABLED = True  # No es necesario con django-cors-headers
