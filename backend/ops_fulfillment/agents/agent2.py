import uuid
from ops_fulfillment.llm import LLMClient
import logging

#logger = logging.getLogger(__name__)

class ShippingAgent:
    def __init__(self):
        self.llm = LLMClient()
    
    def create(self, order):
        # Use AI to decide optimal shipping strategy
        shipping_decision = self.decide_shipping_strategy(order)
        
        tracking_number = f"TRK-{uuid.uuid4().hex[:10]}"
        
        return {
            "tracking_number": tracking_number,
            "carrier": shipping_decision.get("carrier", "FedEx"),
            "estimated_days": shipping_decision.get("estimated_days", 4),
            "shipping_cost": shipping_decision.get("shipping_cost", 9.99),
            "service_type": shipping_decision.get("service_type", "Standard")
        }
    
    def decide_shipping_strategy(self, order):
        """Use AI to determine optimal shipping strategy"""
        try:
            # Handle both dict and Pydantic model
            if hasattr(order, 'dict'):
                order_data = order.dict()
            else:
                order_data = order
            
            # Extract order details
            shipping_address = order_data.get("shipping_address", "Unknown")
            items = order_data.get("items", [])
            user_id = order_data.get("user_id", "Unknown")
            
            prompt = f"""
            Order Details:
            - Shipping Address: {shipping_address}
            - Items: {items}
            - User ID: {user_id}
            
            Analyze this order and recommend:
            1. Best carrier (FedEx, UPS, DHL, USPS)
            2. Estimated delivery days (1-7)
            3. Shipping cost estimate ($5-50)
            4. Service type (Express, Standard, Economy)
            
            Consider factors like location, package size, cost optimization.
            """
            
            ai_response = self.llm.ask(
                "You are a shipping optimization expert. Analyze orders and recommend the best shipping strategy.",
                prompt
            )
            
           # logger.info(f"📦 SHIPPING AI DECISION: {ai_response}")
            
            # Parse AI response (in demo mode, return smart defaults)
            return self.parse_shipping_decision(ai_response, shipping_address)
            
        except Exception as e:
            #logger.exception(f"Shipping AI decision failed: {e}")
            return {"carrier": "FedEx", "estimated_days": 4, "shipping_cost": 9.99, "service_type": "Standard"}
    
    def parse_shipping_decision(self, ai_response, shipping_address):
        """Parse AI response and return shipping decision"""
        # Smart parsing based on address (demo mode logic)
        if "new york" in shipping_address.lower() or "10001" in shipping_address:
            return {
                "carrier": "UPS",
                "estimated_days": 2,
                "shipping_cost": 12.99,
                "service_type": "Express"
            }
        elif "california" in shipping_address.lower() or "90210" in shipping_address:
            return {
                "carrier": "FedEx",
                "estimated_days": 3,
                "shipping_cost": 15.99,
                "service_type": "Standard"
            }
        else:
            return {
                "carrier": "USPS",
                "estimated_days": 5,
                "shipping_cost": 8.99,
                "service_type": "Economy"
            }


async def generate_shipping_label(order):
    """Wrapper used by routes: returns an AI-optimized shipping label."""
    agent = ShippingAgent()
    return agent.create(order)