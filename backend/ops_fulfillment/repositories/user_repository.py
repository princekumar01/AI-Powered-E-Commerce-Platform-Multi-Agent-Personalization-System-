from db__conn.session import get_connection

class UserRepository:
    def get_user(self, user_id):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT user_id, email, name, loyalty_tier, total_spent, 
                   shipping_address, status, created_at, updated_at
            FROM ecommerce.users 
            WHERE user_id=%s
        """, (user_id,))
        row = cur.fetchone()
        conn.close()
        return row
    
    def update_total_spent(self, user_id, amount):
        """Update user's total spent amount"""
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            UPDATE ecommerce.users
            SET total_spent = total_spent + %s, updated_at = CURRENT_TIMESTAMP
            WHERE user_id = %s
        """, (amount, user_id))
        conn.commit()
        conn.close()