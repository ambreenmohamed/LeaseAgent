import base64
from fastapi import APIRouter, UploadFile, File
from app.agents.lease_image_agent.graph import agent1

router = APIRouter(prefix="/lease-image", tags=["Lease Image Extraction Agent"])

@router.post("/extract")
async def extract_lease_image(
    image: UploadFile = File(...),
    manager_email: str | None = None
):
    image_bytes = await image.read()
    image_base64 = base64.b64encode(image_bytes).decode()

    result = agent1.invoke({
        "image_base64": image_base64,
        "manager_email": manager_email
    })

    return {
        "status": "completed",
        "output": result
    }
