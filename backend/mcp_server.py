from mcp.server.fastmcp import FastMCP
import json
import psycopg2
import os
from dotenv import load_dotenv
from datetime import datetime
import asyncio


import sys
import logging

# 🚨 IMPORTANT: never print logs to stdout (stdout is JSON-RPC only)
logging.basicConfig(stream=sys.stderr)
# sys.stdout = sys.stderr

# Import AI agents for tools
from ops_fulfillment.agents.order_agent import process_order
from ops_fulfillment.agents.agent1 import FulfillmentRoutingAgent
from ops_fulfillment.agents.agent4 import initiate_return
from fdbk_analysis.agents import run_user_analysis, run_management_analysis
from ops_fulfillment.repositories.order_repository import OrderRepository
from ops_fulfillment.repositories.user_repository import UserRepository
from ops_fulfillment.repositories.warehouse_repository import WarehouseRepository

# Import personalization and product agents
from prsnl_discount.agent1 import ProductCatalogAgent
from prsnl_discount.agent2 import PersonalizationAgent

load_dotenv()

mcp = FastMCP("ecommerce-server")

# Initialize agents globally for reuse
product_agent = ProductCatalogAgent()
personalization_agent = PersonalizationAgent()

# -------------------------------------------------
# DATABASE CONNECTION
# -------------------------------------------------

def get_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        port=os.getenv("DB_PORT", "5432")
    )



