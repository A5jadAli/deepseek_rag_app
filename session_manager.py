import uuid
from datetime import datetime
from typing import Dict, List

from models import SessionHistory, SessionData

class SessionManager:
    """
    Manages session creation, retrieval, and history tracking.
    """
    def __init__(self):
        self.sessions: Dict[str, SessionData] = {}

    def create_session(self) -> str:
        """
        Creates a new session with a unique session_id.

        Returns:
            str: A unique session_id.
        """
        session_id = str(uuid.uuid4())
        self.sessions[session_id] = SessionData(session_id=session_id, history=[])
        return session_id

    def get_session(self, session_id: str) -> SessionData:
        """
        Retrieves session data by session_id.

        Args:
            session_id (str): The unique identifier for the session.

        Returns:
            SessionData: The session data associated with the session_id.

        Raises:
            ValueError: If the session_id does not exist.
        """
        if session_id not in self.sessions:
            raise ValueError(f"Session ID {session_id} not found.")
        return self.sessions[session_id]

    def add_history(self, session_id: str, action: str) -> None:
        """
        Adds an action to the session's history.

        Args:
            session_id (str): The unique identifier for the session.
            action (str): Description of the action performed.

        Raises:
            ValueError: If the session_id does not exist.
        """
        if session_id not in self.sessions:
            raise ValueError(f"Session ID {session_id} not found.")
        self.sessions[session_id].history.append(SessionHistory(accessed_at=datetime.now(), action=action))

    def get_history(self, session_id: str) -> List[SessionHistory]:
        """
        Retrieves the history for a given session.

        Args:
            session_id (str): The unique identifier for the session.

        Returns:
            List[SessionHistory]: A list of session history records.

        Raises:
            ValueError: If the session_id does not exist.
        """
        if session_id not in self.sessions:
            raise ValueError(f"Session ID {session_id} not found.")
        return self.sessions[session_id].history