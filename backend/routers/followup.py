
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from services.followup_service import get_followup_recommendations


router = APIRouter(
    prefix="/api/followups",
    tags=["Milestone 4 - Automated Follow-ups"]
)


@router.get("/")
def get_followups(db: Session = Depends(get_db)):
    """
    Get automated follow-up recommendations for active leads.
    """

    try:
        return get_followup_recommendations(db)

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate follow-up recommendations: {str(e)}"
        )


@router.get("/{lead_id}")
def get_followup_by_lead(
    lead_id: int,
    db: Session = Depends(get_db)
):
    """
    Get follow-up recommendation for a specific lead.
    """

    try:
        result = get_followup_recommendations(db)

        recommendation = next(
            (
                item
                for item in result["recommendations"]
                if item["lead_id"] == lead_id
            ),
            None
        )

        if recommendation is None:
            raise HTTPException(
                status_code=404,
                detail="No follow-up recommendation found for this lead"
            )

        return recommendation

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve follow-up: {str(e)}"
        )
