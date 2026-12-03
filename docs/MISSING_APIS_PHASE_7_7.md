# Missing APIs for Phase 7.7 - AI Chat Frontend Integration

This document lists backend APIs that are required for full functionality of the AI Chat feature but are not currently implemented.

## Status: Pending Backend Implementation

### 1. Mentor Escalation - Create Support Request

**Required Endpoint:**
```
POST /api/v1/mentors/support-requests
```

**Request Schema:**
```json
{
  "mentor_id": "number",
  "subject": "string",
  "description": "string",
  "priority": "low | normal | high | urgent",
  "chat_session_id": "number (optional)"
}
```

**Response Schema:**
```json
{
  "id": "number",
  "trainee_id": "number",
  "trainee_name": "string",
  "mentor_id": "number",
  "subject": "string",
  "description": "string",
  "priority": "low | normal | high | urgent",
  "status": "open",
  "chat_session_id": "number | null",
  "created_at": "string (ISO date)"
}
```

**Use Case:** When a trainee needs help beyond what the AI can provide, they should be able to escalate to their assigned mentor directly from the chat interface.

**Current Status:** Not implemented. The `mentorService.getSupportRequests()` returns empty array and logs warning.

**Location in Frontend:** Could be added to chat interface as "Request Mentor Help" button.

---

### 2. Mentor Escalation - Get Support Requests for Trainee

**Required Endpoint:**
```
GET /api/v1/users/{user_id}/support-requests
```

**Response Schema:**
```json
[
  {
    "id": "number",
    "mentor_id": "number",
    "mentor_name": "string",
    "subject": "string",
    "description": "string",
    "priority": "string",
    "status": "string",
    "created_at": "string",
    "resolved_at": "string | null"
  }
]
```

**Use Case:** Allow trainees to view their pending and resolved support requests.

**Current Status:** Not implemented.

---

### 3. Real-Time Streaming for AI Responses

**Required Endpoint Enhancement:**
```
POST /api/v1/chat/sessions/{session_id}/messages/stream
```

**Expected Behavior:**
- Server-Sent Events (SSE) or WebSocket connection
- Stream tokens as they are generated
- Provide better UX for longer responses

**Current Status:** Backend uses simulated AI responses (`_simulate_claude_completion`). When real Bedrock integration is added, streaming should be considered.

**Note:** This is a future enhancement, not blocking current functionality.

---

### 4. Chat Session Title Auto-Generation

**Required Enhancement:**
```
PUT /api/v1/chat/sessions/{session_id}
```

**Request Schema:**
```json
{
  "title": "string"
}
```

**Use Case:** Automatically generate meaningful titles based on the first message or conversation summary.

**Current Status:** Sessions are created with "New Chat" title. Backend supports title field but frontend doesn't update it.

**Priority:** Low - Nice to have for better UX.

---

### 5. Real AWS Bedrock Claude Integration

**Current Status:** Backend chat service uses `_simulate_claude_completion()` which returns pre-defined responses. 

**Location:** `backend/app/services/chat.py` lines 112-115

```python
# Simulate Bedrock Claude call (in production, invoke actual AWS Bedrock)
assistant_response = self._simulate_claude_completion(
    messages_text, session_obj.context, rag_context, temperature
)
```

**Required for Production:**
- AWS Bedrock client initialization
- Real Claude model invocation
- Proper error handling for rate limits and API errors
- Token usage tracking

**Security Note:** AWS credentials must be configured server-side only. Frontend never has direct access to Bedrock APIs.

---

### 6. Real RAG Document Search

**Current Status:** Backend RAG service (`backend/app/services/rag.py`) simulates document retrieval.

**Required for Production:**
- Vector database integration (e.g., Pinecone, Weaviate, pgvector)
- Document embedding generation
- Semantic search implementation
- Source document citation with actual file/page references

**Note:** Current implementation returns simulated `source_documents` list. Frontend displays these when returned.

---

## Workarounds Implemented

1. **No Mentor Escalation:** Feature not available in UI. Would require backend implementation first.

2. **No Streaming:** Messages appear all at once after AI responds. Loading indicator shown while waiting.

3. **Static Titles:** Chat sessions use "New Chat" as default title.

4. **Simulated AI:** Backend returns simulated responses. Frontend treats these identically to real responses.

5. **Simulated RAG:** When "Search company documents" is enabled, backend returns simulated source documents.

---

## Priority Order for Backend Implementation

1. **High Priority (Required for Production):**
   - Real AWS Bedrock Claude Integration
   - Real RAG Document Search with vector database

2. **Medium Priority (Feature Enhancement):**
   - Mentor Escalation Endpoints
   - Chat Session Title Auto-Generation

3. **Low Priority (Future Enhancement):**
   - Real-Time Streaming Responses

---

## Security Notes

1. **No Direct AI Access:** All AI requests go through backend APIs. Frontend never calls AWS Bedrock directly.

2. **Session Isolation:** Users can only access their own chat sessions. Backend enforces `user_id` matching.

3. **Tenant Isolation:** All API calls include `tenant_id`. Backend enforces tenant boundaries.

4. **No Credential Exposure:** AWS credentials are server-side only. Frontend uses standard HTTP APIs.

5. **RAG Source Verification:** When displaying source documents, frontend shows only what backend returns. No fabrication of citations.
