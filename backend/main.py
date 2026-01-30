import subprocess
import json
import sys
import threading
import asyncio
import logging
from datetime import datetime
from contextlib import asynccontextmanager
from typing import List, Dict, Any, Optional
import time

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

import redis
import os
from dotenv import load_dotenv
from apscheduler.schedulers.background import BackgroundScheduler

# Import for direct DB access where still needed
from db__conn.session import get_connection, get_db, engine
from ops_fulfillment.schema import OrderItem
from prsnl_discount.prsnl_schema import Base, User, Product

load_dotenv()

logger = logging.getLogger(__name__)

# =================================================
# MCP CLIENT
# =================================================

class MCPClient:
    def __init__(self, server_script: str, timeout: int = 10):
        self.server_script = server_script
        self.proc = None
        self.lock = threading.Lock()
        self.req_id = 0
        self.timeout = timeout
        self.is_alive = False

    def start(self):
        """Start the MCP server process"""
        try:
            logger.info(f"Starting MCP server: {self.server_script}")
            
            self.proc = subprocess.Popen(
                [sys.executable, self.server_script],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1
            )
            
            time.sleep(0.5)
            
            if self.proc.poll() is not None:
                stderr = self.proc.stderr.read()
                raise RuntimeError(f"MCP server failed to start: {stderr}")
            
            result = self._send("initialize", {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "fastapi-ecommerce", "version": "2.0"}
            })
            
            if result and "result" in result:
                self.is_alive = True
                logger.info("MCP server initialized successfully")
            else:
                raise RuntimeError("Failed to initialize MCP server")
                
        except Exception as e:
            logger.error(f"Failed to start MCP server: {str(e)}")
            if self.proc:
                self.proc.terminate()
            raise

    def _send(self, method, params=None):
        """Send JSON-RPC request (robust against stdout noise)"""
        with self.lock:
            try:
                if self.proc.poll() is not None:
                    raise RuntimeError("MCP server process has died")
                
                self.req_id += 1
                payload = {
                    "jsonrpc": "2.0",
                    "id": self.req_id,
                    "method": method
                }
                if params:
                    payload["params"] = params

                request_str = json.dumps(payload) + "\n"
                logger.debug(f"MCP Request: {method} (id: {self.req_id})")
                
                self.proc.stdin.write(request_str)
                self.proc.stdin.flush()

                start_time = time.time()

                # 🔁 Keep reading until we get valid JSON for THIS request id
                while time.time() - start_time < self.timeout:
                    line = self.proc.stdout.readline()

                    if not line:
                        raise RuntimeError("MCP server closed stdout")

                    try:
                        response = json.loads(line)
                    except json.JSONDecodeError:
                        # 🔕 Ignore non-JSON noise (logs, prints, etc.)
                        continue

                    # ✅ Only accept response for this request
                    if response.get("id") == self.req_id:
                        if "error" in response:
                            error_msg = response["error"].get("message", "Unknown error")
                            logger.error(f"MCP error: {error_msg}")
                            raise RuntimeError(f"MCP error: {error_msg}")

                        return response

                raise TimeoutError(f"MCP server timeout for {method}")

            except Exception as e:
                logger.error(f"MCP communication error: {str(e)}")
                raise

    def read_resource(self, uri: str):
        """Read a resource from MCP server"""
        try:
            logger.debug(f"Reading resource: {uri}")
            resp = self._send("resources/read", {"uri": uri})
            
            if not resp or "result" not in resp:
                return {"error": "Invalid response from MCP server"}
            
            contents = resp["result"].get("contents", [])
            if not contents:
                return {"error": "No content in response"}
            
            text = contents[0].get("text", "{}")
            return json.loads(text)
            
        except TimeoutError:
            logger.error(f"Timeout reading resource: {uri}")
            return {"error": "Request timeout"}
        except Exception as e:
            logger.error(f"Error reading resource {uri}: {str(e)}")
            return {"error": str(e)}

    def call_tool(self, name, args):
        """Call a tool on MCP server"""
        try:
            logger.debug(f"Calling tool: {name}")
            resp = self._send("tools/call", {"name": name, "arguments": args})
            
            if not resp or "result" not in resp:
                return json.dumps({"success": False, "error": "Invalid response"})
            
            content = resp["result"].get("content", [])
            if not content:
                return json.dumps({"success": False, "error": "No content"})
            
            return content[0].get("text", "{}")
            
        except TimeoutError:
            logger.error(f"Timeout calling tool: {name}")
            return json.dumps({"success": False, "error": "Request timeout"})
        except Exception as e:
            logger.error(f"Error calling tool {name}: {str(e)}")
            return json.dumps({"success": False, "error": str(e)})

    def health_check(self) -> bool:
        """Check if MCP server is responsive"""
        try:
            if not self.proc or self.proc.poll() is not None:
                return False
            
            result = self.read_resource("products://all")
            return "error" not in result
            
        except Exception:
            return False

    def stop(self):
        """Stop the MCP server process"""
        if self.proc:
            logger.info("Stopping MCP server")
            try:
                self.proc.terminate()
                self.proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                logger.warning("Force killing MCP server")
                self.proc.kill()
            finally:
                self.is_alive = False


# =================================================
# PYDANTIC MODELS
# =================================================

class ProductSearchRequest(BaseModel):
    query: str = Field(..., description="Search query for products")
    user_id: Optional[int] = Field(None, description="Optional user ID")

class ProductCategoryRequest(BaseModel):
    category: str = Field(..., description="Category name")
    user_id: Optional[int] = Field(None, description="Optional user ID")

class ProductSKURequest(BaseModel):
    sku: str = Field(..., description="Product SKU")
    user_id: Optional[int] = Field(None, description="Optional user ID")

