"""
Discount and offer repositories.
"""
from typing import List, Optional, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session
from prsnl_discount.prsnl_schema import StakeholderDiscount, PaymentOffer
from db__conn.repositories.base_repository import BaseRepository


class StakeholderDiscountRepository(BaseRepository[StakeholderDiscount]):
    """Repository for StakeholderDiscount entity."""
    
    def __init__(self, session: Session):
        super().__init__(StakeholderDiscount, session)
    
    def get_by_id(self, rule_id: int) -> Optional[StakeholderDiscount]:
        """Get discount rule by discount_id (overrides base implementation)."""
        return self.session.query(StakeholderDiscount).filter(StakeholderDiscount.discount_id == rule_id).first()
    
    def get_active_rules(self) -> List[StakeholderDiscount]:
        """Get all active discount rules."""
        now = datetime.utcnow()
        return self.session.query(StakeholderDiscount).filter(
            StakeholderDiscount.active == True
        ).all()
    
    def archive_rule(self, rule_id: int, actor: Optional[str] = None) -> bool:
        """Archive (deactivate) a discount rule."""
        rule = self.get_by_id(rule_id)
        if not rule:
            return False
        
        rule.active = False
        self.session.commit()
        
        self._log_audit(
            action="archive",
            entity_type="stakeholder_discounts",
            entity_id=str(rule_id),
            actor=actor
        )
        
        return True
    
    def get_by_scope(self, scope_type: str) -> List[StakeholderDiscount]:
        """Get rules by scope type (sitewide, sku, category, brand)."""
        return self.session.query(StakeholderDiscount).filter(
            StakeholderDiscount.scope_type == scope_type,
            StakeholderDiscount.active == True
        ).all()


class PaymentOfferRepository(BaseRepository[PaymentOffer]):
    """Repository for PaymentOffer entity."""
    
    def __init__(self, session: Session):
        super().__init__(PaymentOffer, session)
    
    def get_by_id(self, offer_id: int) -> Optional[PaymentOffer]:
        """Get payment offer by payment_offers_id (overrides base implementation)."""
        return self.session.query(PaymentOffer).filter(PaymentOffer.payment_offers_id == offer_id).first()
    
    def get_active_offers(self, method_type: Optional[str] = None) -> List[PaymentOffer]:
        """Get all active payment offers, optionally filtered by method type."""
        now = datetime.utcnow()
        query = self.session.query(PaymentOffer).filter(PaymentOffer.active == True)
        
        if method_type:
            query = query.filter(PaymentOffer.method_type == method_type)
        
        return query.all()
    
    def get_by_method_type(self, method_type: str) -> List[PaymentOffer]:
        """Get offers for a specific payment method."""
        return self.get_active_offers(method_type)
    
    def archive_offer(self, offer_id: int, actor: Optional[str] = None) -> bool:
        """Archive (deactivate) a payment offer."""
        offer = self.get_by_id(offer_id)
        if not offer:
            return False
        
        offer.active = False
        self.session.commit()
        
        self._log_audit(
            action="archive",
            entity_type="payment_offers",
            entity_id=str(offer_id),
            actor=actor
        )
        
        return True
