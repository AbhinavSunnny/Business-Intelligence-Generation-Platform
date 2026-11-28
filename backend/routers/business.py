# ============================================================
# BUSINESS INTELLIGENCE PLATFORM
# BUSINESS ROUTER
# ============================================================
#
# Purpose:
# This module defines the API endpoints related to
# business analysis and dashboard operations.
#
# Responsibilities:
# 1. Verify that the business router is working.
# 2. Accept business analysis requests.
# 3. Generate AI-powered business analysis.
# 4. Retrieve previously saved analysis history.
# 5. Delete an individual saved analysis.
# 6. Retrieve dashboard statistics.
# 7. Retrieve industry-wise analysis distribution.
# 8. Retrieve daily analysis activity trends.
# 9. Retrieve recently generated analyses.
#
# Backend Framework: FastAPI
#
# ============================================================


# ============================================================
# 1. IMPORT REQUIRED MODULES
# ============================================================

from fastapi import APIRouter, HTTPException, Query

from backend.models.business import (
    BusinessRequest,
    BusinessAnalysis
)

from backend.services.business_service import (
    analyze_business_problem
)

from backend.database.database import (
    get_analysis_history,
    delete_analysis,
    get_dashboard_statistics,
    get_industry_distribution,
    get_analysis_trend,
    get_recent_analyses
)


# ============================================================
# 2. INITIALIZE API ROUTER
# ============================================================

router = APIRouter()


# ============================================================
# 3. BUSINESS ROUTER HEALTH CHECK
# ============================================================

@router.get("/business")
def get_business():
    """
    Verify that the business router is working.
    """

    return {
        "message": "Business router is working"
    }


# ============================================================
# 4. BUSINESS ANALYSIS ENDPOINT
# ============================================================

@router.post(
    "/analyze",
    response_model=BusinessAnalysis
)
def analyze_business(request: BusinessRequest):
    """
    Accept a business problem and generate AI analysis.

    Workflow:
        1. Receive business problem and industry.
        2. Pass information to the business service.
        3. Generate AI-powered analysis.
        4. Return the validated analysis response.
    """

    result = analyze_business_problem(
        business_problem=request.business_problem,
        industry=request.industry
    )

    return result


# ============================================================
# 5. ANALYSIS HISTORY ENDPOINT
# ============================================================

@router.get("/history")
def retrieve_analysis_history():
    """
    Retrieve all previously saved business analyses.

    Returns:
        total_records:
            Total number of saved analyses.

        history:
            List of historical analysis records.
    """

    history = get_analysis_history()

    return {
        "total_records": len(history),
        "history": history
    }


# ============================================================
# 6. DELETE ANALYSIS ENDPOINT
# ============================================================

@router.delete("/history/{analysis_id}")
def remove_analysis(analysis_id: str):
    """
    Delete one saved business analysis using its ID.

    Responses:
        200:
            The analysis was deleted successfully.

        400:
            The supplied ID is invalid or not positive.

        404:
            No analysis exists with the supplied ID.
    """

    try:

        deleted = delete_analysis(analysis_id)

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    if not deleted:

        raise HTTPException(
            status_code=404,
            detail=f"Analysis with ID {analysis_id} was not found."
        )

    return {
        "message": "Business analysis deleted successfully.",
        "deleted_analysis_id": int(analysis_id)
    }


# ============================================================
# 7. DASHBOARD STATISTICS ENDPOINT
# ============================================================

@router.get("/dashboard/statistics")
def retrieve_dashboard_statistics():
    """
    Retrieve summary statistics for the BI dashboard.

    Returns:
        total_analyses:
            Total saved business analyses.

        total_industries:
            Number of unique industries.

        todays_reports:
            Number of reports created today.

        latest_analysis:
            Timestamp of the latest analysis.
    """

    statistics = get_dashboard_statistics()

    return statistics


# ============================================================
# 8. INDUSTRY DISTRIBUTION ENDPOINT
# ============================================================

@router.get("/dashboard/industry-distribution")
def retrieve_industry_distribution():
    """
    Retrieve the number of analyses belonging to each industry.

    This data will be used to generate the industry
    distribution chart in the Streamlit dashboard.
    """

    distribution = get_industry_distribution()

    return {
        "total_industries": len(distribution),
        "distribution": distribution
    }


# ============================================================
# 9. ANALYSIS ACTIVITY TREND ENDPOINT
# ============================================================

@router.get("/dashboard/analysis-trend")
def retrieve_analysis_trend(
    days: int = Query(
        default=30,
        ge=1,
        le=365,
        description="Number of calendar days to retrieve."
    )
):
    """
    Retrieve daily analysis counts for the requested period.

    Parameters:
        days:
            Number of calendar days.
            Default is 30.
            Minimum is 1.
            Maximum is 365.

    This data will be used to generate the analysis
    activity trend chart.
    """

    trend = get_analysis_trend(days=days)

    return {
        "period_days": days,
        "trend": trend
    }


# ============================================================
# 10. RECENT ANALYSES ENDPOINT
# ============================================================

@router.get("/dashboard/recent-analyses")
def retrieve_recent_analyses(
    limit: int = Query(
        default=5,
        ge=1,
        le=100,
        description="Maximum number of recent analyses."
    )
):
    """
    Retrieve the most recently created business analyses.

    Parameters:
        limit:
            Number of recent records to retrieve.
            Default is 5.
            Minimum is 1.
            Maximum is 100.

    This data will be used to display recent activity
    in the Streamlit dashboard.
    """

    recent_analyses = get_recent_analyses(limit=limit)

    return {
        "total_records": len(recent_analyses),
        "recent_analyses": recent_analyses
    }


# ============================================================
# END OF BUSINESS ROUTER
# ============================================================