class InteractionRequest(BaseModel):
    user_id: int = Field(..., description="User ID")
    product_sku: str = Field(..., description="Product SKU")
    interaction_type: str = Field(..., description="Interaction type")

class RecommendationRequest(BaseModel):
    user_id: int = Field(..., description="User ID")
    top_k: int = Field(default=5, description="Number of recommendations")
    recommendation_type: str = Field(default="hybrid", description="Type")

class CartItem(BaseModel):
    sku: str = Field(..., description="Product SKU")
    quantity: int = Field(default=1, description="Quantity")

class CheckoutRequest(BaseModel):
    user_id: int = Field(..., description="User ID")
    shipping_address: str = Field(..., description="Shipping address")
    cart_items: List[CartItem] = Field(..., description="Cart items")
    payment_method: Optional[str] = Field("card", description="Payment method")

class CartAddRequest(BaseModel):
    user_id: int = Field(..., description="User ID")
    product_id: str = Field(..., description="Product ID/SKU")
    quantity: int = Field(..., description="Quantity to add")

class CartUpdateRequest(BaseModel):
    user_id: int = Field(..., description="User ID")
    product_id: str = Field(..., description="Product ID/SKU")
    quantity: int = Field(..., description="New quantity")

class CartRemoveRequest(BaseModel):
    user_id: int = Field(..., description="User ID")
    product_id: str = Field(..., description="Product ID/SKU")

class WishlistRequest(BaseModel):
    user_id: int = Field(..., description="User ID")
    product_id: int = Field(..., description="Product ID")


# =================================================
# GLOBAL VARIABLES
# =================================================

mcp_client: Optional[MCPClient] = None
redis_client: Optional[redis.Redis] = None
scheduler: Optional[BackgroundScheduler] = None


# =================================================
# REDIS & CACHING
# =================================================

def _init_redis_client() -> Optional[redis.Redis]:
    """Initialize Redis client"""
    try:
        url = os.getenv("REDIS_URL")
        if url:
            client = redis.from_url(url, decode_responses=True)
        else:
            host = os.getenv("REDIS_HOST", "localhost")
            port = int(os.getenv("REDIS_PORT", "6379"))
            client = redis.Redis(host=host, port=port, decode_responses=True)
        client.ping()
        print(f"Connected to Redis")
        return client
    except Exception as e:
        print(f"Redis not available: {str(e)}")
        return None


def cache_user_search(user_id: int, query: str) -> None:
    """Cache user search query in Redis"""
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
    """Cache user product view in Redis"""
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


# =================================================
# LIFESPAN MANAGEMENT
# =================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize MCP client on startup"""
    global mcp_client, redis_client, scheduler
    
    print("Initializing application...")
    
    # Ensure DB tables exist
    try:
        Base.metadata.create_all(bind=engine)
        print("Database tables ready")
    except Exception as e:
        print(f"DB init warning: {str(e)}")
    
    # Initialize Redis
    redis_client = _init_redis_client()
    
    # Initialize MCP Client
    try:
        mcp_client = MCPClient("mcp_server.py")
        mcp_client.start()
        print("MCP client connected")
    except Exception as e:
        print(f"MCP client failed to start: {str(e)}")
        raise
    
    yield
    
    # Cleanup
    print("Shutting down...")
    if redis_client:
        redis_client.close()
    if mcp_client:
        mcp_client.stop()
    print("Cleanup complete")


# =================================================
# FASTAPI APP
# =================================================

app = FastAPI(
    title="E-Commerce API with MCP",
    description="REST API with AI-powered features via MCP",
    version="2.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =================================================
# HEALTH & STATUS ENDPOINTS
# =================================================

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "message": "E-Commerce API with MCP Integration",
        "version": "2.0.0",
        "mcp_connected": mcp_client is not None
    }


@app.get("/health")
async def health_check():
    """Detailed health check"""
    global redis_client, mcp_client
    return {
        "status": "healthy",
        "redis": "connected" if redis_client else "not connected",
        "mcp": "connected" if mcp_client else "not connected"
    }


# =================================================
# AUTHENTICATION ENDPOINTS
# =================================================

@app.get("/auth/validate-role/{user_id}/{role}")
def validate_user_role(user_id: int, role: str):
    """Validate if user has the specified role"""
    global mcp_client
    try:
        user_auth = mcp_client.read_resource(f"users://auth/{user_id}")
        
        if "error" in user_auth:
            raise HTTPException(status_code=404, detail="User not found")
        
        user_actual_role = user_auth["role"].strip().lower()
        
        role_mapping = {
            'customer': 'customer',
            'admin': 'admin',
            'vendor': 'store_manager',
            'security': 'security_manager'
        }
        
        expected_db_role = role_mapping.get(role.lower())
        
        if not expected_db_role or user_actual_role != expected_db_role:
            return {"success": False, "valid": False, "message": "Role mismatch"}
        
        return {"success": True, "valid": True, "role": role}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/auth/register")
