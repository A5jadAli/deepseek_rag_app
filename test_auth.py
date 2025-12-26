import pytest
from httpx import AsyncClient
from fastapi import FastAPI, status
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from app import app  # Assuming the FastAPI app is initialized in app.py
from models import Base, User  # Assuming User model is defined in models.py
from dependencies import get_db
from auth import get_password_hash

DATABASE_URL = "sqlite:///./test_database.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture
async def client():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac

@pytest.fixture
def test_user(db_session):
    user_data = {"username": "testuser", "email": "test@example.com", "password": "password123"}
    user_data["hashed_password"] = get_password_hash(user_data["password"])
    del user_data["password"]
    db_user = User(**user_data)
    db_session.add(db_user)
    db_session.commit()
    db_session.refresh(db_user)
    return db_user

@pytest.mark.asyncio
async def test_register_user(client: AsyncClient):
    response = await client.post(
        "/register",
        json={"username": "newuser", "email": "newuser@example.com", "password": "newpassword123"},
    )
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["username"] == "newuser"
    assert "id" in data

@pytest.mark.asyncio
async def test_login_user(client: AsyncClient, test_user):
    response = await client.post(
        "/login",
        data={"username": "testuser", "password": "password123"},
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

@pytest.mark.asyncio
async def test_failed_login(client: AsyncClient):
    response = await client.post(
        "/login",
        data={"username": "wronguser", "password": "wrongpassword"},
    )
    assert response.status_code == status.HTTP_401_UNAUTHORIZED

@pytest.mark.asyncio
async def test_secure_endpoint_unauthorized(client: AsyncClient):
    response = await client.get("/secure-endpoint")
    assert response.status_code == status.HTTP_401_UNAUTHORIZED

@pytest.mark.asyncio
async def test_secure_endpoint_authorized(client: AsyncClient, test_user):
    login_response = await client.post(
        "/login",
        data={"username": "testuser", "password": "password123"},
    )
    token = login_response.json()["access_token"]
    response = await client.get(
        "/secure-endpoint",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == status.HTTP_200_OK