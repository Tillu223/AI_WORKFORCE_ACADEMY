# AWS Bedrock Setup Guide

**Phase 9C: AI/ML Services Configuration**

## Overview

AWS Bedrock provides foundation model access for the AI Workforce Academy:
- **Amazon Titan Embed Text v2**: Document embeddings for RAG
- **Claude 3 Sonnet**: Chat completions and AI coaching

## Prerequisites

- AWS Account with Bedrock access enabled
- Bedrock model access granted (via AWS Console)
- AWS CLI configured with appropriate credentials
- Python 3.11+ with boto3 installed

## Model Access Request

Before using Bedrock, you must request access to the models:

1. Navigate to AWS Console > Amazon Bedrock > Model access
2. Request access to:
   - `amazon.titan-embed-text-v2:0`
   - `anthropic.claude-3-sonnet-20240229-v1:0`
3. Wait for approval (usually instant for Titan, may take longer for Claude)

## Configuration

### Environment Variables

```bash
# Required
AWS_REGION=us-east-1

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
        "bedrock:InvokeModel",
        "bedrock:InvokeModelWithResponseStream"
      ],
      "Resource": [
        "arn:aws:bedrock:us-east-1::foundation-model/amazon.titan-embed-text-v2:0",
        "arn:aws:bedrock:us-east-1::foundation-model/anthropic.claude-3-sonnet-20240229-v1:0"
      ]
    }
  ]
}
```

## Usage

### Service Initialization

```python
from app.services.aws_bedrock import BedrockService

# Initialize service
bedrock = BedrockService()

# Or with custom configuration
bedrock = BedrockService(
    region="us-west-2",
    use_localstack=False
)
```

### Generate Embeddings

```python
# Single text
success, embedding = bedrock.generate_embedding("Course introduction text")
if success:
    print(f"Embedding dimension: {len(embedding)}")  # 1024

# Batch embeddings
texts = ["Text 1", "Text 2", "Text 3"]
results = bedrock.generate_embeddings_batch(texts)
for success, embedding in results:
    if success:
        process_embedding(embedding)
```

### Chat Completion

```python
messages = [
    {"role": "user", "content": "Explain machine learning basics"}
]

success, response, tokens = bedrock.chat_completion(
    messages=messages,
    system_prompt="You are a helpful AI tutor.",
    max_tokens=2048,
    temperature=0.7
)

if success:
    print(response)
    print(f"Tokens used: {tokens}")
```

### RAG-Augmented Completion

```python
# Context chunks from vector search
context_chunks = [
    {"title": "ML Fundamentals", "content": "Machine learning is..."},
    {"title": "Neural Networks", "content": "A neural network consists of..."}
]

success, response, tokens = bedrock.rag_completion(
    query="What is machine learning?",
    context_chunks=context_chunks,
    conversation_history=[],
    max_tokens=2048,
    temperature=0.7
)
```

## Model Specifications

### Amazon Titan Embed Text v2

| Property | Value |
|----------|-------|
| Model ID | `amazon.titan-embed-text-v2:0` |
| Embedding Dimensions | 1024 (configurable: 256, 512, 1024) |
| Max Input Tokens | 8,192 |
| Normalization | Supported |

**Request Format:**
```json
{
  "inputText": "Text to embed",
  "dimensions": 1024,
  "normalize": true
}
```

### Claude 3 Sonnet

| Property | Value |
|----------|-------|
| Model ID | `anthropic.claude-3-sonnet-20240229-v1:0` |
| Max Output Tokens | 4,096 |
| Context Window | 200,000 tokens |
| Vision | Supported |

**Request Format:**
```json
{
  "anthropic_version": "bedrock-2023-05-31",
  "max_tokens": 2048,
  "temperature": 0.7,
  "top_p": 0.9,
  "system": "System prompt here",
  "messages": [
    {"role": "user", "content": "User message"}
  ]
}
```

## Embedding Workflow

```
Document Upload
     ↓
Text Extraction (PDF/Word parsing)
     ↓
Chunking (split into ~500 token segments)
     ↓
Embedding Generation (Titan Embed)
     ↓
Store in Vector Database
     ↓
RAG Query Processing
```

## Cost Estimation

```python
# Calculate embedding cost
cost = bedrock.calculate_embedding_cost(
    text_count=1000,
    avg_tokens=100
)
print(f"Estimated cost: ${cost:.4f}")

# Calculate chat cost
cost = bedrock.calculate_chat_cost(
    input_tokens=1000,
    output_tokens=500
)
print(f"Estimated cost: ${cost:.4f}")
```

## Mock Mode

When AWS credentials are unavailable, the service automatically falls back to mock mode:

```python
# Mock embedding: deterministic hash-based vector
embedding = BedrockService._mock_embedding("Sample text")

# Mock chat: contextual placeholder response
response = BedrockService._mock_chat_response(messages)
```

This enables:
- Local development without AWS costs
- CI/CD testing without real API calls
- Rapid prototyping

## Error Handling

```python
from botocore.exceptions import ClientError

try:
    success, embedding = bedrock.generate_embedding(text)
    if not success:
        # Handle API error
        log_error("Embedding generation failed")
except Exception as e:
    # Handle unexpected errors
    log_critical(f"Bedrock service error: {e}")
```

## Best Practices

1. **Batch embeddings** - Process multiple texts together when possible
2. **Cache embeddings** - Store generated embeddings to avoid re-computation
3. **Set appropriate temperatures** - Lower for factual (0.3), higher for creative (0.9)
4. **Monitor token usage** - Track costs with the built-in cost calculators
5. **Use streaming for long responses** - Better UX for chat applications
6. **Implement retry logic** - Handle transient API errors gracefully

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Access Denied | Request model access in AWS Console |
| ThrottlingException | Implement exponential backoff |
| ValidationException | Check input format and size limits |
| Model not found | Verify region supports the model |
| Empty embedding | Check input text isn't empty |

## Security Considerations

1. **Never log prompts or responses** containing sensitive data
2. **Implement rate limiting** to control costs
3. **Use VPC endpoints** for private network access
4. **Enable CloudTrail** for API call auditing
5. **Review model outputs** before displaying to users

See [AWS_COST_ESTIMATION.md](AWS_COST_ESTIMATION.md) for detailed pricing breakdown.
