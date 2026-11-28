
# ============================================================
# BUSINESS INTELLIGENCE PLATFORM
# DATABASE MODULE
# ============================================================
#
# Purpose:
# This module manages all SQLite database operations.
#
# Responsibilities:
# 1. Configure the database file location.
# 2. Establish database connections.
# 3. Create the analysis history table.
# 4. Save AI-generated business analysis.
# 5. Retrieve previously saved analysis records.
# 6. Generate dashboard statistics.
# 7. Generate industry-wise analysis distribution.
# 8. Generate daily analysis activity trends.
# 9. Retrieve recently generated analyses.
#
# Database: SQLite
# Database file: analysis_history.db
# Table name: analysis_history
#
# ============================================================


# ============================================================
# 1. IMPORT REQUIRED LIBRARIES
# ============================================================

import sqlite3
import json

from pathlib import Path
from datetime import date, timedelta


# ============================================================
# 2. DATABASE CONFIGURATION
# ============================================================

# Get the absolute path of the project root directory.

BASE_DIR = Path(__file__).resolve().parents[2]

# Define the SQLite database file location.

DATABASE_PATH = BASE_DIR / "analysis_history.db"


# ============================================================
# 3. DATABASE CONNECTION FUNCTION
# ============================================================

def get_connection():
    """
    Establish a connection to the SQLite database.

    Returns:
        sqlite3.Connection:
            An active database connection.

    row_factory allows us to access columns by name.
    Example: row["business_problem"]
    """

    connection = sqlite3.connect(DATABASE_PATH)

    # Allow rows to behave like dictionaries.

    connection.row_factory = sqlite3.Row

    return connection


# ============================================================
# 4. CREATE DATABASE TABLE
# ============================================================

def create_table():
    """
    Create the analysis_history table if it does not exist.

    This function is called when the FastAPI application starts.
    """

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS analysis_history (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                business_problem TEXT NOT NULL,

                industry TEXT,

                possible_causes TEXT,

                recommendations TEXT,

                expected_outcomes TEXT,

                additional_information_needed TEXT,

                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

            )
        """)

        # Save the table creation operation.

        connection.commit()

        print("Database table checked/created successfully.")

    finally:

        connection.close()


# ============================================================
# 5. SAVE BUSINESS ANALYSIS
# ============================================================

def save_analysis(business_problem, industry, analysis):
    """
    Save a successfully generated AI business analysis
    into the SQLite database.

    Parameters:
        business_problem:
            The business problem entered by the user.

        industry:
            The industry selected by the user.

        analysis:
            A validated Python dictionary containing:
                - possible_causes
                - recommendations
                - expected_outcomes
                - additional_information_needed

    Returns:
        None

    Python lists are converted into JSON strings before
    being stored in SQLite TEXT columns.
    """

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO analysis_history (

                business_problem,
                industry,
                possible_causes,
                recommendations,
                expected_outcomes,
                additional_information_needed

            )

            VALUES (?, ?, ?, ?, ?, ?)

        """, (

            business_problem,

            industry,

            json.dumps(analysis["possible_causes"]),

            json.dumps(analysis["recommendations"]),

            json.dumps(analysis["expected_outcomes"]),

            json.dumps(
                analysis["additional_information_needed"]
            )

        ))

        # Permanently save the inserted record.

        connection.commit()

        print("Business analysis saved successfully.")

    finally:

        connection.close()


# ============================================================
# 6. RETRIEVE BUSINESS ANALYSIS HISTORY
# ============================================================

def get_analysis_history():
    """
    Retrieve all previously saved business analyses.

    Returns:
        list:
            A list of dictionaries containing all analysis
            records, ordered from newest to oldest.

    JSON strings are converted back into Python lists.
    """

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT *

            FROM analysis_history

            ORDER BY created_at DESC, id DESC

        """)

        # Fetch all database records.

        rows = cursor.fetchall()

        history = []

        # Process each database record.

        for row in rows:

            # Convert SQLite Row into a Python dictionary.

            analysis = dict(row)

            # Convert JSON strings into Python lists.

            analysis["possible_causes"] = json.loads(
                analysis["possible_causes"] or "[]"
            )

            analysis["recommendations"] = json.loads(
                analysis["recommendations"] or "[]"
            )

            analysis["expected_outcomes"] = json.loads(
                analysis["expected_outcomes"] or "[]"
            )

            analysis["additional_information_needed"] = json.loads(
                analysis["additional_information_needed"] or "[]"
            )

            history.append(analysis)

        return history

    finally:

        connection.close()




# ============================================================
# 7. DELETE A SAVED BUSINESS ANALYSIS
# ============================================================

def delete_analysis(analysis_id):
    """
    Delete one saved business analysis using its database ID.

    Parameters:
        analysis_id:
            The unique ID of the analysis record.

    Returns:
        bool:
            True if a record was deleted.
            False if no record with that ID exists.

    Raises:
        ValueError:
            If the supplied ID is not a positive integer.
    """

    try:
        analysis_id = int(analysis_id)
    except (TypeError, ValueError):
        raise ValueError("Analysis ID must be a positive integer.")

    if analysis_id < 1:
        raise ValueError("Analysis ID must be a positive integer.")

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute(
            "DELETE FROM analysis_history WHERE id = ?",
            (analysis_id,)
        )

        # Commit only after the DELETE statement succeeds.

        connection.commit()

        # rowcount is 1 when a record was deleted, otherwise 0.

        return cursor.rowcount > 0

    finally:

        connection.close()




# ============================================================
# 8. RETRIEVE DASHBOARD STATISTICS
# ============================================================

def get_dashboard_statistics():
    """
    Retrieve summary statistics for the BI dashboard.

    Returns:
        dict:
            total_analyses:
                Total number of saved business analyses.

            total_industries:
                Number of unique, non-empty industries.

            todays_reports:
                Number of analyses created today.

            latest_analysis:
                Timestamp of the most recently created analysis.
    """

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT

                COUNT(*) AS total_analyses,

                COUNT(
                    DISTINCT NULLIF(TRIM(industry), '')
                ) AS total_industries,

                SUM(
                    CASE
                        WHEN DATE(created_at, 'localtime')
                             = DATE('now', 'localtime')
                        THEN 1
                        ELSE 0
                    END
                ) AS todays_reports,

                MAX(created_at) AS latest_analysis

            FROM analysis_history
        """)

        row = cursor.fetchone()

        statistics = dict(row)

        # Handle empty database results safely.

        statistics["total_analyses"] = (
            statistics["total_analyses"] or 0
        )

        statistics["total_industries"] = (
            statistics["total_industries"] or 0
        )

        statistics["todays_reports"] = (
            statistics["todays_reports"] or 0
        )

        statistics["latest_analysis"] = (
            statistics["latest_analysis"]
            or "No analyses yet"
        )

        return statistics

    finally:

        connection.close()


