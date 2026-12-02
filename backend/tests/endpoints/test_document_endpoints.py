"""Tests for document endpoints."""

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import get_session


@pytest.fixture
def client(test_session):
    """Create test client."""
    app.dependency_overrides[get_session] = lambda: test_session
    return TestClient(app)


def test_list_documents(client):
    """Test listing documents."""
    response = client.get("/api/v1/documents?tenant_id=1")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_upload_document(client):
    """Test uploading document."""
    payload = {
        "title": "Test Document",
        "description": "Test doc",
        "is_public": False,
    }
    response = client.post(
        "/api/v1/documents?tenant_id=1&created_by=1", json=payload
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Test Document"
    assert data["s3_url"]


def test_get_document(client):
    """Test getting document."""
    # Create first
    create_payload = {
        "title": "Test Document",
        "description": "Test",
        "is_public": False,
    }
    create_response = client.post(
        "/api/v1/documents?tenant_id=1&created_by=1", json=create_payload
    )
    doc_id = create_response.json()["id"]

    # Get
    response = client.get(f"/api/v1/documents/{doc_id}?tenant_id=1")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == doc_id


def test_delete_document(client):
    """Test deleting document."""
    # Create
    create_payload = {
        "title": "Test Document",
        "description": "Test",
        "is_public": False,
    }
    create_response = client.post(
        "/api/v1/documents?tenant_id=1&created_by=1", json=create_payload
    )
    doc_id = create_response.json()["id"]

    # Delete
    response = client.delete(f"/api/v1/documents/{doc_id}?tenant_id=1")
    assert response.status_code == 200
    assert response.json()["success"] == True


def test_get_document_chunks(client):
    """Test getting document chunks."""
    # Create document
    create_payload = {
        "title": "Test Document",
        "description": "Test",
        "is_public": False,
    }
    create_response = client.post(
        "/api/v1/documents?tenant_id=1&created_by=1", json=create_payload
    )
    doc_id = create_response.json()["id"]

    # Get chunks
    response = client.get(f"/api/v1/documents/{doc_id}/chunks?tenant_id=1")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_search_documents(client):
    """Test searching documents."""
    search_payload = {
        "query": "test query",
        "tenant_id": 1,
        "top_k": 5,
        "score_threshold": 0.0,
    }
    response = client.post("/api/v1/documents/search", json=search_payload)
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_process_document(client):
    """Test processing document."""
    # Create
    create_payload = {
        "title": "Test Document",
        "description": "Test",
        "is_public": False,
    }
    create_response = client.post(
        "/api/v1/documents?tenant_id=1&created_by=1", json=create_payload
    )
    doc_id = create_response.json()["id"]

    # Process
    response = client.post(
        f"/api/v1/documents/{doc_id}/process?tenant_id=1"
    )
    assert response.status_code == 200
    data = response.json()
    assert "chunks_created" in data
    assert "embeddings_created" in data


def test_get_document_stats(client):
    """Test getting document stats."""
    # Create
    create_payload = {
        "title": "Test Document",
        "description": "Test",
        "is_public": False,
    }
    create_response = client.post(
        "/api/v1/documents?tenant_id=1&created_by=1", json=create_payload
    )
    doc_id = create_response.json()["id"]

    # Get stats
    response = client.get(f"/api/v1/documents/{doc_id}/stats?tenant_id=1")
    assert response.status_code == 200
    data = response.json()
    assert "total_documents" in data
    assert "processed_documents" in data


def test_get_document_embeddings(client):
    """Test getting document embeddings."""
    # Create
    create_payload = {
        "title": "Test Document",
        "description": "Test",
        "is_public": False,
    }
    create_response = client.post(
        "/api/v1/documents?tenant_id=1&created_by=1", json=create_payload
    )
    doc_id = create_response.json()["id"]

    # Get embeddings
    response = client.get(f"/api/v1/documents/{doc_id}/embeddings?tenant_id=1")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_document_not_found(client):
    """Test getting non-existent document."""
    response = client.get("/api/v1/documents/99999?tenant_id=1")
    assert response.status_code == 404


def test_delete_nonexistent_document(client):
    """Test deleting non-existent document."""
    response = client.delete("/api/v1/documents/99999?tenant_id=1")
    assert response.status_code == 404


def test_missing_tenant_id_on_list(client):
    """Test missing tenant_id on list."""
    response = client.get("/api/v1/documents")
    assert response.status_code == 422


def test_missing_tenant_id_on_upload(client):
    """Test missing tenant_id on upload."""
    payload = {
        "title": "Test",
        "description": "Test",
        "is_public": False,
    }
    response = client.post("/api/v1/documents", json=payload)
    assert response.status_code == 422


def test_upload_without_created_by(client):
    """Test upload without created_by."""
    payload = {
        "title": "Test",
        "description": "Test",
        "is_public": False,
    }
    response = client.post("/api/v1/documents?tenant_id=1", json=payload)
    assert response.status_code == 422


def test_process_missing_tenant_id(client):
    """Test process without tenant_id."""
    # Create first
    create_payload = {
        "title": "Test",
        "description": "Test",
        "is_public": False,
    }
    create_response = client.post(
        "/api/v1/documents?tenant_id=1&created_by=1", json=create_payload
    )
    doc_id = create_response.json()["id"]

    # Process without tenant_id
    response = client.post(f"/api/v1/documents/{doc_id}/process")
    assert response.status_code == 422
