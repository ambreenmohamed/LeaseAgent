from langgraph.graph import StateGraph, START, END
from .state import LeaseState
from .nodes import (
    node_extract,
    node_validate,
    node_send_email,
    node_append_dataset
)

def route_after_validation(state: LeaseState):
    if state["missing_fields"]:
        return "email"
    return "append"

builder = StateGraph(LeaseState)

builder.add_node("extract", node_extract)
builder.add_node("validate", node_validate)
builder.add_node("email", node_send_email)
builder.add_node("append", node_append_dataset)

builder.add_edge(START, "extract")
builder.add_edge("extract", "validate")

builder.add_conditional_edges(
    "validate",
    route_after_validation,
    {
        "email": "email",
        "append": "append"
    }
)

builder.add_edge("email", END)
builder.add_edge("append", END)

agent1 = builder.compile()