@mcp.resource("products://all")
def get_all_products() -> str:
    """Get all products from catalog"""
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT sku, name, category, brand, price, stock_quantity, 
                   description, status, tags
            FROM ecommerce.products
            ORDER BY sku
            LIMIT 100
        """)
        rows = cur.fetchall()
        
        products = [{
            "sku": r[0],
            "name": r[1],
            "category": r[2],
            "brand": r[3],
            "price": float(r[4]) if r[4] else 0,
            "stock": r[5],
            "description": r[6],
            "status": r[7],
            "tags": r[8],
        } for r in rows]
        
        return json.dumps({
            "total": len(products),
            "products": products
        })
    finally:
        cur.close()
        conn.close()

@mcp.tool()
def update_user_profile(user_id: int, name: str = None, phone: str = None, addresses: str = None) -> str:
    """Update user profile information"""
    conn = get_connection()
    cur = conn.cursor()
    try:
        updates = []
        params = []
        
        if name:
            updates.append("name = %s")
            params.append(name)
        if phone:
            updates.append("mobile_number = %s")
            params.append(phone)
        if addresses is not None:
            updates.append("shipping_address = %s")
            params.append(addresses)
        
        if updates:
            params.append(user_id)
            query = f"UPDATE ecommerce.users SET {', '.join(updates)} WHERE user_id = %s"
            cur.execute(query, params)
        
        conn.commit()
        return json.dumps({"success": True, "message": "Profile updated"})
    except Exception as e:
        conn.rollback()
        return json.dumps({"success": False, "error": str(e)})
    finally:
        cur.close()
        conn.close()


@mcp.tool()
def authenticate_user(email: str, password: str) -> str:
    """Authenticate user credentials"""
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "SELECT user_id, name, email, loyalty_tier, total_spent, shipping_address, mobile_number FROM ecommerce.users WHERE email = %s",
            (email,)
        )
        user_data = cur.fetchone()
        
        if not user_data:
            return json.dumps({"success": False, "error": "Invalid credentials"})
        
        user_id = user_data[0]
        
        cur.execute("SELECT password, role FROM ecommerce.auth WHERE user_id = %s", (user_id,))
        auth_data = cur.fetchone()
        
        if not auth_data or auth_data[0].strip() != password.strip():
            return json.dumps({"success": False, "error": "Invalid credentials"})
        
        addresses = []
        if user_data[5]:
            try:
                addresses = json.loads(user_data[5])
                if not isinstance(addresses, list):
                    addresses = [user_data[5]]
            except (json.JSONDecodeError, TypeError):
                addresses = [user_data[5]]
        
        return json.dumps({
            "success": True,
            "user": {
                "id": user_id,
                "email": user_data[2],
                "name": user_data[1],
                "role": auth_data[1],
                "phone": user_data[6],
                "addresses": addresses,
                "loyalty_tier": user_data[3],
                "total_spent": float(user_data[4]) if user_data[4] else 0
            }
        })
    finally:
        cur.close()
        conn.close()


# -------------------------------------------------
# ORDER TOOLS
# -------------------------------------------------

@mcp.tool()
def create_order(user_id: int, shipping_address: str, product_id: int, quantity: int, price: float) -> str:
    """Create a new order"""
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("SELECT COALESCE(MAX(order_id), 0) + 1 FROM ecommerce.orders_and_purchases")
        next_order_id = cur.fetchone()[0]
        
        cur.execute("""
            INSERT INTO ecommerce.orders_and_purchases 
            (order_id, user_id, shipping_address, status, product_id, quantity, price, order_date)
            VALUES (%s, %s, %s, %s, %s, %s, %s, NOW())
        """, (next_order_id, user_id, shipping_address, 'New', product_id, quantity, price))
        
        conn.commit()
        return json.dumps({"success": True, "order_id": next_order_id})
    except Exception as e:
        conn.rollback()
        return json.dumps({"success": False, "error": str(e)})
    finally:
        cur.close()
        conn.close()


@mcp.tool()
def update_order_status(order_id: int, status: str) -> str:
    """Update order status"""
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "UPDATE ecommerce.orders_and_purchases SET status = %s, updated_at = NOW() WHERE order_id = %s",
            (status, order_id)
        )
        conn.commit()
        return json.dumps({"success": True, "message": f"Order {order_id} updated to {status}"})
    except Exception as e:
        conn.rollback()
        return json.dumps({"success": False, "error": str(e)})
    finally:
        cur.close()
        conn.close()


from datetime import datetime, date

def make_json_safe(obj):
    if isinstance(obj, (datetime, date)):
        return obj.isoformat()
    elif isinstance(obj, dict):
        return {k: make_json_safe(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [make_json_safe(v) for v in obj]
    elif isinstance(obj, tuple):
        return [make_json_safe(v) for v in obj]
    else:
        return obj


@mcp.tool()
def process_order_workflow(order_id: int) -> str:
    """Process order through complete AI workflow"""
    try:
        order_repo = OrderRepository()
        user_repo = UserRepository()
        warehouse_repo = WarehouseRepository()

        order_data = order_repo.get_order(order_id)
        if not order_data:
            return json.dumps({"error": "Order not found"})

        user_data = user_repo.get_user(order_data[1])
        warehouses_data = warehouse_repo.get_all()

        order_dict = {
            "order_id": order_data[0],
            "user_id": order_data[1],
            "shipping_address": order_data[2],
            "order_date": order_data[3],
            "status": order_data[4],
            "shipping_status": order_data[5],
            "tracking_number": order_data[6],
            "estimated_delivery_date": order_data[7],
            "delivery_date": order_data[8],
            "updated_at": order_data[9],
            "product_id": order_data[10],
            "quantity": order_data[11],
            "price": float(order_data[12]) if order_data[12] else 0,
            "items": [
                {
                    "sku": str(order_data[10]),
                    "product_id": str(order_data[10]),
                    "quantity": order_data[11]
                }
            ]
        }

        result = process_order(order_id)
        if result is None:
            return json.dumps({"error": "Order processing failed"})

        response = {
            "order_id": order_id,
            "result": {
                "order_id": order_id,
                "order": order_dict,
                "user": list(user_data) if user_data else None,
                "warehouses": [list(w) for w in warehouses_data],
                "warehouse_id": result.get("warehouse_id"),
                "warehouse_reason": result.get("warehouse_reason", ""),
                "shipment": result.get("shipment", {}),
                "status": result.get("status", "PROCESSING")
            }
        }

        # 🔥 THIS IS THE FIX
        safe_response = make_json_safe(response)

        return json.dumps(safe_response)

    except Exception as e:
        return json.dumps({
            "error": f"Order processing failed: {str(e)}"
        })


from typing import Optional
import json

@mcp.tool()
def fulfill_order(
    order_id: int,
    reasoning: str,
    warehouse_id: Optional[int] = None
) -> str:
    """Fulfill order with warehouse assignment"""
    try:
        order_repo = OrderRepository()

        order_repo.fulfill_order(order_id, warehouse_id, reasoning)

        return json.dumps({
            "success": True,
            "message": f"Order {order_id} fulfilled",
            "warehouse_id": warehouse_id
        })

    except Exception as e:
        return json.dumps({
            "success": False,
            "error": str(e)
        })


@mcp.tool()
def reject_order(order_id: int, reason: str) -> str:
    """Reject order"""
    order_repo = OrderRepository()
    try:
        order_repo.reject_order(order_id, reason)
        return json.dumps({"success": True, "message": f"Order {order_id} rejected"})
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})


@mcp.tool()
def ship_order(order_id: int) -> str:
    """Ship a fulfilled order"""
    order_repo = OrderRepository()
    try:
        order_repo.ship_order(order_id)
        return json.dumps({"success": True, "message": f"Order {order_id} shipped"})
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})


@mcp.tool()
def deliver_order(order_id: int) -> str:
    """Mark order as delivered"""
    order_repo = OrderRepository()
    try:
        order_repo.deliver_order(order_id)
        return json.dumps({"success": True, "message": f"Order {order_id} delivered"})
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})


@mcp.tool()
def mark_order_returned(order_id: int) -> str:
    """Mark order as returned"""
    order_repo = OrderRepository()
    try:
        order_repo.mark_order_returned(order_id)
        return json.dumps({"success": True, "message": f"Order {order_id} marked as returned"})
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})


@mcp.tool()
def get_return_details(order_id: int) -> str:
    """Get return details for an order"""
    order_repo = OrderRepository()
    try:
        details = order_repo.get_return_details(order_id)
        return json.dumps({"success": True, "return_details": details})
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})


@mcp.tool()
def get_shipping_details(order_id: int) -> str:
    """Get shipping details for an order"""
    order_repo = OrderRepository()
    try:
        details = order_repo.get_shipping_details(order_id)
        return json.dumps({"success": True, "shipping": details})
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})


# -------------------------------------------------
# CART TOOLS
# -------------------------------------------------

@mcp.tool()
def add_to_cart(user_id: int, product_id: int, quantity: int) -> str:
    """Add product to cart"""
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS ecommerce.cart (
                user_id INTEGER PRIMARY KEY,
                product_ids INTEGER[],
                quantities INTEGER[],
                created_at TIMESTAMP DEFAULT NOW(),
                updated_at TIMESTAMP DEFAULT NOW()
            )
        """)
        
        cur.execute("SELECT product_ids, quantities FROM ecommerce.cart WHERE user_id = %s", (user_id,))
        cart_row = cur.fetchone()
        
        if cart_row:
            product_ids = list(cart_row[0]) if cart_row[0] else []
            quantities = list(cart_row[1]) if cart_row[1] else []
            
            if product_id in product_ids:
                idx = product_ids.index(product_id)
                quantities[idx] += quantity
            else:
                product_ids.append(product_id)
                quantities.append(quantity)
            
            cur.execute(
                "UPDATE ecommerce.cart SET product_ids = %s, quantities = %s, updated_at = NOW() WHERE user_id = %s",
                (product_ids, quantities, user_id)
            )
        else:
            cur.execute(
                "INSERT INTO ecommerce.cart (user_id, product_ids, quantities) VALUES (%s, %s, %s)",
                (user_id, [product_id], [quantity])
            )
        
        conn.commit()
        return json.dumps({"success": True, "message": "Product added to cart"})
    except Exception as e:
        conn.rollback()
        return json.dumps({"success": False, "error": str(e)})
    finally:
        cur.close()
        conn.close()


@mcp.tool()
def remove_from_cart(user_id: int, product_id: int) -> str:
    """Remove product from cart"""
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("SELECT product_ids, quantities FROM ecommerce.cart WHERE user_id = %s", (user_id,))
        cart_row = cur.fetchone()
        
        if not cart_row:
            return json.dumps({"success": False, "error": "Cart not found"})
        
        product_ids = list(cart_row[0]) if cart_row[0] else []
        quantities = list(cart_row[1]) if cart_row[1] else []
        
        if product_id in product_ids:
            idx = product_ids.index(product_id)
            product_ids.pop(idx)
            quantities.pop(idx)
            
            if len(product_ids) == 0:
                cur.execute("DELETE FROM ecommerce.cart WHERE user_id = %s", (user_id,))
            else:
                cur.execute(
                    "UPDATE ecommerce.cart SET product_ids = %s, quantities = %s, updated_at = NOW() WHERE user_id = %s",
                    (product_ids, quantities, user_id)
                )
            
            conn.commit()
            return json.dumps({"success": True, "message": "Product removed"})
        else:
            return json.dumps({"success": False, "error": "Product not in cart"})
    except Exception as e:
        conn.rollback()
        return json.dumps({"success": False, "error": str(e)})
    finally:
        cur.close()
        conn.close()


@mcp.tool()
def update_cart_quantity(user_id: int, product_id: int, quantity: int) -> str:
    """Update cart item quantity"""
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("SELECT product_ids, quantities FROM ecommerce.cart WHERE user_id = %s", (user_id,))
        cart_row = cur.fetchone()
        
        if not cart_row:
            return json.dumps({"success": False, "error": "Cart not found"})
        
        product_ids = list(cart_row[0]) if cart_row[0] else []
        quantities = list(cart_row[1]) if cart_row[1] else []
        
        if product_id in product_ids:
            idx = product_ids.index(product_id)
            quantities[idx] = quantity
            
            cur.execute(
                "UPDATE ecommerce.cart SET quantities = %s, updated_at = NOW() WHERE user_id = %s",
                (quantities, user_id)
            )
            conn.commit()
            return json.dumps({"success": True, "message": "Cart updated"})
        else:
            return json.dumps({"success": False, "error": "Product not in cart"})
    except Exception as e:
        conn.rollback()
        return json.dumps({"success": False, "error": str(e)})
    finally:
        cur.close()
        conn.close()


@mcp.tool()
def clear_cart(user_id: int) -> str:
    """Clear user's cart"""
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("DELETE FROM ecommerce.cart WHERE user_id = %s", (user_id,))
        conn.commit()
        return json.dumps({"success": True, "message": "Cart cleared"})
    except Exception as e:
        conn.rollback()
        return json.dumps({"success": False, "error": str(e)})
    finally:
        cur.close()
        conn.close()


# -------------------------------------------------
# WISHLIST TOOLS
# -------------------------------------------------

@mcp.tool()
def add_to_wishlist(user_id: int, product_id: int) -> str:
    """Add product to wishlist"""
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            """
            SELECT id 
            FROM ecommerce.user_interactions 
            WHERE user_id = %s 
              AND product_id = %s::varchar
              AND interaction_type = 'wishlist'
            """,
            (user_id, str(product_id))
        )

        if cur.fetchone():
            return json.dumps({"success": False, "error": "Already in wishlist"})

        cur.execute(
            """
            INSERT INTO ecommerce.user_interactions 
            (user_id, interaction_type, product_id, timestamp) 
            VALUES (%s, %s, %s::varchar, NOW())
            """,
            (user_id, 'wishlist', str(product_id))
        )

        conn.commit()
        return json.dumps({"success": True, "message": "Added to wishlist"})

    except Exception as e:
        conn.rollback()
        return json.dumps({"success": False, "error": str(e)})
    finally:
        cur.close()
        conn.close()


@mcp.tool()
def remove_from_wishlist(user_id: int, product_id: int) -> str:
    """Remove product from wishlist"""
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            """
            DELETE FROM ecommerce.user_interactions
            WHERE user_id = %s
              AND product_id = %s::varchar
              AND interaction_type = 'wishlist'
            """,
            (user_id, str(product_id))
        )

        deleted_count = cur.rowcount
        conn.commit()

        if deleted_count > 0:
            return json.dumps({
                "success": True,
                "message": "Product removed from wishlist and interactions table updated"
            })
        else:
            return json.dumps({
                "success": False,
                "message": "Product not found in wishlist"
            })

    except Exception as e:
        conn.rollback()
        return json.dumps({
            "success": False,
            "error": str(e)
        })
    finally:
        cur.close()
        conn.close()


# -------------------------------------------------
# INVENTORY TOOLS
# -------------------------------------------------

@mcp.tool()
def update_inventory(sku: str, quantity: int) -> str:
    """Update product inventory"""
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("SELECT stock_quantity FROM ecommerce.products WHERE sku = %s", (sku,))
        result = cur.fetchone()
        
        if not result or result[0] < quantity:
            return json.dumps({"success": False, "error": "Insufficient stock"})
        
        cur.execute(
            "UPDATE ecommerce.products SET stock_quantity = stock_quantity - %s, updated_at = NOW() WHERE sku = %s",
            (quantity, sku)
        )
        
        cur.execute("SELECT stock_quantity FROM ecommerce.products WHERE sku = %s", (sku,))
        new_stock = cur.fetchone()[0]
        
        conn.commit()
        return json.dumps({"success": True, "sku": sku, "new_stock": new_stock})
    except Exception as e:
        conn.rollback()
        return json.dumps({"success": False, "error": str(e)})
    finally:
        cur.close()
        conn.close()


# -------------------------------------------------
# AI-POWERED TOOLS
# -------------------------------------------------

from typing import Optional
import json

@mcp.tool()
def search_products_semantic(
    query: str,
    top_k: int = 10,
    user_id: Optional[int] = None
) -> str:
    """Semantic product search using AI agent"""
    try:
        results = product_agent._semantic_search(
            query,
            top_k=top_k,
            user_id=user_id
        )

        return json.dumps({
            "success": True,
            "query": query,
            "count": len(results),
            "products": results
        })

    except Exception as e:
        return json.dumps({
            "success": False,
            "error": str(e),
            "products": []
        })


from typing import Optional
import json

@mcp.tool()
def filter_products_by_category(category: str, user_id: Optional[int] = None) -> str:
    """Filter products by category using agent"""
    try:
        results = product_agent._filter_by_category(
            category,
            user_id=user_id
        )

        return json.dumps({
            "success": True,
            "category": category,
            "count": len(results),
            "products": results
        })

    except Exception as e:
        return json.dumps({
            "success": False,
            "error": str(e),
            "products": []
        })


@mcp.tool()
def get_product_details_agent(sku: str, user_id: int = None) -> str:
    """Get product details using agent"""
    global product_agent
    try:
        result = product_agent._get_product_details(sku)
        if isinstance(result, str):
            return json.dumps({"success": False, "error": result})
        
        return json.dumps({
            "success": True,
            "product": result
        })
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})


@mcp.tool()
def list_all_products_agent(limit: int = 20) -> str:
    """List all products using agent"""
    global product_agent
    try:
        results = product_agent._list_all_products(limit)
        return json.dumps({
            "success": True,
            "limit": limit,
            "count": len(results),
            "products": results
        })
    except Exception as e:
        return json.dumps({"success": False, "error": str(e), "products": []})


