from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver

from app.agents.issue_agent.state import IssueState
from app.agents.issue_agent.nodes import (
    node_llm_issue_analysis,
    node_human_review,
    node_save
)


def build_issue_agent():
    builder = StateGraph(IssueState)

    builder.add_node("analyze", node_llm_issue_analysis)
    builder.add_node("review", node_human_review)
    builder.add_node("save", node_save)

    builder.add_edge(START, "analyze")
    builder.add_edge("analyze", "review")
    builder.add_edge("review", "save")
    builder.add_edge("save", END)

    return builder.compile(checkpointer=InMemorySaver())


agent3 = build_issue_agent()
