from ops_fulfillment.agents.agent1 import FulfillmentRoutingAgent
from ops_fulfillment.agents.agent2 import ShippingAgent
from ops_fulfillment.agents.agent3 import InventoryTrackingAgent
from ops_fulfillment.agents.agent4 import ReturnRefundAgent
from ops_fulfillment.repositories.product_repository import ProductRepository
import logging
from datetime import datetime

#logger = logging.getLogger(__name__)

def fulfillment_node(state):
    #logger.info("🚚 FULFILLMENT AGENT: Starting warehouse selection...")
    agent = FulfillmentRoutingAgent()
    result = agent.decide(state["order"])
    state["warehouse_id"] = result["warehouse_id"]
    state["warehouse_reason"] = result["warehouse_reason"]
    #logger.info(f"🚚 FULFILLMENT AGENT: Selected warehouse {state['warehouse_id']}")
    return state

def shipping_node(state):
    #logger.info("📦 SHIPPING AGENT: Creating AI-optimized shipment...")
    agent = ShippingAgent()
    state["shipment"] = agent.create(state["order"])
    #logger.info(f"📦 SHIPPING AGENT: AI-optimized shipment created - {state['shipment']['carrier']} {state['shipment']['service_type']}")
    return state

def inventory_node(state):
    #logger.info("📊 INVENTORY AGENT: AI-powered stock reservation...")
    agent = InventoryTrackingAgent()
    product_repo = ProductRepository()
    items = state["order"].get("items", [{"product_id": 1, "quantity": 2}])  # Demo data
    agent.reserve(items, product_repo)
    #logger.info(f"📊 INVENTORY AGENT: AI-optimized reservation for {len(items)} items")
    return state

def return_node(state):
    #logger.info("🔄 RETURNS AGENT: AI-powered return evaluation...")
    agent = ReturnRefundAgent()
    order_date = state["order"].get("order_date", datetime.now())  # Use datetime object
    
    # Use AI for comprehensive return evaluation
    return_decision = agent.evaluate_return_request(
        state["order_id"], 
        "Customer return request", 
        order_date
    )
    
    state["status"] = return_decision["status"]
    state["return_details"] = return_decision
    #logger.info(f"🔄 RETURNS AGENT: AI decision - {return_decision['status']} ({return_decision['reason']})")
    return state