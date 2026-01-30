from db__conn.session import get_connection

class WarehouseRepository:
    def get_all(self):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT warehouse_id, serviceable_pincodes, priority, status 
            FROM ecommerce.warehouses 
            WHERE status='active' 
            ORDER BY priority
        """)
        rows = cur.fetchall()
        conn.close()
        return rows
    
    def get_by_id(self, warehouse_id):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT warehouse_id, serviceable_pincodes, priority, status 
            FROM ecommerce.warehouses 
            WHERE warehouse_id=%s
        """, (warehouse_id,))
        row = cur.fetchone()
        conn.close()
        return row
    
    def get_inventory_by_warehouse(self, warehouse_id):
        """Get inventory for a specific warehouse"""
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT p.sku, p.sku, p.name, 
                   CASE 
                       WHEN %s = 1 THEN GREATEST(p.stock_quantity * 0.4, 0)::INTEGER
                       WHEN %s = 2 THEN GREATEST(p.stock_quantity * 0.3, 0)::INTEGER  
                       WHEN %s = 3 THEN GREATEST(p.stock_quantity * 0.2, 0)::INTEGER
                       WHEN %s = 4 THEN GREATEST(p.stock_quantity * 0.1, 0)::INTEGER
                       ELSE GREATEST(p.stock_quantity * 0.15, 0)::INTEGER
                   END as warehouse_stock,
                   CASE 
                       WHEN %s = 1 THEN GREATEST(p.stock_quantity * 0.05, 0)::INTEGER
                       WHEN %s = 2 THEN GREATEST(p.stock_quantity * 0.08, 0)::INTEGER
                       WHEN %s = 3 THEN GREATEST(p.stock_quantity * 0.03, 0)::INTEGER
                       WHEN %s = 4 THEN GREATEST(p.stock_quantity * 0.12, 0)::INTEGER
                       ELSE GREATEST(p.stock_quantity * 0.06, 0)::INTEGER
                   END as reserved_quantity,
                   CASE WHEN p.stock_quantity < 50 THEN 50 ELSE 20 END as low_stock_threshold
            FROM ecommerce.products p
            WHERE p.stock_quantity > 0
            ORDER BY p.name
        """, (warehouse_id, warehouse_id, warehouse_id, warehouse_id, warehouse_id, warehouse_id, warehouse_id, warehouse_id))
        rows = cur.fetchall()
        conn.close()
        return rows
    
    # def get_warehouse_inventory_for_order(self, warehouse_id, order_items):
    #     """Get warehouse inventory for specific order items"""
    #     conn = get_connection()
    #     cur = conn.cursor()
        
    #     # Get product IDs from order items (they might be stored as product_id, not sku)
    #     product_ids = [str(item['sku']) for item in order_items]
    #     id_placeholders = ','.join(['%s'] * len(product_ids))
        
    #     cur.execute(f"""
    #         SELECT p.sku, p.name, 
    #                CASE 
    #                    WHEN %s = 1 THEN GREATEST(p.stock_quantity * 0.4, 0)::INTEGER
    #                    WHEN %s = 2 THEN GREATEST(p.stock_quantity * 0.3, 0)::INTEGER  
    #                    WHEN %s = 3 THEN GREATEST(p.stock_quantity * 0.2, 0)::INTEGER
    #                    WHEN %s = 4 THEN GREATEST(p.stock_quantity * 0.1, 0)::INTEGER
    #                    ELSE GREATEST(p.stock_quantity * 0.15, 0)::INTEGER
    #                END as available_stock
    #         FROM ecommerce.products p
    #         WHERE p.sku IN ({id_placeholders})
    #     """
    #     params=[warehouse_id, warehouse_id, warehouse_id, warehouse_id] + product_ids)
        
    #     rows = cur.fetchall()
    #     conn.close()
        
    #     # Convert to dictionary for easy lookup
    #     inventory = {}
    #     for row in rows:
    #         inventory[str(row[0])] = {
    #             'name': row[1],
    #             'available': row[2]
    #         }
        
    #     # If no matches found, try alternative lookup
    #     if not inventory and product_ids:
    #         conn = get_connection()
    #         cur = conn.cursor()
            
    #         # Try looking up by any available products
    #         cur.execute("""
    #             SELECT sku, name, stock_quantity
    #             FROM ecommerce.products 
    #             WHERE stock_quantity > 0
    #             LIMIT 5
    #         """)
            
    #         fallback_rows = cur.fetchall()
    #         conn.close()
            
    #         # Use fallback data for demonstration
    #         for i, product_id in enumerate(product_ids):
    #             if i < len(fallback_rows):
    #                 row = fallback_rows[i]
    #                 warehouse_stock = max(1, int(row[2] * (0.4 if warehouse_id == 1 else 0.3 if warehouse_id == 2 else 0.2)))
    #                 inventory[product_id] = {
    #                     'name': row[1],
    #                     'available': warehouse_stock
    #                 }
    #             else:
    #                 inventory[product_id] = {
    #                     'name': f'Product {product_id}',
    #                     'available': 5  # Default stock
    #                 }
        
    #     return inventory
    
 
    def get_warehouse_inventory_for_order(self, warehouse_id: int, order_items: list) -> dict:
        """Get warehouse inventory for specific order items"""
        
        # Extract product IDs from order items
        product_ids = []
        for item in order_items:
            try:
                # Handle both 'sku' and 'product_id' fields
                sku = item.get('sku') or item.get('product_id')
                if sku:
                    # Convert to integer if it's a string
                    product_ids.append(int(sku) if isinstance(sku, str) else sku)
            except (ValueError, TypeError):
                continue
        
        # FIX: Return empty dict if no valid product IDs
        if not product_ids:
            return {}
        
        conn = get_connection()
        cur = conn.cursor()
        
        try:
            # Create placeholders for the IN clause
            id_placeholders = ','.join(['%s'] * len(product_ids))
            
            # Build the query
            query = f"""
                SELECT p.sku, p.name, 
                    CASE 
                        WHEN %s = 1 THEN GREATEST(p.stock_quantity * 0.4, 0)::INTEGER
                        WHEN %s = 2 THEN GREATEST(p.stock_quantity * 0.3, 0)::INTEGER  
                        WHEN %s = 3 THEN GREATEST(p.stock_quantity * 0.2, 0)::INTEGER
                        WHEN %s = 4 THEN GREATEST(p.stock_quantity * 0.1, 0)::INTEGER
                        ELSE GREATEST(p.stock_quantity * 0.15, 0)::INTEGER
                    END as available_stock
                FROM ecommerce.products p
                WHERE p.sku IN ({id_placeholders})
            """
            
            # Combine warehouse_id parameters with product_ids
            params = [warehouse_id, warehouse_id, warehouse_id, warehouse_id] + product_ids
            
            cur.execute(query, params)
            rows = cur.fetchall()
            
            # Build result dictionary
            inventory = {}
            for row in rows:
                inventory[str(row[0])] = {
                    'name': row[1],
                    'available': row[2]
                }
            
            return inventory
            
        except Exception as e:
            print(f"Error getting warehouse inventory: {str(e)}")
            return {}
        finally:
            cur.close()
            conn.close()


    def get_warehouse_with_location(self):
        """Get warehouses with location info for recommendations"""
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT warehouse_id, serviceable_pincodes, priority, status,
                   CASE warehouse_id 
                       WHEN 1 THEN 'Newark, NJ'
                       WHEN 2 THEN 'Los Angeles, CA'
                       WHEN 3 THEN 'Dallas, TX'
                       WHEN 4 THEN 'Atlanta, GA'
                       WHEN 7 THEN 'Hyderabad, IN'
                       WHEN 8 THEN 'Kolkata, IN'
                       WHEN 9 THEN 'Delhi, IN'
                       WHEN 10 THEN 'Mumbai, IN'
                       ELSE 'Unknown Location'
                   END as location
            FROM ecommerce.warehouses 
            WHERE status='active' 
            ORDER BY priority
        """)
        rows = cur.fetchall()
        conn.close()
        return rows