# ============================================================
# 9. INDUSTRY-WISE ANALYSIS DISTRIBUTION
# ============================================================

def get_industry_distribution():
    """
    Retrieve the number of analyses belonging to each industry.

    Returns:
        list:
            A list of dictionaries containing:

            industry:
                Industry name.

            total_analyses:
                Number of reports in that industry.

    Example:

        [
            {
                "industry": "Retail",
                "total_analyses": 5
            },
            {
                "industry": "Healthcare",
                "total_analyses": 3
            }
        ]

    Reports without an industry are grouped under
    'Not specified'.
    """

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT

                COALESCE(
                    NULLIF(TRIM(industry), ''),
                    'Not specified'
                ) AS industry,

                COUNT(*) AS total_analyses

            FROM analysis_history

            GROUP BY
                COALESCE(
                    NULLIF(TRIM(industry), ''),
                    'Not specified'
                )

            ORDER BY total_analyses DESC, industry ASC

        """)

        rows = cursor.fetchall()

        distribution = [
            dict(row)
            for row in rows
        ]

        return distribution

    finally:

        connection.close()


# ============================================================
# 10. DAILY BUSINESS ANALYSIS ACTIVITY TREND
# ============================================================

def get_analysis_trend(days=30):
    """
    Retrieve daily analysis counts for the requested
    number of days.

    Parameters:
        days:
            Number of calendar days to retrieve.
            Default is 30.

    Returns:
        list:
            A list of dictionaries containing:

            date:
                Calendar date.

            total_analyses:
                Number of reports created on that date.

    Days without reports are included with a count of zero.

    This makes the result suitable for a continuous
    dashboard line chart.
    """

    # Validate the requested number of days.

    days = int(days)

    if days < 1 or days > 365:
        raise ValueError(
            "Days must be between 1 and 365."
        )

    connection = get_connection()

    try:

        cursor = connection.cursor()

        # Calculate the beginning of the date range.

        today = date.today()

        start_date = today - timedelta(days=days - 1)

        start_date_string = start_date.isoformat()

        # Retrieve report counts grouped by local calendar date.

        cursor.execute("""
            SELECT

                DATE(created_at, 'localtime') AS analysis_date,

                COUNT(*) AS total_analyses

            FROM analysis_history

            WHERE DATE(created_at, 'localtime') >= ?

              AND DATE(created_at, 'localtime') <=
                  DATE('now', 'localtime')

            GROUP BY DATE(created_at, 'localtime')

            ORDER BY analysis_date ASC

        """, (start_date_string,))

        rows = cursor.fetchall()

        # Convert database results into a dictionary.
        #
        # Example:
        # {
        #     "2026-11-26": 2,
        #     "2026-11-27": 3
        # }

        daily_counts = {
            row["analysis_date"]: row["total_analyses"]
            for row in rows
        }

        # Create a complete date range.
        # Missing dates will receive a count of zero.

        trend = []

        for day_number in range(days):

            current_date = (
                start_date + timedelta(days=day_number)
            )

            current_date_string = current_date.isoformat()

            trend.append({

                "date": current_date_string,

                "total_analyses": daily_counts.get(
                    current_date_string,
                    0
                )

            })

        return trend

    finally:

        connection.close()


# ============================================================
# 11. RETRIEVE RECENT BUSINESS ANALYSES
# ============================================================

def get_recent_analyses(limit=5):
    """
    Retrieve the most recently created business analyses.

    Parameters:
        limit:
            Maximum number of recent records to retrieve.
            Default is 5.

            The allowed range is 1 to 100.

    Returns:
        list:
            A list of dictionaries containing:

            id:
                Analysis record ID.

            business_problem:
                Submitted business problem.

            industry:
                Selected industry.

            created_at:
                Analysis creation timestamp.

    Only the fields needed for the dashboard are retrieved.
    """

    # Validate the requested record limit.

    limit = int(limit)

    if limit < 1 or limit > 100:
        raise ValueError(
            "Limit must be between 1 and 100."
        )

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT

                id,

                business_problem,

                industry,

                created_at

            FROM analysis_history

            ORDER BY created_at DESC, id DESC

            LIMIT ?

        """, (limit,))

        rows = cursor.fetchall()

        # Convert database rows into Python dictionaries.

        recent_analyses = [
            dict(row)
            for row in rows
        ]

        return recent_analyses

    finally:

        connection.close()


# ============================================================
# END OF DATABASE MODULE
# ============================================================
