"""
Search history repository.
"""
from typing import List, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import desc
from prsnl_discount.prsnl_schema import UserSearchHistory
from db__conn.repositories.base_repository import BaseRepository


class SearchHistoryRepository(BaseRepository[UserSearchHistory]):
    """Repository for UserSearchHistory entity."""
    
    def __init__(self, session: Session):
        super().__init__(UserSearchHistory, session)
    
    def record_search(self, user_id: int, search_text: str, actor: Optional[str] = None) -> UserSearchHistory:
        """Record or update a user search query."""
        # Check if search text already exists for this user
        existing = self.session.query(UserSearchHistory).filter(
            UserSearchHistory.user_id == user_id,
            UserSearchHistory.search_text == search_text
        ).first()
        
        if existing:
            # Increment count and update timestamp
            existing.search_count += 1
            existing.last_searched_at = datetime.utcnow()
            self.session.commit()
            self.session.refresh(existing)
            
            self._log_audit(
                action="update_search_count",
                entity_type="user_search_history",
                entity_id=str(existing.id),
                actor=actor,
                payload_summary={"search_text": search_text, "count": existing.search_count}
            )
            
            return existing
        else:
            # Create new search record
            data = {
                "user_id": user_id,
                "search_text": search_text,
                "search_count": 1,
                "last_searched_at": datetime.utcnow()
            }
            return self.create(data, actor=actor)
    
    def get_user_searches(self, user_id: int, limit: int = 20) -> List[UserSearchHistory]:
        """Get recent searches for a user."""
        return self.session.query(UserSearchHistory).filter(
            UserSearchHistory.user_id == user_id
        ).order_by(desc(UserSearchHistory.last_searched_at)).limit(limit).all()
    
    def get_popular_searches(self, limit: int = 10) -> List[UserSearchHistory]:
        """Get most popular search queries across all users."""
        return self.session.query(UserSearchHistory).order_by(
            desc(UserSearchHistory.search_count)
        ).limit(limit).all()
