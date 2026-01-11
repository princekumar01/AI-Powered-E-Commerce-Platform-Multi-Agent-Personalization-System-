from typing import TypedDict, List, Dict, Any

class OrderState(TypedDict):
    order_id: int
    order: Dict[str, Any]
    user: Dict[str, Any]
    warehouses: List[Dict[str, Any]]
    warehouse_id: str
    warehouse_reason: str
    shipment: Dict[str, Any]
    status: str