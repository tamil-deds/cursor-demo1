from django.conf import settings
from storages.backends.s3 import S3Storage


class MediaStorage(S3Storage):
    """Store files on MinIO/S3 but expose public URLs under /media/."""

    default_acl = None
    querystring_auth = False
    file_overwrite = False

    def url(self, name, parameters=None, expire=None, http_method=None):
        return f"{settings.MEDIA_URL.rstrip('/')}/{name.lstrip('/')}"