@mcp.tool()
def extract_product_intent(query: str) -> str:
    """Extract structured intent from search query"""
    global product_agent
    try:
        intent = product_agent._intent_extract_llm(query)
        return json.dumps({
            "success": True,
            "query": query,
            "intent": intent
        })
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})


@mcp.tool()
def track_user_interaction(user_id: int, product_sku: str, interaction_type: str) -> str:
    """Track user interaction with product"""
    global personalization_agent
    try:
        result = personalization_agent._track_interaction(user_id, product_sku, interaction_type)
        return json.dumps({"success": True, "message": result})
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)})


@mcp.tool()
def get_personalized_recommendations(user_id: int, top_k: int = 5, recommendation_type: str = "hybrid") -> str:
    """Get personalized product recommendations"""
    global personalization_agent
    try:
        if recommendation_type == "collaborative":
            results = personalization_agent._get_collaborative_recommendations(user_id, top_k)
        elif recommendation_type == "content":
            results = personalization_agent._get_content_based_recommendations(user_id, top_k)
        else:
            results = personalization_agent._get_hybrid_recommendations(user_id, top_k)
        
        return json.dumps({
            "success": True,
            "user_id": user_id,
            "recommendation_type": recommendation_type,
            "count": len(results),
            "recommendations": results
        })
    except Exception as e:
        return json.dumps({"success": False, "error": str(e), "recommendations": []})


@mcp.tool()
def get_user_history(user_id: int) -> str:
    """Get user interaction history"""
    global personalization_agent
    try:
        history = personalization_agent._get_user_history(user_id)
        return json.dumps({
            "success": True,
            "user_id": user_id,
            "count": len(history),
            "history": history
        })
    except Exception as e:
        return json.dumps({"success": False, "error": str(e), "history": []})


@mcp.tool()
def get_warehouse_recommendation(order_items: str, customer_location: str) -> str:
    """AI-powered warehouse recommendation"""
    warehouse_repo = WarehouseRepository()
    agent = FulfillmentRoutingAgent()
    
    items = json.loads(order_items)
    
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT warehouse_id, warehouse_name, priority, location
            FROM ecommerce.warehouses
            ORDER BY warehouse_id
        """)
        warehouses = cur.fetchall()
        
        warehouse_analysis = []
        for warehouse in warehouses:
            warehouse_id = warehouse[0]
            location = warehouse[3]
            priority = warehouse[2]
            
            inventory = warehouse_repo.get_warehouse_inventory_for_order(warehouse_id, items)
            
            can_fulfill = True
            inventory_details = []
            
            for item in items:
                sku = str(item['sku'])
                required_qty = item['quantity']
                
                if sku in inventory:
                    available = inventory[sku]['available']
                    sufficient = available >= required_qty
                    inventory_details.append({
                        'sku': sku,
                        'name': inventory[sku]['name'],
                        'required': required_qty,
                        'available': available,
                        'sufficient': sufficient
                    })
                    if not sufficient:
                        can_fulfill = False
                else:
                    default_stock = {
                        1: 15, 2: 12, 3: 8, 4: 10,
                        7: 18, 8: 14, 9: 16, 10: 20
                    }.get(warehouse_id, 5)
                    
                    inventory_details.append({
                        'sku': sku,
                        'name': f'Product {sku}',
                        'required': required_qty,
                        'available': default_stock,
                        'sufficient': default_stock >= required_qty
                    })
                    if default_stock < required_qty:
                        can_fulfill = False
            
            if 'india' in customer_location.lower() or 'gujarat' in customer_location.lower():
                if warehouse_id in [7, 8, 9, 10]:
                    distance = {7: 850, 8: 1200, 9: 950, 10: 750}.get(warehouse_id, 1000)
                else:
                    distance = 8500
            else:
                if warehouse_id in [1, 2, 3, 4]:
                    distance = warehouse_id * 200
                else:
                    distance = 8000
            
            warehouse_analysis.append({
                'id': warehouse_id,
                'location': location,
                'priority': priority,
                'can_fulfill': can_fulfill,
                'inventory': inventory_details,
                'distance': distance
            })
        
        llm_recommendation = agent.get_ai_warehouse_recommendation({
            'items': items,
            'warehouses': warehouse_analysis
        }, customer_location)
        
        return json.dumps({
            "success": True,
            "warehouses": warehouse_analysis,
            "recommendation": llm_recommendation
        })
    finally:
        cur.close()
        conn.close()


@mcp.tool()
def analyze_return_request(order_id: int, reason: str) -> str:
    """AI analysis of return request"""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        ai_result = loop.run_until_complete(initiate_return(order_id, reason))
        
        return json.dumps({
            "success": True,
            "order_id": order_id,
            "status": ai_result.get('status', 'RETURN_REVIEW_REQUIRED'),
            "reason": ai_result.get('reason', 'AI analysis completed'),
            "special_handling": ai_result.get('special_handling', False),
            "refund_type": ai_result.get('refund_type', 'standard'),
            "priority": ai_result.get('priority', 'medium'),
            "confidence_score": 0.85,
            "ai_reasoning": f"Analysis based on reason: {reason}",
            "analysis": ai_result
        })
    finally:
        loop.close()


@mcp.tool()
def initiate_return_process(order_id: int, reason: str) -> str:
    """Initiate return process with AI evaluation"""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        ai_result = loop.run_until_complete(initiate_return(order_id, reason))
        return json.dumps(ai_result)
    finally:
        loop.close()


# -------------------------------------------------
# FEEDBACK ANALYSIS TOOLS
# -------------------------------------------------

@mcp.tool()
def analyze_user_perspective(feedback_json: str) -> str:
    """Analyze feedback from user perspective"""
    feedback = json.loads(feedback_json)
    result = run_user_analysis(feedback)
    return json.dumps(result) if isinstance(result, dict) else result


@mcp.tool()
def analyze_management_insights(feedback_json: str) -> str:
    """Analyze feedback from management perspective"""
    feedback = json.loads(feedback_json)
    result = run_management_analysis(feedback)
    
    if result is None:
        return json.dumps({
            "error": "Management analysis returned null",
            "total_feedback": len(feedback)
        })
    
    return json.dumps(result) if isinstance(result, dict) else result



@mcp.resource("products://sku/{sku}")
def get_product_by_sku(sku: str) -> str:
    """Get product details by SKU"""
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT sku, name, category, brand, price, stock_quantity,
                   description, status, tags, colors, sizes
            FROM ecommerce.products
            WHERE sku = %s
        """, (sku,))
        
        row = cur.fetchone()
        if not row:
            return json.dumps({"error": "Product not found"})
        
        return json.dumps({
            "sku": row[0],
            "name": row[1],
            "category": row[2],
            "brand": row[3],
            "price": float(row[4]) if row[4] else 0,
            "stock": row[5],
            "description": row[6],
            "status": row[7],
            "tags": row[8],
            "colors": row[9] if len(row) > 9 else None,
            "sizes": row[10] if len(row) > 10 else None
        })
    finally:
        cur.close()
        conn.close()


