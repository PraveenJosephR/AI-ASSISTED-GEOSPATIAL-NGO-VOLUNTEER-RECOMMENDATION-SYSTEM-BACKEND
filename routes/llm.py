from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from ..services.groq_services import get_groq_response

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