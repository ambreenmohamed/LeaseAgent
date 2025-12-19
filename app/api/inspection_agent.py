from fastapi import APIRouter, HTTPException
from app.agents.inspection_agent import agent2
from app.models.inspection_models import InspectionTriggerRequest

router = APIRouter(prefix="/inspection", tags=["Inspection Agent"])


@router.post("/run")
async def run_inspection(payload: InspectionTriggerRequest):

    try:
        result = agent2.invoke({
            "manager_email": payload.manager_email
        })
        return {"status": "completed", "message": "Inspection completed successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
