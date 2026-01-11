from db__conn.session import get_connection

class ProductRepository:
    def reduce_stock(self, product_identifier, qty):
        """Reduce stock using SKU"""
        conn = get_connection()
        cur = conn.cursor()

        # Use SKU for the update
        cur.execute("""
            UPDATE ecommerce.products
            SET stock_quantity = stock_quantity - %s, updated_at = CURRENT_TIMESTAMP
            WHERE sku = %s AND stock_quantity >= %s
        """, (qty, product_identifier, qty))

        conn.commit()
        conn.close()

    def get_by_sku(self, sku):
        """Get product by SKU"""
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT product_id, sku, name, brand, category, price, description, 
                   tags, stock_quantity, status, last_sold, created_at, updated_at 
            FROM ecommerce.products WHERE sku=%s
        """, (sku,))
        row = cur.fetchone()
        conn.close()
        return row

    def get_by_id(self, product_id):
        """Get product by ID"""
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT product_id, sku, name, brand, category, price, description, 
                   tags, stock_quantity, status, last_sold, created_at, updated_at 
            FROM ecommerce.products WHERE product_id=%s
        """, (product_id,))
        row = cur.fetchone()
        conn.close()
        return row
    
    def get_low_stock_items(self, threshold=50):
        """Get products with low stock"""
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT product_id, sku, name, stock_quantity, status
            FROM ecommerce.products 
            WHERE stock_quantity < %s AND status = 'available'
            ORDER BY stock_quantity ASC
        """, (threshold,))
        rows = cur.fetchall()
        conn.close()
        return rows
    
    def update_stock_quantity(self, sku, new_quantity):
        """Update stock quantity for a product"""
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            UPDATE ecommerce.products 
            SET stock_quantity = %s, updated_at = CURRENT_TIMESTAMP 
            WHERE sku = %s
        """, (new_quantity, sku))
        conn.commit()
        conn.close()
    
    def get_current_stock(self, sku):
        """Get current stock quantity for a product"""
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT stock_quantity FROM ecommerce.products WHERE sku = %s", (sku,))
        result = cur.fetchone()
        conn.close()
        return result[0] if result else 0