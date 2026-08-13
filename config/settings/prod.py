from .base import *  # noqa: F403
from .s3 import apply_s3_storage

DEBUG = False
ALLOWED_HOSTS = env_list("ALLOWED_HOSTS", "www.bpmbi.com,bpmbi.com")  # noqa: F405
CSRF_TRUSTED_ORIGINS = env_list(  # noqa: F405
    "CSRF_TRUSTED_ORIGINS",
    "https://www.bpmbi.com,https://bpmbi.com",
)
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
USE_X_FORWARDED_HOST = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "same-origin"
CANONICAL_HOST = env("CANONICAL_HOST", "www.bpmbi.com")  # noqa: F405

EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = env("EMAIL_HOST", "")  # noqa: F405
EMAIL_PORT = int(env("EMAIL_PORT", "587"))  # noqa: F405
EMAIL_HOST_USER = env("EMAIL_HOST_USER", "")  # noqa: F405
EMAIL_HOST_PASSWORD = env("EMAIL_HOST_PASSWORD", "")  # noqa: F405
EMAIL_USE_TLS = env_bool("EMAIL_USE_TLS", True)  # noqa: F405

apply_s3_storage(globals())
