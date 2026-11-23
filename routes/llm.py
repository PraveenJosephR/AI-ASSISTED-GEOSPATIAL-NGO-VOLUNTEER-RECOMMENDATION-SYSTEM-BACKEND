from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from services.groq_services import get_groq_response
from services.filter_service import get_active_work_types

router = APIRouter()


class PromptRequest(BaseModel):
    prompt: str


@router.post("/ask")
def ask_groq(request: PromptRequest):

    try:
        result = get_groq_response(request.prompt)

        return {
            "success": True,
            "response": result
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

@router.get("/work-types")
def get_work_types():
    try:
        result = get_active_work_types()

        return {
            "success": True,
            "text": result
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )