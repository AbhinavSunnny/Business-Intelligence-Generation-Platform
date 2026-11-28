
from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.routers import business as business_router


# ============================================================
# 1. CREATE AN ISOLATED TEST APPLICATION
# ============================================================

app = FastAPI()
app.include_router(business_router.router)

client = TestClient(app)


# ============================================================
# 2. SAMPLE TEST DATA
# ============================================================

def sample_analysis():

    return {
        "possible_causes": ["Poor customer service"],
        "recommendations": ["Improve customer service"],
        "expected_outcomes": ["Better customer retention"],
        "additional_information_needed": ["Customer feedback"]
    }


# ============================================================
# 3. BUSINESS ROUTER HEALTH CHECK
# ============================================================

def test_business_router_health_check():

    response = client.get("/business")

    assert response.status_code == 200

    assert response.json() == {
        "message": "Business router is working"
    }


# ============================================================
# 4. BUSINESS ANALYSIS ENDPOINT
# ============================================================

def test_analyze_business_success(monkeypatch):

    def fake_analyze_business_problem(
        business_problem,
        industry
    ):
        return sample_analysis()

    monkeypatch.setattr(
        business_router,
        "analyze_business_problem",
        fake_analyze_business_problem
    )

    response = client.post(
        "/analyze",
        json={
            "business_problem": "Customer retention is decreasing",
            "industry": "Retail"
        }
    )

    assert response.status_code == 200

    assert response.json() == sample_analysis()


def test_analyze_business_invalid_request():

    response = client.post(
        "/analyze",
        json={
            "business_problem": "Short",
            "industry": "Retail"
        }
    )

    assert response.status_code == 422


# ============================================================
# 5. ANALYSIS HISTORY ENDPOINT
# ============================================================

def test_retrieve_analysis_history(monkeypatch):

    sample_history = [
        {
            "id": 1,
            "business_problem": "Customer retention is decreasing",
            "industry": "Retail",
            "possible_causes": ["Poor customer service"]
        }
    ]

    monkeypatch.setattr(
        business_router,
        "get_analysis_history",
        lambda: sample_history
    )

    response = client.get("/history")

    assert response.status_code == 200

    result = response.json()

    assert result["total_records"] == 1

    assert result["history"] == sample_history


# ============================================================
# 6. DELETE ANALYSIS ENDPOINT
# ============================================================

def test_delete_analysis_success(monkeypatch):

    monkeypatch.setattr(
        business_router,
        "delete_analysis",
        lambda analysis_id: True
    )

    response = client.delete("/history/1")

    assert response.status_code == 200

    assert response.json() == {
        "message": "Business analysis deleted successfully.",
        "deleted_analysis_id": 1
    }


def test_delete_analysis_invalid_id(monkeypatch):

    def fake_delete_analysis(analysis_id):
        raise ValueError("Invalid analysis ID")

    monkeypatch.setattr(
        business_router,
        "delete_analysis",
        fake_delete_analysis
    )

    response = client.delete("/history/abc")

    assert response.status_code == 400

    assert response.json()["detail"] == "Invalid analysis ID"


def test_delete_analysis_not_found(monkeypatch):

    monkeypatch.setattr(
        business_router,
        "delete_analysis",
        lambda analysis_id: False
    )

    response = client.delete("/history/9999")

    assert response.status_code == 404


# ============================================================
# 7. DASHBOARD STATISTICS ENDPOINT
# ============================================================

def test_dashboard_statistics(monkeypatch):

    sample_statistics = {
        "total_analyses": 10,
        "total_industries": 3,
        "todays_reports": 2,
        "latest_analysis": "2026-11-28 10:00:00"
    }

    monkeypatch.setattr(
        business_router,
        "get_dashboard_statistics",
        lambda: sample_statistics
    )

    response = client.get("/dashboard/statistics")

    assert response.status_code == 200

    assert response.json() == sample_statistics


# ============================================================
# 8. INDUSTRY DISTRIBUTION ENDPOINT
# ============================================================

def test_industry_distribution(monkeypatch):

    sample_distribution = [
        {
            "industry": "Retail",
            "total_analyses": 5
        },
        {
            "industry": "Healthcare",
            "total_analyses": 3
        }
    ]

    monkeypatch.setattr(
        business_router,
        "get_industry_distribution",
        lambda: sample_distribution
    )

    response = client.get(
        "/dashboard/industry-distribution"
    )

    assert response.status_code == 200

    result = response.json()

    assert result["total_industries"] == 2

    assert result["distribution"] == sample_distribution


# ============================================================
# 9. ANALYSIS TREND ENDPOINT
# ============================================================

def test_analysis_trend_success(monkeypatch):

    sample_trend = [
        {
            "date": "2026-11-27",
            "total_analyses": 2
        },
        {
            "date": "2026-11-28",
            "total_analyses": 3
        }
    ]

    monkeypatch.setattr(
        business_router,
        "get_analysis_trend",
        lambda days: sample_trend
    )

    response = client.get(
        "/dashboard/analysis-trend?days=7"
    )

    assert response.status_code == 200

    result = response.json()

    assert result["period_days"] == 7

    assert result["trend"] == sample_trend


def test_analysis_trend_invalid_days():

    response = client.get(
        "/dashboard/analysis-trend?days=400"
    )

    assert response.status_code == 422


# ============================================================
# 10. RECENT ANALYSES ENDPOINT
# ============================================================

def test_recent_analyses_success(monkeypatch):

    sample_recent_analyses = [
        {
            "id": 3,
            "business_problem": "Sales are decreasing",
            "industry": "Retail",
            "created_at": "2026-11-28 10:00:00"
        }
    ]

    monkeypatch.setattr(
        business_router,
        "get_recent_analyses",
        lambda limit: sample_recent_analyses
    )

    response = client.get(
        "/dashboard/recent-analyses?limit=5"
    )

    assert response.status_code == 200

    result = response.json()

    assert result["total_records"] == 1

    assert result["recent_analyses"] == sample_recent_analyses


def test_recent_analyses_invalid_limit():

    response = client.get(
        "/dashboard/recent-analyses?limit=150"
    )

    assert response.status_code == 422
