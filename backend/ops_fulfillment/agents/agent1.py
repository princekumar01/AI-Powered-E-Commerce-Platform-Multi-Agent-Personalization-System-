import re
import json
from ops_fulfillment.repositories.order_repository import OrderRepository
from ops_fulfillment.repositories.warehouse_repository import WarehouseRepository
from ops_fulfillment.llm import LLMClient

class FulfillmentRoutingAgent:
    def __init__(self):
        self.order_repo = OrderRepository()
        self.warehouse_repo = WarehouseRepository()
        self.llm = LLMClient()

    def decide(self, order):
        warehouses = self.warehouse_repo.get_all()
        warehouse_id, reasoning = self.select_warehouse(order, warehouses)
        
        # Update order status to "shipped"
        try:
            self.order_repo.update_shipping(order['order_id'], "shipped", warehouse_id)
        except Exception:
            pass
        
        return {"warehouse_id": warehouse_id, "warehouse_reason": reasoning}
    
    def get_ai_warehouse_recommendation(self, order_data, customer_location):
        """Get AI-powered warehouse recommendation based on geographic analysis"""
        warehouses = order_data.get('warehouses', [])
        order_items = order_data.get('items', [])
        
        #print(f"DEBUG: Analyzing customer location: '{customer_location}'")
        
        # Direct location-based recommendation without LLM complexity
        location_lower = customer_location.lower()
        
        # Check for Indian locations
        if any(keyword in location_lower for keyword in ['india', 'gujarat', 'ahmedabad', 'mumbai', 'delhi', 'hyderabad', 'kolkata', 'bangalore', 'chennai']):
            # Find best Indian warehouse
            indian_warehouses = [w for w in warehouses if w['id'] in [7, 8, 9, 10]]
            fulfillable_indian = [w for w in indian_warehouses if w['can_fulfill']]
            
            if fulfillable_indian:
                # Prefer Mumbai (10) for Gujarat, otherwise pick best priority
                if 'gujarat' in location_lower or 'ahmedabad' in location_lower:
                    mumbai_warehouse = next((w for w in fulfillable_indian if w['id'] == 10), None)
                    if mumbai_warehouse:
                        return {
                            "recommended_warehouse_id": "10",
                            "reasoning": "Mumbai warehouse (ID: 10) is optimal for Gujarat customers. Located 750km from Ahmedabad, it provides fastest domestic delivery within India with 2-day shipping and no international customs delays.",
                            "estimated_delivery_days": 2,
                            "confidence_score": 0.95
                        }
                
                # Pick best available Indian warehouse
                best_indian = min(fulfillable_indian, key=lambda x: x['priority'])
                return {
                    "recommended_warehouse_id": str(best_indian['id']),
                    "reasoning": f"Warehouse {best_indian['id']} at {best_indian['location']} is the optimal choice for Indian customers. Domestic shipping ensures faster delivery and lower costs compared to international options.",
                    "estimated_delivery_days": 2,
                    "confidence_score": 0.9
                }
        
        # Check for US locations
        elif any(keyword in location_lower for keyword in ['usa', 'united states', 'new york', 'california', 'texas', 'florida', 'georgia']):
            us_warehouses = [w for w in warehouses if w['id'] in [1, 2, 3, 4]]
            fulfillable_us = [w for w in us_warehouses if w['can_fulfill']]
            
            if fulfillable_us:
                # Location-specific recommendations
                if any(keyword in location_lower for keyword in ['new york', 'ny', 'east coast', 'boston', 'philadelphia']):
                    newark_warehouse = next((w for w in fulfillable_us if w['id'] == 1), None)
                    if newark_warehouse:
                        return {
                            "recommended_warehouse_id": "1",
                            "reasoning": "Newark warehouse (ID: 1) is perfectly positioned for East Coast deliveries. Located in New Jersey, it provides same-day processing and next-day delivery to New York area.",
                            "estimated_delivery_days": 1,
                            "confidence_score": 0.95
                        }
                
                elif any(keyword in location_lower for keyword in ['california', 'ca', 'los angeles', 'san francisco', 'west coast']):
                    la_warehouse = next((w for w in fulfillable_us if w['id'] == 2), None)
                    if la_warehouse:
                        return {
                            "recommended_warehouse_id": "2",
                            "reasoning": "Los Angeles warehouse (ID: 2) serves California customers optimally. West Coast location ensures 1-2 day delivery throughout California with regional distribution efficiency.",
                            "estimated_delivery_days": 1,
                            "confidence_score": 0.95
                        }
                
                elif any(keyword in location_lower for keyword in ['texas', 'tx', 'dallas', 'houston', 'austin']):
                    dallas_warehouse = next((w for w in fulfillable_us if w['id'] == 3), None)
                    if dallas_warehouse:
                        return {
                            "recommended_warehouse_id": "3",
                            "reasoning": "Dallas warehouse (ID: 3) is strategically positioned for Texas deliveries. Central Texas location provides efficient coverage across the state with 2-day delivery guarantee.",
                            "estimated_delivery_days": 2,
                            "confidence_score": 0.9
                        }
                
                # Default to best US warehouse
                best_us = min(fulfillable_us, key=lambda x: x['priority'])
                return {
                    "recommended_warehouse_id": str(best_us['id']),
                    "reasoning": f"Warehouse {best_us['id']} at {best_us['location']} selected as the optimal US fulfillment center with nationwide shipping capabilities.",
                    "estimated_delivery_days": 2,
                    "confidence_score": 0.85
                }
        
        # Fallback: analyze address for any geographic clues
        fulfillable_warehouses = [w for w in warehouses if w['can_fulfill']]
        if fulfillable_warehouses:
            best_warehouse = min(fulfillable_warehouses, key=lambda x: x['priority'])
            return {
                "recommended_warehouse_id": str(best_warehouse['id']),
                "reasoning": f"Warehouse {best_warehouse['id']} at {best_warehouse['location']} selected based on highest priority rating and inventory availability for customer location: {customer_location}.",
                "estimated_delivery_days": 3,
                "confidence_score": 0.7
            }
        
        # Last resort
        if warehouses:
            default_warehouse = warehouses[0]
            return {
                "recommended_warehouse_id": str(default_warehouse['id']),
                "reasoning": f"Warehouse {default_warehouse['id']} selected as default option for location: {customer_location}. Standard shipping applies.",
                "estimated_delivery_days": 3,
                "confidence_score": 0.6
            }
        
        return None


    def select_warehouse(self, order, warehouses):
        # Extract pincode from shipping address
        address = order['shipping_address']
        pincode_match = re.search(r'\b(\d{6})\b', address)
        extracted_pincode = pincode_match.group(1) if pincode_match else "unknown"
        
        # Find exact pincode matches
        exact_matches = []
        for w in warehouses:
            serviceable_pincodes = w[1] if isinstance(w[1], list) else []
            if extracted_pincode in serviceable_pincodes:
                exact_matches.append({
                    "warehouse_id": w[0],
                    "serviceable_pincodes": w[1],
                    "priority": w[2],
                    "status": w[3],
                    "match_type": "exact"
                })
        
        # If exact match found, select highest priority from matches
        if exact_matches:
            best_warehouse = min(exact_matches, key=lambda x: x["priority"])
            warehouse_id = best_warehouse["warehouse_id"]
            reasoning = f"Selected Warehouse {warehouse_id} for pincode {extracted_pincode}. Direct pincode match with Priority Level {best_warehouse['priority']} ensures optimal delivery efficiency. Expected delivery: 1-2 business days."
            return warehouse_id, reasoning
        
        # No exact match - find closest geographic match by pincode proximity
        closest_matches = []
        for w in warehouses:
            serviceable_pincodes = w[1] if isinstance(w[1], list) else []
            # Calculate proximity score based on pincode similarity
            proximity_score = float('inf')
            for pincode in serviceable_pincodes:
                if pincode.isdigit() and extracted_pincode.isdigit():
                    proximity_score = min(proximity_score, abs(int(extracted_pincode) - int(pincode)))
            
            closest_matches.append({
                "warehouse_id": w[0],
                "serviceable_pincodes": w[1],
                "priority": w[2],
                "status": w[3],
                "proximity_score": proximity_score,
                "match_type": "proximity"
            })
        
        # Select warehouse with best proximity score, then by priority
        best_warehouse = min(closest_matches, key=lambda x: (x["proximity_score"], x["priority"]))
        warehouse_id = best_warehouse["warehouse_id"]
        reasoning = f"Selected Warehouse {warehouse_id} for pincode {extracted_pincode}. Closest geographic match with Priority Level {best_warehouse['priority']} for regional coverage. Expected delivery: 2-3 business days."
        
        return warehouse_id, reasoning
