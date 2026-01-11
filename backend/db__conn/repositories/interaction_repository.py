"""
User interaction and purchase repositories.
"""
from typing import List, Optional, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import desc
from prsnl_discount.prsnl_schema import UserInteraction, UserPurchase
from db__conn.repositories.base_repository import BaseRepository


class InteractionRepository(BaseRepository[UserInteraction]):
    """Repository for UserInteraction entity."""
    
    def __init__(self, session: Session):
        super().__init__(UserInteraction, session)
    
    def create_interaction(
        self,
        user_id: int,
        product_id: str,
        interaction_type: str,
        actor: Optional[str] = None
    ) -> UserInteraction:
        """Create a new user interaction."""
        data = {
            "user_id": user_id,
            "product_id": product_id,
            "interaction_type": interaction_type,
            "timestamp": datetime.utcnow()
        }
        return self.create(data, actor=actor)
    
    def get_user_history(self, user_id: int, limit: int = 50) -> List[UserInteraction]:
        """Get user's interaction history."""
        return self.session.query(UserInteraction).filter(
            UserInteraction.user_id == user_id
        ).order_by(desc(UserInteraction.timestamp)).limit(limit).all()
    
    def get_product_interactions(self, product_id: str, interaction_type: Optional[str] = None) -> List[UserInteraction]:
        """Get all interactions for a product."""
        query = self.session.query(UserInteraction).filter(UserInteraction.product_id == product_id)
        if interaction_type:
            query = query.filter(UserInteraction.interaction_type == interaction_type)
        return query.all()
    
    def get_all_for_user(self, user_id: int) -> List[UserInteraction]:
        """Get all interactions for a user."""
        return self.session.query(UserInteraction).filter(
            UserInteraction.user_id == user_id
        ).all()


class PurchaseRepository(BaseRepository[UserPurchase]):
    """Repository for UserPurchase entity."""
    
    def __init__(self, session: Session):
        super().__init__(UserPurchase, session)
    
    def create_purchase(
        self,
        user_id: int,
        product_id: str,
        quantity: int,
        price: float,
        actor: Optional[str] = None
    ) -> UserPurchase:
        """Create a new purchase record."""
        data = {
            "user_id": user_id,
            "product_id": product_id,
            "quantity": quantity,
            "price": price,
            "timestamp": datetime.utcnow()
        }
        return self.create(data, actor=actor)
    
    def get_user_purchases(self, user_id: int, limit: Optional[int] = None) -> List[UserPurchase]:
        """Get all purchases for a user."""
        query = self.session.query(UserPurchase).filter(
            UserPurchase.user_id == user_id
        ).order_by(desc(UserPurchase.timestamp))
        
        if limit:
            query = query.limit(limit)
        
        return query.all()
    
    def get_total_spent(self, user_id: int) -> float:
        """Calculate total amount spent by user."""
        purchases = self.get_user_purchases(user_id)
        return sum(p.price * p.quantity for p in purchases)
    
    def get_purchased_product_ids(self, user_id: int) -> List[str]:
        """Get list of product IDs purchased by user."""
        purchases = self.get_user_purchases(user_id)
        return list(set(p.product_id for p in purchases))
