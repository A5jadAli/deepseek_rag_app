from fastapi import APIRouter, HTTPException, status
from uuid import uuid4
from typing import List
from models import SessionData, SessionHistory
from session_manager import SessionManager

router = APIRouter()

session_manager = SessionManager()

@router.post("/sessions/", response_model=SessionData, status_code=status.HTTP_201_CREATED)
async def create_session():
    """
    Create a new session and return its details.
    """
    session_id = str(uuid4())
    session_data = session_manager.create_session(session_id)
    if not session_data:
        raise HTTPException(status_code=500, detail="Failed to create a new session.")
    return session_data

@router.get("/sessions/{session_id}", response_model=SessionData)
async def get_session(session_id: str):
    """
    Retrieve a session's details by its session_id.
    """
    session_data = session_manager.get_session(session_id)
    if not session_data:
        raise HTTPException(status_code=404, detail="Session not found.")
    return session_data

@router.delete("/sessions/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_session(session_id: str):
    """
    Delete a session by its session_id.
    """
    success = session_manager.delete_session(session_id)
    if not success:
        raise HTTPException(status_code=404, detail="Session not found.")
    return {"detail": "Session deleted successfully."}

@router.get("/sessions/{session_id}/history", response_model=List[SessionHistory])
async def get_session_history(session_id: str):
    """
    Retrieve the history of a session by its session_id.
    """
    history = session_manager.get_session_history(session_id)
    if history is None:
        raise HTTPException(status_code=404, detail="Session not found.")
    return history

@router.post("/sessions/{session_id}/history", response_model=SessionHistory, status_code=status.HTTP_201_CREATED)
async def add_session_history(session_id: str, session_history: SessionHistory):
    """
    Add a new entry to a session's history.
    """
    updated_history = session_manager.add_session_history(session_id, session_history)
    if updated_history is None:
        raise HTTPException(status_code=404, detail="Session not found.")
    return updated_history