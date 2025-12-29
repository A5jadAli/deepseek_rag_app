from typing import List, Optional
from pydantic import BaseModel, Field, UUID4
from datetime import datetime

class SessionHistory(BaseModel):
    """
    Pydantic model representing a session's history.
    """
    accessed_at: datetime = Field(default_factory=datetime.now, description="Timestamp of when the session was accessed")
    action: str = Field(..., description="Description of the action performed during the session")

class SessionData(BaseModel):
    """
    Pydantic model for storing session data.
    """
    session_id: UUID4 = Field(..., description="Unique identifier for the session")
    user_id: UUID4 = Field(..., description="Unique identifier for the user")
    created_at: datetime = Field(default_factory=datetime.now, description="Timestamp of when the session was created")
    last_accessed: datetime = Field(default_factory=datetime.now, description="Timestamp of the last access in the session")
    history: List[SessionHistory] = Field(default_factory=list, description="List of session history records")

class SessionCreate(BaseModel):
    """
    Pydantic model for creating a new session.
    """
    user_id: UUID4 = Field(..., description="Unique identifier for the user")

class SessionUpdate(BaseModel):
    """
    Pydantic model for updating session data.
    """
    last_accessed: Optional[datetime] = Field(None, description="Timestamp of the last access in the session")
    history: Optional[List[SessionHistory]] = Field(None, description="List of new session history records to be added")