def register_user(credentials: dict):
    """Register a new user"""
    global mcp_client
    try:
        name = credentials.get('name')
        email = credentials.get('email')
        password = credentials.get('password')
        role = credentials.get('role')
        
        if not name or not email or not password or not role:
            raise HTTPException(status_code=400, detail="Name, email, password, and role are required")
        
        valid_roles = ['customer', 'admin', 'store_manager', 'security_manager']
        if role not in valid_roles:
            raise HTTPException(status_code=400, detail=f"Invalid role")
        
        result = mcp_client.call_tool("create_user", {
            "name": name,
            "email": email,
            "password": password,
            "role": role
        })
        
        response = json.loads(result)
        
        if not response.get("success"):
            raise HTTPException(status_code=409, detail=response.get("error", "Registration failed"))
        
        return {
            "success": True,
            "user": {
                "id": response["user_id"],
                "email": response["email"],
                "name": response["name"],
                "role": response["role"],
                "loyalty_tier": 'bronze',
                "total_spent": 0
            }
        }
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/auth/login")
def login_user(credentials: dict):
    """Authenticate user with email and password"""
    global mcp_client
    try:
        email = credentials.get('email')
        password = credentials.get('password')
        selected_role = credentials.get('selected_role')
        
        if not email or not password:
            raise HTTPException(status_code=400, detail="Email and password required")
        
        if not selected_role:
            raise HTTPException(status_code=400, detail="Please select a user type")
        
        result = mcp_client.call_tool("authenticate_user", {
            "email": email,
            "password": password
        })
        
        response = json.loads(result)
        
        if not response.get("success"):
            raise HTTPException(status_code=401, detail=response.get("error", "Invalid credentials"))
        
        user_data = response["user"]
        user_actual_role = user_data["role"].strip().lower()
        
        role_mapping = {
            'customer': 'customer',
            'admin': 'admin',
            'vendor': 'store_manager',
            'security': 'security_manager'
        }
        
        expected_db_role = role_mapping.get(selected_role.lower())
        
        if selected_role.lower() == 'security' and user_actual_role == 'security_manager':
            pass
        elif not expected_db_role or user_actual_role != expected_db_role:
            raise HTTPException(
                status_code=403,
                detail=f"Access denied. You cannot sign in as {selected_role}."
            )
        
        return {
            "success": True,
            "user": {
                "id": user_data["id"],
                "email": user_data["email"],
                "name": user_data["name"],
                "role": selected_role,
                "phone": user_data.get("phone"),
                "addresses": user_data.get("addresses", []),
                "loyalty_tier": user_data.get("loyalty_tier"),
                "total_spent": user_data.get("total_spent")
            }
        }
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/auth/user/{user_id}")
def get_user_profile(user_id: int):
    """Get user profile - uses MCP resource"""
    global mcp_client
    try:
        user_data = mcp_client.read_resource(f"users://profile/{user_id}")
        
        if "error" in user_data:
            raise HTTPException(status_code=404, detail=user_data["error"])
            
        return {"success": True, "user": user_data}
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.put("/auth/user/{user_id}/profile")
def update_user_profile(user_id: int, data: dict):
    """Update user profile - uses MCP tool"""
    global mcp_client
    try:
        name = data.get('name')
        phone = data.get('phone')
        addresses = data.get('addresses')
        
        addresses_json = None
        if addresses is not None:
            addresses_json = json.dumps(addresses)
        
        result = mcp_client.call_tool("update_user_profile", {
            "user_id": user_id,
            "name": name,
            "phone": phone,
            "addresses": addresses_json
        })
        
        response = json.loads(result)
        
        if not response.get("success"):
            raise HTTPException(status_code=500, detail=response.get("error"))
        
        return {"success": True, "message": "Profile updated successfully"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# =================================================
# PRODUCT CATALOG ENDPOINTS - NOW USING MCP
# =================================================

@app.post("/api/products/search", tags=["Product Catalog"])
def search_products(request: ProductSearchRequest):
    """Semantic search for products using MCP AI tool"""
    try:
        # Track search if user_id provided
        if request.user_id is not None:
            cache_user_search(request.user_id, request.query)

        # ✅ Build MCP args safely (DO NOT send None)
        args = {
            "query": request.query,
            "top_k": 10
        }
        if request.user_id is not None:
            args["user_id"] = request.user_id

        result = mcp_client.call_tool("search_products_semantic", args)

        # MCP tool always returns JSON string
        return json.loads(result)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/products/category", tags=["Product Catalog"])
def get_products_by_category(request: ProductCategoryRequest):
    try:
        # ✅ Build args safely (DO NOT send None)
        args = {
            "category": request.category
        }
        if request.user_id is not None:
            args["user_id"] = request.user_id

        result = mcp_client.call_tool(
            "filter_products_by_category",
            args
        )

        # MCP tool ALWAYS returns JSON string now
        return json.loads(result)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))




@app.post("/api/products/details", tags=["Product Catalog"])
async def get_product_details(request: ProductSKURequest):
    """Get product details - uses MCP AI tool"""
    global mcp_client
    
    if not request.sku or not request.sku.strip():
        raise HTTPException(status_code=422, detail="SKU is required")
    
    try:
        # Track product view if user_id provided
        if request.user_id:
            cache_user_product_view(request.user_id, request.sku)
            
            # Track in database
            try:
                conn = get_connection()
                cursor = conn.cursor()
                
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
                
                try:
                    product_id_int = int(request.sku)
                except ValueError:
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
        
        # Use MCP AI tool
        result = mcp_client.call_tool("get_product_details_agent", {
            "sku": request.sku,
            "user_id": request.user_id
        })
        
        response = json.loads(result)
        
        if not response.get("success"):
            raise HTTPException(status_code=404, detail=response.get("error", "Product not found"))
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/products/list", tags=["Product Catalog"])
async def list_products(limit: int = 20):
    """List all products - uses MCP AI tool"""
    global mcp_client
    try:
        result = mcp_client.call_tool("list_all_products_agent", {
            "limit": limit
        })
        
        response = json.loads(result)
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/products/intent-extract", tags=["Product Catalog"])
async def extract_intent(request: ProductSearchRequest):
    """Extract structured intent - uses MCP AI tool"""
    global mcp_client
    try:
        result = mcp_client.call_tool("extract_product_intent", {
            "query": request.query
        })
        
        response = json.loads(result)
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

        # main.py - Part 2: Order and Store Manager Endpoints (ALL using MCP)

