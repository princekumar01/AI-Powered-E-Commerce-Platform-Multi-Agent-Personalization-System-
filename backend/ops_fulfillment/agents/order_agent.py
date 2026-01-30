from ops_fulfillment.langgraph.graph import build_graph
from ops_fulfillment.repositories.order_repository import OrderRepository
from ops_fulfillment.repositories.user_repository import UserRepository
from ops_fulfillment.repositories.warehouse_repository import WarehouseRepository
import logging
from datetime import datetime

#logger = logging.getLogger(__name__)

_graph = build_graph()


def process_order(order_id):
    """Load order, user and warehouses and invoke the LangGraph workflow safely.

    Returns the workflow result or None on error.
    """
    #logger.info(f"🚀 WORKFLOW STARTED: Processing order {order_id}")
    order_repo = OrderRepository()
    user_repo = UserRepository()
    warehouse_repo = WarehouseRepository()

    order = None
    user = None

    try:
        #logger.info("💾 Loading order data...")
        order = order_repo.get_order(order_id)
    except Exception as e:
        #logger.exception("Failed to load order %s: %s", order_id, e)
        return None

    # Try to extract a user_id from the order (supports both mapping and row tuple)
    user_id = None
    if order:
        try:
            user_id = order.get("user_id") if hasattr(order, "get") else (order[1] if len(order) > 1 else None)
        except Exception:
            user_id = None

    if user_id:
        try:
            #logger.info(f"💾 Loading user {user_id}...")
            user = user_repo.get_user(user_id)
        except Exception as e:
            pass
           # logger.exception("Failed to load user %s: %s", user_id, e)

    try:
        #logger.info("💾 Loading warehouses...")
        warehouses = warehouse_repo.get_all()
        #logger.info(f"💾 Found {len(warehouses)} warehouses")
    except Exception as e:
        #logger.exception("Failed to load warehouses: %s", e)
        warehouses = []

    # Create demo order data if needed
    if not order:
        order = {
            "order_id": order_id,
            "user_id": 1,
            "shipping_address": "123 Main St, New York, NY 10001",
            "items": [{"sku": "PHONE-001", "product_id": 1, "quantity": 2}],
            "order_date": datetime.now(),
            "status": "processing"
        }
        #logger.info("🎭 Using demo order data with official schema")
    else:
        # Convert tuple from database to dictionary for easier access
        if isinstance(order, tuple):
            order = {
                "order_id": order[0],
                "user_id": order[1],
                "shipping_address": order[2],
                "order_date": order[3],
                "status": order[4],
                "shipping_status": order[5],
                "tracking_number": order[6],
                "estimated_delivery_date": order[7],
                "delivery_date": order[8],
                "updated_at": order[9],
                "product_id": order[10],
                "quantity": order[11],
                "price": order[12],
                "items": [{"sku": order[10], "product_id": order[10], "quantity": order[11]}]
            }
            #logger.info("💾 Converted database tuple to dictionary format")

    state = {
        "order_id": order_id,
        "order": order,
        "user": user,
        "warehouses": warehouses,
    }

    #logger.info("🔄 LANGGRAPH: Starting agent workflow...")
    try:
        result = _graph.invoke(state)
        #logger.info(f"✅ WORKFLOW COMPLETED: {result}")
        return result
    except Exception as e:
        #logger.exception("Workflow invocation failed for order %s: %s", order_id, e)
        return None
