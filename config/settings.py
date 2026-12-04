from pathlib import Path
from urllib.parse import urlsplit

from django.utils.translation import gettext_lazy as _
from django_jinja.builtins import DEFAULT_EXTENSIONS
from environs import Env
from jinja2 import select_autoescape


BASE_DIR = Path(__file__).resolve().parent.parent
env = Env()
env.read_env(BASE_DIR / '.env', recurse=False)
BUILD = env.bool('BUILD_MODE', default=False)


SITE_FULL_URL = (env.str('SITE_FULL_URL', default='http://localhost') if BUILD
                 else env.str('SITE_FULL_URL')).rstrip('/')
_DOMAIN = urlsplit(SITE_FULL_URL).hostname

SECRET_KEY = env.str('SECRET_KEY', default='build-only') if BUILD else env.str('SECRET_KEY')
DEBUG = env.bool('DEBUG', default=False)
ALLOWED_HOSTS = env.list('ALLOWED_HOSTS', default=[_DOMAIN])

SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
CSRF_TRUSTED_ORIGINS = [SITE_FULL_URL]
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG

SITE_ID = 1
SITE_NAME = env.str('SITE_NAME', default='TLOQ')
SITE_LONG_NAME = env.str('SITE_LONG_NAME', default='TLOQ: Thang Long Da Lat Online Quiz')
SITE_ADMIN_EMAIL = env.str('SITE_ADMIN_EMAIL', default='support@tloi.vn')

INSTALLED_APPS = (
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.sites',
    'django_jinja',
    'django_cleanup.apps.CleanupConfig',
    'tloq.core',
    'tloq.accounts',
    'tloq.organizations',
    'tloq.authoring',
    'tloq.delivery',
    'tloq.results',
    'tloq.notifications',
    'tloq.audit',
)

MIDDLEWARE = (
    'tloq.core.middleware.CloudflareRealIPMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.locale.LocaleMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
)

ROOT_URLCONF = 'config.urls'
WSGI_APPLICATION = 'config.wsgi.application'
LOGIN_REDIRECT_URL = '/'
LOGOUT_REDIRECT_URL = '/'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

TEMPLATES = [
    {
        'BACKEND': 'django_jinja.backend.Jinja2',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'match_extension': ('.html', '.txt'),
            'match_regex': '^(?!admin/|registration/)',
            'context_processors': [
                'django.template.context_processors.media',
                'django.template.context_processors.tz',
                'django.template.context_processors.i18n',
                'django.template.context_processors.request',
                'django.contrib.messages.context_processors.messages',
                'tloq.core.context_processors.site',
            ],
            'autoescape': select_autoescape(['html', 'xml']),
            'trim_blocks': True,
            'lstrip_blocks': True,
            'extensions': DEFAULT_EXTENSIONS,
            'bytecode_cache': {
                'enabled': True,
            },
        },
    },
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.contrib.auth.context_processors.auth',
                'django.template.context_processors.media',
                'django.template.context_processors.tz',
                'django.template.context_processors.i18n',
                'django.template.context_processors.request',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': env.str('DATABASE_NAME', default='online_quiz'),
        'USER': env.str('DATABASE_USER', default='online_quiz'),
        'PASSWORD': env.str('DATABASE_PASSWORD', default=''),
        'HOST': env.str('DATABASE_HOST', default='postgres-primary.database.svc.cluster.local'),
        'PORT': env.int('DATABASE_PORT', default=5432),
        'CONN_MAX_AGE': env.int('DATABASE_CONN_MAX_AGE', default=60),
        'CONN_HEALTH_CHECKS': True,
    },
}


class _NoMigrations(dict):
    def __contains__(self, item):
        return True

    def __getitem__(self, item):
        return None


MIGRATION_MODULES = _NoMigrations()

_redis_password = env.str('REDIS_PASSWORD', default='')
_redis_base = 'redis://%s%s:%s' % (':%s@' % _redis_password if _redis_password else '',
                                   env.str('REDIS_HOST', default='redis'), env.int('REDIS_PORT', default=6379))

CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': '%s/%s' % (_redis_base, env.int('REDIS_CACHE_DB', default=1)),
        'OPTIONS': {'CLIENT_CLASS': 'django_redis.client.DefaultClient'},
    },
}

SESSION_ENGINE = 'django.contrib.sessions.backends.cached_db'

LANGUAGE_CODE = 'vi'
LANGUAGES = [
    ('en', _('English')),
    ('vi', _('Vietnamese')),
]
LOCALE_PATHS = [BASE_DIR / 'locale']
TIME_ZONE = 'Asia/Ho_Chi_Minh'
DEFAULT_USER_TIME_ZONE = 'Asia/Ho_Chi_Minh'
USE_I18N = True
USE_TZ = True

STATICFILES_FINDERS = (
    'django.contrib.staticfiles.finders.FileSystemFinder',
    'django.contrib.staticfiles.finders.AppDirectoriesFinder',
)
STATICFILES_DIRS = [BASE_DIR / 'resources']
STATIC_ROOT = env.str('STATIC_ROOT', default=str(BASE_DIR / 'static'))
STATIC_URL = '/static/'
STORAGES = {
    'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.ManifestStaticFilesStorage'},
}
WHITENOISE_ROOT = BASE_DIR / 'rootfiles'

MEDIA_ROOT = env.str('MEDIA_ROOT', default='/media')
MEDIA_URL = env.str('MEDIA_URL', default='/media/')

EMAIL_BACKEND = env.str('EMAIL_BACKEND', default='django.core.mail.backends.smtp.EmailBackend')
EMAIL_HOST = env.str('EMAIL_HOST', default='localhost')
EMAIL_PORT = env.int('EMAIL_PORT', default=25)
EMAIL_USE_TLS = env.bool('EMAIL_USE_TLS', default=False)
EMAIL_HOST_USER = env.str('EMAIL_HOST_USER', default='')
EMAIL_HOST_PASSWORD = env.str('EMAIL_HOST_PASSWORD', default='')
EMAIL_TIMEOUT = env.int('EMAIL_TIMEOUT', default=10)
DEFAULT_FROM_EMAIL = env.str('DEFAULT_FROM_EMAIL', default='TLOI Support <support@tloi.vn>')
SERVER_EMAIL = env.str('SERVER_EMAIL', default='support@tloi.vn')
ADMINS = tuple(tuple(pair.split(':', 1)) for pair in env.list('ADMINS', default=[]) if ':' in pair)

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'file': {'format': '%(levelname)s %(asctime)s %(module)s %(message)s'},
    },
    'handlers': {
        'console': {'level': 'DEBUG', 'class': 'logging.StreamHandler', 'formatter': 'file'},
        'mail_admins': {'level': 'ERROR', 'class': 'django.utils.log.AdminEmailHandler'},
    },
    'loggers': {
        'django.request': {'handlers': ['mail_admins', 'console'], 'level': 'ERROR', 'propagate': False},
        '': {'handlers': ['console'], 'level': env.str('LOG_LEVEL', default='INFO')},
    },
}
