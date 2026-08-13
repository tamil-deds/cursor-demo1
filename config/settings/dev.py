from .base import *  # noqa: F403

DEBUG = True
ALLOWED_HOSTS = env_list("ALLOWED_HOSTS", "localhost,127.0.0.1")  # noqa: F405
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

if env("S3_ENDPOINT"):  # noqa: F405
    from .s3 import apply_s3_storage

    apply_s3_storage(globals())
