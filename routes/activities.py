
from fastapi import APIRouter, HTTPException
from services.filter_service import get_filtered_jobs
from fastapi import Request

router = APIRouter()


@router.get("/filter-jobs")
def get_jobs(request: Request):
    try:
        filters = dict(request.query_params)
        result = get_filtered_jobs(filters)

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