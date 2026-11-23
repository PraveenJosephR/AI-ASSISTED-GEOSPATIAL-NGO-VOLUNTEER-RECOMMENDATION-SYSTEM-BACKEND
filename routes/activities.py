
from fastapi import APIRouter, HTTPException
from services.filter_service import get_filtered_jobs

router = APIRouter()


@router.get("/filter-jobs")
def get_jobs():
    try:
        result = get_filtered_jobs()

        return {
            "success": True,
            "count": len(result),
            "jobs": result
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )