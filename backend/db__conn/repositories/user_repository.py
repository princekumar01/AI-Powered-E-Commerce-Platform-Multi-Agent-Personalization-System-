"""
User repository for database operations.
"""
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
from prsnl_discount.prsnl_schema import User
from db__conn.repositories.base_repository import BaseRepository


class UserRepository(BaseRepository[User]):
    """Repository for User entity."""
    
    def __init__(self, session: Session):
        super().__init__(User, session)
    
    def get_by_id(self, user_id: int) -> Optional[User]:
        """Get user by user_id (overrides base implementation)."""
        return self.session.query(User).filter(User.user_id == user_id).first()
    
    def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email."""
        return self.session.query(User).filter(User.email == email).first()
    
    def update_loyalty_tier(self, user_id: int, tier: str, actor: Optional[str] = None) -> Optional[User]:
        """Update user loyalty tier."""
        user = self.get_by_id(user_id)
        if not user:
            return None
        
        old_tier = user.loyalty_tier
        user.loyalty_tier = tier
        self.session.commit()
        self.session.refresh(user)
        
        self._log_audit(
            action="update_loyalty_tier",
            entity_type="users",
            entity_id=str(user_id),
            actor=actor,
            payload_summary={"old_tier": old_tier, "new_tier": tier}
        )
        
        return user
    
    def increment_total_spent(self, user_id: int, amount: float, actor: Optional[str] = None) -> Optional[User]:
        """Increment user's total spent amount."""
        user = self.get_by_id(user_id)
        if not user:
            return None
        
        old_total = user.total_spent
        user.total_spent += amount
        self.session.commit()
        self.session.refresh(user)
        
        self._log_audit(
            action="increment_total_spent",
            entity_type="users",
            entity_id=str(user_id),
            actor=actor,
            payload_summary={"old_total": old_total, "new_total": user.total_spent, "amount": amount}
        )
        
        return user
    
    def to_dict(self, user: User) -> Dict[str, Any]:
        """Convert user to dictionary."""
        return {
            "id": user.user_id,
            "email": user.email,
            "name": user.name,
            "loyalty_tier": user.loyalty_tier,
            "total_spent": float(user.total_spent),
            "created_at": user.created_at.isoformat() if user.created_at else None,
            "updated_at": user.updated_at.isoformat() if user.updated_at else None,
        }
