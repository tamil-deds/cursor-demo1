from .base import *  # noqa: F403

DEBUG = False
ALLOWED_HOSTS = env_list("ALLOWED_HOSTS", "testserver,localhost")  # noqa: F405
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
DATABASES["default"] = dj_database_url.config(  # noqa: F405
    env="DATABASE_URL",
    default="postgres://bpmbi:bpmbi@127.0.0.1:5432/bpmbi_test",
    conn_max_age=0,
)
WAGTAILADMIN_BASE_URL = "http://testserver"