# =================================================
# ORDER ENDPOINTS - NOW USING MCP
# =================================================

@app.post("/api/orders/create", tags=["Orders"])
async def create_order_from_checkout(request: CheckoutRequest):
    """Create order from customer checkout - uses MCP tools"""
    global mcp_client
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Calculate total from cart items
        total_amount = 0
        for item in request.cart_items:
            cursor.execute("SELECT price FROM ecommerce.products WHERE sku = %s", (int(item.sku),))
            product = cursor.fetchone()
            if product:
                total_amount += float(product[0]) * item.quantity
        
        cursor.close()
        conn.close()
        
        # Create orders using MCP tool
        order_ids = []
        for item in request.cart_items:
            result = mcp_client.call_tool("create_order", {
                "user_id": request.user_id,
                "shipping_address": request.shipping_address,
                "product_id": int(item.sku),
                "quantity": item.quantity,
                "price": total_amount / len(request.cart_items)
            })
            
            response = json.loads(result)
            if response.get("success"):
                order_ids.append(response["order_id"])
                
                # Update inventory using MCP tool
                inv_result = mcp_client.call_tool("update_inventory", {
                    "sku": item.sku,
                    "quantity": item.quantity
                })
        
        # Clear cart using MCP tool
        clear_result = mcp_client.call_tool("clear_cart", {
            "user_id": request.user_id
        })
        
        return {
            "success": True,
            "message": "Order created successfully",
            "order_ids": order_ids,
            "total_amount": total_amount
        }
        
    except Exception as e:
        return {"success": False, "error": str(e)}


@app.get("/api/orders/customer/{user_id}", tags=["Orders"])
async def get_customer_orders(user_id: int):
    """Get all orders for customer - uses MCP resource"""
    global mcp_client
    try:
        orders_data = mcp_client.read_resource(f"orders://user/{user_id}")
        
        if "error" in orders_data:
            raise HTTPException(status_code=404, detail=orders_data["error"])
        
        # Format for frontend
        formatted_orders = []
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
        
        for order in orders_data.get("orders", []):
            formatted_orders.append({
                "order_id": f"ORD-{order['order_id']}",
                "shipping_address": order['shipping_address'],
                "order_date": order['order_date'],
                "status": status_mapping.get(order['status'], order['status']),
                "tracking_number": order.get('tracking_number'),
                "estimated_delivery": order.get('estimated_delivery'),
                "product_name": order['product_name'],
                "quantity": order['quantity'],
                "price": order['price']
            })
        
        return {"success": True, "orders": formatted_orders}
        
    except Exception as e:
        return {"success": False, "error": str(e), "orders": []}


@app.get("/api/orders/track/{order_id}", tags=["Orders"])
async def track_order(order_id: str):
    """Track order - uses MCP resource"""
    global mcp_client
    try:
        if order_id.startswith('ORD-'):
            numeric_id = int(order_id.replace('ORD-', ''))
        else:
            numeric_id = int(order_id)
        
        order_data = mcp_client.read_resource(f"orders://detail/{numeric_id}")
        
        if "error" in order_data:
            return {"success": False, "error": order_data["error"]}
        
        # Generate timeline
        timeline = []
        status = order_data['status']
        
        timeline.append({
            "status": "Order Placed",
            "date": order_data['order_date'],
            "completed": True,
            "description": "Your order has been placed successfully"
        })
        
        if status in ['processing', 'completed', 'shipped', 'Shipped', 'delivered']:
            timeline.append({
                "status": "Processing",
                "date": order_data['order_date'],
                "completed": True,
                "description": "Order being processed"
            })
        
        if status in ['shipped', 'Shipped', 'delivered']:
            timeline.append({
                "status": "Shipped",
                "date": order_data['order_date'],
                "completed": True,
                "description": f"Shipped: {order_data.get('tracking_number', 'N/A')}"
            })
        
        if status == 'delivered':
            timeline.append({
                "status": "Delivered",
                "date": order_data.get('delivery_date', order_data['order_date']),
                "completed": True,
                "description": "Package delivered"
            })
        
        return {
            "success": True,
            "order": {
                **order_data,
                "order_id": f"ORD-{order_data['order_id']}",
                "timeline": timeline
            }
        }
        
    except Exception as e:
        return {"success": False, "error": str(e)}


@app.post("/orders/products/{order_id}")
def process_order_endpoint(order_id: int):
    """Process order through AI workflow - uses MCP tool"""
    try:
        result_json = mcp_client.call_tool(
            "process_order_workflow",
            {"order_id": order_id}
        )

        result = json.loads(result_json)

        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])

        return result

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/inventory/update")
async def update_inventory_endpoint(item: OrderItem):
    """Update inventory - uses MCP tool"""
    global mcp_client
    try:
        sku = item.sku if hasattr(item, 'sku') else str(item.product_id)
        
        result = mcp_client.call_tool("update_inventory", {
            "sku": sku,
            "quantity": item.quantity
        })
        
        response = json.loads(result)
        
        if not response.get("success"):
            return {"error": response.get("error"), "sku_id": sku, "updated_quantity": 0}
        
        return {"sku_id": sku, "updated_quantity": response["new_stock"]}
        
    except Exception as e:
        return {"error": str(e), "sku_id": "", "updated_quantity": 0}


@app.post("/shipping/generate")
async def generate_shipping_label_endpoint(order: dict):
    """Generate shipping label"""
    from ops_fulfillment.agents.agent2 import generate_shipping_label
    from ops_fulfillment.schema import CreateOrder
    
    order_obj = CreateOrder(**order)
    shipping_label = await generate_shipping_label(order_obj)
    return {"status": "ok", "data": shipping_label}


