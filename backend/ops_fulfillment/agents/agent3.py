from ops_fulfillment.llm import LLMClient
import logging

#logger = logging.getLogger(__name__)

class InventoryTrackingAgent:
    def __init__(self):
        self.llm = LLMClient()
    
    def reserve(self, items, product_repo):
        for item in items:
            # Use AI to decide inventory strategy
            inventory_decision = self.decide_inventory_strategy(item)
            
            # Use SKU if available, fallback to product_id
            product_identifier = item.get('sku') or item.get('product_id')
            if product_identifier:
                # Apply AI-recommended quantity (could be different from requested)
                recommended_qty = inventory_decision.get('recommended_quantity', item['quantity'])
                product_repo.reduce_stock(product_identifier, recommended_qty)
                
                #logger.info(f"📊 INVENTORY AI: Reserved {recommended_qty} units of {product_identifier}")
    
    def decide_inventory_strategy(self, item):
        """Use AI to determine optimal inventory allocation strategy"""
        try:
            product_id = item.get('sku') or item.get('product_id', 'Unknown')
            quantity = item.get('quantity', 1)
            
            prompt = f"""
            Inventory Request:
            - Product: {product_id}
            - Requested Quantity: {quantity}
            - Current Stock: 50 (simulated)
            
            Analyze this inventory request and recommend:
            1. Should we fulfill the full quantity or partial?
            2. Is this a high-demand item requiring stock alerts?
            3. Should we reserve from multiple warehouses?
            4. Any inventory optimization suggestions?
            
            Consider stock levels, demand patterns, and allocation efficiency.
            """
            
            ai_response = self.llm.ask(
                "You are an inventory optimization expert. Analyze stock requests and recommend the best allocation strategy.",
                prompt
            )
            
           ## logger.info(f"📊 INVENTORY AI DECISION: {ai_response}")
            
            # Parse AI response (in demo mode, return smart defaults)
            return self.parse_inventory_decision(ai_response, item)
            
        except Exception as e:
            #logger.exception(f"Inventory AI decision failed: {e}")
            return {"recommended_quantity": item.get('quantity', 1), "strategy": "standard"}
    
    def parse_inventory_decision(self, ai_response, item):
        """Parse AI response and return inventory decision"""
        quantity = item.get('quantity', 1)
        
        # Smart logic based on quantity (demo mode)
        if quantity > 5:
            return {
                "recommended_quantity": quantity,
                "strategy": "bulk_reserve",
                "alert": "High quantity order - monitor stock levels"
            }
        elif "PHONE" in str(item.get('sku', '')):
            return {
                "recommended_quantity": quantity,
                "strategy": "priority_reserve",
                "alert": "High-demand item - ensure availability"
            }
        else:
            return {
                "recommended_quantity": quantity,
                "strategy": "standard_reserve",
                "alert": None
            }


async def update_inventory(item):
    """Wrapper used by routes: AI-powered inventory management.

    Item can be a mapping or a pydantic model with .dict().
    """
    from types import SimpleNamespace
    from ops_fulfillment.repositories.product_repository import ProductRepository

    agent = InventoryTrackingAgent()
    repo = ProductRepository()

    payload = item if isinstance(item, dict) else item.dict()
    agent.reserve([payload], repo)

    # Return both sku and product_id for compatibility
    sku_id = payload.get("sku") or payload.get("product_id")
    quantity = payload.get("quantity")

    return SimpleNamespace(sku_id=sku_id, quantity=quantity)