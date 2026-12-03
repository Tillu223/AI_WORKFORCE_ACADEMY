# AWS Cost Estimation

**AI Workforce Academy - Phase 9B/9C Services**

## Executive Summary

This document provides cost estimates for AWS services used by the AI Workforce Academy platform. All prices are based on US East (N. Virginia) region as of December 2026.

## Service Breakdown

### 1. Amazon S3 (Document Storage)

| Component | Price | Usage Estimate | Monthly Cost |
|-----------|-------|----------------|--------------|
| Storage (Standard) | $0.023/GB | 50 GB | $1.15 |
| PUT requests | $0.005/1000 | 10,000 | $0.05 |
| GET requests | $0.0004/1000 | 100,000 | $0.04 |
| Data Transfer Out | $0.09/GB | 10 GB | $0.90 |
| **S3 Subtotal** | | | **$2.14** |

**Usage assumptions:**
- 1,000 documents at ~50MB average
- 10,000 uploads/month (new documents)
- 100,000 downloads/month (document access)
- 10 GB data transfer to users

### 2. Amazon Bedrock (AI Services)

#### Titan Embed Text v2 (Embeddings)

| Component | Price | Usage Estimate | Monthly Cost |
|-----------|-------|----------------|--------------|
| Input tokens | $0.00002/1K tokens | 5M tokens | $0.10 |
| **Embedding Subtotal** | | | **$0.10** |

**Usage assumptions:**
- 1,000 documents chunked into 50 segments each
- Average 100 tokens per chunk
- One-time embedding generation (amortized monthly)

#### Claude 3 Sonnet (Chat/RAG)

| Component | Price | Usage Estimate | Monthly Cost |
|-----------|-------|----------------|--------------|
| Input tokens | $3.00/1M tokens | 2M tokens | $6.00 |
| Output tokens | $15.00/1M tokens | 500K tokens | $7.50 |
| **Chat Subtotal** | | | **$13.50** |

**Usage assumptions:**
- 500 active users
- 20 chat sessions per user per month
- 200 input tokens per message (including RAG context)
- 50 output tokens per response

### 3. Additional AWS Services (Optional)

| Service | Purpose | Monthly Cost |
|---------|---------|--------------|
| CloudWatch Logs | Monitoring/debugging | $0.50 |
| CloudTrail | API auditing | $2.00 |
| KMS | Encryption keys | $1.00 |
| **Additional Subtotal** | | **$3.50** |

## Cost Scenarios

### Small Scale (100 users)

| Service | Monthly Cost |
|---------|--------------|
| S3 Storage | $0.50 |
| Bedrock Embeddings | $0.02 |
| Bedrock Chat | $2.70 |
| **Total** | **$3.22** |

### Medium Scale (500 users)

| Service | Monthly Cost |
|---------|--------------|
| S3 Storage | $2.14 |
| Bedrock Embeddings | $0.10 |
| Bedrock Chat | $13.50 |
| **Total** | **$15.74** |

### Large Scale (2,000 users)

| Service | Monthly Cost |
|---------|--------------|
| S3 Storage | $8.50 |
| Bedrock Embeddings | $0.40 |
| Bedrock Chat | $54.00 |
| **Total** | **$62.90** |

### Enterprise Scale (10,000 users)

| Service | Monthly Cost |
|---------|--------------|
| S3 Storage | $42.50 |
| Bedrock Embeddings | $2.00 |
| Bedrock Chat | $270.00 |
| **Total** | **$314.50** |

## Cost Optimization Strategies

### 1. S3 Optimization

- **Intelligent-Tiering**: Automatically moves data to cost-effective tiers
  - Savings: 20-40% on infrequently accessed documents
  
- **Lifecycle Policies**: Archive old documents to Glacier
  ```json
  {
    "Rules": [{
      "ID": "ArchiveOldDocs",
      "Status": "Enabled",
      "Transitions": [
        {"Days": 90, "StorageClass": "GLACIER"}
      ]
    }]
  }
  ```
  - Savings: Up to 68% on archived data

- **Enable Compression**: Compress documents before upload
  - Savings: 30-50% on storage costs

