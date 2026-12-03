"""AWS S3 service for document storage.

Phase 9B: Real AWS S3 integration for document upload, download, and management.
Supports presigned URLs for secure client-side uploads.
"""

import os
import logging
from typing import Optional, Tuple
from datetime import datetime

try:
    import boto3
    from botocore.exceptions import ClientError, NoCredentialsError
    AWS_AVAILABLE = True
except ImportError:
    AWS_AVAILABLE = False

logger = logging.getLogger(__name__)


class S3Service:
    """AWS S3 service for document storage."""

    def __init__(
        self,
        bucket_name: Optional[str] = None,
        region: Optional[str] = None,
        use_localstack: bool = False,
    ):
        """Initialize S3 service.

        Args:
            bucket_name: S3 bucket name (defaults to env var AWS_S3_BUCKET)
            region: AWS region (defaults to env var AWS_REGION)
            use_localstack: Use LocalStack for local development
        """
        self.bucket_name = bucket_name or os.getenv("AWS_S3_BUCKET", "ai-workforce-academy-docs")
        self.region = region or os.getenv("AWS_REGION", "us-east-1")
        self.use_localstack = use_localstack or os.getenv("USE_LOCALSTACK", "false").lower() == "true"

        self._client = None
        self._initialized = False

    @property
    def client(self):
        """Lazy initialization of S3 client."""
        if self._client is None:
            self._client = self._create_client()
        return self._client

    def _create_client(self):
        """Create S3 client with appropriate configuration."""
        if not AWS_AVAILABLE:
            logger.warning("boto3 not installed - S3 operations will use mock mode")
            return None

        try:
            if self.use_localstack:
                endpoint_url = os.getenv("LOCALSTACK_ENDPOINT", "http://localhost:4566")
                return boto3.client(
                    "s3",
                    endpoint_url=endpoint_url,
                    region_name=self.region,
                    aws_access_key_id="test",
                    aws_secret_access_key="test",
                )
            else:
                return boto3.client("s3", region_name=self.region)
        except NoCredentialsError:
            logger.warning("AWS credentials not configured - S3 operations will use mock mode")
            return None
        except Exception as e:
            logger.error(f"Failed to create S3 client: {e}")
            return None

    def _ensure_bucket_exists(self) -> bool:
        """Ensure the S3 bucket exists, create if necessary."""
        if self.client is None:
            return False

        try:
            self.client.head_bucket(Bucket=self.bucket_name)
            return True
        except ClientError as e:
            error_code = e.response.get("Error", {}).get("Code", "")
            if error_code == "404":
                try:
                    if self.region == "us-east-1":
                        self.client.create_bucket(Bucket=self.bucket_name)
                    else:
                        self.client.create_bucket(
                            Bucket=self.bucket_name,
                            CreateBucketConfiguration={"LocationConstraint": self.region},
                        )
                    logger.info(f"Created S3 bucket: {self.bucket_name}")
                    return True
                except ClientError as create_error:
                    logger.error(f"Failed to create bucket: {create_error}")
                    return False
            else:
                logger.error(f"Error checking bucket: {e}")
                return False

    def upload_file(
        self,
        file_content: bytes,
        s3_key: str,
        content_type: str = "application/octet-stream",
        metadata: Optional[dict] = None,
    ) -> Tuple[bool, str]:
        """Upload file to S3.

        Args:
            file_content: File content as bytes
            s3_key: S3 object key (path in bucket)
            content_type: MIME type of the file
            metadata: Optional metadata dict

        Returns:
            Tuple of (success: bool, url_or_error: str)
        """
        if self.client is None:
            mock_url = f"https://{self.bucket_name}.s3.{self.region}.amazonaws.com/{s3_key}"
            logger.info(f"Mock S3 upload: {s3_key} -> {mock_url}")
            return True, mock_url

        try:
            self._ensure_bucket_exists()

            extra_args = {"ContentType": content_type}
            if metadata:
                extra_args["Metadata"] = {k: str(v) for k, v in metadata.items()}

            self.client.put_object(
                Bucket=self.bucket_name,
                Key=s3_key,
                Body=file_content,
                **extra_args,
            )

            url = f"https://{self.bucket_name}.s3.{self.region}.amazonaws.com/{s3_key}"
            logger.info(f"Uploaded to S3: {s3_key}")
            return True, url

        except ClientError as e:
            error_msg = str(e)
            logger.error(f"S3 upload failed: {error_msg}")
            return False, error_msg

    def download_file(self, s3_key: str) -> Tuple[bool, bytes]:
        """Download file from S3.

        Args:
            s3_key: S3 object key

        Returns:
            Tuple of (success: bool, content_or_empty: bytes)
        """
        if self.client is None:
            logger.info(f"Mock S3 download: {s3_key}")
            return True, b"Mock file content"

        try:
            response = self.client.get_object(Bucket=self.bucket_name, Key=s3_key)
            content = response["Body"].read()
            logger.info(f"Downloaded from S3: {s3_key}")
            return True, content

        except ClientError as e:
            logger.error(f"S3 download failed: {e}")
            return False, b""

    def delete_file(self, s3_key: str) -> bool:
        """Delete file from S3.

        Args:
            s3_key: S3 object key

        Returns:
            True if deleted successfully
        """
        if self.client is None:
            logger.info(f"Mock S3 delete: {s3_key}")
            return True

        try:
            self.client.delete_object(Bucket=self.bucket_name, Key=s3_key)
            logger.info(f"Deleted from S3: {s3_key}")
            return True

        except ClientError as e:
            logger.error(f"S3 delete failed: {e}")
            return False

    def generate_presigned_upload_url(
        self,
        s3_key: str,
        content_type: str = "application/octet-stream",
        expires_in: int = 3600,
    ) -> Tuple[bool, str]:
        """Generate presigned URL for client-side upload.

        Args:
            s3_key: S3 object key
            content_type: Expected content type
            expires_in: URL expiration in seconds

        Returns:
            Tuple of (success: bool, url_or_error: str)
        """
        if self.client is None:
            mock_url = f"https://{self.bucket_name}.s3.{self.region}.amazonaws.com/{s3_key}?presigned=mock"
            return True, mock_url

        try:
            self._ensure_bucket_exists()

            url = self.client.generate_presigned_url(
                "put_object",
                Params={
                    "Bucket": self.bucket_name,
                    "Key": s3_key,
                    "ContentType": content_type,
                },
                ExpiresIn=expires_in,
            )
            return True, url

        except ClientError as e:
            logger.error(f"Failed to generate presigned upload URL: {e}")
            return False, str(e)

    def generate_presigned_download_url(
        self,
        s3_key: str,
        expires_in: int = 3600,
    ) -> Tuple[bool, str]:
        """Generate presigned URL for download.

        Args:
            s3_key: S3 object key
            expires_in: URL expiration in seconds

        Returns:
            Tuple of (success: bool, url_or_error: str)
        """
        if self.client is None:
            mock_url = f"https://{self.bucket_name}.s3.{self.region}.amazonaws.com/{s3_key}?presigned=mock"
            return True, mock_url

        try:
            url = self.client.generate_presigned_url(
                "get_object",
                Params={"Bucket": self.bucket_name, "Key": s3_key},
                ExpiresIn=expires_in,
            )
            return True, url

        except ClientError as e:
            logger.error(f"Failed to generate presigned download URL: {e}")
            return False, str(e)

    def list_files(self, prefix: str = "", max_keys: int = 1000) -> list:
        """List files in bucket with optional prefix.

        Args:
            prefix: S3 key prefix filter
            max_keys: Maximum number of keys to return

        Returns:
            List of file info dicts
        """
        if self.client is None:
            return [
                {"key": f"{prefix}mock_file.pdf", "size": 1024, "last_modified": datetime.utcnow()}
            ]

        try:
            response = self.client.list_objects_v2(
                Bucket=self.bucket_name,
                Prefix=prefix,
                MaxKeys=max_keys,
            )

            files = []
            for obj in response.get("Contents", []):
                files.append({
                    "key": obj["Key"],
                    "size": obj["Size"],
                    "last_modified": obj["LastModified"],
                })
            return files

        except ClientError as e:
            logger.error(f"Failed to list files: {e}")
            return []

    def get_file_metadata(self, s3_key: str) -> Optional[dict]:
        """Get file metadata from S3.

        Args:
            s3_key: S3 object key

        Returns:
            Metadata dict or None
        """
        if self.client is None:
            return {
                "content_type": "application/pdf",
                "content_length": 1024,
                "last_modified": datetime.utcnow(),
                "metadata": {},
            }

        try:
            response = self.client.head_object(Bucket=self.bucket_name, Key=s3_key)
            return {
                "content_type": response.get("ContentType"),
                "content_length": response.get("ContentLength"),
                "last_modified": response.get("LastModified"),
                "metadata": response.get("Metadata", {}),
            }

        except ClientError as e:
            logger.error(f"Failed to get file metadata: {e}")
            return None


def generate_s3_key(tenant_id: int, filename: str, prefix: str = "documents") -> str:
    """Generate a unique S3 key for a file.

    Args:
        tenant_id: Tenant ID for isolation
        filename: Original filename
        prefix: Key prefix (e.g., "documents", "uploads")

    Returns:
        S3 key string
    """
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    safe_filename = "".join(c if c.isalnum() or c in ".-_" else "_" for c in filename)
    return f"{prefix}/tenant_{tenant_id}/{timestamp}_{safe_filename}"
