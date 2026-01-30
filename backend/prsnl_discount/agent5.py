"""
Promotions Agent - Applies simple business rules to a cart

Agent 3: Promotions and Discounts
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Dict, Any

from sqlalchemy.orm import Session

from db__conn.session import get_db
from prsnl_discount.prsnl_schema import User, Product


@dataclass
class PromotionResult:
    subtotal: float
    discount_total: float
    final_total: float
    applied: List[Dict[str, Any]]


class PromotionsAgent:
	"""
	Minimal promotions engine with a few example rules:
	- Loyalty tier percent off (bronze/silver/gold)
	- Extra discount for electronics carts above a threshold
	- Flat discount for 3+ items in cart
	- Hard cap on total discount
	"""

	LOYALTY_DISCOUNTS = {
		"gold": 0.15,
		"silver": 0.10,
		"bronze": 0.05,
	}

	ELECTRONICS_THRESHOLD = 15000.0
	ELECTRONICS_EXTRA = 0.05
	CART_SIZE_FLAT_OFF = 500.0
	MAX_DISCOUNT_CAP = 5000.0

	def __init__(self):
		self.db: Session = next(get_db())

	def _get_product(self, sku: str) -> Product | None:
		"""Get product by SKU (now supports P001 format directly)"""
		return self.db.query(Product).filter(Product.sku == sku).first()

	def _get_user(self, user_id: int) -> User | None:
		return self.db.query(User).filter(User.user_id == user_id).first()

	def price_cart(self, cart_items: List[Dict[str, Any]]) -> Dict[str, Any]:
		"""
		Compute line totals for a list of items: [{sku, quantity}].
		Returns an enriched list with name, price, line_total.
		"""
		enriched = []
		for item in cart_items:
			sku = item.get("sku")
			qty = int(item.get("quantity", 1) or 1)
			p = self._get_product(sku)
			if not p:
				continue
			line_total = float(p.price) * qty
			enriched.append({
				"sku": p.sku,
				"name": p.name,
				"category": p.category,
				"unit_price": float(p.price),
				"quantity": qty,
				"line_total": line_total,
			})
		return {
			"items": enriched,
			"subtotal": sum(i["line_total"] for i in enriched)
		}

	def apply_promotions(self, user_id: int, cart_items: List[Dict[str, Any]]) -> PromotionResult:
		user = self._get_user(user_id)
		priced = self.price_cart(cart_items)
		items = priced["items"]
		subtotal = float(priced["subtotal"]) if items else 0.0

		applied: List[Dict[str, Any]] = []
		discount_total = 0.0

		if not items or subtotal <= 0:
			return PromotionResult(subtotal=0.0, discount_total=0.0, final_total=0.0, applied=[])

		# Rule 1: Loyalty tier percentage
		if user:
			tier = (user.loyalty_tier or "bronze").lower()
			pct = self.LOYALTY_DISCOUNTS.get(tier, 0.0)
			if pct > 0:
				amount = round(subtotal * pct, 2)
				applied.append({"name": f"Loyalty ({tier.title()})", "type": "percent", "value": pct, "amount": amount})
				discount_total += amount

		# Rule 2: Electronics threshold extra percent
		has_electronics = any(i["category"].lower() == "electronics" for i in items)
		if has_electronics and subtotal >= self.ELECTRONICS_THRESHOLD:
			amount = round(subtotal * self.ELECTRONICS_EXTRA, 2)
			applied.append({"name": "Electronics Cart Bonus", "type": "percent", "value": self.ELECTRONICS_EXTRA, "amount": amount})
			discount_total += amount

		# Rule 3: Cart size flat off
		total_qty = sum(i["quantity"] for i in items)
		if total_qty >= 3:
			amount = self.CART_SIZE_FLAT_OFF
			applied.append({"name": "3+ Items Bonus", "type": "flat", "value": amount, "amount": amount})
			discount_total += amount

		# Cap discounts
		if discount_total > self.MAX_DISCOUNT_CAP:
			applied.append({"name": "Discount Cap Applied", "type": "cap", "value": self.MAX_DISCOUNT_CAP, "amount": discount_total - self.MAX_DISCOUNT_CAP})
			discount_total = self.MAX_DISCOUNT_CAP

		final_total = max(0.0, round(subtotal - discount_total, 2))

		return PromotionResult(
			subtotal=round(subtotal, 2),
			discount_total=round(discount_total, 2),
			final_total=final_total,
			applied=applied,
		)

	def close(self):
		if hasattr(self, "db"):
			self.db.close()


def main():
	# Example cart
	cart = [
		{"sku": "P001", "quantity": 1},
		{"sku": "P004", "quantity": 1},
		{"sku": "P010", "quantity": 1},
	]

	agent = PromotionsAgent()
	try:
		result = agent.apply_promotions(user_id=1, cart_items=cart)
		#print("\n=== PROMOTIONS SUMMARY ===")
		#print(f"Subtotal: ₹{result.subtotal:.2f}")
		for promo in result.applied:
			name = promo.get("name")
			amount = promo.get("amount", 0.0)
			#print(f"- {name}: -₹{amount:.2f}")
		#print(f"Discount Total: -₹{result.discount_total:.2f}")
		#print(f"Final Total: ₹{result.final_total:.2f}")
	finally:
		agent.close()


if __name__ == "__main__":
	main()

