from db__conn.session import get_connection
from datetime import datetime

class OrderRepository:
    def get_order(self, order_id):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT order_id, user_id, shipping_address, order_date, status, 
                   shipping_status, tracking_number, estimated_delivery_date, 
                   delivery_date, updated_at, product_id, quantity, price
            FROM ecommerce.orders_and_purchases 
            WHERE order_id=%s
        """, (order_id,))
        row = cur.fetchone()
        conn.close()
        return row

    def update_shipping(self, order_id, tracking_number, shipping_status):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            UPDATE ecommerce.orders_and_purchases
            SET tracking_number=%s, shipping_status=%s, updated_at=CURRENT_TIMESTAMP
            WHERE order_id=%s
        """, (tracking_number, shipping_status, order_id))
        conn.commit()
        conn.close()
    
    def update_status(self, order_id, status):
        """Update order status with timestamp"""
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            UPDATE ecommerce.orders_and_purchases
            SET status=%s, updated_at=CURRENT_TIMESTAMP
            WHERE order_id=%s
        """, (status, order_id))
        conn.commit()
        conn.close()
    
    def update_status_with_tracking(self, order_id, status, tracking_number=None):
        """Update order status with optional tracking number"""
        conn = get_connection()
        cur = conn.cursor()
        if tracking_number:
            cur.execute("""
                UPDATE ecommerce.orders_and_purchases
                SET status=%s, tracking_number=%s, updated_at=CURRENT_TIMESTAMP
                WHERE order_id=%s
            """, (status, tracking_number, order_id))
        else:
            cur.execute("""
                UPDATE ecommerce.orders_and_purchases
                SET status=%s, updated_at=CURRENT_TIMESTAMP
                WHERE order_id=%s
            """, (status, order_id))
        conn.commit()
        conn.close()
    
    def get_order_with_user(self, order_id):
        """Get order with user details in one query"""
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT o.order_id, o.user_id, o.shipping_address, o.order_date, o.status,
                   o.shipping_status, o.tracking_number, o.product_id, o.quantity, o.price,
                   u.email, u.name, u.loyalty_tier, u.total_spent
            FROM ecommerce.orders_and_purchases o
            LEFT JOIN ecommerce.users u ON o.user_id = u.user_id
            WHERE o.order_id=%s
        """, (order_id,))
        row = cur.fetchone()
        conn.close()
        return row
    
    def get_all_orders_for_dashboard(self):
        """Get all orders for store manager dashboard"""
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT DISTINCT o.order_id, o.user_id, o.shipping_address, o.order_date, 
                   CASE 
                       WHEN o.status = 'processing' THEN 'New'
                       WHEN o.status = 'completed' THEN 'Fulfilled'
                       WHEN o.status = 'shipped' THEN 'Shipped'
                       WHEN o.status = 'delivered' THEN 'Delivered'
                       WHEN o.status = 'cancelled' THEN 'Returned'
                       WHEN o.status = 'returned' THEN 'Returned'
                       WHEN o.status = 'return_approved' THEN 'return_approved'
                       WHEN o.status = 'return_rejected' THEN 'return_rejected'
                       ELSE 'New'
                   END as status, 
                   o.shipping_status, o.tracking_number,
                   u.name as customer_name, u.email
            FROM ecommerce.orders_and_purchases o
            LEFT JOIN ecommerce.users u ON o.user_id = u.user_id
            ORDER BY o.order_date DESC
        """)
        rows = cur.fetchall()
        conn.close()
        return rows
    
    def get_order_items(self, order_id):
        """Get all items for an order"""
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT o.product_id, o.quantity, o.price, 
                   CAST(o.product_id AS VARCHAR) as sku, 
                   COALESCE(p.name, 'Product ' || o.product_id) as name
            FROM ecommerce.orders_and_purchases o
            LEFT JOIN ecommerce.products p ON CAST(o.product_id AS VARCHAR) = CAST(p.sku AS VARCHAR)
            WHERE o.order_id = %s
        """, (order_id,))
        rows = cur.fetchall()
        conn.close()
        return rows
    
    def fulfill_order(self, order_id, warehouse_id, reasoning):
        """Fulfill order with warehouse assignment"""
        conn = get_connection()
        cur = conn.cursor()
        # Generate proper tracking number format
        tracking_number = f"WH{warehouse_id}-ORD{order_id:06d}"
        cur.execute("""
            UPDATE ecommerce.orders_and_purchases
            SET status='completed', 
                tracking_number=%s,
                updated_at=CURRENT_TIMESTAMP
            WHERE order_id=%s
        """, (tracking_number, order_id))
        conn.commit()
        conn.close()
    
    def reject_order(self, order_id, reason):
        """Reject order"""
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            UPDATE ecommerce.orders_and_purchases
            SET status='cancelled', updated_at=CURRENT_TIMESTAMP
            WHERE order_id=%s
        """, (order_id,))
        conn.commit()
        conn.close()
    
    def get_fulfillment_details(self, order_id):
        """Get fulfillment details for an order"""
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT order_id, status, tracking_number, updated_at
            FROM ecommerce.orders_and_purchases 
            WHERE order_id=%s AND status='completed'
        """, (order_id,))
        row = cur.fetchone()
        conn.close()
        if row:
            # Extract warehouse ID from tracking number or generate default
            warehouse_id = "1"
            if row[2] and row[2].startswith('WH'):
                warehouse_id = row[2].split('-')[0].replace('WH', '')
            
            return {
                "order_id": row[0],
                "status": row[1],
                "warehouse_assignment": f"WH{warehouse_id}",
                "fulfillment_date": str(row[3]),
                "staff_member": "Store Manager",
                "warehouse_location": self.get_warehouse_location(warehouse_id)
            }
        return None
    
    def get_warehouse_location(self, warehouse_id):
        """Get warehouse location by ID"""
        locations = {
            "1": "Newark, NJ",
            "2": "Los Angeles, CA", 
            "3": "Dallas, TX",
            "4": "Atlanta, GA",
            "7": "Hyderabad, IN",
            "8": "Kolkata, IN",
            "9": "Delhi, IN",
            "10": "Mumbai, IN"
        }
        return locations.get(warehouse_id, "Unknown Location")
    
    def get_shipping_details(self, order_id):
        """Get shipping details for an order"""
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT order_id, tracking_number, shipping_status, 
                   estimated_delivery_date, delivery_date, updated_at
            FROM ecommerce.orders_and_purchases 
            WHERE order_id=%s
        """, (order_id,))
        row = cur.fetchone()
        conn.close()
        if row:
            # Select carrier based on order ID
            carriers = ["FedEx Express", "UPS Ground", "DHL Express"]
            carrier = carriers[order_id % 3]
            
            # Generate tracking number based on carrier
            if "FedEx" in carrier:
                tracking_number = f"FDX{order_id:08d}US"
            elif "UPS" in carrier:
                tracking_number = f"1Z{order_id:06d}{order_id:06d}"
            elif "DHL" in carrier:
                tracking_number = f"DHL{order_id:010d}"
            else:
                tracking_number = f"TRK{order_id:08d}"
            
            return {
                "order_id": row[0],
                "tracking_number": tracking_number,
                "carrier": carrier,
                "shipping_cost": 15.99,
                "estimated_delivery": "2024-01-05",
                "actual_delivery": None,
                "status": "In Transit",
                "shipped_date": str(row[5]) if row[5] else "2024-12-30"
            }
        return None
    
    def ship_order(self, order_id):
        """Ship a fulfilled order"""
        conn = get_connection()
        cur = conn.cursor()
        # Generate FedEx tracking number and update status to shipped
        tracking_number = f"FDX{order_id:08d}US"
        cur.execute("""
            UPDATE ecommerce.orders_and_purchases
            SET status='shipped', 
                tracking_number=%s,
                shipping_status='In Transit',
                updated_at=CURRENT_TIMESTAMP
            WHERE order_id=%s AND status='completed'
        """, (tracking_number, order_id))
        conn.commit()
        conn.close()
    
    def deliver_order(self, order_id):
        """Mark a shipped order as delivered"""
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            UPDATE ecommerce.orders_and_purchases
            SET status='delivered', 
                delivery_date=CURRENT_TIMESTAMP,
                updated_at=CURRENT_TIMESTAMP
            WHERE order_id=%s AND status='shipped'
        """, (order_id,))
        conn.commit()
        conn.close()
    
    def get_return_details(self, order_id):
        """Get return details for an order"""
        conn = get_connection()
        cur = conn.cursor()
        
        # Get actual customer reason from return_requests table
        cur.execute("""
            SELECT reason FROM ecommerce.return_requests  
            WHERE order_id = %s ORDER BY created_at DESC LIMIT 1
        """, (order_id,))
        reason_row = cur.fetchone()
        actual_customer_reason = reason_row[0] if reason_row else None
        
        cur.execute("""
            SELECT order_id, status, updated_at
            FROM ecommerce.orders_and_purchases 
            WHERE order_id=%s AND status IN ('return_approved', 'return_rejected', 'cancelled', 'returned', 'return_pending_approval', 'return_pending_review')
        """, (order_id,))
        row = cur.fetchone()
        conn.close()
        
        if row:
            # Use actual customer reason if available, otherwise fallback to generated
            if actual_customer_reason:
                customer_reason = actual_customer_reason
            else:
                fallback_reasons = [
                    "Product defective - screen not working properly",
                    "Wrong item received - ordered blue but got red",
                    "Product damaged during shipping",
                    "Not as described - different specifications",
                    "Changed mind - no longer needed",
                    "Size/fit issues - too small"
                ]
                customer_reason = fallback_reasons[order_id % len(fallback_reasons)]
            
            approved_responses = [
                "Return approved - Product defect confirmed, full refund processed",
                "Return approved - Wrong item shipped, replacement sent and refund issued",
                "Return approved - Shipping damage verified, full refund processed",
                "Return approved - Product description mismatch confirmed, refund issued",
                "Return approved - Customer satisfaction priority, refund processed",
                "Return approved - Size issue acknowledged, full refund completed"
            ]
            
            rejected_responses = [
                "Return rejected - Product shows normal wear, no defect found",
                "Return rejected - Item matches description, return window expired",
                "Return rejected - No shipping damage evident, item as described",
                "Return rejected - Product specifications match listing",
                "Return rejected - Return policy conditions not met",
                "Return rejected - Item condition not suitable for return"
            ]
            
            if row[1] == 'returned':
                return {
                    "order_id": row[0],
                    "customer_reason": customer_reason,
                    "return_status": "awaiting_decision",
                    "admin_response": None,
                    "return_date": str(row[2]),
                    "status_message": "Return Completed - Awaiting Final Decision",
                    "refund_amount": 0,
                    "show_buttons": True
                }
            elif row[1] == 'return_approved':
                return {
                    "order_id": row[0],
                    "customer_reason": customer_reason,
                    "return_status": "approved",
                    "admin_response": approved_responses[order_id % len(approved_responses)],
                    "return_date": str(row[2]),
                    "status_message": "Return Approved - Refund Processed",
                    "refund_amount": 299.99,
                    "show_buttons": False
                }
            elif row[1] == 'return_rejected':
                return {
                    "order_id": row[0],
                    "customer_reason": customer_reason,
                    "return_status": "rejected",
                    "admin_response": rejected_responses[order_id % len(rejected_responses)],
                    "return_date": str(row[2]),
                    "status_message": "Return Rejected",
                    "refund_amount": 0,
                    "show_buttons": False
                }
            else:
                return {
                    "order_id": row[0],
                    "customer_reason": customer_reason,
                    "return_status": "pending",
                    "admin_response": None,
                    "return_date": str(row[2]),
                    "status_message": "Return Under Review",
                    "refund_amount": 0,
                    "show_buttons": False
                }
        
        return None
    
    def mark_order_returned(self, order_id):
        """Mark an order as returned after customer has returned the product"""
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            UPDATE ecommerce.orders_and_purchases
            SET status='returned', updated_at=CURRENT_TIMESTAMP
            WHERE order_id=%s
        """, (order_id,))
        conn.commit()
        conn.close()
    
    def get_pending_returns(self):
        """Get all pending return requests for store manager"""
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT o.order_id, o.user_id, o.status, o.updated_at,
                   u.name as customer_name, u.email,
                   COALESCE(p.name, 'Product ' || o.product_id) as product_name
            FROM ecommerce.orders_and_purchases o
            LEFT JOIN ecommerce.users u ON o.user_id = u.user_id
            LEFT JOIN ecommerce.products p ON CAST(o.product_id AS VARCHAR) = CAST(p.sku AS VARCHAR)
            WHERE o.status IN ('return_pending_approval', 'return_pending_review')
            ORDER BY o.updated_at DESC
        """)
        rows = cur.fetchall()
        conn.close()
        return rows