"""
Payment Discount Agent
Applies method-type payment offers (card/upi/wallet) with percent/flat discounts.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import List, Dict, Any

from sqlalchemy.orm import Session

from db__conn.session import get_db
from prsnl_discount.prsnl_schema import Product, PaymentOffer


@dataclass
class DiscountQuote:
    subtotal: float
    discount_total: float
    final_total: float
    applied: List[Dict[str, Any]]


class PaymentDiscountAgent:
    def __init__(self):
        self.db: Session = next(get_db())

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

    def _offer_active(self, offer: PaymentOffer) -> bool:
        now = self._now()
        if not offer.active:
            return False
        if offer.start_at and offer.start_at > now:
            return False
        if offer.end_at and offer.end_at < now:
            return False
        return True

    def list_offers(self, method_type: str | None = None) -> List[PaymentOffer]:
        q = self.db.query(PaymentOffer)
        if method_type:
            q = q.filter(PaymentOffer.method_type == method_type)
        return q.all()

    def get_available_discounts(self, cart_items: List[Dict[str, Any]], method_type: str) -> List[Dict[str, Any]]:
        """Get list of available payment discounts with calculated amounts"""
        priced = self._price_cart(cart_items)
        subtotal = float(priced["subtotal"])
        if subtotal <= 0:
            return []

        offers = [o for o in self.list_offers(method_type) if self._offer_active(o)]
        available = []

        for offer in offers:
            if offer.min_cart_value and subtotal < offer.min_cart_value:
                continue
            amt = 0.0
            if offer.offer_type == "percent":
                amt = subtotal * float(offer.value)
            elif offer.offer_type == "flat":
                amt = float(offer.value)
            if offer.max_discount is not None:
                amt = min(amt, float(offer.max_discount))
            amt = round(amt, 2)
            if amt <= 0:
                continue

            available.append({
                "id": offer.payment_offers_id,
                "type": "payment",
                "name": offer.name,
                "method_type": offer.method_type,
                "offer_type": offer.offer_type,
                "value": offer.value,
                "discount_amount": amt,
                "description": f"{offer.name} - Save ₹{amt:.2f}"
            })

        return available

    def apply_discounts(self, cart_items: List[Dict[str, Any]], method_type: str, selected_offer_id: int | None = None) -> DiscountQuote:
        priced = self._price_cart(cart_items)
        items = priced["items"]
        subtotal = float(priced["subtotal"])
        if not items or subtotal <= 0:
            return DiscountQuote(subtotal=0.0, discount_total=0.0, final_total=0.0, applied=[])

        # If specific offer selected, apply only that one
        if selected_offer_id:
            offers = [o for o in self.db.query(PaymentOffer).filter(
                PaymentOffer.payment_offers_id == selected_offer_id,
                PaymentOffer.method_type == method_type
            ).all() if self._offer_active(o)]
        else:
            offers = [o for o in self.list_offers(method_type) if self._offer_active(o)]
        
        applied: List[Dict[str, Any]] = []
        total_discount = 0.0

        for offer in offers:
            if offer.min_cart_value and subtotal < offer.min_cart_value:
                continue
            amt = 0.0
            if offer.offer_type == "percent":
                amt = subtotal * float(offer.value)
            elif offer.offer_type == "flat":
                amt = float(offer.value)
            if offer.max_discount is not None:
                amt = min(amt, float(offer.max_discount))
            amt = round(amt, 2)
            if amt <= 0:
                continue
            total_discount += amt
            applied.append({
                "source": "payment",
                "offer_id": offer.payment_offers_id,
                "name": offer.name,
                "method_type": offer.method_type,
                "amount": amt,
                "offer_type": offer.offer_type,
                "value": offer.value,
            })
            # If specific offer selected, apply only one
            if selected_offer_id:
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
    agent = PaymentDiscountAgent()
    cart = [
        {"sku": "P001", "quantity": 1},
        {"sku": "P004", "quantity": 1},
    ]
    try:
        quote = agent.apply_discounts(cart, method_type="card")
        #print("\n=== PAYMENT DISCOUNTS (card) ===")
        #print(f"Subtotal: ₹{quote.subtotal:.2f}")
        # for line in quote.applied:
        #     print(f"- {line['name']}: -₹{line['amount']:.2f}")
        # print(f"Total Discount: -₹{quote.discount_total:.2f}")
        # print(f"Final Total: ₹{quote.final_total:.2f}")
    finally:
        agent.close()


if __name__ == "__main__":
    main()
