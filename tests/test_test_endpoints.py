import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch
from http import HTTPStatus
from app import app

@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client

def test_read_main(client):
    response = client.get("/")
    assert response.status_code == HTTPStatus.OK
    assert response.json() == {"message": "Welcome to the API"}

@patch('routers.session_router.SessionManager.create_session')
def test_create_session_success(mock_create_session, client):
    mock_create_session.return_value = "test_session_id"
    response = client.post("/sessions/create")
    assert response.status_code == HTTPStatus.OK
    assert response.json() == {"session_id": "test_session_id"}

@patch('routers.session_router.SessionManager.create_session')
def test_create_session_failure(mock_create_session, client):
    mock_create_session.side_effect = Exception("Creation failed")
    response = client.post("/sessions/create")
    assert response.status_code == HTTPStatus.INTERNAL_SERVER_ERROR

@patch('routers.session_router.SessionManager.get_session_data')
def test_get_session_data_success(mock_get_session_data, client):
    mock_get_session_data.return_value = {"accessed_at": "2023-01-01T00:00:00", "action": "test_action"}
    response = client.get("/sessions/data/test_session_id")
    assert response.status_code == HTTPStatus.OK
    assert response.json() == {"accessed_at": "2023-01-01T00:00:00", "action": "test_action"}

@patch('routers.session_router.SessionManager.get_session_data')
def test_get_session_data_not_found(mock_get_session_data, client):
    mock_get_session_data.return_value = None
    response = client.get("/sessions/data/invalid_session_id")
    assert response.status_code == HTTPStatus.NOT_FOUND

def test_404_endpoint(client):
    response = client.get("/undefined_endpoint")
    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {"detail": "Not Found"}

@pytest.mark.parametrize("method,endpoint", [
    ("get", "/"),
    ("post", "/sessions/create"),
    ("get", "/sessions/data/test_session_id"),
])
def test_method_not_allowed(client, method, endpoint):
    if method == "get":
        response = client.post(endpoint)
    elif method == "post":
        response = client.get(endpoint)
    else:
        pytest.fail(f"Unsupported method: {method}")
    assert response.status_code == HTTPStatus.METHOD_NOT_ALLOWED