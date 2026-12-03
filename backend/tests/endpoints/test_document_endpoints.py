"""Tests for document endpoints.

Phase 9A Security Remediation: Tests updated to use JWT authentication.
All endpoints now derive user/tenant identity from JWT tokens.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete
from app.main import app
from app.database import get_session
from app.models.user import User, Role
from app.models.organization import Tenant, Organization
from app.models.document import Document, DocumentChunk, DocumentEmbedding
from app.security import create_access_token


@pytest.fixture
def client(test_session):
    """Create test client."""
    app.dependency_overrides[get_session] = lambda: test_session
    tc = TestClient(app)
    yield tc
    app.dependency_overrides.clear()


@pytest.fixture
async def setup_data(test_session):
    """Create test data."""
    await test_session.execute(delete(DocumentEmbedding))
    await test_session.execute(delete(DocumentChunk))
    await test_session.execute(delete(Document))
    await test_session.execute(delete(User))
    await test_session.execute(delete(Role))
    await test_session.execute(delete(Tenant))
    await test_session.execute(delete(Organization))
    await test_session.commit()

    org = Organization(name="Test Org", is_active=True)
    test_session.add(org)
    await test_session.flush()

    tenant = Tenant(organization_id=org.id, name="Test Tenant", slug="test-tenant", is_active=True)
    test_session.add(tenant)
    await test_session.flush()

    admin_role = Role(tenant_id=tenant.id, name="admin", is_system=True)
    student_role = Role(tenant_id=tenant.id, name="student", is_system=True)
    test_session.add_all([admin_role, student_role])
    await test_session.flush()

    admin = User(
        tenant_id=tenant.id,
        email="admin@test.com",
        username="admin",
        full_name="Admin User",
        password_hash="$2b$12$dummy",
        is_active=True,
        roles=[admin_role],
    )
    student = User(
        tenant_id=tenant.id,
        email="student@test.com",
        username="student",
        full_name="Student User",
        password_hash="$2b$12$dummy",
        is_active=True,
        roles=[student_role],
    )
    test_session.add_all([admin, student])
    await test_session.commit()

    yield {
        "tenant": tenant,
        "admin": admin,
        "student": student,
    }

    await test_session.execute(delete(DocumentEmbedding))
    await test_session.execute(delete(DocumentChunk))
    await test_session.execute(delete(Document))
    await test_session.execute(delete(User))
    await test_session.execute(delete(Role))
    await test_session.execute(delete(Tenant))
    await test_session.execute(delete(Organization))
    await test_session.commit()


def get_token(user_id: int, email: str) -> str:
    """Generate JWT token."""
    return create_access_token({"sub": str(user_id), "email": email})


@pytest.mark.asyncio
async def test_list_documents(client, setup_data):
    """Test listing documents."""
    data = setup_data
    token = get_token(data["admin"].id, data["admin"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/v1/documents", headers=headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)


@pytest.mark.asyncio
async def test_upload_document(client, setup_data):
    """Test uploading document."""
    data = setup_data
    token = get_token(data["admin"].id, data["admin"].email)
    headers = {"Authorization": f"Bearer {token}"}

    payload = {
        "title": "Test Document",
        "description": "Test doc",
        "is_public": False,
    }
    response = client.post("/api/v1/documents", json=payload, headers=headers)
    assert response.status_code == 200
    result = response.json()
    assert result["title"] == "Test Document"
    assert result["s3_url"]


@pytest.mark.asyncio
async def test_get_document(client, setup_data):
    """Test getting document."""
    data = setup_data
    token = get_token(data["admin"].id, data["admin"].email)
    headers = {"Authorization": f"Bearer {token}"}

    create_payload = {
        "title": "Test Document",
        "description": "Test",
        "is_public": False,
    }
    create_response = client.post("/api/v1/documents", json=create_payload, headers=headers)
    doc_id = create_response.json()["id"]

    response = client.get(f"/api/v1/documents/{doc_id}", headers=headers)
    assert response.status_code == 200
    result = response.json()
    assert result["id"] == doc_id


@pytest.mark.asyncio
async def test_delete_document(client, setup_data):
    """Test deleting document."""
    data = setup_data
    token = get_token(data["admin"].id, data["admin"].email)
    headers = {"Authorization": f"Bearer {token}"}

    create_payload = {
        "title": "Test Document",
        "description": "Test",
        "is_public": False,
    }
    create_response = client.post("/api/v1/documents", json=create_payload, headers=headers)
    doc_id = create_response.json()["id"]

    response = client.delete(f"/api/v1/documents/{doc_id}", headers=headers)
    assert response.status_code == 200
    assert response.json()["success"] == True


@pytest.mark.asyncio
async def test_get_document_chunks(client, setup_data):
    """Test getting document chunks."""
    data = setup_data
    token = get_token(data["admin"].id, data["admin"].email)
    headers = {"Authorization": f"Bearer {token}"}

    create_payload = {
        "title": "Test Document",
        "description": "Test",
        "is_public": False,
    }
    create_response = client.post("/api/v1/documents", json=create_payload, headers=headers)
    doc_id = create_response.json()["id"]

    response = client.get(f"/api/v1/documents/{doc_id}/chunks", headers=headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)


@pytest.mark.asyncio
async def test_search_documents(client, setup_data):
    """Test searching documents."""
    data = setup_data
    token = get_token(data["admin"].id, data["admin"].email)
    headers = {"Authorization": f"Bearer {token}"}

    search_payload = {
        "query": "test query",
        "top_k": 5,
        "score_threshold": 0.0,
    }
    response = client.post("/api/v1/documents/search", json=search_payload, headers=headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)


@pytest.mark.asyncio
async def test_process_document(client, setup_data):
    """Test processing document."""
    data = setup_data
    token = get_token(data["admin"].id, data["admin"].email)
    headers = {"Authorization": f"Bearer {token}"}

    create_payload = {
        "title": "Test Document",
        "description": "Test",
        "is_public": False,
    }
    create_response = client.post("/api/v1/documents", json=create_payload, headers=headers)
    doc_id = create_response.json()["id"]

    response = client.post(f"/api/v1/documents/{doc_id}/process", headers=headers)
    assert response.status_code == 200
    result = response.json()
    assert "chunks_created" in result
    assert "embeddings_created" in result


@pytest.mark.asyncio
async def test_get_document_stats(client, setup_data):
    """Test getting document stats."""
    data = setup_data
    token = get_token(data["admin"].id, data["admin"].email)
    headers = {"Authorization": f"Bearer {token}"}

    create_payload = {
        "title": "Test Document",
        "description": "Test",
        "is_public": False,
    }
    create_response = client.post("/api/v1/documents", json=create_payload, headers=headers)
    doc_id = create_response.json()["id"]

    response = client.get(f"/api/v1/documents/{doc_id}/stats", headers=headers)
    assert response.status_code == 200
    result = response.json()
    assert "total_documents" in result
    assert "processed_documents" in result


@pytest.mark.asyncio
async def test_get_document_embeddings(client, setup_data):
    """Test getting document embeddings."""
    data = setup_data
    token = get_token(data["admin"].id, data["admin"].email)
    headers = {"Authorization": f"Bearer {token}"}

    create_payload = {
        "title": "Test Document",
        "description": "Test",
        "is_public": False,
    }
    create_response = client.post("/api/v1/documents", json=create_payload, headers=headers)
    doc_id = create_response.json()["id"]

    response = client.get(f"/api/v1/documents/{doc_id}/embeddings", headers=headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)


@pytest.mark.asyncio
async def test_document_not_found(client, setup_data):
    """Test getting non-existent document."""
    data = setup_data
    token = get_token(data["admin"].id, data["admin"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/v1/documents/99999", headers=headers)
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_nonexistent_document(client, setup_data):
    """Test deleting non-existent document."""
    data = setup_data
    token = get_token(data["admin"].id, data["admin"].email)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.delete("/api/v1/documents/99999", headers=headers)
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_missing_authentication(client, setup_data):
    """Test endpoints require authentication."""
    response = client.get("/api/v1/documents")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_student_cannot_upload(client, setup_data):
    """Test student role cannot upload documents."""
    data = setup_data
    token = get_token(data["student"].id, data["student"].email)
    headers = {"Authorization": f"Bearer {token}"}

    payload = {
        "title": "Test Document",
        "description": "Test",
        "is_public": False,
    }
    response = client.post("/api/v1/documents", json=payload, headers=headers)
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_student_cannot_delete(client, setup_data):
    """Test student role cannot delete documents."""
    data = setup_data
    admin_token = get_token(data["admin"].id, data["admin"].email)
    student_token = get_token(data["student"].id, data["student"].email)
    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    student_headers = {"Authorization": f"Bearer {student_token}"}

    create_payload = {
        "title": "Test Document",
        "description": "Test",
        "is_public": False,
    }
    create_response = client.post("/api/v1/documents", json=create_payload, headers=admin_headers)
    doc_id = create_response.json()["id"]

    response = client.delete(f"/api/v1/documents/{doc_id}", headers=student_headers)
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_student_can_read(client, setup_data):
    """Test student role can read documents."""
    data = setup_data
    admin_token = get_token(data["admin"].id, data["admin"].email)
    student_token = get_token(data["student"].id, data["student"].email)
    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    student_headers = {"Authorization": f"Bearer {student_token}"}

    create_payload = {
        "title": "Test Document",
        "description": "Test",
        "is_public": False,
    }
    create_response = client.post("/api/v1/documents", json=create_payload, headers=admin_headers)
    doc_id = create_response.json()["id"]

    response = client.get(f"/api/v1/documents/{doc_id}", headers=student_headers)
    assert response.status_code == 200
