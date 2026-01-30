"""
Stakeholder Discount Agent
Applies global stakeholder-driven discounts (percent/flat) across SKUs/categories/brands/sitewide.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import List, Dict, Any, Optional

from sqlalchemy.orm import Session

from db__conn.session import get_db
from prsnl_discount.prsnl_schema import Product, StakeholderDiscount


@dataclass
class DiscountQuote:
    subtotal: float
    discount_total: float
    final_total: float
    applied: List[Dict[str, Any]]


class StakeholderDiscountAgent:
    def __init__(self):
        self.db: Session = next(get_db())

    # --- Helpers ---
    def _now(self) -> datetime:
        return datetime.utcnow()

    def _price_cart(self, cart_items: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Price cart items (now with standard P001 SKU format)"""
        enriched = []
        for item in cart_items:
            sku = item.get("sku")
            qty = int(item.get("quantity", 1) or 1)
            product = self.db.query(Product).filter(Product.sku == sku).first()
            if not product:
                continue
            line_total = float(product.price) * qty
            enriched.append({
                "sku": product.sku,
                "name": product.name,
                "brand": product.brand,
                "category": product.category,
                "unit_price": float(product.price),
                "quantity": qty,
                "line_total": line_total,
            })
        return {"items": enriched, "subtotal": sum(i["line_total"] for i in enriched)}

    def _rule_active(self, rule: StakeholderDiscount) -> bool:
        now = self._now()
        if not rule.active:
            return False
        if rule.start_at and rule.start_at > now:
            return False
        if rule.end_at and rule.end_at < now:
            return False
        return True

    def _match_scope(self, item: Dict[str, Any], rule: StakeholderDiscount) -> bool:
        scope_type = (rule.scope_type or "sitewide").lower()
        if scope_type == "sitewide":
            return True
        values = (rule.scope_value or "").replace("|", ",").split(",")
        values = [v.strip() for v in values if v.strip()]
        if not values:
            return False
        if scope_type == "sku":
            return item.get("sku") in values
        if scope_type == "category":
            return item.get("category") in values
        if scope_type == "brand":
            return (item.get("brand") or "") in values
        return False

    # --- Public API ---
    def list_rules(self) -> List[StakeholderDiscount]:
        return self.db.query(StakeholderDiscount).all()

    def create_rule(self, payload: Dict[str, Any]) -> StakeholderDiscount:
        rule = StakeholderDiscount(**payload)
        self.db.add(rule)
        self.db.commit()
        self.db.refresh(rule)
        return rule

    def update_rule(self, rule_id: int, patch: Dict[str, Any]) -> Optional[StakeholderDiscount]:
        rule = self.db.query(StakeholderDiscount).filter(StakeholderDiscount.discount_id == rule_id).first()
        if not rule:
            return None
        for k, v in patch.items():
            if hasattr(rule, k):
                setattr(rule, k, v)
        self.db.commit()
        self.db.refresh(rule)
        return rule

    def archive_rule(self, rule_id: int) -> bool:
        updated = self.db.query(StakeholderDiscount).filter(StakeholderDiscount.discount_id == rule_id).update({"active": False})
        self.db.commit()
        return updated > 0

    def get_available_discounts(self, cart_items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Get list of available stakeholder discounts with calculated amounts"""
        priced = self._price_cart(cart_items)
        items = priced["items"]
        subtotal = float(priced["subtotal"])
        if not items:
            return []

        rules = [r for r in self.db.query(StakeholderDiscount).all() if self._rule_active(r)]
        available = []

        for rule in rules:
            eligible_items = [i for i in items if self._match_scope(i, rule)]
            if not eligible_items:
                continue
            rule_subtotal = sum(i["line_total"] for i in eligible_items)
            if rule.min_cart_value and rule_subtotal < rule.min_cart_value:
                continue

            amt = 0.0
            if rule.rule_type == "percent":
                amt = rule_subtotal * float(rule.value)
            elif rule.rule_type == "flat":
                amt = float(rule.value)
            if rule.max_discount is not None:
                amt = min(amt, float(rule.max_discount))
            amt = round(amt, 2)
            if amt <= 0:
                continue

            available.append({
                "id": rule.discount_id,
                "type": "stakeholder",
                "name": rule.name,
                "scope": rule.scope_type,
                "rule_type": rule.rule_type,
                "value": rule.value,
                "discount_amount": amt,
                "description": f"{rule.name} - Save ₹{amt:.2f}"
            })

        return available

    def apply_discounts(self, cart_items: List[Dict[str, Any]], selected_rule_id: Optional[int] = None) -> DiscountQuote:
        priced = self._price_cart(cart_items)
        items = priced["items"]
        subtotal = float(priced["subtotal"])
        if not items:
            return DiscountQuote(subtotal=0.0, discount_total=0.0, final_total=0.0, applied=[])

        # If specific rule selected, apply only that one
        if selected_rule_id:
            rules = [r for r in self.db.query(StakeholderDiscount).filter(
                StakeholderDiscount.discount_id == selected_rule_id
            ).all() if self._rule_active(r)]
        else:
            rules = [r for r in self.db.query(StakeholderDiscount).all() if self._rule_active(r)]
        
        applied: List[Dict[str, Any]] = []
        total_discount = 0.0

        for rule in rules:
            eligible_items = [i for i in items if self._match_scope(i, rule)]
            if not eligible_items:
                continue
            rule_subtotal = sum(i["line_total"] for i in eligible_items)
            if rule.min_cart_value and rule_subtotal < rule.min_cart_value:
                continue

            amt = 0.0
            if rule.rule_type == "percent":
                amt = rule_subtotal * float(rule.value)
            elif rule.rule_type == "flat":
                amt = float(rule.value)
            if rule.max_discount is not None:
                amt = min(amt, float(rule.max_discount))
            amt = round(amt, 2)
            if amt <= 0:
                continue
            total_discount += amt
            applied.append({
                "source": "stakeholder",
                "rule_id": rule.discount_id,
                "name": rule.name,
                "scope": rule.scope_type,
                "amount": amt,
                "rule_type": rule.rule_type,
                "value": rule.value,
            })
            # If specific rule selected, apply only one
            if selected_rule_id:
                break

        final_total = max(0.0, round(subtotal - total_discount, 2))
        return DiscountQuote(
            subtotal=round(subtotal, 2),
            discount_total=round(total_discount, 2),
            final_total=final_total,
            applied=applied,
        )

    def close(self):
        if hasattr(self, "db"):
            self.db.close()


def main():
        agent = StakeholderDiscountAgent()
        cart = [
            {"sku": "P001", "quantity": 1},
            {"sku": "P004", "quantity": 1},
        ]
        try:
            quote = agent.apply_discounts(cart)
            # print("\n=== STAKEHOLDER DISCOUNTS ===")
            # print(f"Subtotal: ₹{quote.subtotal:.2f}")
            # for line in quote.applied:
            #     print(f"- {line['name']}: -₹{line['amount']:.2f}")
            # print(f"Total Discount: -₹{quote.discount_total:.2f}")
            # print(f"Final Total: ₹{quote.final_total:.2f}")
        finally:
            agent.close()


if __name__ == "__main__":
    main()
