from pydantic import BaseModel


# ---------- START REQUEST ----------
class IssueStartRequest(BaseModel):
    lease_id: str
    property_name: str
    issue: str
    status: str


# ---------- START RESPONSE ----------
class IssuePendingResponse(BaseModel):
    message: str
    review_payload: dict


# ---------- RESUME REQUEST ----------
class IssueResumeRequest(BaseModel):
    reviewed_output: dict
    thread_id: str


# ---------- FINAL RESPONSE ----------
class IssueFinalResponse(BaseModel):
    LeaseID: str
    PropertyName: str
    Issue: str
    Status: str
    Severity: str
    Suggestion: str
