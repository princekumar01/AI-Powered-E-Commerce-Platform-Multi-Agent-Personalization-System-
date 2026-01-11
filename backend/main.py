from fastapi import FastAPI, HTTPException, Depends
import asyncio
import logging

from ops_fulfillment.agents.order_agent import process_order
from ops_fulfillment.schema import CreateOrder, ReturnRequest, OrderItem
from ops_fulfillment.agents.agent3 import update_inventory
from ops_fulfillment.agents.agent2 import generate_shipping_label
from ops_fulfillment.agents.agent4 import initiate_return
from db__conn.session import get_connection

# cart management imports
from cart_mangement.agent1 import AddressValidatorAgent
from cart_mangement.multi_agent_cart_system import MultiAgentCartSystem

# personal discounts imports


from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from contextlib import asynccontextmanager
import os
from datetime import datetime
from dotenv import load_dotenv

import redis
from apscheduler.schedulers.background import BackgroundScheduler

from prsnl_discount.agent1 import ProductCatalogAgent
from prsnl_discount.agent2 import PersonalizationAgent
from prsnl_discount.agent3 import DiscountOrchestrator
from db__conn.session import get_db
from prsnl_discount.prsnl_schema import User, Product, Base
from db__conn.session import engine


# fedbk imports

import json
import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from db__conn.session import get_connection
from fdbk_analysis.agents import run_user_analysis, run_management_analysis


logger = logging.getLogger(__name__) 

# -----------cart management --------------

agent = AddressValidatorAgent()
# TODO: Replace with your own GitHub token or use environment variable
github_token = os.getenv("GITHUB_TOKEN", "your_github_token_here")
cart_system = MultiAgentCartSystem(github_token)
    


#--------------personal discounts --------------

load_dotenv()

# Pydantic Models for Request/Response

class ProductSearchRequest(BaseModel):
    query: str = Field(..., description="Search query for products")
    user_id: Optional[int] = Field(None, description="Optional user ID to personalize suggestions")
    
class ProductCategoryRequest(BaseModel):
    category: str = Field(..., description="Category name")
    user_id: Optional[int] = Field(None, description="Optional user ID to track interaction")

class ProductPriceRequest(BaseModel):
    min_price: float = Field(..., description="Minimum price")
    max_price: float = Field(..., description="Maximum price")
    user_id: Optional[int] = Field(None, description="Optional user ID to track interaction")

class ProductSKURequest(BaseModel):
    sku: str = Field(..., description="Product SKU")
    user_id: Optional[int] = Field(None, description="Optional user ID to track interaction")

class InteractionRequest(BaseModel):
    user_id: int = Field(..., description="User ID")
    product_sku: str = Field(..., description="Product SKU")
    interaction_type: str = Field(..., description="Interaction type: view, cart_add, purchase")

class RecommendationRequest(BaseModel):
    user_id: int = Field(..., description="User ID")
    top_k: int = Field(default=5, description="Number of recommendations")
    recommendation_type: str = Field(default="hybrid", description="Type: collaborative, content, hybrid")

class CartItem(BaseModel):
    sku: str = Field(..., description="Product SKU")
    quantity: int = Field(default=1, description="Quantity")

class DiscountRequest(BaseModel):
    user_id: int = Field(..., description="User ID")
    cart_items: List[CartItem] = Field(..., description="Cart items")
    payment_method_type: Optional[str] = Field(None, description="Payment method: card, upi, wallet")

class ApplyDiscountRequest(BaseModel):
    user_id: int = Field(..., description="User ID")
    cart_items: List[CartItem] = Field(..., description="Cart items")
    payment_method_type: Optional[str] = Field(None, description="Payment method")
    selected_discounts: Optional[Dict[str, Any]] = Field(None, description="Selected discount IDs by type")

# Global agent instances
product_agent: Optional[ProductCatalogAgent] = None
personalization_agent: Optional[PersonalizationAgent] = None
discount_orchestrator: Optional[DiscountOrchestrator] = None
redis_client: Optional[redis.Redis] = None
scheduler: Optional[BackgroundScheduler] = None


def _init_redis_client() -> Optional[redis.Redis]:
    """Initialize Redis client from environment, return None if unavailable."""
    try:
        url = os.getenv("REDIS_URL")
        if url:
            client = redis.from_url(url, decode_responses=True)
        else:
            host = os.getenv("REDIS_HOST", "localhost")
            port = int(os.getenv("REDIS_PORT", "6379"))
            client = redis.Redis(host=host, port=port, decode_responses=True)
        # Verify connection
        client.ping()
        print(f"Connected to Redis at {client.connection_pool.connection_kwargs}")
        return client
    except Exception as e:
        print(f"Redis not available: {str(e)}")
        return None


def cache_user_search(user_id: int, query: str) -> None:
    """Cache user search query in Redis (recent 20, TTL 1 hour)."""
    global redis_client
    if not redis_client:
        return
    try:
        key = f"user:search:{user_id}"
        redis_client.rpush(key, query)
        redis_client.ltrim(key, -20, -1)
        redis_client.expire(key, 3600)
    except Exception:
        pass


def cache_user_product_view(user_id: int, product_sku: str) -> None:
    """Cache user product view in Redis (TTL 5 minutes)."""
    global redis_client
    if not redis_client:
        return
    try:
        key = f"user:views:{user_id}"
        redis_client.lpush(key, product_sku)
        redis_client.ltrim(key, 0, 49)
        redis_client.expire(key, 300)
    except Exception:
        pass


def get_recent_queries(user_id: int, limit: int = 5) -> List[str]:
    """Get recent queries from Redis for a user."""
    global redis_client
    if not redis_client:
        return []
    try:
        key = f"user:search:{user_id}"
        return redis_client.lrange(key, -limit, -1) or []
    except Exception:
        return []


