import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch
from http import HTTPStatus
from app import app

client = TestClient(app)

def test_read_main():
    """
    Test the main endpoint to ensure it returns a 200 status code and the expected welcome message.
    """
    response = client.get("/")
    assert response.status_code == HTTPStatus.OK
    assert response.json() == {"message": "Welcome to the API"}

@patch('routers.session_router.SessionManager.create_session')
def test_create_session(mock_create_session):
    """
    Test the session creation endpoint to ensure it returns a 200 status code and a session_id.
    
    Args:
        mock_create_session: Mock object for the SessionManager.create_session method.
    """
    mock_create_session.return_value = "test_session_id"
    response = client.post("/sessions/create")
    assert response.status_code == HTTPStatus.OK
    assert response.json() == {"session_id": "test_session_id"}

@patch('routers.session_router.SessionManager.get_session_data')
def test_get_session_data(mock_get_session_data):
    """
    Test the session data retrieval endpoint to ensure it returns a 200 status code and the expected session data.
    
    Args:
        mock_get_session_data: Mock object for the SessionManager.get_session_data method.
    """
    mock_get_session_data.return_value = {"accessed_at": "2023-01-01T00:00:00", "action": "test_action"}
    response = client.get("/sessions/data/test_session_id")
    assert response.status_code == HTTPStatus.OK
    assert response.json() == {"accessed_at": "2023-01-01T00:00:00", "action": "test_action"}

def test_404_endpoint():
    """
    Test an undefined endpoint to ensure it returns a 404 status code.
    """
    response = client.get("/undefined_endpoint")
    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {"detail": "Not Found"}