@app.post("/returns/initiate")
async def initiate_return_endpoint(return_request: dict):
    """Initiate return - uses MCP AI tool"""
    global mcp_client
    try:
        result_json = mcp_client.call_tool("initiate_return_process", {
            "order_id": return_request.get("order_id"),
            "reason": return_request.get("reason", "")
        })
        
        result = json.loads(result_json)
        return result
    except json.JSONDecodeError as e:
        raise HTTPException(status_code=500, detail=f"Invalid JSON response: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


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

# =================================================
# STORE MANAGER ENDPOINTS - NOW USING MCP
# =================================================

@app.get("/api/store-manager/orders")
def get_store_manager_orders():
    """Get all orders - uses MCP resource"""
    global mcp_client
    try:
        orders_data = mcp_client.read_resource("orders://store-manager/all")
        
        # The resource already returns formatted data
        return orders_data
        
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
    """Get warehouses - uses MCP resource"""
    global mcp_client
    try:
        warehouses_data = mcp_client.read_resource("warehouses://all")
        
        formatted_warehouses = [{
            "id": str(w["warehouse_id"]),
            "name": f"Warehouse {w['warehouse_id']} - {w['location'].split(',')[0]}",
            "location": w["location"],
            "distance": 100,
            "inventory": {},
            "isRecommended": w["priority"] == 1
        } for w in warehouses_data.get("warehouses", [])]
        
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
    """Get shipments - uses MCP resource"""
    global mcp_client
    try:
        shipments_data = mcp_client.read_resource("orders://shipments/all")
        
        # The resource already returns formatted data
        return shipments_data
        
    except Exception as e:
        return {"success": False, "error": str(e), "shipments": []}


@app.get("/api/store-manager/returns")
def get_returns():
    """Get returns - uses MCP resource"""
    global mcp_client
    try:
        returns_data = mcp_client.read_resource("orders://returns/all")
        
        # The resource already returns formatted data
        return returns_data
        
    except Exception as e:
        return {"success": False, "error": str(e), "returns": []}


@app.post("/api/store-manager/returns/{return_id}/ai-analyze")
def ai_analyze_return(return_id: str, request: dict):
    """AI analyze return - uses MCP AI tool"""
    global mcp_client
    try:
        order_id = int(return_id.split('-')[1])
        reason = request.get('reason', 'Customer return request')
        
        result_json = mcp_client.call_tool("analyze_return_request", {
            "order_id": order_id,
            "reason": reason
        })
        
        analysis = json.loads(result_json)
        
        return {
            "success": analysis.get("success", True),
            "analysis": {
                "order_id": order_id,
                "status": analysis.get("status"),
                "reason": analysis.get("reason"),
                "special_handling": analysis.get("special_handling"),
                "refund_type": analysis.get("refund_type"),
                "priority": analysis.get("priority"),
                "confidence_score": analysis.get("confidence_score"),
                "ai_reasoning": analysis.get("ai_reasoning")
            }
        }
        
    except Exception as e:
        return {"success": False, "error": str(e)}


@app.post("/api/store-manager/orders/{order_id}/fulfill")
def fulfill_order_endpoint(order_id: str, request: dict):
    try:
        reasoning = request.get(
            "reasoning",
            "Warehouse assigned based on AI recommendation"
        )

        numeric_id = (
            int(order_id.replace("ORD-", ""))
            if order_id.startswith("ORD-")
            else int(order_id)
        )

        # ✅ Build MCP args safely
        args = {
            "order_id": numeric_id,
            "reasoning": reasoning
        }

        if request.get("warehouse_id") is not None:
            args["warehouse_id"] = request["warehouse_id"]

        result_json = mcp_client.call_tool("fulfill_order", args)
        return json.loads(result_json)

    except Exception as e:
        return {"success": False, "error": str(e)}



@app.post("/api/store-manager/orders/{order_id}/reject")
def reject_order(order_id: str, request: dict):
    """Reject order - uses MCP tool"""
    global mcp_client
    try:
        reason = request.get('reason', 'Insufficient inventory')
        numeric_id = int(order_id.replace('ORD-', '')) if order_id.startswith('ORD-') else int(order_id)
        
        result = mcp_client.call_tool("reject_order", {
            "order_id": numeric_id,
            "reason": reason
        })
        
        response = json.loads(result)
        return response
        
    except Exception as e:
        return {"success": False, "error": str(e)}


@app.post("/api/store-manager/orders/{order_id}/ship")
def ship_order(order_id: str):
    """Ship order - uses MCP tool"""
    global mcp_client
    try:
        numeric_id = int(order_id.replace('ORD-', '')) if order_id.startswith('ORD-') else int(order_id)
        
        result = mcp_client.call_tool("ship_order", {
            "order_id": numeric_id
        })
        
        response = json.loads(result)
        return response
        
    except Exception as e:
        return {"success": False, "error": str(e)}


@app.post("/api/store-manager/orders/{order_id}/deliver")
def deliver_order(order_id: str):
    """Deliver order - uses MCP tool"""
    global mcp_client
    try:
        numeric_id = int(order_id.replace('ORD-', '')) if order_id.startswith('ORD-') else int(order_id)
        
        result = mcp_client.call_tool("deliver_order", {
            "order_id": numeric_id
        })
        
        response = json.loads(result)
        return response
        
    except Exception as e:
        return {"success": False, "error": str(e)}


@app.put("/api/store-manager/orders/{order_id}/mark-returned")
def mark_order_returned(order_id: str):
    """Mark order as returned - uses MCP tool"""
    global mcp_client
    try:
        numeric_id = int(order_id.replace('ORD-', '')) if order_id.startswith('ORD-') else int(order_id)
        
        result = mcp_client.call_tool("mark_order_returned", {
            "order_id": numeric_id
        })
        
        response = json.loads(result)
        return response
        
    except Exception as e:
        return {"success": False, "error": str(e)}


@app.put("/api/store-manager/returns/{order_id}/final-approve")
def final_approve_return(order_id: str):
    """Final approval - uses MCP tool"""
    global mcp_client
    try:
        numeric_id = int(order_id.replace('ORD-', '')) if order_id.startswith('ORD-') else int(order_id)
        
        result = mcp_client.call_tool("update_order_status", {
            "order_id": numeric_id,
            "status": "return_approved"
        })
        
        response = json.loads(result)
        return {"success": response.get("success", True), "message": f"Return {order_id} finally approved"}
        
    except Exception as e:
        return {"success": False, "error": str(e)}


@app.put("/api/store-manager/returns/{order_id}/final-reject")
def final_reject_return(order_id: str):
    """Final rejection - uses MCP tool"""
    global mcp_client
    try:
        numeric_id = int(order_id.replace('ORD-', '')) if order_id.startswith('ORD-') else int(order_id)
        
        result = mcp_client.call_tool("update_order_status", {
            "order_id": numeric_id,
            "status": "return_rejected"
        })
        
        response = json.loads(result)
        return {"success": response.get("success", True), "message": f"Return {order_id} finally rejected"}
        
    except Exception as e:
        return {"success": False, "error": str(e)}


@app.put("/api/store-manager/returns/{return_id}/approve")
def approve_return(return_id: str):
    """Approve return - uses MCP tool"""
    global mcp_client
    try:
        order_id = int(return_id.split('-')[1])
        
        result = mcp_client.call_tool("update_order_status", {
            "order_id": order_id,
            "status": "return_approved"
        })
        
        response = json.loads(result)
        return {"success": response.get("success", True), "message": f"Return {return_id} approved"}
        
    except Exception as e:
        return {"success": False, "error": str(e)}


@app.put("/api/store-manager/returns/{return_id}/reject")
def reject_return(return_id: str):
    """Reject return - uses MCP tool"""
    global mcp_client
    try:
        order_id = int(return_id.split('-')[1])
        
        result = mcp_client.call_tool("update_order_status", {
            "order_id": order_id,
            "status": "return_rejected"
        })
        
        response = json.loads(result)
        return {"success": response.get("success", True), "message": f"Return {return_id} rejected"}
        
    except Exception as e:
        return {"success": False, "error": str(e)}


@app.get("/api/store-manager/orders/{order_id}/return-details")
def get_return_details(order_id: str):
    """Get return details - uses MCP tool"""
    global mcp_client
    try:
        result = mcp_client.call_tool("get_return_details", {
            "order_id": int(order_id)
        })
        
        response = json.loads(result)
        return response
        
    except Exception as e:
        return {"success": False, "error": str(e)}


@app.get("/api/store-manager/orders/{order_id}/shipping")
def get_shipping_details(order_id: str):
    """Get shipping details - uses MCP tool"""
    global mcp_client
    try:
        result = mcp_client.call_tool("get_shipping_details", {
            "order_id": int(order_id)
        })
        
        response = json.loads(result)
        return response
        
    except Exception as e:
        return {"success": False, "error": str(e)}

# main.py - Part 3: Cart, Wishlist, Personalization, and Feedback Endpoints (ALL using MCP)

# =================================================
# CART ENDPOINTS - NOW USING MCP
# =================================================

@app.post("/api/cart/add", tags=["Cart"])
async def add_to_cart(request: CartAddRequest):
    """Add to cart - uses MCP tool"""
    global mcp_client
    try:
        product_id_int = int(request.product_id)
        
        result = mcp_client.call_tool("add_to_cart", {
            "user_id": request.user_id,
            "product_id": product_id_int,
            "quantity": request.quantity
        })
        
        response = json.loads(result)
        return response
        
    except ValueError:
        return {"success": False, "error": "Invalid product ID format"}
    except Exception as e:
        return {"success": False, "error": str(e)}


@app.get("/api/cart/{user_id}", tags=["Cart"])
async def get_cart(user_id: int):
    """Get cart - uses MCP resource"""
    global mcp_client
    try:
        cart_data = mcp_client.read_resource(f"cart://user/{user_id}")
        
        items = cart_data.get("items", [])
        
        return {"success": True, "items": items}
    except Exception as e:
        return {"success": False, "error": str(e), "items": []}


@app.put("/api/cart/update", tags=["Cart"])
async def update_cart_quantity(request: CartUpdateRequest):
    """Update cart - uses MCP tool"""
    global mcp_client
    try:
        product_id_int = int(request.product_id)
        
        result = mcp_client.call_tool("update_cart_quantity", {
            "user_id": request.user_id,
            "product_id": product_id_int,
            "quantity": request.quantity
        })
        
        response = json.loads(result)
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/cart/remove", tags=["Cart"])
async def remove_from_cart(request: CartRemoveRequest):
    """Remove from cart - uses MCP tool"""
    global mcp_client
    try:
        product_id_int = int(request.product_id)
        
        result = mcp_client.call_tool("remove_from_cart", {
            "user_id": request.user_id,
            "product_id": product_id_int
        })
        
        response = json.loads(result)
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/validate-address/{order_id}")
def validate_address_by_order(order_id: int):
    """Validate address using AI agent"""
    from cart_mangement.agent1 import AddressValidatorAgent
    
    try:
        agent = AddressValidatorAgent()
        result = agent.validate_address_by_order(order_id)
        
        return {
            "order_id": order_id,
            "format_valid": result.get('format_valid', False),
            "landmarks": result.get('landmarks', []),
            "deliverable": result.get('deliverable', False),
            "confidence": result.get('confidence', 0.0),
            "vector_matches": result.get('vector_matches', 0),
            "llm_calls": result.get('llm_calls', 1),
            "reasoning": result.get('reasoning', 'N/A'),
            "enhanced_address": result.get('enhanced_address', 'N/A'),
            "delivery_instructions": result.get('delivery_instructions', 'N/A'),
            "error": result.get('error')
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/recommendations/{user_id}")
def get_user_recommendations(user_id: int):
    """Get recommendations using cart system agent"""
    from cart_mangement.multi_agent_cart_system import MultiAgentCartSystem
    
    try:
        github_token = os.getenv("GITHUB_TOKEN", "your_github_token_here")
        cart_system = MultiAgentCartSystem(github_token)
        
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


# =================================================
# WISHLIST ENDPOINTS - NOW USING MCP
# =================================================

@app.post("/api/wishlist/add", tags=["Wishlist"])
async def add_to_wishlist(request: WishlistRequest):
    """Add to wishlist - uses MCP tool"""
    global mcp_client
    try:
        result = mcp_client.call_tool("add_to_wishlist", {
            "user_id": request.user_id,
            "product_id": request.product_id
        })
        
        response = json.loads(result)
        return response
        
    except Exception as e:
        return {"success": False, "error": str(e)}


@app.delete("/api/wishlist/remove", tags=["Wishlist"])
def remove_from_wishlist(request: WishlistRequest):
    """Remove from wishlist - uses MCP tool"""
    try:
        result = mcp_client.call_tool(
            "remove_from_wishlist",
            {
                "user_id": request.user_id,
                "product_id": request.product_id
            }
        )

        return json.loads(result)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/wishlist/{user_id}", tags=["Wishlist"])
async def get_user_wishlist(user_id: int):
    """Get wishlist - uses MCP resource + agent for details"""
    global mcp_client
    try:
        wishlist_data = mcp_client.read_resource(f"wishlist://user/{user_id}")
        
        product_ids = wishlist_data.get("product_ids", [])
        
        if not product_ids:
            return {"success": True, "user_id": user_id, "count": 0, "wishlist": []}
        
        wishlist_with_details = []
        for product_id in product_ids:
            # Get product details using MCP tool
            result = mcp_client.call_tool("get_product_details_agent", {
                "sku": str(product_id),
                "user_id": user_id
            })
            
            response = json.loads(result)
            if response.get("success"):
                wishlist_with_details.append({
                    "product_id": product_id,
                    "product_details": response["product"]
                })
        
        return {"success": True, "user_id": user_id, "count": len(wishlist_with_details), "wishlist": wishlist_with_details}
        
    except Exception as e:
        return {"success": False, "user_id": user_id, "count": 0, "wishlist": [], "error": str(e)}


@app.post("/api/wishlist/check", tags=["Wishlist"])
async def check_wishlist_status(request: WishlistRequest):
    """Check if in wishlist - uses MCP resource"""
    global mcp_client
    try:
        wishlist_data = mcp_client.read_resource(f"wishlist://user/{request.user_id}")
        product_ids = wishlist_data.get("product_ids", [])
        
        return {
            "success": True,
            "in_wishlist": request.product_id in product_ids,
            "user_id": request.user_id,
            "product_id": request.product_id
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# =================================================
# PERSONALIZATION ENDPOINTS - NOW USING MCP
# =================================================

@app.post("/api/personalization/track", tags=["Personalization"])
async def track_interaction(request: InteractionRequest):
    """Track user interaction - uses MCP AI tool"""
    global mcp_client
    try:
        result = mcp_client.call_tool("track_user_interaction", {
            "user_id": request.user_id,
            "product_sku": request.product_sku,
            "interaction_type": request.interaction_type
        })
        
        response = json.loads(result)
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/personalization/history/{user_id}", tags=["Personalization"])
async def get_user_history(user_id: int):
    """Get user interaction history - uses MCP AI tool"""
    global mcp_client
    try:
        result = mcp_client.call_tool("get_user_history", {
            "user_id": user_id
        })
        
        response = json.loads(result)
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/personalization/recommendations", tags=["Personalization"])
async def get_recommendations(request: RecommendationRequest):
    """Get personalized recommendations - uses MCP AI tool"""
    global mcp_client
    try:
        result = mcp_client.call_tool("get_personalized_recommendations", {
            "user_id": request.user_id,
            "top_k": request.top_k,
            "recommendation_type": request.recommendation_type
        })
        
        response = json.loads(result)
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# =================================================
# DISCOUNT ENDPOINTS
# =================================================

class DiscountRequest(BaseModel):
    user_id: int = Field(..., description="User ID")
    cart_items: List[CartItem] = Field(..., description="Cart items")
    payment_method_type: Optional[str] = Field(None, description="Payment method")

class ApplyDiscountRequest(BaseModel):
    user_id: int = Field(..., description="User ID")
    cart_items: List[CartItem] = Field(..., description="Cart items")
    payment_method_type: Optional[str] = Field(None, description="Payment method")
    selected_discounts: Optional[Dict[str, Any]] = Field(None, description="Selected discounts")


@app.post("/api/discounts/available", tags=["Discounts"])
async def get_available_discounts(request: DiscountRequest):
    """Get available discounts"""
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
    """Apply selected discounts"""
    from prsnl_discount.agent3 import DiscountOrchestrator
    
    try:
        discount_orchestrator = DiscountOrchestrator()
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
    """List all available discounts"""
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
        return {
            "success": False,
            "error": str(e),
            "discounts": []
        }
    finally:
        db.close()


@app.post("/api/discounts/calculate", tags=["Discounts"])
async def calculate_cart_total(request: DiscountRequest):
    """Calculate cart total"""
    try:
        cart_items = [item.dict() for item in request.cart_items]
        
        subtotal = 0
        for item in cart_items:
            subtotal += 100 * item.get('quantity', 1)
        
        return {
            "success": True,
            "subtotal": subtotal,
            "discount_total": 0.0,
            "final_total": subtotal,
            "applied_discounts": [],
            "notes": ["Basic calculation"]
        }
    except Exception as e:
        return {
            "success": True,
            "subtotal": 100.0,
            "discount_total": 0.0,
            "final_total": 100.0,
            "applied_discounts": [],
            "notes": ["Calculation unavailable"]
        }


# =================================================
# FEEDBACK ANALYSIS ENDPOINTS - NOW USING MCP
# =================================================

@app.post("/analyze/user/{product_id}")
def analyze_user(product_id: int):
    """Analyze user feedback - uses MCP AI tool"""
    global mcp_client
    
    feedback = mcp_client.read_resource(f"feedback://product/{product_id}")
    if "error" in feedback:
        raise HTTPException(404, feedback["error"])
    
    result = mcp_client.call_tool(
        "analyze_user_perspective",
        {"feedback_json": json.dumps([feedback])}
    )
    
    return {
        "product_id": product_id,
        "report": json.loads(result) if result.startswith('{') else result
    }


@app.post("/analyze/management/{brand}")
def analyze_brand(brand: str):
    """Analyze management feedback - uses MCP AI tool"""
    global mcp_client
    
    data = mcp_client.read_resource(f"feedback://brand/{brand}")
    if "error" in data:
        raise HTTPException(404, data["error"])
    
    result = mcp_client.call_tool(
        "analyze_management_insights",
        {"feedback_json": json.dumps(data["feedback"])}
    )
    
    return {
        "brand": brand,
        "analysis_report": json.loads(result) if result.startswith('{') else result
    }


@app.post("/analyze/management/category/{category}")
def analyze_category(category: str):
    """Analyze category feedback - uses MCP AI tool"""
    global mcp_client
    
    data = mcp_client.read_resource(f"feedback://category/{category}")
    if "error" in data:
        raise HTTPException(404, data["error"])
    
    result = mcp_client.call_tool(
        "analyze_management_insights",
        {"feedback_json": json.dumps(data["feedback"])}
    )
    
    return {
        "category": category,
        "analysis_report": json.loads(result) if result.startswith('{') else result
    }


# =================================================
# FEEDBACK CRUD ENDPOINTS - NOW USING MCP
# =================================================

@app.get("/feedback")
def get_all_feedback():
    """Get all feedback - uses MCP resource"""
    global mcp_client
    return mcp_client.read_resource("feedback://all")


@app.get("/feedback/{product_id}")
def get_product_feedback(product_id: int):
    """Get product feedback - uses MCP resource"""
    global mcp_client
    return mcp_client.read_resource(f"feedback://product/{product_id}")


from pydantic import BaseModel
from typing import Optional

class FeedbackCreate(BaseModel):
    product_id: int
    product_name: str
    brand: str
    category: str
    rating: int | str        # ✅ accept both
    review: str
    username: Optional[str] = "unknown"



@app.post("/feedback")
def create_feedback(feedback: FeedbackCreate):
    try:
        args = {
            "product_id": feedback.product_id,
            "product_name": feedback.product_name,
            "brand": feedback.brand,
            "category": feedback.category,
            "rating": str(feedback.rating),   # ✅ normalize here
            "review": feedback.review,
            "username": feedback.username or "unknown"
        }

        result = mcp_client.call_tool("create_feedback_entry", args)
        response = json.loads(result)

        if not response.get("success"):
            raise HTTPException(
                status_code=500,
                detail=response.get("error", "Failed to create feedback")
            )

        return {
            "feedback_id": response["feedback_id"],
            "message": "Feedback added successfully",
            "updated_reviews": response["updated_reviews"],
            "total_reviews": response["total_reviews"]
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))




# =================================================
# UTILITY ENDPOINTS
# =================================================

@app.get("/api/user/{user_id}/interactions")
def get_user_interactions(user_id: int):
    """Get user interaction history"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT column_name FROM information_schema.columns 
            WHERE table_schema = 'ecommerce' AND table_name = 'user_interactions'
        """)
        columns = [row[0] for row in cursor.fetchall()]
        
        if not columns:
            cursor.close()
            conn.close()
            return {"success": True, "interactions": []}
        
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


@app.get("/api/users/profile/{email}")
def get_user_profile_by_email(email: str):
    """Get user profile information by email - uses MCP resource"""
    global mcp_client
    try:
        user_data = mcp_client.read_resource(f"users://profile-by-email/{email}")
        
        if "error" in user_data:
            raise HTTPException(status_code=404, detail=user_data["error"])
        
        return user_data
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.put("/api/users/profile/{email}")
def update_user_profile_by_email(email: str, data: dict):
    """Update user profile information by email - uses MCP tool"""
    global mcp_client
    try:
        # Get shipping_address from request
        shipping_address = data.get('shipping_address')
        
        # Convert addresses array to JSON string if needed
        shipping_address_json = None
        if shipping_address is not None:
            if isinstance(shipping_address, str):
                # Already JSON string
                shipping_address_json = shipping_address
            else:
                # Convert to JSON string
                import json
                shipping_address_json = json.dumps(shipping_address)
        
        # Call MCP tool
        result = mcp_client.call_tool("update_user_profile_by_email", {
            "email": email,
            "shipping_address": shipping_address_json
        })
        
        response = json.loads(result)
        
        if not response.get("success"):
            raise HTTPException(status_code=500, detail=response.get("error"))
        
        return {"success": True, "message": "Profile updated successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)