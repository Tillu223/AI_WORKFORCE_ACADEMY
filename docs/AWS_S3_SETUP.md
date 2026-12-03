# AWS S3 Setup Guide

**Phase 9B: Document Storage Configuration**

## Overview

AWS S3 provides scalable document storage for the AI Workforce Academy. Documents are organized by tenant for complete data isolation.

## Prerequisites

- AWS Account with appropriate permissions
- AWS CLI installed and configured
- Python 3.11+ with boto3 installed

## Configuration

### Environment Variables

```bash
# Required
AWS_REGION=us-east-1
AWS_S3_BUCKET=ai-workforce-academy-docs

# Optional (for local development)
USE_LOCALSTACK=false
LOCALSTACK_ENDPOINT=http://localhost:4566

# AWS Credentials (use IAM roles in production)
AWS_ACCESS_KEY_ID=your-access-key
AWS_SECRET_ACCESS_KEY=your-secret-key
```

### IAM Policy

Create an IAM policy with minimum required permissions:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:PutObject",
        "s3:GetObject",
        "s3:DeleteObject",
        "s3:ListBucket",
        "s3:HeadObject"
      ],
      "Resource": [
        "arn:aws:s3:::ai-workforce-academy-docs",
        "arn:aws:s3:::ai-workforce-academy-docs/*"
      ]
    }
  ]
}
```

### Bucket Configuration

1. **Create the bucket:**
```bash
aws s3 mb s3://ai-workforce-academy-docs --region us-east-1
```

2. **Enable versioning (recommended):**
```bash
aws s3api put-bucket-versioning \
  --bucket ai-workforce-academy-docs \
  --versioning-configuration Status=Enabled
```

3. **Configure CORS for presigned uploads:**
```bash
aws s3api put-bucket-cors --bucket ai-workforce-academy-docs --cors-configuration '{
  "CORSRules": [
    {
      "AllowedOrigins": ["https://your-domain.com"],
      "AllowedMethods": ["GET", "PUT", "POST"],
      "AllowedHeaders": ["*"],
      "ExposeHeaders": ["ETag"],
      "MaxAgeSeconds": 3600
    }
  ]
}'
```

4. **Block public access (recommended):**
```bash
aws s3api put-public-access-block --bucket ai-workforce-academy-docs \
  --public-access-block-configuration \
  "BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true"
```

## Usage

### Service Initialization

```python
from app.services.aws_s3 import S3Service, generate_s3_key

# Initialize service
s3_service = S3Service()

# Or with custom configuration
s3_service = S3Service(
    bucket_name="custom-bucket",
    region="us-west-2",
    use_localstack=False
)
```

### Upload Documents

```python
# Direct upload
content = open("document.pdf", "rb").read()
s3_key = generate_s3_key(tenant_id=1, filename="document.pdf")
success, url = s3_service.upload_file(
    file_content=content,
    s3_key=s3_key,
    content_type="application/pdf",
    metadata={"uploaded_by": "user123"}
)
```

### Generate Presigned URLs

```python
# For client-side upload
success, upload_url = s3_service.generate_presigned_upload_url(
    s3_key="documents/tenant_1/file.pdf",
    content_type="application/pdf",
    expires_in=3600  # 1 hour
)

# For download
success, download_url = s3_service.generate_presigned_download_url(
    s3_key="documents/tenant_1/file.pdf",
    expires_in=3600
)
```

### Download Documents

```python
success, content = s3_service.download_file(s3_key)
if success:
    with open("downloaded.pdf", "wb") as f:
        f.write(content)
```

## Tenant Isolation

Documents are organized using the key structure:
```
{prefix}/tenant_{tenant_id}/{timestamp}_{filename}
```

Example: `documents/tenant_1/20261203_143022_report.pdf`

This ensures:
- Complete data separation between tenants
- Easy per-tenant backup and restore
- Simplified access control via IAM policies

## Local Development with LocalStack

1. **Install LocalStack:**
```bash
pip install localstack
```

2. **Start LocalStack:**
```bash
localstack start
```

3. **Configure environment:**
```bash
export USE_LOCALSTACK=true
export LOCALSTACK_ENDPOINT=http://localhost:4566
```

4. **Create local bucket:**
```bash
aws --endpoint-url=http://localhost:4566 s3 mb s3://ai-workforce-academy-docs
```

## Security Best Practices

1. **Never store credentials in code** - Use IAM roles or environment variables
2. **Enable bucket versioning** - Protect against accidental deletion
3. **Use presigned URLs** - Never expose permanent URLs to clients
4. **Set appropriate expiration** - 1 hour is recommended for uploads
5. **Validate file types** - Check MIME types before upload
6. **Scan for malware** - Consider AWS Macie or third-party scanning
7. **Monitor access** - Enable S3 access logging and CloudTrail

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Access Denied | Check IAM policy and bucket policy |
| Bucket not found | Verify bucket name and region |
| CORS errors | Update CORS configuration |
| Presigned URL expired | Generate new URL with longer expiration |
| Connection timeout | Check network/firewall settings |

## Cost Optimization

- Use S3 Intelligent-Tiering for automatic cost optimization
- Set lifecycle rules to move old documents to Glacier
- Enable S3 analytics to identify access patterns
- Use S3 Transfer Acceleration for global uploads (if needed)

See [AWS_COST_ESTIMATION.md](AWS_COST_ESTIMATION.md) for detailed pricing.
