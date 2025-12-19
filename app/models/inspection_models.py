from pydantic import BaseModel
from typing import Optional


class InspectionTriggerRequest(BaseModel):
    manager_email: Optional[str] = None
