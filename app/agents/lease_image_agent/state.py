from typing import TypedDict, List, Dict

class LeaseState(TypedDict):
    image_base64: str
    manager_email: str | None
    extracted: Dict
    missing_fields: List[str]
    result: str
