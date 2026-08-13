"""S3-compatible storage (MinIO in-cluster). URLs stay on /media/ for nginx."""


def apply_s3_storage(settings):
    endpoint = settings["env"]("S3_ENDPOINT")
    if not endpoint:
        return

    settings["STORAGES"] = {
        "default": {"BACKEND": "website.storage.MediaStorage"},
        "staticfiles": settings["STORAGES"]["staticfiles"],
    }
    settings["AWS_S3_ENDPOINT_URL"] = endpoint
    settings["AWS_ACCESS_KEY_ID"] = settings["env"]("S3_ACCESS_KEY", "")
    settings["AWS_SECRET_ACCESS_KEY"] = settings["env"]("S3_SECRET_KEY", "")
    settings["AWS_STORAGE_BUCKET_NAME"] = settings["env"]("S3_BUCKET", "bpmbi-media")
    settings["AWS_S3_REGION_NAME"] = settings["env"]("S3_REGION", "us-east-1")
    settings["AWS_S3_ADDRESSING_STYLE"] = "path"
    settings["AWS_QUERYSTRING_AUTH"] = False
    settings["AWS_DEFAULT_ACL"] = None
    settings["AWS_S3_FILE_OVERWRITE"] = False
