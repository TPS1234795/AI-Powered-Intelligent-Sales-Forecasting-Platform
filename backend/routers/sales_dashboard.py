
from fastapi import APIRouter, HTTPException, Query

from services.sales_forecasting import forecast_sales
from services.revenue_analysis import forecast_revenue_profit
from services.sales_analytics import get_sales_analytics
from services.strategic_insights import generate_strategic_insights


router = APIRouter(
    prefix="/api/dashboard",
    tags=["Milestone 4 - Sales Dashboard"]
)


@router.get("/forecast")
def sales_forecast(
    months: int = Query(default=6, ge=1, le=12)
):
    """Get future monthly sales predictions."""

    try:
        return forecast_sales(months)
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@router.get("/revenue-forecast")
def revenue_forecast(
    months: int = Query(default=6, ge=1, le=12)
):
    """Get future revenue and profit predictions."""

    try:
        return forecast_revenue_profit(months)
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@router.get("/analytics")
def sales_analytics():
    """Get product, category and region performance."""

    try:
        return get_sales_analytics()
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@router.get("/insights")
def strategic_insights():
    """Get strategic business insights."""

    try:
        return generate_strategic_insights()
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@router.get("/overview")
def dashboard_overview():
    """Get all Milestone 4 dashboard information."""

    try:
        return {
            "sales_forecast": forecast_sales(6),
            "revenue_forecast": forecast_revenue_profit(6),
            "sales_analytics": get_sales_analytics(),
            "strategic_insights": generate_strategic_insights()
        }
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
