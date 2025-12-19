from pydantic import BaseModel
from typing import Dict, List, Optional


class LeaseImageResponse(BaseModel):
    status: str
    output: Dict