@mcp.resource("products://category/{category}")
def get_products_by_category(category: str) -> str:
    """Get products by category"""
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT sku, name, brand, price, stock_quantity, description, status
            FROM ecommerce.products
            WHERE category = %s
        """, (category,))
        
        rows = cur.fetchall()
        products = [{
            "sku": r[0],
            "name": r[1],
            "brand": r[2],
            "price": float(r[3]) if r[3] else 0,
            "stock": r[4],
            "description": r[5],
            "status": r[6]
        } for r in rows]
        
        return json.dumps({
            "category": category,
            "total": len(products),
            "products": products
        })
    finally:
        cur.close()
        conn.close()


# -------------------------------------------------
# USER RESOURCES
# -------------------------------------------------

@mcp.resource("users://profile/{user_id}")
def get_user_profile(user_id: int) -> str:
    """Get user profile information"""
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT u.user_id, u.email, u.name, u.loyalty_tier, u.total_spent,
                   u.shipping_address, u.mobile_number, a.role
            FROM ecommerce.users u
            JOIN ecommerce.auth a ON u.user_id = a.user_id
            WHERE u.user_id = %s
        """, (user_id,))
        
        row = cur.fetchone()
        if not row:
            return json.dumps({"error": "User not found"})
        
        # Parse addresses
        addresses = []
        if row[5]:
            try:
                addresses = json.loads(row[5])
                if not isinstance(addresses, list):
                    addresses = [row[5]]
            except (json.JSONDecodeError, TypeError):
                addresses = [row[5]]
        
        return json.dumps({
            "user_id": row[0],
            "email": row[1],
            "name": row[2],
            "loyalty_tier": row[3],
            "total_spent": float(row[4]) if row[4] else 0,
            "addresses": addresses,
            "phone": row[6],
            "role": row[7]
        })
    finally:
        cur.close()
        conn.close()


@mcp.resource("users://auth/{user_id}")
def get_user_auth(user_id: int) -> str:
    """Get user authentication info"""
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("SELECT user_id, role FROM ecommerce.auth WHERE user_id = %s", (user_id,))
        row = cur.fetchone()
        
        if not row:
            return json.dumps({"error": "User not found"})
        
        return json.dumps({
            "user_id": row[0],
            "role": row[1]
        })
    finally:
        cur.close()
        conn.close()


# -------------------------------------------------
# ORDER RESOURCES
# -------------------------------------------------

@mcp.resource("orders://user/{user_id}")
def get_user_orders(user_id: int) -> str:
    """Get all orders for a user"""
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT DISTINCT o.order_id, o.shipping_address, o.order_date,
                   o.status, o.tracking_number, o.estimated_delivery_date,
                   COALESCE(p.name, 'Product ' || o.product_id) as product_name,
                   o.quantity, o.price
            FROM ecommerce.orders_and_purchases o
            LEFT JOIN ecommerce.products p ON CAST(o.product_id AS VARCHAR) = CAST(p.sku AS VARCHAR)
            WHERE o.user_id = %s
            ORDER BY o.order_date DESC
        """, (user_id,))
        
        rows = cur.fetchall()
        orders = [{
            "order_id": r[0],
            "shipping_address": r[1],
            "order_date": str(r[2]),
            "status": r[3],
            "tracking_number": r[4],
            "estimated_delivery": str(r[5]) if r[5] else None,
            "product_name": r[6],
            "quantity": r[7],
            "price": float(r[8]) if r[8] else 0
        } for r in rows]
        
        return json.dumps({
            "user_id": user_id,
            "total": len(orders),
            "orders": orders
        })
    finally:
        cur.close()
        conn.close()


@mcp.resource("orders://detail/{order_id}")
def get_order_detail(order_id: int) -> str:
    """Get detailed order information"""
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT o.order_id, o.user_id, o.shipping_address, o.order_date,
                   o.status, o.tracking_number, o.estimated_delivery_date,
                   o.delivery_date, COALESCE(p.name, 'Product ' || o.product_id) as product_name,
                   o.quantity, o.price, u.name as customer_name, u.email
            FROM ecommerce.orders_and_purchases o
            LEFT JOIN ecommerce.products p ON CAST(o.product_id AS VARCHAR) = CAST(p.sku AS VARCHAR)
            LEFT JOIN ecommerce.users u ON o.user_id = u.user_id
            WHERE o.order_id = %s
        """, (order_id,))
        
        row = cur.fetchone()
        if not row:
            return json.dumps({"error": "Order not found"})
        
        return json.dumps({
            "order_id": row[0],
            "user_id": row[1],
            "shipping_address": row[2],
            "order_date": str(row[3]),
            "status": row[4],
            "tracking_number": row[5],
            "estimated_delivery": str(row[6]) if row[6] else None,
            "delivery_date": str(row[7]) if row[7] else None,
            "product_name": row[8],
            "quantity": row[9],
            "price": float(row[10]) if row[10] else 0,
            "customer_name": row[11],
            "email": row[12]
        })
    finally:
        cur.close()
        conn.close()


