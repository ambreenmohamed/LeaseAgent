from fastapi import APIRouter, HTTPException
from langgraph.types import Command

from app.models.issue_models import (
    IssueStartRequest,
    IssuePendingResponse,
    IssueResumeRequest,
    IssueFinalResponse
)
from app.agents.issue_agent import agent3

router = APIRouter(prefix="/issue", tags=["Issue Severity HITL Agent"])


# -----------------------------
# START AGENT (PAUSES AT HITL)
# -----------------------------
@router.post("/start", response_model=IssuePendingResponse)
async def start_issue_analysis(payload: IssueStartRequest):

    config = {"configurable": {"thread_id": payload.lease_id}}

    result = agent3.invoke(payload.model_dump(), config=config)

    return {
        "message": "Awaiting human review",
        "review_payload": result["llm_output"]
    }


# -----------------------------
# RESUME AGENT AFTER HITL
# -----------------------------
@router.post("/resume", response_model=IssueFinalResponse)
async def resume_issue_analysis(payload: IssueResumeRequest):

    config = {"configurable": {"thread_id": payload.thread_id}}

    result = agent3.invoke(
        Command(resume=payload.reviewed_output),
        config=config
    )

    return payload.reviewed_output
