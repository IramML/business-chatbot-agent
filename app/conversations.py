from datetime import datetime
from typing import Optional, List
from dataclasses import dataclass
from sqlalchemy import text
from app.database import get_session

@dataclass
class Conversation:
    id: Optional[int] = None
    started_at: Optional[datetime] = None
    escalated: bool = False
    notes: Optional[str] = None
    
    def __post_init__(self):
        if self.started_at is None:
            self.started_at = datetime.now()

    def escalate(self, reason: str) -> None:
        self.escalated = True
        if self.notes:
            self.notes += f"\n[ESCALATED] {reason}"
        else:
            self.notes = f"[ESCALATED] {reason}"

    def add_note(self, note: str) -> None:
        if self.notes:
            self.notes += f"\n{note}"
        else:
            self.notes = note

class ConversationRepository:
    
    def create(self, notes: Optional[str] = None) -> Conversation:
        with get_session() as session:
            result = session.execute(
                text("INSERT INTO conversations (notes, escalated) VALUES (:notes, :escalated)"),
                {"notes": notes, "escalated": False}
            )
            session.commit()
            
            return Conversation(
                id=result.lastrowid,
                started_at=datetime.now(),
                escalated=False,
                notes=notes
            )
    
    def get(self, conversation_id: int) -> Optional[Conversation]:
        with get_session() as session:
            result = session.execute(
                text("SELECT id, started_at, escalated, notes FROM conversations WHERE id = :id"),
                {"id": conversation_id}
            ).fetchone()
            
            if not result:
                return None
            
            return Conversation(
                id=result.id,
                started_at=result.started_at,
                escalated=bool(result.escalated),
                notes=result.notes
            )
    
    def update(self, conversation: Conversation) -> bool:
        if not conversation.id:
            return False
        
        with get_session() as session:
            result = session.execute(
                text("UPDATE conversations SET escalated = :escalated, notes = :notes WHERE id = :id"),
                {"escalated": conversation.escalated, "notes": conversation.notes, "id": conversation.id}
            )
            session.commit()
            return result.rowcount > 0
    
    def get_escalated(self) -> List[Conversation]:
        with get_session() as session:
            results = session.execute(
                text("SELECT id, started_at, escalated, notes FROM conversations WHERE escalated = TRUE ORDER BY started_at DESC")
            ).fetchall()
            
            return [
                Conversation(id=row.id, started_at=row.started_at, escalated=bool(row.escalated), notes=row.notes)
                for row in results
            ]
    
    def escalate(self, conversation_id: int, reason: str) -> bool:
        conversation = self.get(conversation_id)
        if not conversation:
            return False
        
        conversation.escalate(reason)
        return self.update(conversation)