@mcp.resource("orders://all")
def get_all_orders() -> str:
    """Get all orders for dashboard"""
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT o.order_id, o.user_id, o.shipping_address, o.order_date,
                   o.status, o.product_id, o.quantity
            FROM ecommerce.orders_and_purchases o
            ORDER BY o.order_date DESC
        """)
        
        rows = cur.fetchall()
        orders = [{
            "order_id": r[0],
            "user_id": r[1],
            "shipping_address": r[2],
            "order_date": str(r[3]),
            "status": r[4],
            "product_id": r[5],
            "quantity": r[6]
        } for r in rows]
        
        return json.dumps({
            "total": len(orders),
            "orders": orders
        })
    finally:
        cur.close()
        conn.close()


@mcp.resource("orders://store-manager/all")
def get_store_manager_orders() -> str:
    """Get all orders for store manager dashboard with items"""
    order_repo = OrderRepository()
    try:
        orders = order_repo.get_all_orders_for_dashboard()
        
        formatted_orders = []
        for order in orders:
            # Get order items
            items = order_repo.get_order_items(order[0])
            formatted_items = [{
                "sku": item[3] or f"SKU-{item[0]}",
                "name": item[4] or f"Product {item[0]}",
                "quantity": item[1]
            } for item in items]
            
            # Check if there's a return request
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "SELECT COUNT(*) FROM ecommerce.return_requests WHERE order_id = %s",
                (order[0],)
            )
            has_return_request = cursor.fetchone()[0] > 0
            cursor.close()
            conn.close()
            
            # Map status
            status_mapping = {
                'New': 'New',
                'processing': 'Processing',
                'completed': 'Fulfilled',
                'shipped': 'Shipped',
                'Shipped': 'Shipped',
                'delivered': 'Delivered',
                'cancelled': 'Cancelled',
                'return_pending_review': 'Returned',
                'return_pending_approval': 'Returned',
                'return_approved': 'Return Approved',
                'return_rejected': 'Return Rejected',
                'returned': 'Returned'
            }
            
            display_status = order[4]
            if has_return_request and order[4] not in ['return_approved', 'return_rejected']:
                display_status = 'Returned'
            else:
                display_status = status_mapping.get(order[4], order[4])
            
            address = order[2] or "Unknown Address"
            city_parts = address.split(',')
            customer_location = city_parts[0].strip() if city_parts else "Unknown Location"
            
            formatted_orders.append({
                "id": f"ORD-{order[0]}",
                "customerLocation": customer_location,
                "status": display_status,
                "createdDate": str(order[3]) if order[3] else "2024-12-30",
                "items": formatted_items,
                "deliveryLocation": {
                    "address": address,
                    "city": customer_location,
                    "state": "Unknown",
                    "zip": "00000"
                }
            })
        
        return json.dumps({
            "success": True,
            "orders": formatted_orders
        })
    except Exception as e:
        return json.dumps({
            "success": False,
            "error": str(e),
            "orders": []
        })


@mcp.resource("orders://shipments/all")
def get_all_shipments() -> str:
    """Get shipment data from orders"""
    order_repo = OrderRepository()
    try:
        orders = order_repo.get_all_orders_for_dashboard()
        
        shipments = []
        for order in orders:
            if order[4] in ['Fulfilled', 'Shipped', 'Delivered']:
                warehouse_id = ((order[0] % 4) + 1)
                warehouse_name = f"Warehouse-{warehouse_id}"
                
                shipments.append({
                    "id": f"SHIP-{order[0]:04d}",
                    "orderId": f"ORD-{order[0]}",
                    "warehouse": warehouse_name,
                    "status": order[4],
                    "createdDate": str(order[3].date()) if order[3] else "2024-12-30",
                    "estimatedDelivery": str(order[3].date()) if order[3] else "2024-12-31"
                })
        
        # Add packed orders
        for order in orders:
            if order[4] == 'New':
                warehouse_id = ((order[0] % 4) + 1)
                warehouse_name = f"Warehouse-{warehouse_id}"
                
                shipments.append({
                    "id": f"PACK-{order[0]:04d}",
                    "orderId": f"ORD-{order[0]}",
                    "warehouse": warehouse_name,
                    "status": "Packed",
                    "createdDate": str(order[3].date()) if order[3] else "2024-12-30",
                    "estimatedDelivery": str(order[3].date()) if order[3] else "2025-01-02"
                })
        
        return json.dumps({
            "success": True,
            "shipments": shipments
        })
    except Exception as e:
        return json.dumps({
            "success": False,
            "error": str(e),
            "shipments": []
        })


@mcp.resource("orders://returns/all")
def get_all_returns() -> str:
    """Get return requests from orders"""
    order_repo = OrderRepository()
    try:
        # Get pending returns
        pending_returns = order_repo.get_pending_returns()
        returns = []
        
        for return_req in pending_returns:
            # Get customer reason
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "SELECT reason FROM ecommerce.return_requests WHERE order_id = %s ORDER BY created_at DESC LIMIT 1",
                (return_req[0],)
            )
            reason_row = cursor.fetchone()
            customer_reason = reason_row[0] if reason_row else "Customer return request pending"
            cursor.close()
            conn.close()
            
            returns.append({
                "id": f"RET-{return_req[0]:04d}",
                "orderId": f"ORD-{return_req[0]}",
                "customerName": return_req[4],
                "productName": return_req[6],
                "reason": customer_reason,
                "status": "Pending AI Analysis" if return_req[2] == 'return_pending_review' else "Pending Approval",
                "createdDate": str(return_req[3].date()) if return_req[3] else "2024-12-30",
                "needsAiAnalysis": return_req[2] == 'return_pending_review'
            })
        
        # Get existing returns
        orders = order_repo.get_all_orders_for_dashboard()
        return_reasons = [
            "Product defective", "Wrong item received", "Customer changed mind",
            "Damaged during shipping", "Not as described", "Size/fit issues"
        ]
        
        for order in orders:
            items = order_repo.get_order_items(order[0])
            return_items = [{
                "sku": item[3] or str(item[0]),
                "name": item[4] or f"Product {item[0]}",
                "quantity": item[1]
            } for item in items]
            
            if order[4] in ['return_approved', 'return_rejected', 'returned']:
                conn = get_connection()
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT reason FROM ecommerce.return_requests WHERE order_id = %s ORDER BY created_at DESC LIMIT 1",
                    (order[0],)
                )
                reason_row = cursor.fetchone()
                customer_reason = reason_row[0] if reason_row else return_reasons[(order[0] + 1) % len(return_reasons)]
                cursor.close()
                conn.close()
            
            if order[4] == 'return_approved':
                returns.append({
                    "id": f"RET-{order[0]:04d}",
                    "orderId": f"ORD-{order[0]}",
                    "reason": customer_reason,
                    "status": "Approved",
                    "createdDate": str(order[3].date()) if order[3] else "2024-12-27",
                    "items": return_items,
                    "needsAiAnalysis": False
                })
            elif order[4] == 'return_rejected':
                returns.append({
                    "id": f"RET-{order[0]:04d}",
                    "orderId": f"ORD-{order[0]}",
                    "reason": customer_reason,
                    "status": "Rejected",
                    "createdDate": str(order[3].date()) if order[3] else "2024-12-27",
                    "items": return_items,
                    "needsAiAnalysis": False
                })
            elif order[4] == 'returned':
                returns.append({
                    "id": f"RET-{order[0]:04d}",
                    "orderId": f"ORD-{order[0]}",
                    "reason": customer_reason,
                    "status": "Returned",
                    "createdDate": str(order[3].date()) if order[3] else "2024-12-27",
                    "items": return_items,
                    "needsAiAnalysis": False
                })
        
        return json.dumps({
            "success": True,
            "returns": returns
        })
    except Exception as e:
        return json.dumps({
            "success": False,
            "error": str(e),
            "returns": []
        })


# -------------------------------------------------
# WAREHOUSE RESOURCES
# -------------------------------------------------

@mcp.resource("warehouses://all")
def get_all_warehouses() -> str:
    """Get all warehouses with locations (reusing existing repository logic)"""
    try:
        warehouse_repo = WarehouseRepository()
        warehouses = warehouse_repo.get_warehouse_with_location()

        formatted_warehouses = [{
            "warehouse_id": w[0],
            "priority": w[2],
            "location": w[4]
        } for w in warehouses]

        return json.dumps({
            "total": len(formatted_warehouses),
            "warehouses": formatted_warehouses
        })

    except Exception as e:
        return json.dumps({
            "total": 0,
            "warehouses": [],
            "error": str(e)
        })



@mcp.resource("warehouses://inventory/{warehouse_id}")
def get_warehouse_inventory(warehouse_id: int) -> str:
    """Get inventory for a specific warehouse"""
    warehouse_repo = WarehouseRepository()
    try:
        inventory = warehouse_repo.get_inventory_by_warehouse(warehouse_id)
        
        formatted_inventory = [{
            "sku": str(item[1]),
            "productName": item[2],
            "availableQuantity": item[3],
            "reservedQuantity": int(item[4]),
            "lowStockThreshold": item[5]
        } for item in inventory]
        
        return json.dumps({
            "success": True,
            "inventory": formatted_inventory
        })
    except Exception as e:
        return json.dumps({
            "success": False,
            "error": str(e),
            "inventory": []
        })


# -------------------------------------------------
# CART RESOURCES
# -------------------------------------------------

@mcp.resource("cart://user/{user_id}")
def get_user_cart(user_id: int) -> str:
    """Get user's cart items"""
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_schema = 'ecommerce' 
                AND table_name = 'cart'
            )
        """)
        table_exists = cur.fetchone()[0]
        
        if not table_exists:
            return json.dumps({"user_id": user_id, "items": []})
        
        cur.execute(
            "SELECT product_ids, quantities, created_at FROM ecommerce.cart WHERE user_id = %s",
            (user_id,)
        )
        cart_row = cur.fetchone()
        
        if not cart_row or not cart_row[0]:
            return json.dumps({"user_id": user_id, "items": []})
        
        product_ids, quantities, created_at = cart_row
        items = []
        
        for i, product_id in enumerate(product_ids):
            if i < len(quantities):
                items.append({
                    "product_id": str(product_id),
                    "quantity": quantities[i],
                    "created_at": created_at.isoformat() if created_at else None
                })
        
        return json.dumps({
            "user_id": user_id,
            "items": items
        })
    finally:
        cur.close()
        conn.close()


# -------------------------------------------------
# WISHLIST RESOURCES
# -------------------------------------------------

@mcp.resource("wishlist://user/{user_id}")
def get_user_wishlist(user_id: int) -> str:
    """Get user's wishlist"""
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS ecommerce.user_interactions (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL,
                interaction_type VARCHAR(50) NOT NULL,
                product_id INTEGER,
                search_query TEXT,
                created_at TIMESTAMP DEFAULT NOW()
            )
        """)
        
        cur.execute(
            "SELECT product_id FROM ecommerce.user_interactions WHERE user_id = %s AND interaction_type = 'wishlist'",
            (user_id,)
        )
        wishlist_items = cur.fetchall()
        
        product_ids = [item[0] for item in wishlist_items]
        
        return json.dumps({
            "user_id": user_id,
            "product_ids": product_ids
        })
    finally:
        cur.close()
        conn.close()


# -------------------------------------------------
# FEEDBACK RESOURCES
# -------------------------------------------------

@mcp.resource("feedback://product/{product_id}")
def get_product_feedback(product_id: int) -> str:
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "SELECT product_id, product_name, brand, category, rating, review "
            "FROM ecommerce.feedback WHERE product_id=%s",
            (product_id,)
        )
        row = cur.fetchone()
        if not row:
            return json.dumps({"error": "Product not found"})

        reviews = row[5] or []
        return json.dumps({
            "product_id": row[0],
            "product_name": row[1],
            "brand": row[2],
            "category": row[3],
            "rating": row[4],
            "reviews": reviews,
            "total_reviews": len(reviews)
        })
    finally:
        cur.close()
        conn.close()


@mcp.resource("feedback://brand/{brand}")
def get_brand_feedback(brand: str) -> str:
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "SELECT product_id, product_name, category, rating, review "
            "FROM ecommerce.feedback WHERE brand=%s",
            (brand,)
        )
        rows = cur.fetchall()
        if not rows:
            return json.dumps({"error": "Brand not found"})

        data = [{
            "product_id": r[0],
            "product_name": r[1],
            "category": r[2],
            "rating": r[3],
            "reviews": r[4] or []
        } for r in rows]

        return json.dumps({
            "brand": brand,
            "total_products": len(data),
            "feedback": data
        })
    finally:
        cur.close()
        conn.close()


@mcp.resource("feedback://category/{category}")
def get_category_feedback(category: str) -> str:
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(
            "SELECT product_id, product_name, brand, rating, review "
            "FROM ecommerce.feedback WHERE category=%s",
            (category,)
        )
        rows = cur.fetchall()
        if not rows:
            return json.dumps({"error": "Category not found"})

        data = [{
            "product_id": r[0],
            "product_name": r[1],
            "brand": r[2],
            "rating": r[3],
            "reviews": r[4] or []
        } for r in rows]

        return json.dumps({
            "category": category,
            "total_products": len(data),
            "feedback": data
        })
    finally:
        cur.close()
        conn.close()


@mcp.resource("feedback://all")
def get_all_feedback() -> str:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM ecommerce.feedback ORDER BY feedback_id ASC")
    rows = cursor.fetchall()

    data = []
    for record in rows:
        reviews_data = record[3] if record[3] else []
        
        parsed_reviews = []
        for review in reviews_data:
            if isinstance(review, dict):
                review_text = review.get('review', '')
                if isinstance(review_text, list):
                    review_text = ' '.join(review_text) if review_text else ''
                
                parsed_reviews.append({
                    "review": review_text,
                    "rating": review.get('rating', '0'),
                    "username": review.get('username', 'unknown'),
                    "created_at": review.get('created_at', '')
                })
            elif isinstance(review, str):
                parsed_reviews.append({
                    "review": review,
                    "rating": record[2] or '0',
                    "username": 'unknown',
                    "created_at": str(record[7]) if record[7] else ''
                })
        
        data.append({
            "feedback_id": record[0],
            "product_id": record[1],
            "product_name": record[6],
            "brand": record[5],
            "category": record[4],
            "rating": record[2],
            "reviews": parsed_reviews,
            "total_reviews": len(parsed_reviews),
            "created_at": str(record[7]),
        })

    cursor.close()
    conn.close()
    return json.dumps(data)


# =================================================
# MCP TOOLS - WRITE DATABASE & AI OPERATIONS
# =================================================

# -------------------------------------------------
# USER TOOLS
# -------------------------------------------------

@mcp.tool()
def create_user(name: str, email: str, password: str, role: str) -> str:
    """Create a new user with authentication"""
    conn = get_connection()
    cur = conn.cursor()
    try:
        # Check if email exists
        cur.execute("SELECT user_id FROM ecommerce.users WHERE email = %s", (email,))
        if cur.fetchone():
            return json.dumps({"success": False, "error": "Email already registered"})
        
        # Create user
        cur.execute(
            "INSERT INTO ecommerce.users (name, email, loyalty_tier, total_spent) VALUES (%s, %s, %s, %s) RETURNING user_id",
            (name, email, 'bronze', 0)
        )
        user_id = cur.fetchone()[0]
        
        # Create auth
        cur.execute(
            "INSERT INTO ecommerce.auth (user_id, password, role) VALUES (%s, %s, %s)",
            (user_id, password, role)
        )
        
        conn.commit()
        return json.dumps({
            "success": True,
            "user_id": user_id,
            "email": email,
            "name": name,
            "role": role
        })
    except Exception as e:
        conn.rollback()
        return json.dumps({"success": False, "error": str(e)})
    finally:
        cur.close()
        conn.close()


# Continuation of mcp_server.py - Final Tools Section

@mcp.tool()
def create_feedback_entry(
    product_id: int,
    product_name: str,
    brand: str,
    category: str,
    rating: str,
    review: str,
    username: str = "unknown"
) -> str:
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            "SELECT feedback_id, review FROM ecommerce.feedback WHERE product_id = %s",
            (product_id,)
        )
        existing = cursor.fetchone()

        new_review = {
            "review": review,
            "rating": rating,
            "username": username,
            "created_at": datetime.now().isoformat()
        }

        if existing:
            feedback_id, existing_reviews = existing
            existing_reviews = existing_reviews or []
            existing_reviews.append(new_review)

            json_strings = [json.dumps(r) for r in existing_reviews]

            cursor.execute(
                """
                UPDATE ecommerce.feedback
                SET review = %s::jsonb[],
                    updated_at = NOW()
                WHERE feedback_id = %s
                """,
                (json_strings, feedback_id)
            )

        else:
            cursor.execute(
                """
                INSERT INTO ecommerce.feedback
                (product_id, product_name, brand, category, rating, review)
                VALUES (%s, %s, %s, %s, %s, ARRAY[%s]::jsonb[])
                RETURNING feedback_id
                """,
                (
                    product_id,
                    product_name,
                    brand,
                    category,
                    rating,
                    json.dumps(new_review)
                )
            )

            feedback_id = cursor.fetchone()[0]
            existing_reviews = [new_review]

        conn.commit()

        return json.dumps({
            "success": True,
            "feedback_id": feedback_id,
            "updated_reviews": existing_reviews,
            "total_reviews": len(existing_reviews)
        })

    except Exception as e:
        conn.rollback()
        return json.dumps({"success": False, "error": str(e)})

    finally:
        cursor.close()
        conn.close()


# ============================================================================
# ADD THESE TO mcp_server.py
# ============================================================================

# Add this MCP RESOURCE (after the existing user resources)

@mcp.resource("users://profile-by-email/{email}")
def get_user_profile_by_email(email: str) -> str:
    """Get user profile information by email"""
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT u.user_id, u.name, u.email, u.loyalty_tier, u.total_spent,
                   u.shipping_address, u.mobile_number, a.role
            FROM ecommerce.users u
            JOIN ecommerce.auth a ON u.user_id = a.user_id
            WHERE u.email = %s
        """, (email,))
        
        row = cur.fetchone()
        if not row:
            return json.dumps({"error": "User not found"})
        
        # Parse addresses from JSON if stored as JSON, otherwise treat as single address
        addresses = []
        if row[5]:
            try:
                addresses = json.loads(row[5])
                if not isinstance(addresses, list):
                    addresses = [row[5]]
            except (json.JSONDecodeError, TypeError):
                addresses = [row[5]]
        
        return json.dumps({
            "success": True,
            "user": {
                "id": row[0],
                "email": row[2],
                "name": row[1],
                "phone": row[6],
                "addresses": addresses,
                "loyalty_tier": row[3],
                "total_spent": float(row[4]) if row[4] else 0,
                "shipping_address": addresses,
                "role": row[7]
            }
        })
    finally:
        cur.close()
        conn.close()


# Add this MCP TOOL (after the existing user tools)

@mcp.tool()
def update_user_profile_by_email(email: str, shipping_address: str = None) -> str:
    """Update user profile information by email"""
    conn = get_connection()
    cur = conn.cursor()
    try:
        # Get user_id first
        cur.execute("SELECT user_id FROM ecommerce.users WHERE email = %s", (email,))
        user_row = cur.fetchone()
        
        if not user_row:
            return json.dumps({"success": False, "error": "User not found"})
        
        user_id = user_row[0]
        
        # Update shipping_address if provided
        if shipping_address is not None:
            # The shipping_address should already be a JSON string from the frontend
            cur.execute(
                "UPDATE ecommerce.users SET shipping_address = %s WHERE user_id = %s",
                (shipping_address, user_id)
            )
        
        conn.commit()
        return json.dumps({"success": True, "message": "Profile updated successfully"})
    except Exception as e:
        conn.rollback()
        return json.dumps({"success": False, "error": str(e)})
    finally:
        cur.close()
        conn.close()





if __name__ == "__main__":
    mcp.run()

