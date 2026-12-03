"""AWS Bedrock service for AI features.

Phase 9C: Real AWS Bedrock integration for:
- Text embeddings via Amazon Titan Embed
- Chat completions via Claude 3 Sonnet
- RAG-augmented responses
"""

import os
import json
import logging
from typing import List, Optional, Tuple

try:
    import boto3
    from botocore.exceptions import ClientError, NoCredentialsError
    AWS_AVAILABLE = True
except ImportError:
    AWS_AVAILABLE = False

logger = logging.getLogger(__name__)


class BedrockService:
    """AWS Bedrock service for embeddings and chat completions."""

    EMBEDDING_MODEL = "amazon.titan-embed-text-v2:0"
    CHAT_MODEL = "anthropic.claude-3-sonnet-20240229-v1:0"
    EMBEDDING_DIMENSION = 1024

    def __init__(
        self,
        region: Optional[str] = None,
        use_localstack: bool = False,
    ):
        """Initialize Bedrock service.

        Args:
            region: AWS region (defaults to env var AWS_REGION)
            use_localstack: Use LocalStack for local development
        """
        self.region = region or os.getenv("AWS_REGION", "us-east-1")
        self.use_localstack = use_localstack or os.getenv("USE_LOCALSTACK", "false").lower() == "true"
        self._client = None

    @property
    def client(self):
        """Lazy initialization of Bedrock Runtime client."""
        if self._client is None:
            self._client = self._create_client()
        return self._client

    def _create_client(self):
        """Create Bedrock Runtime client."""
        if not AWS_AVAILABLE:
            logger.warning("boto3 not installed - Bedrock operations will use mock mode")
            return None

        try:
            if self.use_localstack:
                endpoint_url = os.getenv("LOCALSTACK_ENDPOINT", "http://localhost:4566")
                return boto3.client(
                    "bedrock-runtime",
                    endpoint_url=endpoint_url,
                    region_name=self.region,
                    aws_access_key_id="test",
                    aws_secret_access_key="test",
                )
            else:
                return boto3.client("bedrock-runtime", region_name=self.region)
        except NoCredentialsError:
            logger.warning("AWS credentials not configured - Bedrock operations will use mock mode")
            return None
        except Exception as e:
            logger.error(f"Failed to create Bedrock client: {e}")
            return None

    def generate_embedding(self, text: str) -> Tuple[bool, List[float]]:
        """Generate text embedding using Amazon Titan.

        Args:
            text: Input text to embed

        Returns:
            Tuple of (success: bool, embedding: List[float])
        """
        if self.client is None:
            mock_embedding = self._mock_embedding(text)
            return True, mock_embedding

        try:
            body = json.dumps({
                "inputText": text,
                "dimensions": self.EMBEDDING_DIMENSION,
                "normalize": True,
            })

            response = self.client.invoke_model(
                modelId=self.EMBEDDING_MODEL,
                contentType="application/json",
                accept="application/json",
                body=body,
            )

            response_body = json.loads(response["body"].read())
            embedding = response_body.get("embedding", [])
            logger.debug(f"Generated embedding with {len(embedding)} dimensions")
            return True, embedding

        except ClientError as e:
            logger.error(f"Bedrock embedding failed: {e}")
            return False, []

    def generate_embeddings_batch(
        self, texts: List[str], batch_size: int = 10
    ) -> List[Tuple[bool, List[float]]]:
        """Generate embeddings for multiple texts.

        Args:
            texts: List of texts to embed
            batch_size: Number of texts per batch (for rate limiting)

        Returns:
            List of (success, embedding) tuples
        """
        results = []
        for text in texts:
            result = self.generate_embedding(text)
            results.append(result)
        return results

    def chat_completion(
        self,
        messages: List[dict],
        system_prompt: Optional[str] = None,
        max_tokens: int = 2048,
        temperature: float = 0.7,
        top_p: float = 0.9,
    ) -> Tuple[bool, str, int]:
        """Generate chat completion using Claude 3.

        Args:
            messages: List of message dicts with 'role' and 'content'
            system_prompt: Optional system prompt
            max_tokens: Maximum response tokens
            temperature: Sampling temperature
            top_p: Top-p sampling parameter

        Returns:
            Tuple of (success: bool, response: str, tokens_used: int)
        """
        if self.client is None:
            mock_response = self._mock_chat_response(messages)
            return True, mock_response, len(mock_response.split())

        try:
            body = {
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": max_tokens,
                "temperature": temperature,
                "top_p": top_p,
                "messages": messages,
            }

            if system_prompt:
                body["system"] = system_prompt

            response = self.client.invoke_model(
                modelId=self.CHAT_MODEL,
                contentType="application/json",
                accept="application/json",
                body=json.dumps(body),
            )

            response_body = json.loads(response["body"].read())
            content = response_body.get("content", [])
            text_response = ""
            for block in content:
                if block.get("type") == "text":
                    text_response += block.get("text", "")

            usage = response_body.get("usage", {})
            tokens_used = usage.get("output_tokens", 0) + usage.get("input_tokens", 0)

            logger.info(f"Chat completion: {tokens_used} tokens used")
            return True, text_response, tokens_used

        except ClientError as e:
            logger.error(f"Bedrock chat completion failed: {e}")
            return False, f"Error: {str(e)}", 0

    def rag_completion(
        self,
        query: str,
        context_chunks: List[dict],
        conversation_history: Optional[List[dict]] = None,
        max_tokens: int = 2048,
        temperature: float = 0.7,
    ) -> Tuple[bool, str, int]:
        """Generate RAG-augmented response.

        Args:
            query: User query
            context_chunks: List of relevant document chunks
            conversation_history: Optional previous messages
            max_tokens: Maximum response tokens
            temperature: Sampling temperature

        Returns:
            Tuple of (success: bool, response: str, tokens_used: int)
        """
        context_text = "\n\n".join([
            f"[Document: {c.get('title', 'Unknown')}]\n{c.get('content', '')}"
            for c in context_chunks
        ])

        system_prompt = f"""You are an AI learning assistant for the AI Workforce Academy.
Your role is to help learners understand course material and provide accurate, helpful responses.

Use the following context from course documents to inform your response.
If the context doesn't contain relevant information, acknowledge this and provide
general guidance based on your knowledge.

CONTEXT:
{context_text}

INSTRUCTIONS:
- Cite specific documents when referencing them
- Be clear and educational in your explanations
- If uncertain, acknowledge limitations
- Encourage further learning and exploration"""

        messages = conversation_history or []
        messages.append({"role": "user", "content": query})

        return self.chat_completion(
            messages=messages,
            system_prompt=system_prompt,
            max_tokens=max_tokens,
            temperature=temperature,
        )

    @staticmethod
    def _mock_embedding(text: str) -> List[float]:
        """Generate mock embedding for development without AWS."""
        import hashlib
        hash_val = hashlib.sha256(text.encode()).hexdigest()
        vector = [
            float(int(hash_val[i:i+2], 16)) / 256.0 - 0.5
            for i in range(0, min(64, len(hash_val)), 2)
        ]
        while len(vector) < BedrockService.EMBEDDING_DIMENSION:
            vector.extend(vector)
        return vector[:BedrockService.EMBEDDING_DIMENSION]

    @staticmethod
    def _mock_chat_response(messages: List[dict]) -> str:
        """Generate mock chat response for development without AWS."""
        last_message = messages[-1].get("content", "") if messages else ""

        return f"""I understand your question about "{last_message[:50]}...".

Based on the learning materials, here are the key points:

1. **Core Concept**: The topic relates to essential skills in modern workforce development.

2. **Practical Application**: Consider how this applies to real-world scenarios in your learning path.

3. **Next Steps**: I recommend reviewing the related course modules and completing the practice exercises.

Would you like me to elaborate on any specific aspect?"""

    def calculate_embedding_cost(self, text_count: int, avg_tokens: int = 100) -> float:
        """Estimate embedding generation cost.

        Args:
            text_count: Number of texts to embed
            avg_tokens: Average tokens per text

        Returns:
            Estimated cost in USD
        """
        # Titan Embed v2 pricing: $0.00002 per 1000 tokens
        total_tokens = text_count * avg_tokens
        return (total_tokens / 1000) * 0.00002

    def calculate_chat_cost(
        self, input_tokens: int, output_tokens: int
    ) -> float:
        """Estimate chat completion cost.

        Args:
            input_tokens: Number of input tokens
            output_tokens: Number of output tokens

        Returns:
            Estimated cost in USD
        """
        # Claude 3 Sonnet pricing: $3/1M input, $15/1M output
        input_cost = (input_tokens / 1_000_000) * 3.0
        output_cost = (output_tokens / 1_000_000) * 15.0
        return input_cost + output_cost


def cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
    """Calculate cosine similarity between two vectors.

    Args:
        vec1: First vector
        vec2: Second vector

    Returns:
        Cosine similarity score (0 to 1)
    """
    if not vec1 or not vec2 or len(vec1) != len(vec2):
        return 0.0

    dot_product = sum(a * b for a, b in zip(vec1, vec2))
    norm1 = sum(a * a for a in vec1) ** 0.5
    norm2 = sum(b * b for b in vec2) ** 0.5

    if norm1 == 0 or norm2 == 0:
        return 0.0

    return dot_product / (norm1 * norm2)
