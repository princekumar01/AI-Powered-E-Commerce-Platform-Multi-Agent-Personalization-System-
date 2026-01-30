"""
Discount Orchestrator
Combines stakeholder, payment, and loyalty discounts with stacking rules and caps.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Dict, Any, Optional

from db__conn.session import get_db
from prsnl_discount.prsnl_schema import Product
from prsnl_discount.agent6 import StakeholderDiscountAgent, DiscountQuote as StakeholderQuote
from prsnl_discount.agent4 import PaymentDiscountAgent, DiscountQuote as PaymentQuote
from prsnl_discount.agent5 import PromotionsAgent, PromotionResult


@dataclass
class CombinedQuote:
    subtotal: float
    discount_total: float
    final_total: float
    applied: List[Dict[str, Any]]
    notes: List[str]


class DiscountOrchestrator:
    GLOBAL_MAX_DISCOUNT_ABS = 6000.0
    GLOBAL_MAX_DISCOUNT_PCT = 0.30  # 30% of subtotal cap

    def __init__(self):
        self.db = next(get_db())
        self.stakeholder = StakeholderDiscountAgent()
        self.payment = PaymentDiscountAgent()
        self.loyalty = PromotionsAgent()  # existing loyalty/bonus rules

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
                "category": product.category,
                "brand": product.brand,
                "unit_price": float(product.price),
                "quantity": qty,
                "line_total": line_total,
            })
        return {"items": enriched, "subtotal": sum(i["line_total"] for i in enriched)}

    def _combine(self, base_subtotal: float, quotes: List[Dict[str, Any]]) -> CombinedQuote:
        applied = []
        total_discount = 0.0
        notes = []
        for q in quotes:
            if not q:
                continue
            total_discount += float(q.get("discount_total", 0.0))
            applied.extend(q.get("applied", []))

        # Apply global caps
        cap_pct = base_subtotal * self.GLOBAL_MAX_DISCOUNT_PCT
        cap_abs = self.GLOBAL_MAX_DISCOUNT_ABS
        max_allowed = min(cap_pct, cap_abs) if cap_pct > 0 else cap_abs
        if total_discount > max_allowed:
            notes.append(f"Global cap applied: discounted reduced from {total_discount:.2f} to {max_allowed:.2f}")
            total_discount = max_allowed

        final_total = max(0.0, round(base_subtotal - total_discount, 2))
        return CombinedQuote(
            subtotal=round(base_subtotal, 2),
            discount_total=round(total_discount, 2),
            final_total=final_total,
            applied=applied,
            notes=notes,
        )

    def list_available_discounts(self, user_id: int, cart_items: List[Dict[str, Any]], payment_method_type: Optional[str] = None) -> Dict[str, List[Dict[str, Any]]]:
        """List all available discounts for user to choose from, grouped by type"""
        available = {
            "stakeholder": [],
            "payment": [],
            "loyalty": []
        }

        # Get stakeholder discounts
        available["stakeholder"] = self.stakeholder.get_available_discounts(cart_items)

        # Get payment discounts
        if payment_method_type:
            available["payment"] = self.payment.get_available_discounts(cart_items, payment_method_type)

        # Get loyalty discount (usually just one tier-based discount)
        priced = self._price_cart(cart_items)
        loyalty_q: PromotionResult = self.loyalty.apply_promotions(user_id, cart_items)
        if loyalty_q and loyalty_q.discount_total > 0:
            available["loyalty"] = [{
                "id": None,  # loyalty doesn't have IDs, it's tier-based
                "type": "loyalty",
                "name": "Loyalty Discount",
                "discount_amount": loyalty_q.discount_total,
                "description": f"Loyalty Discount - Save ₹{loyalty_q.discount_total:.2f}"
            }]

        return available

    def get_best_quote(self, user_id: int, cart_items: List[Dict[str, Any]], payment_method_type: Optional[str] = None, 
                      selected_discounts: Optional[Dict[str, int]] = None) -> CombinedQuote:
        priced = self._price_cart(cart_items)
        subtotal = float(priced["subtotal"])
        if subtotal <= 0:
            return CombinedQuote(subtotal=0.0, discount_total=0.0, final_total=0.0, applied=[], notes=["Empty cart"])

        # Parse selected discounts (one per type max)
        selected_stakeholder_id = None
        selected_payment_id = None
        apply_loyalty = True
        
        if selected_discounts:
            selected_stakeholder_id = selected_discounts.get("stakeholder")
            selected_payment_id = selected_discounts.get("payment")
            # If user explicitly set loyalty to False/None, don't apply it
            if "loyalty" in selected_discounts and not selected_discounts["loyalty"]:
                apply_loyalty = False

        # Collect quotes - only one per type
        stake_q: StakeholderQuote = self.stakeholder.apply_discounts(cart_items, selected_rule_id=selected_stakeholder_id)
        pay_q: Optional[PaymentQuote] = None
        if payment_method_type:
            pay_q = self.payment.apply_discounts(cart_items, payment_method_type, selected_offer_id=selected_payment_id)
        loyalty_q: Optional[PromotionResult] = None
        if apply_loyalty:
            loyalty_q = self.loyalty.apply_promotions(user_id, cart_items)

        # Convert to dict for combining
        quotes_dicts: List[Dict[str, Any]] = []
        if stake_q and stake_q.discount_total > 0:
            quotes_dicts.append({"discount_total": stake_q.discount_total, "applied": stake_q.applied})
        if pay_q and pay_q.discount_total > 0:
            quotes_dicts.append({"discount_total": pay_q.discount_total, "applied": pay_q.applied})
        if loyalty_q and loyalty_q.discount_total > 0:
            quotes_dicts.append({"discount_total": loyalty_q.discount_total, "applied": loyalty_q.applied})

        combined = self._combine(base_subtotal=subtotal, quotes=quotes_dicts)
        return combined

    def close(self):
        for agent in (self.stakeholder, self.payment, self.loyalty):
            if hasattr(agent, "close"):
                agent.close()
        if hasattr(self, "db"):
            self.db.close()


def main():
    cart = [
        {"sku": "P001", "quantity": 1},
        {"sku": "P004", "quantity": 1},
        {"sku": "P010", "quantity": 1},
    ]
    orchestrator = DiscountOrchestrator()
    try:
        # Step 1: Show available discounts
        #print("\n=== AVAILABLE DISCOUNTS ===")
        available = orchestrator.list_available_discounts(user_id=1, cart_items=cart, payment_method_type="card")
        
        #for disc_type, discounts in available.items():
            # if discounts:
            #     #print(f"\n{disc_type.upper()} Discounts (choose ONE):")
            #     for disc in discounts:
            #         print(f"  ID: {disc.get('id')} - {disc.get('description')}")
        
        # Step 2: Apply with user selection (example: selecting first of each type)
        selected = {}
        if available["stakeholder"]:
            selected["stakeholder"] = available["stakeholder"][0]["id"]
        if available["payment"]:
            selected["payment"] = available["payment"][0]["id"]
        if available["loyalty"]:
            selected["loyalty"] = True
        
        #print(f"\n=== APPLYING SELECTED DISCOUNTS ===")
        #print(f"Selected: {selected}")
        
        quote = orchestrator.get_best_quote(user_id=1, cart_items=cart, payment_method_type="card", selected_discounts=selected)
        # print("\n=== FINAL DISCOUNT SUMMARY ===")
        # print(f"Subtotal: ₹{quote.subtotal:.2f}")
        for line in quote.applied:
            name = line.get("name") or line.get("source")
            amt = line.get("amount", 0.0)
            #print(f"- {name}: -₹{amt:.2f}")
        # if quote.notes:
        #     #print("Notes:")
        #     for n in quote.notes:
        #         print(f"  - {n}")
        # print(f"Total Discount: -₹{quote.discount_total:.2f}")
        # print(f"Final Total: ₹{quote.final_total:.2f}")
    finally:
        orchestrator.close()


if __name__ == "__main__":
    main()
