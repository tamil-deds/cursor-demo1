from django.conf import settings
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Create the S3-compatible media bucket when S3_ENDPOINT is set."

    def handle(self, *args, **options):
        endpoint = getattr(settings, "AWS_S3_ENDPOINT_URL", None)
        bucket = getattr(settings, "AWS_STORAGE_BUCKET_NAME", None)
        if not endpoint or not bucket:
            self.stdout.write("S3 is not configured; skipping bucket create.")
            return

        import boto3
        from botocore.client import Config

        client = boto3.client(
            "s3",
            endpoint_url=endpoint,
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=getattr(settings, "AWS_S3_REGION_NAME", "us-east-1"),
            config=Config(signature_version="s3v4"),
        )
        existing = [item["Name"] for item in client.list_buckets().get("Buckets", [])]
        if bucket not in existing:
            client.create_bucket(Bucket=bucket)
            self.stdout.write(self.style.SUCCESS(f"Created bucket {bucket}"))
        else:
            self.stdout.write(f"Bucket {bucket} already exists.")
        policy = (
            '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":'
            '{"AWS":["*"]},"Action":["s3:GetObject"],"Resource":["arn:aws:s3:::'
            + bucket
            + '/*"]}]}'
        )
        client.put_bucket_policy(Bucket=bucket, Policy=policy)
