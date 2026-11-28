
import sqlite3
from datetime import date

import pytest

from backend.database import database


# ============================================================
# 1. TEMPORARY DATABASE FIXTURE
# ============================================================

@pytest.fixture
def temporary_database(monkeypatch, tmp_path):
    """
    Create an isolated SQLite database for each test.

    The actual project database is never modified.
    """

    test_database_path = tmp_path / "test_analysis_history.db"

    monkeypatch.setattr(
        database,
        "DATABASE_PATH",
        test_database_path
    )

    database.create_table()

    return test_database_path


# ============================================================
# 2. SAMPLE BUSINESS ANALYSIS DATA
# ============================================================

def sample_analysis():

    return {
        "possible_causes": [
            "Poor customer service",
            "High product prices"
        ],
        "recommendations": [
            "Improve customer service",
            "Review pricing strategy"
        ],
        "expected_outcomes": [
            "Better customer retention"
        ],
        "additional_information_needed": [
            "Customer feedback",
            "Sales data"
        ]
    }


def save_sample_record(problem, industry):

    database.save_analysis(
        business_problem=problem,
        industry=industry,
        analysis=sample_analysis()
    )


# ============================================================
# 3. DATABASE TABLE CREATION TEST
# ============================================================

def test_create_database_table(temporary_database):

    connection = sqlite3.connect(temporary_database)

    cursor = connection.cursor()

    cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        AND name = 'analysis_history'
    """)

    result = cursor.fetchone()

    connection.close()

    assert result is not None
    assert result[0] == "analysis_history"


# ============================================================
# 4. SAVE AND RETRIEVE ANALYSIS TEST
# ============================================================

def test_save_and_retrieve_analysis(temporary_database):

    save_sample_record(
        "Customer retention is decreasing",
        "Retail"
    )

    history = database.get_analysis_history()

    assert len(history) == 1

    record = history[0]

    assert record["business_problem"] == (
        "Customer retention is decreasing"
    )

    assert record["industry"] == "Retail"

    assert record["possible_causes"] == (
        sample_analysis()["possible_causes"]
    )

    assert record["recommendations"] == (
        sample_analysis()["recommendations"]
    )

    assert record["expected_outcomes"] == (
        sample_analysis()["expected_outcomes"]
    )

    assert record["additional_information_needed"] == (
        sample_analysis()["additional_information_needed"]
    )


# ============================================================
# 5. DELETE ANALYSIS TEST
# ============================================================

def test_delete_existing_analysis(temporary_database):

    save_sample_record(
        "Customer retention is decreasing",
        "Retail"
    )

    history = database.get_analysis_history()

    analysis_id = history[0]["id"]

    result = database.delete_analysis(analysis_id)

    assert result is True

    remaining_history = database.get_analysis_history()

    assert len(remaining_history) == 0


def test_delete_nonexistent_analysis(temporary_database):

    result = database.delete_analysis(9999)

    assert result is False


@pytest.mark.parametrize(
    "invalid_id",
    [0, -1, "invalid", None]
)
def test_delete_analysis_with_invalid_id(
    temporary_database,
    invalid_id
):

    with pytest.raises(ValueError):
        database.delete_analysis(invalid_id)


# ============================================================
# 6. DASHBOARD STATISTICS TEST
# ============================================================

def test_dashboard_statistics(temporary_database):

    save_sample_record("Retail problem one", "Retail")

    save_sample_record("Retail problem two", "Retail")

    save_sample_record("Healthcare problem", "Healthcare")

    save_sample_record("Unspecified industry problem", "")

    statistics = database.get_dashboard_statistics()

    assert statistics["total_analyses"] == 4

    assert statistics["total_industries"] == 2

    assert statistics["todays_reports"] == 4

    assert statistics["latest_analysis"] != "No analyses yet"


def test_dashboard_statistics_with_empty_database(
    temporary_database
):

    statistics = database.get_dashboard_statistics()

    assert statistics["total_analyses"] == 0

    assert statistics["total_industries"] == 0

    assert statistics["todays_reports"] == 0

    assert statistics["latest_analysis"] == "No analyses yet"


# ============================================================
# 7. INDUSTRY DISTRIBUTION TEST
# ============================================================

def test_industry_distribution(temporary_database):

    save_sample_record("Retail problem one", "Retail")

    save_sample_record("Retail problem two", "Retail")

    save_sample_record("Healthcare problem", "Healthcare")

    save_sample_record("Unknown industry problem", "")

    distribution = database.get_industry_distribution()

    distribution_dict = {
        item["industry"]: item["total_analyses"]
        for item in distribution
    }

    assert distribution_dict["Retail"] == 2

    assert distribution_dict["Healthcare"] == 1

    assert distribution_dict["Not specified"] == 1


# ============================================================
# 8. DAILY ANALYSIS TREND TEST
# ============================================================

def test_analysis_trend(temporary_database):

    save_sample_record(
        "Customer retention is decreasing",
        "Retail"
    )

    trend = database.get_analysis_trend(days=7)

    assert len(trend) == 7

    assert all(
        "date" in record and "total_analyses" in record
        for record in trend
    )

    assert trend[-1]["date"] == date.today().isoformat()

    assert sum(
        record["total_analyses"]
        for record in trend
    ) >= 1


@pytest.mark.parametrize(
    "invalid_days",
    [0, -1, 366]
)
def test_analysis_trend_with_invalid_days(
    temporary_database,
    invalid_days
):

    with pytest.raises(ValueError):
        database.get_analysis_trend(days=invalid_days)


# ============================================================
# 9. RECENT ANALYSES TEST
# ============================================================

def test_get_recent_analyses(temporary_database):

    save_sample_record("First business problem", "Retail")

    save_sample_record("Second business problem", "Healthcare")

    save_sample_record("Third business problem", "Banking")

    recent_records = database.get_recent_analyses(limit=2)

    assert len(recent_records) == 2

    assert recent_records[0]["business_problem"] == (
        "Third business problem"
    )

    assert recent_records[1]["business_problem"] == (
        "Second business problem"
    )

    assert "possible_causes" not in recent_records[0]


@pytest.mark.parametrize(
    "invalid_limit",
    [0, -1, 101]
)
def test_recent_analyses_with_invalid_limit(
    temporary_database,
    invalid_limit
):

    with pytest.raises(ValueError):
        database.get_recent_analyses(limit=invalid_limit)