### 2. Bedrock Optimization

- **Cache Embeddings**: Store generated embeddings in database
  - Savings: Avoid re-generating embeddings for existing documents

- **Prompt Caching**: Reuse common system prompts
  - Savings: 10-20% on input tokens

- **Response Length Limits**: Set appropriate max_tokens
  - Savings: Prevent unnecessarily long responses

- **Batch Processing**: Generate embeddings in batches during off-peak
  - Savings: Better resource utilization

### 3. Architecture Optimization

- **CDN for Documents**: Use CloudFront for frequently accessed docs
  - Savings: Reduced S3 transfer costs

- **Regional Selection**: Choose region closest to users
  - Savings: Lower latency and transfer costs

## Cost Calculator Functions

Built into the BedrockService:

```python
from app.services.aws_bedrock import BedrockService

bedrock = BedrockService()

# Estimate embedding costs
embedding_cost = bedrock.calculate_embedding_cost(
    text_count=1000,
    avg_tokens=100
)
# Returns: $0.002

# Estimate chat costs
chat_cost = bedrock.calculate_chat_cost(
    input_tokens=1000,
    output_tokens=500
)
# Returns: $0.0105
```

## Monitoring and Alerts

### Set up Cost Alerts

```bash
aws budgets create-budget \
  --account-id YOUR_ACCOUNT_ID \
  --budget '{
    "BudgetName": "AI-Workforce-Academy",
    "BudgetLimit": {"Amount": "50", "Unit": "USD"},
    "TimeUnit": "MONTHLY",
    "BudgetType": "COST"
  }' \
  --notifications-with-subscribers '[{
    "Notification": {
      "NotificationType": "ACTUAL",
      "ComparisonOperator": "GREATER_THAN",
      "Threshold": 80,
      "ThresholdType": "PERCENTAGE"
    },
    "Subscribers": [{
      "SubscriptionType": "EMAIL",
      "Address": "admin@example.com"
    }]
  }]'
```

### Track Usage

```python
import boto3

# Get Bedrock usage metrics
cloudwatch = boto3.client('cloudwatch')
response = cloudwatch.get_metric_statistics(
    Namespace='AWS/Bedrock',
    MetricName='InvocationCount',
    Dimensions=[{'Name': 'ModelId', 'Value': 'anthropic.claude-3-sonnet'}],
    StartTime=datetime.utcnow() - timedelta(days=30),
    EndTime=datetime.utcnow(),
    Period=86400,
    Statistics=['Sum']
)
```

## Free Tier Considerations

| Service | Free Tier | Duration |
|---------|-----------|----------|
| S3 | 5 GB storage, 20K GET, 2K PUT | 12 months |
| Bedrock | No free tier | N/A |

## Annual Cost Projection

| Scale | Monthly | Annual | With 20% Buffer |
|-------|---------|--------|-----------------|
| Small (100 users) | $3.22 | $38.64 | $46.37 |
| Medium (500 users) | $15.74 | $188.88 | $226.66 |
| Large (2,000 users) | $62.90 | $754.80 | $905.76 |
| Enterprise (10,000 users) | $314.50 | $3,774.00 | $4,528.80 |

## Comparison with Alternatives

| Provider | Embedding (1M tokens) | Chat (1M in + 1M out) |
|----------|----------------------|----------------------|
| AWS Bedrock (Titan/Claude) | $0.02 | $18.00 |
| OpenAI (ada-002/GPT-4) | $0.10 | $90.00 |
| Google (Gecko/Gemini Pro) | $0.025 | $3.50 |
| Azure OpenAI | $0.10 | $90.00 |

AWS Bedrock offers competitive pricing, especially for embedding generation.

## Recommendations

1. **Start with mock mode** during development (zero cost)
2. **Enable cost alerts** at 50%, 80%, and 100% of budget
3. **Review usage weekly** during initial rollout
4. **Implement caching early** to minimize repeated API calls
5. **Use Intelligent-Tiering** for S3 from day one
6. **Monitor token usage** closely for chat features

---

*Last updated: December 2026*
*Prices subject to change - verify current pricing at aws.amazon.com*
