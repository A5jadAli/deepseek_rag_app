import pytest
from httpx import AsyncClient
from fastapi import FastAPI, status
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from app import app as fastapi_app  # Assuming this is the FastAPI app instance
from models import SessionData  # Assuming this is the Pydantic model for session data
from session_manager import create_session, get_session_data  # Assuming these are the session management utilities

# Setup for database connection, adjust the DATABASE_URL as per your configuration
DATABASE_URL = "sqlite+aiosqlite:///./test.db"
engine = create_async_engine(DATABASE_URL, echo=True)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, class_=AsyncSession)

@pytest.fixture
async def override_get_db():
    async with TestingSessionLocal() as testing_session:
        yield testing_session

@pytest.fixture
def app():
    fastapi_app.dependency_overrides[get_session_data] = override_get_db
    yield fastapi_app

@pytest.mark.asyncio
async def test_create_session(app: FastAPI):
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.post("/sessions/")
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["session_id"] is not None
        assert "accessed_at" in data

@pytest.mark.asyncio
async def test_get_session(app: FastAPI):
    # First, create a session to ensure there is something to retrieve
    async with AsyncClient(app=app, base_url="http://test") as ac:
        create_response = await ac.post("/sessions/")
        created_session_id = create_response.json()["session_id"]

    # Now, attempt to retrieve the session we just created
    async with AsyncClient(app=app, base_url="http://test") as ac:
        get_response = await ac.get(f"/sessions/{created_session_id}")
        assert get_response.status_code == status.HTTP_200_OK
        data = get_response.json()
        assert data["session_id"] == created_session_id
        assert "accessed_at" in data

@pytest.mark.asyncio
async def test_session_not_found(app: FastAPI):
    non_existent_session_id = "non-existent-session-id"
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.get(f"/sessions/{non_existent_session_id}")
        assert response.status_code == status.HTTP_404_NOT_FOUND