def persist_search_history_job():
    """Periodic job: persist Redis search history to DB and update embeddings."""
    global redis_client, personalization_agent
    if not redis_client:
        return
    try:
        cursor = 0
        while True:
            cursor, keys = redis_client.scan(cursor=cursor, match="user:search:*", count=100)
            for key in keys:
                try:
                    user_id_str = key.split(":")[-1]
                    user_id = int(user_id_str)
                except Exception:
                    continue
                queries = redis_client.lrange(key, 0, -1) or []
                if not queries:
                    continue
                # Aggregate counts
                aggregate: Dict[str, int] = {}
                for q in queries:
                    if q:
                        aggregate[q] = aggregate.get(q, 0) + 1
                # Persist to DB
                db = next(get_db())
                from backend.prsnl_discount.prsnl_schema import UserSearchHistory
                try:
                    for text, cnt in aggregate.items():
                        row = db.query(UserSearchHistory).filter(
                            UserSearchHistory.user_id == user_id,
                            UserSearchHistory.search_text == text
                        ).first()
                        if row:
                            row.search_count = int(row.search_count) + int(cnt)
                            row.last_searched_at = datetime.utcnow()
                        else:
                            db.add(UserSearchHistory(
                                user_id=user_id,
                                search_text=text,
                                search_count=int(cnt),
                                last_searched_at=datetime.utcnow()
                            ))
                    db.commit()
                except Exception:
                    db.rollback()
                finally:
                    db.close()
                # Update long-term embedding
                try:
                    if personalization_agent:
                        personalization_agent.update_user_profile_embedding(user_id)
                except Exception:
                    pass
            if cursor == 0:
                break
    except Exception as e:
        print(f"Persist job error: {str(e)}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize agents on startup and cleanup on shutdown"""
    global product_agent, personalization_agent, discount_orchestrator, redis_client, scheduler
    
    print("Initializing agents...")
    # Ensure DB tables exist
    try:
        Base.metadata.create_all(bind=engine)
        print("Database tables ready")
    except Exception as e:
        print(f"DB init warning: {str(e)}")
    
    product_agent = ProductCatalogAgent()
    personalization_agent = PersonalizationAgent()
    discount_orchestrator = DiscountOrchestrator()
    print("All agents initialized")

    # Initialize Redis
    redis_client = _init_redis_client()
    
    # Start scheduler
    try:
        scheduler = BackgroundScheduler()
        scheduler.add_job(persist_search_history_job, 'interval', minutes=5, id='persist_search_history', replace_existing=True)
        scheduler.start()
        print("Scheduler started (5-minute persistence job)")
    except Exception as e:
        print(f"Scheduler not started: {str(e)}")
    
    yield
    
    print("Shutting down agents...")
    if personalization_agent:
        personalization_agent.close()
    if discount_orchestrator:
        discount_orchestrator.close()
    # Shutdown scheduler
    try:
        if scheduler:
            scheduler.shutdown(wait=False)
            print("Scheduler stopped")
    except Exception:
        pass
    # Close Redis
    try:
        if redis_client:
            redis_client.close()
            print("Redis connection closed")
    except Exception:
        pass
    print("Cleanup complete")


app = FastAPI(
    title="E-Commerce Discovery & Personalization API",
    description="REST API for product discovery, personalization, and discount management",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# AUTHENTICATION ENDPOINTS
# ============================================================================

@app.get("/auth/validate-role/{user_id}/{role}")
def validate_user_role(user_id: int, role: str):
    """Validate if user has the specified role"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT role FROM ecommerce.auth WHERE user_id = %s", (user_id,))
        auth_data = cursor.fetchone()
        
        cursor.close()
        conn.close()
        
        if not auth_data:
            raise HTTPException(status_code=404, detail="User not found")
        
        user_actual_role = auth_data[0].strip().lower()
        
        # Map frontend role to database role
        role_mapping = {
            'customer': 'customer',
            'admin': 'admin',
            'vendor': 'store_manager',
            'security': 'security_manager'  # Updated to match login endpoint mapping
        }
        
        expected_db_role = role_mapping.get(role.lower())
        
        # Debug logging for role validation
        print(f"DEBUG: Role validation - actual: '{user_actual_role}', expected: '{expected_db_role}', requested: '{role}'")
        
        if not expected_db_role or user_actual_role != expected_db_role:
            return {"success": False, "valid": False, "message": "Role mismatch"}
        
        return {"success": True, "valid": True, "role": role}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/auth/register")
def register_user(credentials: dict):
    """Register a new user with email, password, and role"""
    try:
        name = credentials.get('name')
        email = credentials.get('email')
        password = credentials.get('password')
        role = credentials.get('role')
        
        if not name or not email or not password or not role:
            raise HTTPException(status_code=400, detail="Name, email, password, and role are required")
        
        # Validate role
        valid_roles = ['customer', 'admin', 'store_manager', 'security_manager']
        if role not in valid_roles:
            raise HTTPException(status_code=400, detail=f"Invalid role. Must be one of: {', '.join(valid_roles)}")
        
        conn = get_connection()
        cursor = conn.cursor()
        
        try:
            # Check if email already exists
            cursor.execute("SELECT user_id FROM ecommerce.users WHERE email = %s", (email,))
            existing_user = cursor.fetchone()
            
            if existing_user:
                raise HTTPException(status_code=409, detail="Email already registered")
            
            # Create user in users table
            cursor.execute(
                "INSERT INTO ecommerce.users (name, email, loyalty_tier, total_spent) VALUES (%s, %s, %s, %s) RETURNING user_id",
                (name, email, 'bronze', 0)
            )
            user_id = cursor.fetchone()[0]
            
            # Create auth entry
            cursor.execute(
                "INSERT INTO ecommerce.auth (user_id, password, role) VALUES (%s, %s, %s)",
                (user_id, password, role)
            )
            
            conn.commit()
            
            return {
                "success": True,
                "user": {
                    "id": user_id,
                    "email": email,
                    "name": name,
                    "role": role,
                    "loyalty_tier": 'bronze',
                    "total_spent": 0
                }
            }
            
        except HTTPException:
            conn.rollback()
            raise
        except Exception as e:
            conn.rollback()
            raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")
        finally:
            cursor.close()
            conn.close()
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/auth/login")
def login_user(credentials: dict):
    """Authenticate user with email and password with role-based validation"""
    try:
        email = credentials.get('email')
        password = credentials.get('password')
        selected_role = credentials.get('selected_role')  # Role selected by user during login
        
        if not email or not password:
            raise HTTPException(status_code=400, detail="Email and password required")
        
        if not selected_role:
            raise HTTPException(status_code=400, detail="Please select a user type")
        
        conn = get_connection()
        cursor = conn.cursor()
        
        try:
            # Get user by email from users table
            cursor.execute(
                "SELECT user_id, name, email, loyalty_tier, total_spent, shipping_address, mobile_number FROM ecommerce.users WHERE email = %s", 
                (email,)
            )
            user_data = cursor.fetchone()
            
            if not user_data:
                raise HTTPException(status_code=401, detail="Invalid credentials")
            
            user_id = user_data[0]
            
            # Check password and role in auth table
            cursor.execute("SELECT password, role FROM ecommerce.auth WHERE user_id = %s", (user_id,))
            auth_data = cursor.fetchone()
            
            print(f"DEBUG: Auth data for user {user_id}: {auth_data}")
            print(f"DEBUG: Comparing passwords - input: '{password}', stored: '{auth_data[0] if auth_data else 'None'}'")
            
            if not auth_data:
                raise HTTPException(status_code=401, detail="Invalid credentials - user not found in auth table")
                
            if auth_data[0].strip() != password.strip():
                print(f"DEBUG: Password mismatch - input: '{password.strip()}', stored: '{auth_data[0].strip()}'")
                raise HTTPException(status_code=401, detail="Invalid credentials - password mismatch")
            
            # Validate that user's actual role matches selected role
            user_actual_role = auth_data[1].strip().lower() if auth_data[1] else ""
            
            print(f"DEBUG: User actual role from DB: '{user_actual_role}'")
            print(f"DEBUG: Selected role from frontend: '{selected_role}'")
            
            # Map frontend role names to database role names
            role_mapping = {
                'customer': 'customer',
                'admin': 'admin', 
                'vendor': 'store_manager',  # vendor in frontend = store_manager in DB
                'security': 'security_manager'  # security in frontend = security_manager in DB
            }
            
            expected_db_role = role_mapping.get(selected_role.lower())
            
            # Debug logging for role validation
            print(f"DEBUG: User role validation - actual: '{user_actual_role}', expected: '{expected_db_role}', selected: '{selected_role}'")
            print(f"DEBUG: Role comparison: {user_actual_role == expected_db_role}")
            
            # Special case for security role
            if selected_role.lower() == 'security' and user_actual_role == 'security_manager':
                print(f"DEBUG: Special case - allowing security frontend role to match security_manager DB role")
                # Allow this match
            elif not expected_db_role or user_actual_role != expected_db_role:
                raise HTTPException(
                    status_code=403, 
                    detail=f"Access denied. You cannot sign in as {selected_role}. Please contact administrator if you believe this is an error."
                )
            
            return {
                "success": True,
                "user": {
                    "id": user_id,
                    "email": user_data[2],
                    "name": user_data[1],
                    "role": selected_role,  # Return the frontend role name
                    "phone": user_data[6],
                    "addresses": [user_data[5]] if user_data[5] and user_data[5].strip() else [],
                    "loyalty_tier": user_data[3],
                    "total_spent": user_data[4]
                }
            }
            
        finally:
            cursor.close()
            conn.close()
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

@app.get("/auth/user/{user_id}")
def get_user_profile(user_id: int):
    """Get user profile information"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Get user from users table and auth table
        cursor.execute(
            "SELECT u.user_id, u.email, u.name, u.loyalty_tier, u.total_spent, u.shipping_address, u.mobile_number, a.role FROM ecommerce.users u JOIN ecommerce.auth a ON u.user_id = a.user_id WHERE u.user_id = %s",
            (user_id,)
        )
        user = cursor.fetchone()
        
        if not user:
            cursor.close()
            conn.close()
            raise HTTPException(status_code=404, detail="User not found")
        
        # Parse addresses from JSON if stored as JSON, otherwise treat as single address
        addresses = []
        if user[5]:  # shipping_address field
            try:
                import json
                addresses = json.loads(user[5])
                if not isinstance(addresses, list):
                    addresses = [user[5]]  # Single address string
            except (json.JSONDecodeError, TypeError):
                addresses = [user[5]]  # Single address string
        
        cursor.close()
        conn.close()
        
        return {
            "success": True,
            "user": {
                "id": user[0],
                "email": user[1],
                "name": user[2],
                "role": user[7],
                "phone": user[6],
                "addresses": addresses,
                "loyalty_tier": user[3],
                "total_spent": user[4]
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/users/profile/{email}")
def get_user_profile_by_email(email: str):
    """Get user profile information by email"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT user_id, name, email, loyalty_tier, total_spent, shipping_address, mobile_number FROM ecommerce.users WHERE email = %s",
            (email,)
        )
        user = cursor.fetchone()
        
        if not user:
            cursor.close()
            conn.close()
            raise HTTPException(status_code=404, detail="User not found")
        
        # Parse addresses from JSON if stored as JSON, otherwise treat as single address
        addresses = []
        if user[5]:  # shipping_address field
            try:
                import json
                addresses = json.loads(user[5])
                if not isinstance(addresses, list):
                    addresses = [user[5]]  # Single address string
            except (json.JSONDecodeError, TypeError):
                addresses = [user[5]]  # Single address string
        
        cursor.close()
        conn.close()
        
        return {
            "success": True,
            "user": {
                "id": user[0],
                "email": user[1],
                "name": user[2],
                "phone": user[6],
                "addresses": addresses,
                "loyalty_tier": user[3],
                "total_spent": user[4],
                "shipping_address": addresses
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.put("/api/users/profile/{email}")
def update_user_profile_by_email(email: str, data: dict):
    """Update user profile information by email"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Get user_id first
        cursor.execute("SELECT user_id FROM ecommerce.users WHERE email = %s", (email,))
        user_row = cursor.fetchone()
        
        if not user_row:
            cursor.close()
            conn.close()
            raise HTTPException(status_code=404, detail="User not found")
        
        user_id = user_row[0]
        
        # Update shipping_address if provided
        if 'shipping_address' in data:
            import json
            addresses_json = data['shipping_address']
            if isinstance(addresses_json, str):
                # Already JSON string
                cursor.execute(
                    "UPDATE ecommerce.users SET shipping_address = %s WHERE user_id = %s",
                    (addresses_json, user_id)
                )
            else:
                # Convert to JSON string
                cursor.execute(
                    "UPDATE ecommerce.users SET shipping_address = %s WHERE user_id = %s",
                    (json.dumps(addresses_json), user_id)
                )
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return {"success": True, "message": "Profile updated successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.put("/auth/user/{user_id}/profile")
def update_user_profile(user_id: int, data: dict):
    """Update user profile information"""
    try:
        name = data.get('name')
        mobile_number = data.get('phone')
        addresses = data.get('addresses')
        
        conn = get_connection()
        cursor = conn.cursor()
        
        # Update user info in users table
        updates = []
        params = []
        
        if name:
            updates.append("name = %s")
            params.append(name)
        if mobile_number:
            updates.append("mobile_number = %s")
            params.append(mobile_number)
        if addresses is not None:
            # Convert addresses array to JSON string for database storage
            import json
            addresses_json = json.dumps(addresses)
            updates.append("shipping_address = %s")
            params.append(addresses_json)
        
        if updates:
            params.append(user_id)
            query = f"UPDATE ecommerce.users SET {', '.join(updates)} WHERE user_id = %s"
            cursor.execute(query, params)
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return {"success": True, "message": "Profile updated successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============================================================================
# OPS FULFILLMENT ENDPOINTS
# ============================================================================

@app.on_event("startup")
async def startup_event():
    """Check database connection on startup."""
    try:
        conn = get_connection()
        logger.info("Database connection successful on startup")
        print("Database connection successful on startup")
        conn.close()
    except Exception as e:
        logger.error(f"Database connection failed on startup: {e}")
        print(f"Database connection failed on startup: {e}")

@app.get("/health")
async def health_check():
    global redis_client
    redis_status = "connected" if redis_client else "not connected"
    return {
        "status": "healthy",
        "redis": redis_status
    }

@app.post("/orders/products/{order_id}")
def process_order_endpoint(order_id: int):
    """Process an order through the LangGraph workflow with comprehensive response."""
    try:
        from ops_fulfillment.repositories.order_repository import OrderRepository
        from ops_fulfillment.repositories.user_repository import UserRepository
        from ops_fulfillment.repositories.warehouse_repository import WarehouseRepository
        
        order_repo = OrderRepository()
        user_repo = UserRepository()
        warehouse_repo = WarehouseRepository()
        
        # Get order data
        order_data = order_repo.get_order(order_id)
        if not order_data:
            raise HTTPException(status_code=404, detail="Order not found")
        
        # Get user data
        user_data = user_repo.get_user(order_data[1])  # user_id is at index 1
        
        # Get warehouses data
        warehouses_data = warehouse_repo.get_all()
        
        # Convert order tuple to dict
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
            "price": order_data[12],
            "items": [{"sku": str(order_data[10]), "product_id": str(order_data[10]), "quantity": order_data[11]}]
        }
        
        # Process through workflow - pass order_id, not order_dict
        result = process_order(order_id)
        if result is None:
            raise HTTPException(status_code=404, detail="Order processing failed")
        
        # Format comprehensive response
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
        
        return response
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Failed to process order {order_id}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/inventory/update")
async def update_inventory_endpoint(item: OrderItem):
    """Update inventory when order is placed"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Get product info
        sku = item.sku if hasattr(item, 'sku') else str(item.product_id)
        quantity = item.quantity
        
        # Check current stock
        cursor.execute("SELECT stock_quantity FROM ecommerce.products WHERE sku = %s", (sku,))
        result = cursor.fetchone()
        
        if not result or result[0] < quantity:
            cursor.close()
            conn.close()
            return {"error": "Insufficient stock", "sku_id": sku, "updated_quantity": 0}
        
        # Update stock
        cursor.execute(
            "UPDATE ecommerce.products SET stock_quantity = stock_quantity - %s, updated_at = NOW() WHERE sku = %s",
            (quantity, sku)
        )
        
        # Get updated stock
        cursor.execute("SELECT stock_quantity FROM ecommerce.products WHERE sku = %s", (sku,))
        new_stock = cursor.fetchone()[0]
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return {"sku_id": sku, "updated_quantity": new_stock}
        
    except Exception as e:
        return {"error": str(e), "sku_id": "", "updated_quantity": 0}

@app.post("/shipping/generate")
async def generate_shipping_label_endpoint(order: CreateOrder):
    shipping_label = await generate_shipping_label(order)
    return {"status": "ok", "data": shipping_label}

@app.post("/returns/initiate")
async def initiate_return_endpoint(return_request: ReturnRequest):
    return_status = await initiate_return(return_request.order_id, return_request.reason)
    return return_status

# ============================================================================
# STORE MANAGER ENDPOINTS  
# ============================================================================



@app.get("/api/store-manager/orders")
def get_store_manager_orders():
    """Get all orders for store manager dashboard"""
    try:
        from ops_fulfillment.repositories.order_repository import OrderRepository
        order_repo = OrderRepository()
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
            
            # Check if there's a return request for this order
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "SELECT COUNT(*) FROM ecommerce.return_requests WHERE order_id = %s",
                (order[0],)
            )
            has_return_request = cursor.fetchone()[0] > 0
            cursor.close()
            conn.close()
            
            # Map database status to store manager dashboard status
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
            
            # If order has return request, show as Returned regardless of current status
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
        
        return {"success": True, "orders": formatted_orders}
    except Exception as e:
        return {"success": False, "error": str(e), "orders": []}

@app.get("/api/store-manager/inventory/{warehouse_id}")
def get_warehouse_inventory(warehouse_id: str):
    """Get inventory for specific warehouse"""
    try:
        from ops_fulfillment.repositories.warehouse_repository import WarehouseRepository
        warehouse_repo = WarehouseRepository()
        inventory = warehouse_repo.get_inventory_by_warehouse(int(warehouse_id))
        
        formatted_inventory = [{
            "sku": str(item[1]),
            "productName": item[2],
            "availableQuantity": item[3],
            "reservedQuantity": int(item[4]),
            "lowStockThreshold": item[5]
        } for item in inventory]
        
        return {"success": True, "inventory": formatted_inventory}
    except Exception as e:
        return {"success": False, "error": str(e), "inventory": []}

@app.get("/api/store-manager/warehouses")
def get_warehouses_list():
    """Get all warehouses with locations"""
    try:
        from ops_fulfillment.repositories.warehouse_repository import WarehouseRepository
        warehouse_repo = WarehouseRepository()
        warehouses = warehouse_repo.get_warehouse_with_location()
        
        formatted_warehouses = [{
            "id": str(w[0]),  # Convert to string for frontend
            "name": f"Warehouse {w[0]} - {w[4].split(',')[0]}",
            "location": w[4],
            "distance": 100,  # Default distance
            "inventory": {},
            "isRecommended": w[2] == 1  # Priority 1 is recommended
        } for w in warehouses]
        
        return {"success": True, "warehouses": formatted_warehouses}
    except Exception as e:
        return {"success": False, "error": str(e), "warehouses": []}

@app.post("/api/store-manager/warehouse-recommendation")
def get_warehouse_recommendation(request: dict):
    """Get AI-powered warehouse recommendation with real inventory"""
    try:
        from ops_fulfillment.repositories.warehouse_repository import WarehouseRepository
        from ops_fulfillment.agents.agent1 import FulfillmentRoutingAgent
        
        warehouse_repo = WarehouseRepository()
        agent = FulfillmentRoutingAgent()
        
        order_data = request.get('order', {})
        customer_location = request.get('customerLocation', 'Unknown')
        order_items = order_data.get('items', [])
        
        print(f"DEBUG: Customer location received: {customer_location}")
        print(f"DEBUG: Order data: {order_data}")
        
        # Get all warehouses with locations
        warehouses = warehouse_repo.get_warehouse_with_location()
        
        # Analyze each warehouse
        warehouse_analysis = []
        for warehouse in warehouses:
            warehouse_id = warehouse[0]
            location = warehouse[4]
            priority = warehouse[2]
            
            # Get inventory for this warehouse and order items
            inventory = warehouse_repo.get_warehouse_inventory_for_order(warehouse_id, order_items)
            
            # Check if warehouse can fulfill the order
            can_fulfill = True
            inventory_details = []
            
            for item in order_items:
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
                    # If SKU not found, assign default stock based on warehouse
                    default_stock = {
                        1: 15, 2: 12, 3: 8, 4: 10,  # US warehouses
                        7: 18, 8: 14, 9: 16, 10: 20  # Indian warehouses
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
            
            # Calculate distance based on geography
            if 'india' in customer_location.lower() or 'gujarat' in customer_location.lower():
                # Indian customer - Indian warehouses are closer
                if warehouse_id in [7, 8, 9, 10]:  # Indian warehouses
                    distance = {7: 850, 8: 1200, 9: 950, 10: 750}.get(warehouse_id, 1000)  # km to Ahmedabad
                else:  # US warehouses
                    distance = 8500  # Very far for Indian customer
            else:
                # US customer - US warehouses are closer
                if warehouse_id in [1, 2, 3, 4]:  # US warehouses
                    distance = warehouse_id * 200  # Miles
                else:  # Indian warehouses
                    distance = 8000  # Very far for US customer
            
            warehouse_analysis.append({
                'id': warehouse_id,
                'location': location,
                'priority': priority,
                'can_fulfill': can_fulfill,
                'inventory': inventory_details,
                'distance': distance
            })
        
        # Get LLM recommendation with proper customer location
        llm_recommendation = agent.get_ai_warehouse_recommendation({
            'items': order_items,
            'warehouses': warehouse_analysis
        }, customer_location)
        
        print(f"DEBUG: LLM recommendation: {llm_recommendation}")
        
        return {
            "success": True, 
            "warehouses": warehouse_analysis,
            "recommendation": llm_recommendation
        }
    except Exception as e:
        print(f"ERROR in warehouse recommendation: {str(e)}")
        return {"success": False, "error": str(e), "warehouses": [], "recommendation": None}

@app.get("/api/store-manager/shipments")
def get_shipments():
    """Get shipment data from orders"""
    try:
        from ops_fulfillment.repositories.order_repository import OrderRepository
        order_repo = OrderRepository()
        orders = order_repo.get_all_orders_for_dashboard()
        
        shipments = []
        for order in orders:
            # Include completed, shipped, and delivered orders in shipments
            if order[4] in ['Fulfilled', 'Shipped', 'Delivered']:
                # Get warehouse assignment (simplified)
                warehouse_id = ((order[0] % 4) + 1)  # Distribute across warehouses 1-4
                warehouse_name = f"Warehouse-{warehouse_id}"
                
                shipments.append({
                    "id": f"SHIP-{order[0]:04d}",
                    "orderId": f"ORD-{order[0]}",
                    "warehouse": warehouse_name,
                    "status": order[4],  # Use the mapped status from dashboard
                    "createdDate": str(order[3].date()) if order[3] else "2024-12-30",
                    "estimatedDelivery": str(order[3].date()) if order[3] else "2024-12-31"
                })
        
        # Add packed orders (processing status)
        for order in orders:
            if order[4] == 'New':  # New orders are being packed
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
        
        return {"success": True, "shipments": shipments}
    except Exception as e:
        return {"success": False, "error": str(e), "shipments": []}

@app.get("/api/store-manager/returns")
def get_returns():
    """Get return requests from orders"""
    try:
        from ops_fulfillment.repositories.order_repository import OrderRepository
        order_repo = OrderRepository()
        
        # Get pending returns first
        pending_returns = order_repo.get_pending_returns()
        returns = []
        
        for return_req in pending_returns:
            # Get customer reason from return_requests table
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
        
        # Get existing returns from orders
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
            
            # Get customer reason for return statuses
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
        
        return {"success": True, "returns": returns}
    except Exception as e:
        return {"success": False, "error": str(e), "returns": []}

@app.post("/api/store-manager/returns/{return_id}/ai-analyze")
def ai_analyze_return(return_id: str, request: dict):
    """AI analysis of return request"""
    try:
        from ops_fulfillment.repositories.order_repository import OrderRepository
        from ops_fulfillment.agents.agent4 import initiate_return
        import asyncio
        
        order_repo = OrderRepository()
        order_id = int(return_id.split('-')[1])
        reason = request.get('reason', 'Customer return request')
        
        # Get order details
        order = order_repo.get_order(order_id)
        if not order:
            return {"success": False, "error": "Order not found"}
        
        # Use AI agent for comprehensive analysis
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            ai_result = loop.run_until_complete(initiate_return(order_id, reason))
        finally:
            loop.close()
        
        return {
            "success": True,
            "analysis": {
                "order_id": order_id,
                "status": ai_result.get('status', 'RETURN_REVIEW_REQUIRED'),
                "reason": ai_result.get('reason', 'AI analysis completed'),
                "special_handling": ai_result.get('special_handling', False),
                "refund_type": ai_result.get('refund_type', 'standard'),
                "priority": ai_result.get('priority', 'medium'),
                "confidence_score": 0.85,
                "ai_reasoning": f"Analysis based on reason: {reason}"
            }
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.put("/api/store-manager/returns/{order_id}/final-approve")
def final_approve_return(order_id: str):
    """Final approval of returned product"""
    try:
        from ops_fulfillment.repositories.order_repository import OrderRepository
        order_repo = OrderRepository()
        
        numeric_id = int(order_id.replace('ORD-', '')) if order_id.startswith('ORD-') else int(order_id)
        order_repo.update_status(numeric_id, 'return_approved')
        
        return {"success": True, "message": f"Return {order_id} finally approved"}
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.put("/api/store-manager/returns/{order_id}/final-reject")
def final_reject_return(order_id: str):
    """Final rejection of returned product"""
    try:
        from ops_fulfillment.repositories.order_repository import OrderRepository
        order_repo = OrderRepository()
        
        numeric_id = int(order_id.replace('ORD-', '')) if order_id.startswith('ORD-') else int(order_id)
        order_repo.update_status(numeric_id, 'return_rejected')
        
        return {"success": True, "message": f"Return {order_id} finally rejected"}
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.put("/api/store-manager/returns/{return_id}/approve")
def approve_return(return_id: str):
    """Approve a return request"""
    try:
        # Extract order ID from return ID (RET-0008 -> 8)
        order_id = int(return_id.split('-')[1])
        
        from ops_fulfillment.repositories.order_repository import OrderRepository
        order_repo = OrderRepository()
        
        # Update order status to indicate return approved
        order_repo.update_status(order_id, 'return_approved')
        
        return {"success": True, "message": f"Return {return_id} approved successfully"}
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.put("/api/store-manager/returns/{return_id}/reject")
def reject_return(return_id: str):
    """Reject a return request"""
    try:
        # Extract order ID from return ID (RET-0008 -> 8)
        order_id = int(return_id.split('-')[1])
        
        from ops_fulfillment.repositories.order_repository import OrderRepository
        order_repo = OrderRepository()
        
        # Update order status to indicate return rejected
        order_repo.update_status(order_id, 'return_rejected')
        
        return {"success": True, "message": f"Return {return_id} rejected successfully"}
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/api/store-manager/orders/{order_id}/fulfill")
def fulfill_order(order_id: str, request: dict):
    """Fulfill order with warehouse assignment"""
    try:
        from ops_fulfillment.repositories.order_repository import OrderRepository
        order_repo = OrderRepository()
        
        warehouse_id = request.get('warehouse_id')
        reasoning = request.get('reasoning', 'Warehouse assigned based on AI recommendation')
        
        # Extract numeric order ID
        numeric_id = int(order_id.replace('ORD-', '')) if order_id.startswith('ORD-') else int(order_id)
        
        # Update order status to completed (fulfilled)
        order_repo.fulfill_order(numeric_id, warehouse_id, reasoning)
        
        return {"success": True, "message": f"Order {order_id} fulfilled with warehouse {warehouse_id}"}
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/api/store-manager/orders/{order_id}/reject")
def reject_order(order_id: str, request: dict):
    """Reject order"""
    try:
        from ops_fulfillment.repositories.order_repository import OrderRepository
        order_repo = OrderRepository()
        
        reason = request.get('reason', 'Insufficient inventory')
        numeric_id = int(order_id.replace('ORD-', '')) if order_id.startswith('ORD-') else int(order_id)
        
        order_repo.reject_order(numeric_id, reason)
        
        return {"success": True, "message": f"Order {order_id} rejected"}
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/api/store-manager/orders/{order_id}/ship")
def ship_order(order_id: str):
    """Ship a fulfilled order"""
    try:
        from ops_fulfillment.repositories.order_repository import OrderRepository
        order_repo = OrderRepository()
        
        numeric_id = int(order_id.replace('ORD-', '')) if order_id.startswith('ORD-') else int(order_id)
        
        # Update order status to shipped and generate tracking number
        order_repo.ship_order(numeric_id)
        
        return {"success": True, "message": f"Order {order_id} shipped successfully"}
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.get("/api/store-manager/orders/{order_id}/return-details")
def get_return_details(order_id: str):
    """Get return details for an order"""
    try:
        from ops_fulfillment.repositories.order_repository import OrderRepository
        order_repo = OrderRepository()
        
        details = order_repo.get_return_details(int(order_id))
        return {"success": True, "return_details": details}
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.get("/api/store-manager/orders/{order_id}/shipping")
def get_shipping_details(order_id: str):
    """Get shipping details for an order"""
    try:
        from ops_fulfillment.repositories.order_repository import OrderRepository
        order_repo = OrderRepository()
        
        details = order_repo.get_shipping_details(int(order_id))
        return {"success": True, "shipping": details}
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/api/store-manager/orders/{order_id}/deliver")
def deliver_order(order_id: str):
    """Mark a shipped order as delivered"""
    try:
        from ops_fulfillment.repositories.order_repository import OrderRepository
        order_repo = OrderRepository()
        
        numeric_id = int(order_id.replace('ORD-', '')) if order_id.startswith('ORD-') else int(order_id)
        
        # Update order status to delivered
        order_repo.deliver_order(numeric_id)
        
        return {"success": True, "message": f"Order {order_id} marked as delivered"}
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.put("/api/store-manager/orders/{order_id}/mark-returned")
def mark_order_returned(order_id: str):
    """Mark an order as returned after customer has physically returned the product"""
    try:
        from ops_fulfillment.repositories.order_repository import OrderRepository
        order_repo = OrderRepository()
        
        numeric_id = int(order_id.replace('ORD-', '')) if order_id.startswith('ORD-') else int(order_id)
        
        # Mark order as returned
        order_repo.mark_order_returned(numeric_id)
        
        return {"success": True, "message": f"Order {order_id} marked as returned"}
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/api/orders/{order_id}/return-request")
def submit_return_request(order_id: str, request: dict):
    """Submit return request from customer"""
    try:
        from ops_fulfillment.repositories.order_repository import OrderRepository
        from ops_fulfillment.agents.agent4 import initiate_return
        import asyncio
        
        order_repo = OrderRepository()
        numeric_id = int(order_id.replace('ORD-', '')) if order_id.startswith('ORD-') else int(order_id)
        reason = request.get('reason', '')
        
        # Check if order exists and is delivered
        order = order_repo.get_order(numeric_id)
        if not order:
            return {"success": False, "error": "Order not found"}
        
        if order[4] != 'delivered':
            return {"success": False, "error": "Only delivered orders can be returned"}
        
        # Check 7-day return window
        from datetime import datetime, timedelta
        order_date = order[3]
        if isinstance(order_date, str):
            order_date = datetime.fromisoformat(order_date)
        
        days_since_order = (datetime.now() - order_date).days
        if days_since_order > 7:
            return {"success": False, "error": "Return window has expired (7 days)"}
        
        # Store the return reason in database
        conn = get_connection()
        cursor = conn.cursor()
        
        # Create return_requests table if not exists
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ecommerce.return_requests (
                id SERIAL PRIMARY KEY,
                order_id INTEGER NOT NULL,
                reason TEXT NOT NULL,
                status VARCHAR(50) DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT NOW()
            )
        """)
        
        # Insert return request with reason
        cursor.execute(
            "INSERT INTO ecommerce.return_requests (order_id, reason) VALUES (%s, %s)",
            (numeric_id, reason)
        )
        
        conn.commit()
        cursor.close()
        conn.close()
        
        # Use AI agent to evaluate return request
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            ai_result = loop.run_until_complete(initiate_return(numeric_id, reason))
        finally:
            loop.close()
        
        # Update order status to pending return based on AI decision
        if ai_result.get('status') == 'RETURN_APPROVED':
            order_repo.update_status(numeric_id, 'return_pending_approval')
        else:
            order_repo.update_status(numeric_id, 'return_pending_review')
        
        return {
            "success": True, 
            "message": "Return request submitted successfully",
            "ai_analysis": ai_result
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


# ============================================================================
# CART MANAGEMENT ENDPOINTS
# ============================================================================

@app.get("/validate-address/{order_id}")
def validate_address_by_order(order_id: int):
    try:
        result = agent.validate_address_by_order(order_id)

        # Structure the response to match the required format
        response = {
            "order_id": order_id,
            "format_valid": result.get('format_valid', False),
            "landmarks": result.get('landmarks', []),
            "deliverable": result.get('deliverable', False),
            "confidence": result.get('confidence', 0.0),
            "vector_matches": result.get('vector_matches', 0),
            "llm_calls": result.get('llm_calls', 1),
            "reasoning": result.get('reasoning', 'N/A'),
            "enhanced_address": result.get('enhanced_address', 'N/A'),
            "delivery_instructions": result.get('delivery_instructions', 'N/A')
        }

        if 'error' in result:
            response["error"] = result['error']

        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/recommendations/{user_id}")
def get_user_recommendations(user_id: int):
    try:
        cart_items = cart_system.get_cart_items_by_user_id(user_id)

        if not cart_items:
            return {
                "user_id": user_id,
                "recommended_product_ids": [],
                "total_recommendations": 0
            }

        result = cart_system.get_recommended_product_ids(cart_items)

        return {
            "user_id": user_id,
            "recommended_product_ids": result.get('recommended_product_ids', []),
            "total_recommendations": len(result.get('recommended_product_ids', []))
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))





# ============================================================================
# PRODUCT CATALOG ENDPOINTS
# ============================================================================

@app.get("/", tags=["Health"])
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "message": "E-Commerce Discovery & Personalization API",
        "version": "1.0.0",
        "agents": {
            "product_catalog": product_agent is not None,
            "personalization": personalization_agent is not None,
            "discount_orchestrator": discount_orchestrator is not None
        }
    }


@app.post("/api/products/search", tags=["Product Catalog"])
async def search_products(request: ProductSearchRequest):
    """
    Semantic search for products using natural language
    
    Example: "wireless headphones", "laptop under 50000"
    """
    if not product_agent:
        raise HTTPException(status_code=503, detail="Product agent not initialized")
    
    try:
        # Track user search if user_id provided
        if request.user_id:
            try:
                conn = get_connection()
                cursor = conn.cursor()
                
                # Create user_interactions table if not exists
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS ecommerce.user_interactions (
                        id SERIAL PRIMARY KEY,
                        user_id INTEGER NOT NULL,
                        interaction_type VARCHAR(50) NOT NULL,
                        product_id INTEGER,
                        search_query TEXT,
                        created_at TIMESTAMP DEFAULT NOW()
                    )
                """)
                
                # Insert search interaction
                cursor.execute(
                    "INSERT INTO ecommerce.user_interactions (user_id, interaction_type, search_query) VALUES (%s, %s, %s)",
                    (request.user_id, 'search', request.query)
                )
                
                conn.commit()
                cursor.close()
                conn.close()
            except Exception as e:
                print(f"Failed to track search: {e}")
        
        # For direct search, skip Redis and only return semantic results
        suggestions: List[Dict[str, Any]] = []

        results = product_agent._semantic_search(request.query, top_k=10, user_id=request.user_id)
        return {
            "success": True,
            "query": request.query,
            "count": len(results),
            "products": results,
            "suggestions": suggestions
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/products/category", tags=["Product Catalog"])
async def get_products_by_category(request: ProductCategoryRequest):
    """Get all products in a specific category"""
    if not product_agent:
        raise HTTPException(status_code=503, detail="Product agent not initialized")
    
    try:
        results = product_agent._filter_by_category(request.category, user_id=request.user_id)
        return {
            "success": True,
            "category": request.category,
            "count": len(results),
            "products": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/products/price-range", tags=["Product Catalog"])
async def get_products_by_price(request: ProductPriceRequest):
    """Filter products by price range"""
    if not product_agent:
        raise HTTPException(status_code=503, detail="Product agent not initialized")
    
    try:
        results = product_agent._filter_by_price(request.min_price, request.max_price, user_id=request.user_id)
        return {
            "success": True,
            "price_range": {"min": request.min_price, "max": request.max_price},
            "count": len(results),
            "products": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/products/details", tags=["Product Catalog"])
async def get_product_details(request: ProductSKURequest):
    """Get detailed information about a specific product"""
    if not product_agent:
        raise HTTPException(status_code=503, detail="Product agent not initialized")
    
    # Validate request
    if not request.sku or not request.sku.strip():
        raise HTTPException(status_code=422, detail="SKU is required and cannot be empty")
    
    try:
        # Track product view if user_id provided
        if request.user_id:
            # Cache in Redis for 5 minutes
            cache_user_product_view(request.user_id, request.sku)
            try:
                conn = get_connection()
                cursor = conn.cursor()
                
                # Create table if not exists
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS ecommerce.user_interactions (
                        id SERIAL PRIMARY KEY,
                        user_id INTEGER NOT NULL,
                        interaction_type VARCHAR(50) NOT NULL,
                        product_id INTEGER,
                        search_query TEXT,
                        created_at TIMESTAMP DEFAULT NOW()
                    )
                """)
                
                # Insert product view interaction - convert SKU to integer if possible
                try:
                    product_id_int = int(request.sku)
                except ValueError:
                    # If SKU is not a number, use a hash or skip tracking
                    product_id_int = None
                
                if product_id_int:
                    cursor.execute(
                        "INSERT INTO ecommerce.user_interactions (user_id, interaction_type, product_id) VALUES (%s, %s, %s)",
                        (request.user_id, 'view', product_id_int)
                    )
                
                conn.commit()
                cursor.close()
                conn.close()
            except Exception as e:
                print(f"Failed to track product view: {e}")
        
        result = product_agent._get_product_details(request.sku)
        if isinstance(result, str):  # Error message
            raise HTTPException(status_code=404, detail=result)
        
        # Log product view interaction if user context available
        if request.user_id:
            try:
                product_agent.interaction_repo.create_interaction(
                    user_id=request.user_id,
                    product_id=request.sku,
                    interaction_type="view",
                    actor="product_details"
                )
            except Exception as e:
                print(f"Warning: Could not log product view: {str(e)}")
        
        return {
            "success": True,
            "product": result
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/products/list", tags=["Product Catalog"])
async def list_products(limit: int = 20):
    """List all products with pagination"""
    if not product_agent:
        raise HTTPException(status_code=503, detail="Product agent not initialized")
    
    try:
        results = product_agent._list_all_products(limit)
        return {
            "success": True,
            "limit": limit,
            "count": len(results),
            "products": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/products/intent-extract", tags=["Product Catalog"])
async def extract_intent(request: ProductSearchRequest):
    """Extract structured intent (categories, tags, brands) from query"""
    if not product_agent:
        raise HTTPException(status_code=503, detail="Product agent not initialized")
    
    try:
        intent = product_agent._intent_extract_llm(request.query)
        return {
            "success": True,
            "query": request.query,
            "intent": intent
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# PERSONALIZATION ENDPOINTS
# ============================================================================

@app.post("/api/personalization/track", tags=["Personalization"])
async def track_interaction(request: InteractionRequest):
    """
    Track user interaction with a product
    
    Interaction types: view, cart_add, purchase
    """
    if not personalization_agent:
        raise HTTPException(status_code=503, detail="Personalization agent not initialized")
    
    try:
        result = personalization_agent._track_interaction(
            request.user_id,
            request.product_sku,
            request.interaction_type
        )
        return {
            "success": True,
            "message": result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/personalization/recommendations", tags=["Personalization"])
async def get_personalized_recommendations(request: RecommendationRequest):
    """
    Get personalized product recommendations for a user
    """
    if not personalization_agent:
        raise HTTPException(status_code=503, detail="Personalization agent not initialized")
    
    try:
        results = personalization_agent._get_recommendations(
            request.user_id,
            top_k=request.top_k,
            recommendation_type=request.recommendation_type
        )
        return {
            "success": True,
            "user_id": request.user_id,
            "recommendation_type": request.recommendation_type,
            "count": len(results),
            "products": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# ORDER CREATION & TRACKING ENDPOINTS
# ============================================================================

class CheckoutRequest(BaseModel):
    user_id: int = Field(..., description="User ID")
    shipping_address: str = Field(..., description="Shipping address")
    cart_items: List[CartItem] = Field(..., description="Cart items to checkout")
    payment_method: Optional[str] = Field("card", description="Payment method")

@app.post("/api/orders/create", tags=["Orders"])
async def create_order_from_checkout(request: CheckoutRequest):
    """Create order from customer checkout"""
    try:
        print(f"DEBUG: Order creation request: user_id={request.user_id}, address='{request.shipping_address}'")
        
        conn = get_connection()
        cursor = conn.cursor()
        
        # Calculate total from cart items
        total_amount = 0
        for item in request.cart_items:
            # Get product price
            cursor.execute("SELECT price FROM ecommerce.products WHERE sku = %s", (int(item.sku),))
            product = cursor.fetchone()
            if product:
                total_amount += float(product[0]) * item.quantity
        
        # Create order entries for each cart item
        order_ids = []
        for item in request.cart_items:
            # Get next available order_id
            cursor.execute("SELECT COALESCE(MAX(order_id), 0) + 1 FROM ecommerce.orders_and_purchases")
            next_order_id = cursor.fetchone()[0]
            
            cursor.execute("""
                INSERT INTO ecommerce.orders_and_purchases 
                (order_id, user_id, shipping_address, status, product_id, quantity, price, order_date)
                VALUES (%s, %s, %s, %s, %s, %s, %s, NOW())
            """, (
                next_order_id,
                request.user_id,
                request.shipping_address,
                'New',
                int(item.sku),
                item.quantity,
                total_amount / len(request.cart_items)
            ))
            order_ids.append(next_order_id)
            
            # Call inventory update endpoint
            order_item = OrderItem(product_id=item.sku, quantity=item.quantity)
            await update_inventory_endpoint(order_item)
            
            print(f"DEBUG: Created order {next_order_id} and updated inventory for product {item.sku}")
        
        # Clear user's cart after successful order
        cursor.execute("DELETE FROM ecommerce.cart WHERE user_id = %s", (request.user_id,))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        print(f"DEBUG: Order creation successful. Order IDs: {order_ids}")
        return {
            "success": True,
            "message": "Order created successfully",
            "order_ids": order_ids,
            "total_amount": total_amount
        }
        
    except Exception as e:
        print(f"ERROR: Order creation failed: {e}")
        return {"success": False, "error": str(e)}

@app.get("/api/orders/customer/{user_id}", tags=["Orders"])
async def get_customer_orders(user_id: int):
    """Get all orders for a customer"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # First check if user exists and has any orders
        cursor.execute("SELECT COUNT(*) FROM ecommerce.orders_and_purchases WHERE user_id = %s", (user_id,))
        order_count = cursor.fetchone()[0]
        print(f"DEBUG: Found {order_count} orders for user {user_id}")
        
        cursor.execute("""
            SELECT DISTINCT o.order_id, o.shipping_address, o.order_date, 
                   o.status, o.tracking_number, o.estimated_delivery_date,
                   COALESCE(p.name, 'Product ' || o.product_id) as product_name, 
                   o.quantity, o.price
            FROM ecommerce.orders_and_purchases o
            LEFT JOIN ecommerce.products p ON CAST(o.product_id AS VARCHAR) = CAST(p.sku AS VARCHAR)
            WHERE o.user_id = %s
            ORDER BY o.order_date DESC
        """, (user_id,))
        
        orders = cursor.fetchall()
        cursor.close()
        conn.close()
        
        print(f"DEBUG: Retrieved {len(orders)} orders for user {user_id}")
        
        formatted_orders = []
        for order in orders:
            # Map database status to customer-friendly status
            status_mapping = {
                'New': 'Order Placed',
                'processing': 'Processing',
                'completed': 'Processing', 
                'shipped': 'Shipped',
                'Shipped': 'Shipped',
                'delivered': 'Delivered',
                'cancelled': 'Cancelled',
                'returned': 'Returned - Awaiting Decision',
                'return_pending_approval': 'Return Requested',
                'return_pending_review': 'Return Requested',
                'return_approved': 'Return Approved',
                'return_rejected': 'Return Rejected'
            }
            
            formatted_orders.append({
                "order_id": f"ORD-{order[0]}",
                "shipping_address": order[1],
                "order_date": str(order[2]),
                "status": status_mapping.get(order[3], order[3]),
                "tracking_number": order[4],
                "estimated_delivery": str(order[5]) if order[5] else None,
                "product_name": order[6],
                "quantity": order[7],
                "price": float(order[8]) if order[8] else 0
            })
        
        print(f"DEBUG: Formatted {len(formatted_orders)} orders")
        return {"success": True, "orders": formatted_orders}
        
    except Exception as e:
        print(f"ERROR: Customer orders failed: {e}")
        return {"success": False, "error": str(e), "orders": []}

@app.get("/api/orders/track/{order_id}", tags=["Orders"])
async def track_order(order_id: str):
    """Get detailed tracking information for an order"""
    try:
        # Extract numeric order ID
        if order_id.startswith('ORD-'):
            numeric_id = int(order_id.replace('ORD-', ''))
        else:
            numeric_id = int(order_id)
        
        print(f"DEBUG: Tracking order - input: {order_id}, numeric: {numeric_id}")
        
        conn = get_connection()
        cursor = conn.cursor()
        
        # First check if order exists
        cursor.execute("SELECT COUNT(*) FROM ecommerce.orders_and_purchases WHERE order_id = %s", (numeric_id,))
        exists = cursor.fetchone()[0]
        print(f"DEBUG: Order exists check: {exists}")
        
        cursor.execute("""
            SELECT o.order_id, o.user_id, o.shipping_address, o.order_date,
                   o.status, o.tracking_number, o.estimated_delivery_date,
                   o.delivery_date, COALESCE(p.name, 'Product ' || o.product_id) as product_name, 
                   o.quantity, o.price, u.name as customer_name, u.email, u.shipping_address as user_address
            FROM ecommerce.orders_and_purchases o
            LEFT JOIN ecommerce.products p ON CAST(o.product_id AS VARCHAR) = CAST(p.sku AS VARCHAR)
            LEFT JOIN ecommerce.users u ON o.user_id = u.user_id
            WHERE o.order_id = %s
        """, (numeric_id,))
        
        order = cursor.fetchone()
        cursor.close()
        conn.close()
        
        print(f"DEBUG: Order query result: {order is not None}")
        
        if not order:
            return {"success": False, "error": f"Order {order_id} not found"}
        
        # Get the shipping address - use order address or fallback to user address
        shipping_address = order[2]  # order shipping address
        if not shipping_address or shipping_address.strip() == "":
            user_address = order[13]  # user shipping address
            if user_address:
                try:
                    import json
                    # Try to parse as JSON array
                    addresses = json.loads(user_address)
                    if isinstance(addresses, list) and len(addresses) > 0:
                        shipping_address = addresses[0]
                    else:
                        shipping_address = user_address
                except (json.JSONDecodeError, TypeError):
                    shipping_address = user_address
            else:
                shipping_address = "Address not available"
        
        print(f"DEBUG: Final shipping address: '{shipping_address}'")
        
        # Generate tracking timeline based on status
        timeline = []
        status = order[4]
        
        # Always show Order Placed
        timeline.append({
            "status": "Order Placed",
            "date": str(order[3]),
            "completed": True,
            "description": "Your order has been placed successfully"
        })
        
        # For return statuses, show complete delivery journey first
        if status in ['return_pending_approval', 'return_pending_review', 'return_approved', 'return_rejected', 'returned']:
            # Show all steps up to delivered
            timeline.append({
                "status": "Processing",
                "date": str(order[3]),
                "completed": True,
                "description": "Order is being processed at warehouse"
            })
            
            timeline.append({
                "status": "Shipped",
                "date": str(order[3]),
                "completed": True,
                "description": f"Package shipped with tracking: {order[5] or 'Pending'}"
            })
            
            timeline.append({
                "status": "Delivered",
                "date": str(order[7]) if order[7] else str(order[3]),
                "completed": True,
                "description": "Package delivered successfully"
            })
            
            # Then show return status
            if status in ['return_pending_approval', 'return_pending_review']:
                timeline.append({
                    "status": "Return Requested",
                    "date": str(order[3]),
                    "completed": True,
                    "description": "Return request submitted and under review"
                })
            elif status == 'return_approved':
                timeline.append({
                    "status": "Return Requested",
                    "date": str(order[3]),
                    "completed": True,
                    "description": "Return request submitted and under review"
                })
                timeline.append({
                    "status": "Return Approved",
                    "date": str(order[3]),
                    "completed": True,
                    "description": "Return request approved, refund processing"
                })
            elif status == 'return_rejected':
                timeline.append({
                    "status": "Return Requested",
                    "date": str(order[3]),
                    "completed": True,
                    "description": "Return request submitted and under review"
                })
                timeline.append({
                    "status": "Return Rejected",
                    "date": str(order[3]),
                    "completed": True,
                    "description": "Return request rejected"
                })
            elif status == 'returned':
                timeline.append({
                    "status": "Return Requested",
                    "date": str(order[3]),
                    "completed": True,
                    "description": "Return request submitted and under review"
                })
                timeline.append({
                    "status": "Returned - Awaiting Decision",
                    "date": str(order[3]),
                    "completed": True,
                    "description": "Product returned, awaiting final approval decision"
                })
        else:
            # Normal order flow (not return)
            if status in ['processing', 'completed', 'shipped', 'Shipped', 'delivered']:
                timeline.append({
                    "status": "Processing",
                    "date": str(order[3]),
                    "completed": True,
                    "description": "Order is being processed at warehouse"
                })
            
            if status in ['shipped', 'Shipped', 'delivered']:
                timeline.append({
                    "status": "Shipped",
                    "date": str(order[3]),
                    "completed": True,
                    "description": f"Package shipped with tracking: {order[5] or 'Pending'}"
                })
            
            if status in ['delivered']:
                timeline.append({
                    "status": "Delivered",
                    "date": str(order[7]) if order[7] else str(order[3]),
                    "completed": True,
                    "description": "Package delivered successfully"
                })
        
        return {
            "success": True,
            "order": {
                "order_id": f"ORD-{order[0]}",
                "customer_name": order[11],
                "shipping_address": shipping_address,
                "order_date": str(order[3]),
                "status": status,
                "tracking_number": order[5],
                "estimated_delivery": str(order[6]) if order[6] else None,
                "product_name": order[8],
                "quantity": order[9],
                "price": float(order[10]) if order[10] else 0,
                "timeline": timeline
            }
        }
        
    except Exception as e:
        print(f"ERROR: Order tracking failed: {e}")
        return {"success": False, "error": str(e)}

# ============================================================================
# CART ENDPOINTS
# ============================================================================

class CartAddRequest(BaseModel):
    user_id: int = Field(..., description="User ID")
    product_id: str = Field(..., description="Product ID/SKU")
    quantity: int = Field(..., description="Quantity to add")
    selected_color: Optional[str] = Field(None, description="Selected color")
    selected_size: Optional[str] = Field(None, description="Selected size")

class CartRemoveRequest(BaseModel):
    user_id: int = Field(..., description="User ID")
    product_id: str = Field(..., description="Product ID/SKU")
    selected_color: Optional[str] = Field(None, description="Selected color")
    selected_size: Optional[str] = Field(None, description="Selected size")

class CartUpdateRequest(BaseModel):
    user_id: int = Field(..., description="User ID")
    product_id: str = Field(..., description="Product ID/SKU")
    quantity: int = Field(..., description="New quantity")
    selected_color: Optional[str] = Field(None, description="Selected color")
    selected_size: Optional[str] = Field(None, description="Selected size")

@app.post("/api/cart/add", tags=["Cart"])
async def add_to_cart(request: CartAddRequest):
    """Add product to user's cart"""
    try:
        print(f"DEBUG: Add to cart request: user_id={request.user_id}, product_id={request.product_id}, quantity={request.quantity}")
        
        conn = get_connection()
        cursor = conn.cursor()
        
        # Check if cart table exists, create if not
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ecommerce.cart (
                user_id INTEGER PRIMARY KEY,
                product_ids INTEGER[],
                quantities INTEGER[],
                created_at TIMESTAMP DEFAULT NOW(),
                updated_at TIMESTAMP DEFAULT NOW()
            )
        """)
        
        # Check if cart exists for user
        cursor.execute("SELECT product_ids, quantities FROM ecommerce.cart WHERE user_id = %s", (request.user_id,))
        cart_row = cursor.fetchone()
        
        try:
            product_id_int = int(request.product_id)
            print(f"DEBUG: Converted product_id to int: {product_id_int}")
        except ValueError:
            print(f"DEBUG: Failed to convert product_id to int: {request.product_id}")
            return {"success": False, "error": f"Invalid product ID format: {request.product_id}"}
        
        if cart_row:
            # Update existing cart
            print(f"DEBUG: Existing cart found for user {request.user_id}")
            product_ids = list(cart_row[0]) if cart_row[0] else []
            quantities = list(cart_row[1]) if cart_row[1] else []
            
            print(f"DEBUG: Current cart - product_ids: {product_ids}, quantities: {quantities}")
            
            if product_id_int in product_ids:
                # Update quantity
                idx = product_ids.index(product_id_int)
                quantities[idx] += request.quantity
                print(f"DEBUG: Updated quantity for existing product {product_id_int} to {quantities[idx]}")
            else:
                # Add new product
                product_ids.append(product_id_int)
                quantities.append(request.quantity)
                print(f"DEBUG: Added new product {product_id_int} with quantity {request.quantity}")
            
            cursor.execute(
                "UPDATE ecommerce.cart SET product_ids = %s, quantities = %s, updated_at = NOW() WHERE user_id = %s",
                (product_ids, quantities, request.user_id)
            )
            print(f"DEBUG: Updated cart in database")
        else:
            # Create new cart
            print(f"DEBUG: Creating new cart for user {request.user_id}")
            cursor.execute(
                "INSERT INTO ecommerce.cart (user_id, product_ids, quantities) VALUES (%s, %s, %s)",
                (request.user_id, [product_id_int], [request.quantity])
            )
            print(f"DEBUG: Created new cart in database")
        
        conn.commit()
        cursor.close()
        conn.close()
        
        print(f"DEBUG: Successfully added product {product_id_int} to cart for user {request.user_id}")
        return {"success": True, "message": "Product added to cart"}
    except Exception as e:
        print(f"DEBUG: Error adding to cart: {str(e)}")
        return {"success": False, "error": str(e)}

@app.get("/api/cart/{user_id}", tags=["Cart"])
async def get_cart(user_id: int):
    """Get user's cart items"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # First check if cart table exists
        cursor.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_schema = 'ecommerce' 
                AND table_name = 'cart'
            )
        """)
        table_exists = cursor.fetchone()[0]
        
        if not table_exists:
            print(f"DEBUG: Cart table does not exist for user {user_id}")
            cursor.close()
            conn.close()
            return {"success": True, "items": []}
        
        cursor.execute(
            "SELECT product_ids, quantities, created_at FROM ecommerce.cart WHERE user_id = %s",
            (user_id,)
        )
        cart_row = cursor.fetchone()
        
        cursor.close()
        conn.close()
        
        print(f"DEBUG: Cart query for user {user_id}, found: {cart_row is not None}")
        
        if not cart_row or not cart_row[0]:
            print(f"DEBUG: No cart items for user {user_id}")
            return {"success": True, "items": []}
        
        product_ids, quantities, created_at = cart_row
        print(f"DEBUG: Cart has {len(product_ids)} products: {product_ids}")
        items = []
        
        for i, product_id in enumerate(product_ids):
            if i < len(quantities):
                try:
                    items.append({
                        "product_id": str(product_id),
                        "quantity": quantities[i],
                        "selected_color": None,
                        "selected_size": None,
                        "created_at": created_at.isoformat() if created_at else None
                    })
                    print(f"DEBUG: Added cart item: product_id={product_id}, quantity={quantities[i]}")
                except Exception as item_error:
                    print(f"DEBUG: Error processing cart item {i}: {str(item_error)}")
        
        print(f"DEBUG: Returning {len(items)} cart items")
        return {"success": True, "items": items}
    except Exception as e:
        print(f"DEBUG: Cart error: {str(e)}")
        return {"success": False, "error": str(e), "items": []}

@app.put("/api/cart/update", tags=["Cart"])
async def update_cart_quantity(request: CartUpdateRequest):
    """Update cart item quantity"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT product_ids, quantities FROM ecommerce.cart WHERE user_id = %s", (request.user_id,))
        cart_row = cursor.fetchone()
        
        if not cart_row:
            cursor.close()
            conn.close()
            return {"success": False, "message": "Cart not found"}
        
        product_ids, quantities = cart_row
        product_id_int = int(request.product_id)
        
        if product_id_int in product_ids:
            idx = product_ids.index(product_id_int)
            quantities[idx] = request.quantity
            
            cursor.execute(
                "UPDATE ecommerce.cart SET quantities = %s, updated_at = NOW() WHERE user_id = %s",
                (quantities, request.user_id)
            )
            conn.commit()
            cursor.close()
            conn.close()
            return {"success": True, "message": "Cart updated"}
        else:
            cursor.close()
            conn.close()
            return {"success": False, "message": "Product not found in cart"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/cart/remove", tags=["Cart"])
async def remove_from_cart(request: CartRemoveRequest):
    """Remove product from cart"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT product_ids, quantities FROM ecommerce.cart WHERE user_id = %s", (request.user_id,))
        cart_row = cursor.fetchone()
        
        if not cart_row:
            cursor.close()
            conn.close()
            return {"success": False, "message": "Cart not found"}
        
        product_ids, quantities = cart_row
        product_id_int = int(request.product_id)
        
        if product_id_int in product_ids:
            idx = product_ids.index(product_id_int)
            product_ids.pop(idx)
            quantities.pop(idx)
            
            if len(product_ids) == 0:
                # Delete cart if empty
                cursor.execute("DELETE FROM ecommerce.cart WHERE user_id = %s", (request.user_id,))
            else:
                # Update cart with remaining items
                cursor.execute(
                    "UPDATE ecommerce.cart SET product_ids = %s, quantities = %s, updated_at = NOW() WHERE user_id = %s",
                    (product_ids, quantities, request.user_id)
                )
            
            conn.commit()
            cursor.close()
            conn.close()
            return {"success": True, "message": "Product removed from cart"}
        else:
            cursor.close()
            conn.close()
            return {"success": False, "message": "Product not found in cart"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/cart/{user_id}/recommendations", tags=["Cart"])
async def get_cart_recommendations(user_id: int):
    """Get recommendations based on user's cart items"""
    if not cart_management_agent:
        raise HTTPException(status_code=503, detail="Cart management agent not initialized")
    
    try:
        results = cart_management_agent._get_cart_recommendations(user_id, top_k=6)
        return {
            "success": True,
            "user_id": user_id,
            "count": len(results),
            "recommendations": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# WISHLIST ENDPOINTS
# ============================================================================

class WishlistRequest(BaseModel):
    user_id: int = Field(..., description="User ID")
    product_id: int = Field(..., description="Product ID")

class WishlistCheckRequest(BaseModel):
    user_id: int = Field(..., description="User ID")
    product_id: int = Field(..., description="Product ID")

@app.post("/api/wishlist/add", tags=["Wishlist"])
async def add_to_wishlist(request: WishlistRequest):
    """Add product to user's wishlist and update interactions table"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Create table if not exists
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ecommerce.user_interactions (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL,
                interaction_type VARCHAR(50) NOT NULL,
                product_id VARCHAR(50),
                search_query TEXT,
                timestamp TIMESTAMP DEFAULT NOW()
            )
        """)
        
        # Check if already wishlisted
        cursor.execute(
            "SELECT id FROM ecommerce.user_interactions WHERE user_id = %s AND product_id = %s AND interaction_type = 'wishlist'",
            (request.user_id, str(request.product_id))
        )
        existing = cursor.fetchone()
        
        if existing:
            cursor.close()
            conn.close()
            return {"success": False, "message": "Product already in wishlist"}
        
        # Insert wishlist interaction
        cursor.execute(
            "INSERT INTO ecommerce.user_interactions (user_id, interaction_type, product_id, timestamp) VALUES (%s, %s, %s, NOW())",
            (request.user_id, 'wishlist', str(request.product_id))
        )
        
        conn.commit()
        cursor.close()
        conn.close()
        
        print(f"DEBUG: Added product {request.product_id} to wishlist for user {request.user_id}")
        return {"success": True, "message": "Product added to wishlist"}
    except Exception as e:
        print(f"DEBUG: Error adding to wishlist: {str(e)}")
        return {"success": False, "error": str(e)}

@app.delete("/api/wishlist/remove", tags=["Wishlist"])
async def remove_from_wishlist(request: WishlistRequest):
    """Remove product from user's wishlist and update interactions table"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Delete wishlist interaction from interactions table
        cursor.execute(
            "DELETE FROM ecommerce.user_interactions WHERE user_id = %s AND product_id = %s AND interaction_type = 'wishlist'",
            (request.user_id, str(request.product_id))
        )
        
        deleted_count = cursor.rowcount
        conn.commit()
        cursor.close()
        conn.close()
        
        print(f"DEBUG: Removed {deleted_count} wishlist items for user {request.user_id}, product {request.product_id}")
        if deleted_count > 0:
            return {"success": True, "message": "Product removed from wishlist and interactions table updated"}
        else:
            return {"success": False, "message": "Product not found in wishlist"}
    except Exception as e:
        print(f"DEBUG: Error removing from wishlist: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/wishlist/{user_id}", tags=["Wishlist"])
async def get_user_wishlist(user_id: int):
    """Get user's wishlist with full product details from interactions table"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Create table if not exists
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ecommerce.user_interactions (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL,
                interaction_type VARCHAR(50) NOT NULL,
                product_id INTEGER,
                search_query TEXT,
                created_at TIMESTAMP DEFAULT NOW()
            )
        """)
        
        cursor.execute(
            "SELECT product_id FROM ecommerce.user_interactions WHERE user_id = %s AND interaction_type = 'wishlist'",
            (user_id,)
        )
        wishlist_items = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        print(f"DEBUG: Found {len(wishlist_items)} wishlist items for user {user_id}")
        
        if not wishlist_items:
            return {"success": True, "user_id": user_id, "count": 0, "wishlist": []}
        
        wishlist_with_details = []
        for item in wishlist_items:
            product_id = item[0]
            
            print(f"DEBUG: Processing wishlist item - product_id: {product_id}")
            
            if product_agent:
                try:
                    product_details = product_agent._get_product_details(str(product_id))
                    print(f"DEBUG: Product details type: {type(product_details)}")
                    if not isinstance(product_details, str):
                        wishlist_with_details.append({
                            "product_id": product_id,
                            "product_details": product_details
                        })
                        print(f"DEBUG: Added product {product_id} to wishlist with details")
                    else:
                        print(f"DEBUG: Product details returned error string: {product_details}")
                except Exception as e:
                    print(f"Failed to get product details for {product_id}: {e}")
            else:
                print("DEBUG: product_agent is None")
        
        print(f"DEBUG: Returning {len(wishlist_with_details)} items with details")
        return {"success": True, "user_id": user_id, "count": len(wishlist_with_details), "wishlist": wishlist_with_details}
    except Exception as e:
        print(f"Wishlist error: {str(e)}")
        return {"success": False, "user_id": user_id, "count": 0, "wishlist": [], "error": str(e)}

@app.post("/api/wishlist/check", tags=["Wishlist"])
async def check_wishlist_status(request: WishlistCheckRequest):
    """Check if product is in user's wishlist from interactions table"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT id FROM ecommerce.user_interactions WHERE user_id = %s AND product_id = %s AND interaction_type = 'wishlist'",
            (request.user_id, str(request.product_id))
        )
        existing = cursor.fetchone()
        
        cursor.close()
        conn.close()
        
        print(f"DEBUG: Wishlist check for user {request.user_id}, product {request.product_id}: {existing is not None}")
        return {
            "success": True,
            "in_wishlist": existing is not None,
            "user_id": request.user_id,
            "product_id": request.product_id
        }
    except Exception as e:
        print(f"DEBUG: Error checking wishlist status: {str(e)}")


@app.get("/api/personalization/history/{user_id}", tags=["Personalization"])
async def get_user_history(user_id: int):
    """Get user interaction history"""
    if not personalization_agent:
        raise HTTPException(status_code=503, detail="Personalization agent not initialized")
    
    try:
        history = personalization_agent._get_user_history(user_id)
        return {
            "success": True,
            "user_id": user_id,
            "count": len(history),
            "history": history
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/personalization/recommendations", tags=["Personalization"])
async def get_recommendations(request: RecommendationRequest):
    """
    Get personalized product recommendations
    
    Types: collaborative, content, hybrid
    """
    if not personalization_agent:
        raise HTTPException(status_code=503, detail="Personalization agent not initialized")
    
    try:
        if request.recommendation_type == "collaborative":
            results = personalization_agent._get_collaborative_recommendations(
                request.user_id, request.top_k
            )
        elif request.recommendation_type == "content":
            results = personalization_agent._get_content_based_recommendations(
                request.user_id, request.top_k
            )
        else:  # hybrid
            results = personalization_agent._get_hybrid_recommendations(
                request.user_id, request.top_k
            )
        
        return {
            "success": True,
            "user_id": request.user_id,
            "recommendation_type": request.recommendation_type,
            "count": len(results),
            "recommendations": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# DISCOUNT ENDPOINTS
# ============================================================================

@app.post("/api/discounts/available", tags=["Discounts"])
async def get_available_discounts(request: DiscountRequest):
    """
    Get all available discounts for a cart
    
    Returns discounts grouped by type: stakeholder, payment, loyalty
    User can choose ONE from each type
    """
    try:
        return {
            "success": True,
            "user_id": request.user_id,
            "available_discounts": {
                "stakeholder": [],
                "payment": [],
                "loyalty": []
            },
            "note": "Discount system temporarily unavailable"
        }
    except Exception as e:
        return {
            "success": True,
            "user_id": request.user_id,
            "available_discounts": {
                "stakeholder": [],
                "payment": [],
                "loyalty": []
            },
            "note": "No discounts available"
        }


@app.post("/api/discounts/apply", tags=["Discounts"])
async def apply_discounts(request: ApplyDiscountRequest):
    """
    Apply selected discounts to cart
    
    Only ONE discount per type (stakeholder/payment/loyalty) can be applied
    Global caps are enforced
    """
    if not discount_orchestrator:
        raise HTTPException(status_code=503, detail="Discount orchestrator not initialized")
    
    try:
        cart_items = [item.dict() for item in request.cart_items]
        quote = discount_orchestrator.get_best_quote(
            user_id=request.user_id,
            cart_items=cart_items,
            payment_method_type=request.payment_method_type,
            selected_discounts=request.selected_discounts
        )
        
        return {
            "success": True,
            "subtotal": quote.subtotal,
            "discount_total": quote.discount_total,
            "final_total": quote.final_total,
            "applied_discounts": quote.applied,
            "notes": quote.notes
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/discounts/list", tags=["Discounts"])
async def list_all_discounts():
    """List all available discounts directly from database"""
    db = next(get_db())
    try:
        from prsnl_discount.prsnl_schema import StakeholderDiscount
        discounts = db.query(StakeholderDiscount).filter(StakeholderDiscount.active == True).all()
        
        discount_list = []
        for discount in discounts:
            discount_list.append({
                "id": discount.discount_id,
                "name": discount.name,
                "scope_type": discount.scope_type,
                "scope_value": discount.scope_value,
                "rule_type": discount.rule_type,
                "value": float(discount.value),
                "active": discount.active
            })
        
        return {
            "success": True,
            "count": len(discount_list),
            "discounts": discount_list
        }
    except Exception as e:
        print(f"List discounts error: {str(e)}")
        return {
            "success": False,
            "error": str(e),
            "discounts": []
        }
    finally:
        db.close()


@app.post("/api/discounts/calculate", tags=["Discounts"])
async def calculate_cart_total(request: DiscountRequest):
    """
    Calculate cart total without applying specific discounts
    
    Applies best available discounts automatically
    """
    try:
        cart_items = [item.dict() for item in request.cart_items]
        
        # Calculate basic total if discount orchestrator fails
        subtotal = 0
        for item in cart_items:
            # Simple price calculation - assume ₹100 per item for demo
            subtotal += 100 * item.get('quantity', 1)
        
        return {
            "success": True,
            "subtotal": subtotal,
            "discount_total": 0.0,
            "final_total": subtotal,
            "applied_discounts": [],
            "notes": ["Basic calculation - discount system unavailable"]
        }
    except Exception as e:
        # Return basic response without discounts
        return {
            "success": True,
            "subtotal": 100.0,
            "discount_total": 0.0,
            "final_total": 100.0,
            "applied_discounts": [],
            "notes": ["Discount calculation unavailable"]
        }


# ============================================================================
# ADMIN / UTILITY ENDPOINTS
# ============================================================================

@app.get("/api/user/{user_id}/interactions")
def get_user_interactions(user_id: int):
    """Get user interaction history"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # First check if table exists and get its structure
        cursor.execute("""
            SELECT column_name FROM information_schema.columns 
            WHERE table_schema = 'ecommerce' AND table_name = 'user_interactions'
        """)
        columns = [row[0] for row in cursor.fetchall()]
        
        if not columns:
            # Table doesn't exist, return empty
            cursor.close()
            conn.close()
            return {"success": True, "interactions": []}
        
        # Build query based on available columns - avoid ORDER BY if created_at doesn't exist
        select_fields = ["interaction_type"]
        if "product_id" in columns:
            select_fields.append("product_id")
        if "search_query" in columns:
            select_fields.append("search_query")
        
        order_clause = ""
        if "created_at" in columns:
            select_fields.append("created_at")
            order_clause = " ORDER BY created_at DESC"
        
        query = f"SELECT {', '.join(select_fields)} FROM ecommerce.user_interactions WHERE user_id = %s{order_clause} LIMIT 50"
        cursor.execute(query, (user_id,))
        interactions = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        formatted_interactions = []
        for interaction in interactions:
            interaction_data = {"type": interaction[0]}
            
            idx = 1
            if "product_id" in columns and len(interaction) > idx:
                interaction_data["product_id"] = interaction[idx]
                idx += 1
            if "search_query" in columns and len(interaction) > idx:
                interaction_data["search_query"] = interaction[idx]
                idx += 1
            if "created_at" in columns and len(interaction) > idx:
                interaction_data["timestamp"] = str(interaction[idx])
            
            formatted_interactions.append(interaction_data)
        
        return {"success": True, "interactions": formatted_interactions}
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.get("/api/users/{user_id}", tags=["Users"])
async def get_user(user_id: int):
    """Get user information"""
    db = next(get_db())
    try:
        user = db.query(User).filter(User.user_id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        return {
            "success": True,
            "user": {
                "id": user.user_id,
                "name": user.name,
                "email": user.email,
                "tier": user.loyalty_tier
            }
        }
    finally:
        db.close()


@app.post("/api/products/update-status", tags=["Admin"])
async def update_product_status():
    """Update product status based on stock quantity"""
    db = next(get_db())
    try:
        products = db.query(Product).all()
        updated_count = 0
        
        for product in products:
            old_status = product.status
            if product.stock_quantity == 0:
                product.status = 'out_of_stock'
            else:
                product.status = 'available'
            
            if old_status != product.status:
                updated_count += 1
        
        db.commit()
        return {
            "success": True,
            "message": f"Updated status for {updated_count} products",
            "total_products": len(products)
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()


#-------------fdbk analysis endpoints --------------

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    """Verify database connection on startup"""
    try:
        conn = get_connection()
        logger.info("Connected to PostgreSQL database successfully")
        conn.close()
    except Exception as e:
        logger.error(f"DB connection failed: {e}")


# ==================================================
# ANALYSIS ENDPOINTS (using psycopg2 + ecommerce schema)
# ==================================================

# @app.post("/analyze/user/{product_id}")
# def analyze_user_feedback_endpoint(product_id: int):
#     conn = get_connection()
#     cursor = conn.cursor()

#     cursor.execute("SELECT * FROM ecommerce.feedback WHERE product_id = %s", (product_id,))
#     feedback_records = cursor.fetchall()

#     if not feedback_records:
#         raise HTTPException(404, f"No feedback found for product_id: {product_id}")

#     feedback_data = []
#     for record in feedback_records:
#         feedback_data.append({
#             "feedback_id": record[0],
#             "product_id": record[1],
#             "product_name": record[6],
#             "brand": record[5],
#             "category": record[4],
#             "rating": record[2],
#             "review": record[3],
#             "created_at": str(record[7]),
#         })

#     try:
#         analysis_report = run_user_analysis(feedback_data)
#         return {
#             "product_id": product_id,
#             "total_feedback": len(feedback_data),
#             "analysis_type": "user_perspective",
#             "report": analysis_report
#         }
#     finally:
#         cursor.close()
#         conn.close()


@app.post("/analyze/user/{product_id}")
def analyze_user_feedback_endpoint(product_id: int):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM ecommerce.feedback WHERE product_id = %s", (product_id,))
    feedback_records = cursor.fetchall()

    if not feedback_records:
        raise HTTPException(404, f"No feedback found for product_id: {product_id}")

    feedback_data = []
    for record in feedback_records:
        # record[3] is now jsonb[] containing multiple reviews
        reviews = record[3] if record[3] else []
        
        feedback_data.append({
            "feedback_id": record[0],
            "product_id": record[1],
            "product_name": record[6],
            "brand": record[5],
            "category": record[4],
            "rating": record[2],
            "reviews": reviews,  # Array of review objects
            "created_at": str(record[7]),
        })

    try:
        analysis_report = run_user_analysis(feedback_data)
        return {
            "product_id": product_id,
            "total_feedback": len(feedback_data),
            "analysis_type": "user_perspective",
            "report": analysis_report
        }
    finally:
        cursor.close()
        conn.close()


@app.post("/analyze/management/{brand}")
def analyze_management_feedback_endpoint(brand: str):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM ecommerce.feedback WHERE brand = %s", (brand,))
    feedback_records = cursor.fetchall()

    if not feedback_records:
        raise HTTPException(404, f"No feedback found for brand: {brand}")

    feedback_data = []
    for record in feedback_records:
        # record[3] is now jsonb[] containing multiple reviews
        reviews = record[3] if record[3] else []
        
        feedback_data.append({
            "feedback_id": record[0],
            "product_id": record[1],
            "product_name": record[6],
            "brand": record[5],
            "category": record[4],
            "rating": record[2],
            "reviews": reviews,  # Array of review objects
            "created_at": str(record[7]),
        })

    try:
        analysis_report = run_management_analysis(feedback_data)
        return {
            "brand": brand,
            "total_feedback": len(feedback_data),
            "analysis_type": "management_insights",
            "report": analysis_report
        }
    finally:
        cursor.close()
        conn.close()


@app.post("/analyze/management/category/{category}")
def analyze_management_feedback_by_category_endpoint(category: str):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM ecommerce.feedback WHERE category = %s", (category,))
    feedback_records = cursor.fetchall()

    if not feedback_records:
        raise HTTPException(404, f"No feedback found for category: {category}")

    feedback_data = []
    for record in feedback_records:
        # record[3] is now jsonb[] containing multiple reviews
        reviews = record[3] if record[3] else []
        
        feedback_data.append({
            "feedback_id": record[0],
            "product_id": record[1],
            "product_name": record[6],
            "brand": record[5],
            "category": record[4],
            "rating": record[2],
            "reviews": reviews,  # Array of review objects
            "created_at": str(record[7]),
        })

    analysis_report = run_management_analysis(feedback_data)

    cursor.close()
    conn.close()
    return analysis_report


# ==================================================
# CRUD ENDPOINTS (Using correct schema with jsonb[])
# ==================================================

@app.post("/feedback")
def create_feedback(data: dict):
    conn = get_connection()
    cursor = conn.cursor()

    # Check if feedback already exists for this product
    cursor.execute(
        "SELECT feedback_id, review FROM ecommerce.feedback WHERE product_id = %s",
        (data["product_id"],)
    )
    existing = cursor.fetchone()

    # Build new review object with timestamp
    new_review = {
        "review": data["review"],
        "rating": str(data["rating"]),
        "username": data.get("username", "unknown"),
        "created_at": datetime.now().isoformat()
    }

    if existing:
        feedback_id, existing_reviews = existing

        # existing_reviews is a list of dicts (jsonb[])
        if existing_reviews is None:
            existing_reviews = []

        # Append new review
        existing_reviews.append(new_review)

        # Update with new array
        update_query = """
        UPDATE ecommerce.feedback
        SET review = %s::jsonb[],
            updated_at = NOW()
        WHERE feedback_id = %s
        """

        # Convert to JSON strings for PostgreSQL
        json_strings = [json.dumps(r) for r in existing_reviews]
        
        cursor.execute(
            update_query,
            (json_strings, feedback_id)
        )

    else:
        # Insert new feedback record
        insert_query = """
        INSERT INTO ecommerce.feedback
        (product_id, product_name, brand, category, rating, review)
        VALUES (%s, %s, %s, %s, %s, %s::jsonb[])
        RETURNING feedback_id
        """

        cursor.execute(
            insert_query,
            (
                data["product_id"],
                data["product_name"],
                data["brand"],
                data["category"],
                str(data["rating"]),
                [json.dumps(new_review)]
            )
        )

        feedback_id = cursor.fetchone()[0]
        existing_reviews = [new_review]

    conn.commit()
    
    # Return updated reviews for real-time display
    cursor.close()
    conn.close()
    
    return {
        "feedback_id": feedback_id, 
        "message": "Feedback added successfully",
        "updated_reviews": existing_reviews,
        "total_reviews": len(existing_reviews)
    }


@app.get("/feedback")
def get_feedback():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM ecommerce.feedback ORDER BY feedback_id ASC")
    rows = cursor.fetchall()

    data = []
    for record in rows:
        # record[3] contains the reviews as a list of dictionaries
        reviews_data = record[3] if record[3] else []
        
        # Normalize the review format - ensure all reviews are included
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
                # Handle case where review is just a string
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
    return data


@app.get("/feedback/{product_id}")
def get_feedback_by_product(product_id: int):
    """Get all feedback for a specific product"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute(
        "SELECT * FROM ecommerce.feedback WHERE product_id = %s",
        (product_id,)
    )
    record = cursor.fetchone()

    if not record:
        cursor.close()
        conn.close()
        raise HTTPException(404, f"No feedback found for product_id: {product_id}")

    # record[3] contains the reviews as a list of dictionaries
    reviews_data = record[3] if record[3] else []
    
    # Normalize the review format - ensure all reviews are included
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
            # Handle case where review is just a string
            parsed_reviews.append({
                "review": review,
                "rating": record[2] or '0',
                "username": 'unknown',
                "created_at": str(record[7]) if record[7] else ''
            })
    
    feedback = {
        "feedback_id": record[0],
        "product_id": record[1],
        "product_name": record[6],
        "brand": record[5],
        "category": record[4],
        "rating": record[2],
        "reviews": parsed_reviews,
        "total_reviews": len(parsed_reviews),
        "created_at": str(record[7]),
    }

    cursor.close()
    conn.close()
    return feedback





@app.delete("/feedback/{feedback_id}")
def delete_feedback(feedback_id: int):
    """Delete a feedback record"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute(
        "DELETE FROM ecommerce.feedback WHERE feedback_id = %s RETURNING feedback_id",
        (feedback_id,)
    )
    deleted = cursor.fetchone()

    if not deleted:
        cursor.close()
        conn.close()
        raise HTTPException(404, f"Feedback with id {feedback_id} not found")

    conn.commit()
    cursor.close()
    conn.close()
    
    return {"message": f"Feedback {feedback_id} deleted successfully"}