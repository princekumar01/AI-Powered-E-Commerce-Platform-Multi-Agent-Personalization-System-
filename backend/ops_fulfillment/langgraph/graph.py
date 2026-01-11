from langgraph.graph import StateGraph, END
from .state import OrderState
from .nodes import fulfillment_node, shipping_node, inventory_node, return_node

def build_graph():
    graph = StateGraph(OrderState)

    graph.add_node("fulfillment", fulfillment_node)
    graph.add_node("shipping", shipping_node)
    graph.add_node("inventory", inventory_node)
    graph.add_node("returns", return_node)

    graph.set_entry_point("fulfillment")

    graph.add_edge("fulfillment", "shipping")
    graph.add_edge("shipping", "inventory")
    graph.add_edge("inventory", "returns")
    graph.add_edge("returns", END)

    return graph.compile()