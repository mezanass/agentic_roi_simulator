"""Session store for KPI calculation follow-up requests"""
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import uuid

SESSION_EXPIRY_HOURS = 2


class SessionStore:
    """
    In-memory session store for simulation context.
    Sessions expire after 2 hours of inactivity.
    """
    
    _sessions: Dict[str, Dict[str, Any]] = {}
    
    @classmethod
    def save_context(
        cls,
        validated_inputs: Dict[str, Any],
        calculations: Dict[str, Any],
        pending_kpis: List[Dict[str, Any]],
        initial_report: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Save simulation context and return session_id.
        
        Args:
            validated_inputs: The validated user inputs (U1-U21, D1.1, etc.)
            calculations: The calculated metrics (financial, workforce, domain)
            pending_kpis: List of KPIs that couldn't be calculated
            initial_report: Pre-calculated report data (summary, recs, etc.)
            
        Returns:
            session_id: UUID string to reference this session
        """
        session_id = str(uuid.uuid4())
        cls._sessions[session_id] = {
            "validated_inputs": validated_inputs,
            "calculations": calculations,
            "pending_kpis": pending_kpis,
            "initial_report": initial_report,
            "created_at": datetime.utcnow()
        }
        
        # Cleanup expired sessions while we're here
        cls._cleanup_expired()
        
        return session_id
    
    @classmethod
    def get_context(cls, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve session context if it exists and hasn't expired.
        
        Args:
            session_id: The UUID string from a previous save_context call
            
        Returns:
            Session context dict or None if not found/expired
        """
        session = cls._sessions.get(session_id)
        if not session:
            return None
            
        # Check expiry
        expiry_time = session["created_at"] + timedelta(hours=SESSION_EXPIRY_HOURS)
        if datetime.utcnow() > expiry_time:
            # Session expired, remove it
            del cls._sessions[session_id]
            return None
            
        return session
    
    @classmethod
    def delete_session(cls, session_id: str) -> bool:
        """Delete a session after successful calculation."""
        if session_id in cls._sessions:
            del cls._sessions[session_id]
            return True
        return False
    
    @classmethod
    def _cleanup_expired(cls) -> None:
        """Remove all expired sessions."""
        now = datetime.utcnow()
        expired = [
            sid for sid, data in cls._sessions.items()
            if now > data["created_at"] + timedelta(hours=SESSION_EXPIRY_HOURS)
        ]
        for sid in expired:
            del cls._sessions[sid]
