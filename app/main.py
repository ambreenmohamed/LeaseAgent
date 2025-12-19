from fastapi import FastAPI

from app.api.issue_agent import router as issue_router       # Agent 3 (HITL)
from app.api.inspection_agent import router as inspection_router  # Agent 2
from app.api.lease_image import router as lease_image_router

app = FastAPI(title="Lease AI Agents")

# Include all agent routers
app.include_router(issue_router)
app.include_router(inspection_router)
app.include_router(lease_image_router)



@app.get("/")
def health():
    return {"status": "running"}
