import time
import requests
import logging
from types import SimpleNamespace
from ops_fulfillment.config import LLM_API_KEY, LLM_MODEL
import json

class LLMClient:
    def __init__(self, max_retries: int = 3, backoff: float = 0.5):
        self.max_retries = max_retries
        self.backoff = backoff
        #self.logger = logging.getLogger("backend.llm")
        self.api_key = LLM_API_KEY
        self.base_url = "https://generativelanguage.googleapis.com/v1beta/models"

    def ask(self, system_prompt, user_prompt):
        """Enhanced demo mode with intelligent AI-like responses"""
        #self.logger.info(f"🤖 AI DEMO - System: {system_prompt}")
        #self.logger.info(f"🤖 AI DEMO - User: {user_prompt}")
        
        # Handle warehouse recommendation requests
        if "ANALYZE WAREHOUSE SELECTION" in user_prompt:
            # Extract customer location from prompt
            customer_location = ""
            if "Customer Address:" in user_prompt:
                lines = user_prompt.split("\n")
                for line in lines:
                    if "Customer Address:" in line:
                        customer_location = line.split("Customer Address:")[1].strip()
                        break
            
            # Geographic analysis for warehouse selection
            if any(location in customer_location.lower() for location in ['india', 'gujarat', 'ahmedabad', 'mumbai']):
                response = "RECOMMENDED_WAREHOUSE: 10 - Mumbai warehouse is optimal for Indian customers. Located in Mumbai, India, it provides fastest domestic delivery to Gujarat region with 2-day shipping. No international customs delays, cost-effective domestic logistics."
            elif "new york" in customer_location.lower() or "ny" in customer_location.lower():
                response = "RECOMMENDED_WAREHOUSE: 1 - Newark warehouse is closest to New York customers. Located in Newark, NJ, it provides same-day processing and next-day delivery to NYC area with minimal shipping distance."
            elif "california" in customer_location.lower() or "ca" in customer_location.lower():
                response = "RECOMMENDED_WAREHOUSE: 2 - Los Angeles warehouse serves California customers optimally. West Coast location ensures 1-2 day delivery throughout California with regional distribution efficiency."
            elif "texas" in customer_location.lower() or "tx" in customer_location.lower():
                response = "RECOMMENDED_WAREHOUSE: 3 - Dallas warehouse is strategically positioned for Texas deliveries. Central Texas location provides efficient coverage across the state with 2-day delivery guarantee."
            else:
                response = "RECOMMENDED_WAREHOUSE: 1 - Newark warehouse selected as default option. East Coast hub provides reliable nationwide shipping with established logistics network and priority processing."
        elif "warehouse" in user_prompt.lower():
            if "10001" in user_prompt or "new york" in user_prompt.lower():
                response = "Based on the shipping address in New York (10001), I recommend warehouse_id 1 as it services pincodes 10001-10003 with priority 1, ensuring fastest delivery to the East Coast."
            elif "90210" in user_prompt or "california" in user_prompt.lower():
                response = "For the California address (90210), warehouse_id 2 is optimal as it covers pincodes 90210-90212 with priority 2, ideal for West Coast deliveries."
            elif "75001" in user_prompt or "texas" in user_prompt.lower():
                response = "The Texas address (75001) is best served by warehouse_id 3, covering pincodes 75001-75003 with priority 3 for Central region efficiency."
            else:
                response = "After analyzing the shipping address and warehouse priorities, I recommend warehouse_id 1 for optimal delivery efficiency and cost-effectiveness."
        else:
            response = "AI analysis completed successfully with optimal decision parameters."
            
        #self.logger.info(f"🤖 AI DEMO RESPONSE: {response}")
        return response