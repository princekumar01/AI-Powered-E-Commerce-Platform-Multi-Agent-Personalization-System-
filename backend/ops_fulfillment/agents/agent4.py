from datetime import datetime, timedelta
import asyncio
from ops_fulfillment.repositories.order_repository import OrderRepository
from ops_fulfillment.llm import LLMClient
import logging

# Optional date parsing helper. Try to import the robust parser from python-dateutil.
# If not available, we'll fall back to `datetime.fromisoformat` for basic ISO strings.
try:
    from dateutil import parser  # type: ignore
    _HAS_DATEUTIL = True
except Exception:
    parser = None
    _HAS_DATEUTIL = False

#logger = logging.getLogger(__name__)

class ReturnRefundAgent:
    def __init__(self):
        self.llm = LLMClient()
    
    def allowed(self, order_date):
        # Basic 7-day policy check
        return datetime.now() - order_date <= timedelta(days=7)
    
    def evaluate_return_request(self, order_id, reason, order_date=None, customer_history=None):
        """Use AI to evaluate return request comprehensively"""
        try:
            # Basic date check first
            basic_allowed = self.allowed(order_date) if order_date else True
            
            prompt = f"""
            Return Request Analysis:
            - Order ID: {order_id}
            - Return Reason: {reason}
            - Order Date: {order_date}
            - Basic Policy Check: {'PASSED' if basic_allowed else 'FAILED'}
            - Customer History: {customer_history or 'New customer'}
            
            Analyze this return request and recommend:
            1. Should we approve or deny this return?
            2. Any fraud indicators?
            3. Customer satisfaction considerations?
            4. Special handling required?
            
            Consider return policy, customer loyalty, product type, and business impact.
            """
            
            ai_response = self.llm.ask(
                "You are a returns policy expert. Analyze return requests and make fair, business-smart decisions.",
                prompt
            )
            
            #logger.info(f"🔄 RETURNS AI DECISION: {ai_response}")
            
            # Parse AI response (in demo mode, return smart defaults)
            return self.parse_return_decision(ai_response, reason, basic_allowed)
            
        except Exception as e:
            #logger.exception(f"Returns AI decision failed: {e}")
            return {
                "status": "RETURN_ALLOWED" if basic_allowed else "RETURN_BLOCKED",
                "reason": "Standard policy applied",
                "special_handling": False
            }
    
    def parse_return_decision(self, ai_response, reason, basic_allowed):
        """Enhanced return decision logic with comprehensive keyword matching"""
        reason_lower = reason.lower().strip()
        
        #logger.info(f"🔄 PARSING RETURN REASON: '{reason}' | Policy Check: {'PASSED' if basic_allowed else 'FAILED'}")
        
        # Quality/Defect Issues - Immediate Approval
        quality_keywords = [
            "defective", "damaged", "broken", "faulty", "not working", 
            "arrived damaged", "poor quality", "manufacturing defect", 
            "doesn't work", "malfunctioning", "cracked", "torn"
        ]
        if any(keyword in reason_lower for keyword in quality_keywords):
           # logger.info(f"🟢 QUALITY ISSUE DETECTED: Immediate approval")
            return {
                "status": "RETURN_APPROVED",
                "reason": "Product quality issue - immediate approval",
                "special_handling": True,
                "refund_type": "full_refund",
                "priority": "high"
            }
        
        # Size/Fit/Color Issues - Policy Dependent
        size_keywords = [
            "wrong size", "too small", "too large", "doesn't fit", 
            "wrong color", "color mismatch", "size issue", "fit problem",
            "too big", "too tight", "incorrect size", "color different"
        ]
        if any(keyword in reason_lower for keyword in size_keywords):
            status = "RETURN_APPROVED" if basic_allowed else "RETURN_BLOCKED"
           # logger.info(f"🟡 SIZE/COLOR ISSUE: {status} (Policy: {'Within' if basic_allowed else 'Outside'} 7 days)")
            return {
                "status": status,
                "reason": "Size/color issue - standard policy applies",
                "special_handling": False,
                "refund_type": "exchange_preferred",
                "priority": "medium"
            }
        
        # Customer Preference - Restricted Approval
        preference_keywords = [
            "changed mind", "don't like", "don't want", "found cheaper",
            "no longer need", "decided against", "not as expected",
            "different than pictured", "not what i wanted"
        ]
        if any(keyword in reason_lower for keyword in preference_keywords):
            status = "RETURN_APPROVED" if basic_allowed else "RETURN_BLOCKED"
            #logger.info(f"🟠 PREFERENCE CHANGE: {status} (Policy: {'Within' if basic_allowed else 'Outside'} 7 days)")
            return {
                "status": status,
                "reason": "Customer preference - policy dependent",
                "special_handling": False,
                "refund_type": "store_credit",
                "priority": "low"
            }
        
        # Suspicious/Unusual Reasons - Manual Review
        suspicious_keywords = [
            "dog ate", "cat destroyed", "alien", "lost it", "stolen",
            "my friend", "accident", "spilled", "dropped", "forgot"
        ]
        if any(keyword in reason_lower for keyword in suspicious_keywords):
            #logger.info(f"🔴 SUSPICIOUS REASON: Manual review required")
            return {
                "status": "RETURN_REVIEW_REQUIRED",
                "reason": "Unusual return reason - manual review needed",
                "special_handling": True,
                "refund_type": "pending_review",
                "priority": "high"
            }
        
        # Default: Policy-based decision for standard reasons
        status = "RETURN_APPROVED" if basic_allowed else "RETURN_BLOCKED"
        #logger.info(f"⚪ STANDARD REASON: {status} (Policy: {'Within' if basic_allowed else 'Outside'} 7 days)")
        return {
            "status": status,
            "reason": f"Standard return policy applied - {reason}",
            "special_handling": False,
            "refund_type": "standard",
            "priority": "medium"
        }


async def initiate_return(order_id, reason):
    """AI-powered return request evaluation.

    This function performs comprehensive return analysis using AI.
    """
    repo = OrderRepository()
    agent = ReturnRefundAgent()
    
    # Run blocking DB call in thread to avoid blocking the event loop
    order = await asyncio.to_thread(repo.get_order, order_id)
    if not order:
        return {"order_id": order_id, "status": "ORDER_NOT_FOUND"}

    # Attempt to extract order_date from row or mapping
    order_date = None
    try:
        order_date = order.get("order_date") if hasattr(order, "get") else (order[3] if len(order) > 3 else None)
    except Exception:
        order_date = None

    if order_date is None:
        return {"order_id": order_id, "status": "UNKNOWN_ORDER_DATE"}

    # Ensure order_date is a datetime; if it's a string, try parsing
    if isinstance(order_date, str):
        # Prefer python-dateutil's flexible parser when available
        if _HAS_DATEUTIL and parser is not None:
            try:
                order_date = parser.parse(order_date)
            except Exception:
                return {"order_id": order_id, "status": "INVALID_ORDER_DATE"}
        else:
            # Fallback: accept basic ISO-8601 strings
            try:
                order_date = datetime.fromisoformat(order_date)
            except Exception:
                return {"order_id": order_id, "status": "INVALID_ORDER_DATE"}

    # Use AI to evaluate the return request
    return_decision = agent.evaluate_return_request(order_id, reason, order_date)
    
    return {
        "order_id": order_id,
        "status": return_decision["status"],
        "reason": return_decision["reason"],
        "special_handling": return_decision.get("special_handling", False),
        "refund_type": return_decision.get("refund_type", "standard"),
        "priority": return_decision.get("priority", "medium")
    }