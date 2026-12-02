# Infrastructure

AWS infrastructure configuration and deployment templates for AI Workforce Academy.

## Structure

```
infrastructure/
├── aws/                  # AWS resources
│   ├── s3/              # S3 bucket configuration
│   ├── bedrock/         # Bedrock integration
│   ├── rds/             # RDS PostgreSQL
│   ├── hosting/         # ECS/App Runner
│   └── monitoring/      # CloudWatch
└── docker/              # Docker configuration
```

## AWS Configuration

### Region
- Primary: `ap-southeast-2` (Sydney)

### Services
- **Compute:** ECS or App Runner
- **Database:** RDS PostgreSQL with pgvector
- **Storage:** S3
- **AI:** Amazon Bedrock
- **Monitoring:** CloudWatch

## Deployment

Infrastructure deployment is defined via AWS CloudFormation or Terraform templates (to be created in next phase).

Currently, local development uses Docker Compose.

## Security

- Use AWS IAM roles for service authentication
- Store secrets in AWS Secrets Manager
- Enable encryption at rest and in transit
- Use VPC with proper security groups
- Enable CloudTrail for audit logging

## Monitoring

CloudWatch is configured for:
- Application logs
- Metrics
- Alarms
- Dashboards

See main project documentation for deployment details.
