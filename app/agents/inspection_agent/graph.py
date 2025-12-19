from langgraph.graph import StateGraph, START, END

from app.agents.inspection_agent.state import InspectionState
from app.agents.inspection_agent.nodes import (
    node_read_dataset,
    node_llm_inspection,
    node_send_email,
    node_save
)


def build_inspection_agent():
    builder = StateGraph(InspectionState)

    builder.add_node("read", node_read_dataset)
    builder.add_node("inspect", node_llm_inspection)
    builder.add_node("email", node_send_email)
    builder.add_node("save", node_save)

    builder.add_edge(START, "read")
    builder.add_edge("read", "inspect")
    builder.add_edge("inspect", "email")
    builder.add_edge("email", "save")
    builder.add_edge("save", END)

    return builder.compile()


agent2 = build_inspection_agent()
