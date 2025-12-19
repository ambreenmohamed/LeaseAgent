from typing import TypedDict


class IssueState(TypedDict):
    lease_id: str
    property_name: str
    issue: str
    status: str
    llm_output: dict
    result: str
