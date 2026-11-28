
# ============================================================
# BUSINESS INTELLIGENCE PLATFORM
# STREAMLIT FRONTEND
# ============================================================
#
# Features:
# 1. Business Analysis
# 2. Business Intelligence Dashboard
# 3. Dashboard KPI Statistics
# 4. Industry Distribution Chart
# 5. Daily Analysis Activity Trend
# 6. Recent Business Analyses
# 7. AI-generated Business Recommendations
# 8. Persistent Analysis History
# 9. Search Business Problems
# 10. Filter Analyses by Industry
# 11. View Individual Historical Reports
#
# Frontend: Streamlit
# Frontend events and errors: logs/bi_platform.log
# Backend: FastAPI
# Database: SQLite
# AI Model: OpenAI
#
# ============================================================


# ============================================================
# 1. IMPORT REQUIRED LIBRARIES
# ============================================================

import logging
import sys
from pathlib import Path

import streamlit as st
import requests
import pandas as pd
from datetime import datetime
from xml.sax.saxutils import escape

# Add the project root to Python's import path.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from config.logging_config import (
    setup_logging,
    FRONTEND_LOG_FILE
)

# Configure a separate rotating log file for Streamlit.
setup_logging(log_file=FRONTEND_LOG_FILE)

logger = logging.getLogger("frontend")


# ============================================================
# 2. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Business Intelligence Platform",
    page_icon="📊",
    layout="wide"
)


# ============================================================
# 3. API CONFIGURATION
# ============================================================

API_URL = "http://127.0.0.1:8000/analyze"

HISTORY_API_URL = "http://127.0.0.1:8000/history"

DELETE_ANALYSIS_API_URL = "http://127.0.0.1:8000/history"

DASHBOARD_STATS_API_URL = (
    "http://127.0.0.1:8000/dashboard/statistics"
)

INDUSTRY_DISTRIBUTION_API_URL = (
    "http://127.0.0.1:8000/dashboard/industry-distribution"
)

ANALYSIS_TREND_API_URL = (
    "http://127.0.0.1:8000/dashboard/analysis-trend"
)

RECENT_ANALYSES_API_URL = (
    "http://127.0.0.1:8000/dashboard/recent-analyses"
)


# ============================================================
# 4. INITIALIZE SESSION STATE
# ============================================================

# Latest AI-generated analysis.

if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None


# Business problem submitted by the user.

if "business_problem" not in st.session_state:
    st.session_state.business_problem = ""


# Selected industry.

if "industry" not in st.session_state:
    st.session_state.industry = ""


# Retrieved historical analyses.

if "analysis_history" not in st.session_state:
    st.session_state.analysis_history = []


# Tracks whether history has been loaded.

if "history_loaded" not in st.session_state:
    st.session_state.history_loaded = False


# ID of the report awaiting deletion confirmation.

if "pending_delete_id" not in st.session_state:
    st.session_state.pending_delete_id = None


# Changes the history selection widget key after a record is deleted.

if "history_selection_version" not in st.session_state:
    st.session_state.history_selection_version = 0


# One-time feedback displayed after a successful deletion.

if "deletion_notice" not in st.session_state:
    st.session_state.deletion_notice = ""


# Current page number in Analysis History.

if "history_page" not in st.session_state:
    st.session_state.history_page = 1


# Number of history records displayed on each page.

if "history_page_size" not in st.session_state:
    st.session_state.history_page_size = 10


# Tracks the last-used search and industry filters.

if "history_filter_signature" not in st.session_state:
    st.session_state.history_filter_signature = None


# Dashboard KPI statistics.

if "dashboard_statistics" not in st.session_state:
    st.session_state.dashboard_statistics = None


# Tracks whether dashboard statistics have been loaded.

if "dashboard_stats_loaded" not in st.session_state:
    st.session_state.dashboard_stats_loaded = False


# Industry distribution data.

if "industry_distribution" not in st.session_state:
    st.session_state.industry_distribution = []


# Daily analysis trend data.

if "analysis_trend" not in st.session_state:
    st.session_state.analysis_trend = []


# Recent analysis records.

if "recent_analyses" not in st.session_state:
    st.session_state.recent_analyses = []


# Tracks whether all dashboard visualizations are loaded.

if "dashboard_visualizations_loaded" not in st.session_state:
    st.session_state.dashboard_visualizations_loaded = False


# ============================================================
# 5. FRONTEND LOGGING HELPERS
# ============================================================

def log_download_event(report_type, report_id=None):
    """Record a user-requested file download without logging report contents."""

    if report_id is None:
        logger.info("Download requested: %s", report_type)
    else:
        logger.info(
            "Download requested: %s for analysis ID %s",
            report_type,
            report_id
        )


# ============================================================
# 6. REUSABLE DASHBOARD STATISTICS FUNCTION
# ============================================================

def load_dashboard_statistics():
    """
    Retrieve dashboard KPI statistics from FastAPI.

    Returns:
        bool:
            True if statistics were retrieved successfully.
            False if the request failed.
    """

    logger.info("Requesting dashboard KPI statistics from FastAPI")

    try:

        response = requests.get(
            DASHBOARD_STATS_API_URL,
            timeout=30
        )

        response.raise_for_status()

        statistics = response.json()

        required_fields = [
            "total_analyses",
            "total_industries",
            "todays_reports",
            "latest_analysis"
        ]

        if not isinstance(statistics, dict):
            raise ValueError("Invalid dashboard response.")

        if not all(
            field in statistics
            for field in required_fields
        ):
            raise ValueError(
                "Dashboard response is missing required fields."
            )

        # Store the statistics in Session State.

        st.session_state.dashboard_statistics = statistics

        st.session_state.dashboard_stats_loaded = True
        logger.info("Dashboard KPI statistics loaded successfully")

        return True

    except requests.exceptions.Timeout:

        logger.exception("Dashboard KPI request timed out")
        st.error(
            "Dashboard request timed out. Please try again."
        )

    except requests.exceptions.ConnectionError:

        logger.exception("Dashboard KPI request could not connect to FastAPI")
        st.error(
            "Unable to connect to FastAPI. "
            "Please check whether the backend is running."
        )

    except requests.exceptions.HTTPError as error:

        logger.exception("Dashboard KPI request returned an HTTP error")
        st.error(f"Backend returned an error: {error}")

        try:
            st.json(response.json())

        except ValueError:
            st.write(response.text)

    except ValueError as error:

        logger.exception("Dashboard KPI response was invalid")
        st.error(
            f"Invalid dashboard response: {error}"
        )

    except requests.exceptions.RequestException as error:

        logger.exception("Dashboard KPI request failed")
        st.error(f"Dashboard request failed: {error}")

    return False


# ============================================================
# 6. LOAD DASHBOARD VISUALIZATION DATA
# ============================================================

def load_dashboard_visualizations():
    """
    Retrieve all three dashboard visualization datasets.

    APIs:
        1. Industry distribution.
        2. Daily analysis activity trend.
        3. Recent analyses.

    Returns:
        bool:
            True if all three datasets were loaded.
            False if any request failed.
    """

    logger.info("Requesting dashboard visualization data from FastAPI")

    try:

        # ----------------------------------------------------
        # 1. INDUSTRY DISTRIBUTION
        # ----------------------------------------------------

        industry_response = requests.get(
            INDUSTRY_DISTRIBUTION_API_URL,
            timeout=30
        )

        industry_response.raise_for_status()

        industry_data = industry_response.json()

        if not isinstance(industry_data, dict):

            raise ValueError(
                "Invalid industry distribution response."
            )

        if not isinstance(
            industry_data.get("distribution"),
            list
        ):

            raise ValueError(
                "Industry distribution data is missing or invalid."
            )


        # ----------------------------------------------------
        # 2. ANALYSIS ACTIVITY TREND
        # ----------------------------------------------------

        trend_response = requests.get(
            ANALYSIS_TREND_API_URL,
            params={"days": 30},
            timeout=30
        )

        trend_response.raise_for_status()

        trend_data = trend_response.json()

        if not isinstance(trend_data, dict):

            raise ValueError(
                "Invalid analysis trend response."
            )

        if not isinstance(trend_data.get("trend"), list):

            raise ValueError(
                "Analysis trend data is missing or invalid."
            )


        # ----------------------------------------------------
        # 3. RECENT ANALYSES
        # ----------------------------------------------------

        recent_response = requests.get(
            RECENT_ANALYSES_API_URL,
            params={"limit": 5},
            timeout=30
        )

        recent_response.raise_for_status()

        recent_data = recent_response.json()

        if not isinstance(recent_data, dict):

            raise ValueError(
                "Invalid recent analyses response."
            )

        if not isinstance(
            recent_data.get("recent_analyses"),
            list
        ):

            raise ValueError(
                "Recent analyses data is missing or invalid."
            )


        # ----------------------------------------------------
        # STORE ALL THREE DATASETS IN SESSION STATE
        # ----------------------------------------------------

        st.session_state.industry_distribution = (
            industry_data["distribution"]
        )

        st.session_state.analysis_trend = (
            trend_data["trend"]
        )

        st.session_state.recent_analyses = (
            recent_data["recent_analyses"]
        )

        st.session_state.dashboard_visualizations_loaded = True
        logger.info(
            "Dashboard visualizations loaded successfully "
            "(industry distribution, activity trend, recent analyses)"
        )

        return True


    # --------------------------------------------------------
    # ERROR HANDLING
    # --------------------------------------------------------

    except requests.exceptions.Timeout:

        logger.exception("Dashboard visualization request timed out")
        st.error(
            "Dashboard visualization request timed out. "
            "Please try again."
        )

    except requests.exceptions.ConnectionError:

        logger.exception("Dashboard visualization request could not connect to FastAPI")
        st.error(
            "Unable to connect to FastAPI. "
            "Please check whether the backend is running."
        )

    except requests.exceptions.HTTPError as error:

        logger.exception("Dashboard visualization API returned an HTTP error")
        st.error(
            f"Dashboard API returned an error: {error}"
        )

    except ValueError as error:

        logger.exception("Dashboard visualization response was invalid")
        st.error(
            f"Invalid dashboard visualization response: {error}"
        )

    except requests.exceptions.RequestException as error:

        logger.exception("Dashboard visualization request failed")
        st.error(
            f"Dashboard request failed: {error}"
        )

    return False


# ============================================================
# 7. REUSABLE ANALYSIS DISPLAY FUNCTION
# ============================================================

def display_analysis(result):
    """
    Display all four sections of a business analysis.

    Reusable for:
        1. Newly generated AI analyses.
        2. Previously saved historical analyses.
    """

    # --------------------------------------------------------
    # POSSIBLE CAUSES
    # --------------------------------------------------------

    with st.container(border=True):

        st.subheader("🔍 1. Possible Causes")

        for cause in result["possible_causes"]:

            st.markdown(f"- {cause}")


    # --------------------------------------------------------
    # RECOMMENDATIONS
    # --------------------------------------------------------

    with st.container(border=True):

        st.subheader("💡 2. Recommendations")

        for recommendation in result["recommendations"]:

            st.markdown(f"- {recommendation}")


    # --------------------------------------------------------
    # EXPECTED BUSINESS OUTCOMES
    # --------------------------------------------------------

    with st.container(border=True):

        st.subheader("📈 3. Expected Business Outcomes")

        for outcome in result["expected_outcomes"]:

            st.markdown(f"- {outcome}")


    # --------------------------------------------------------
    # ADDITIONAL INFORMATION NEEDED
    # --------------------------------------------------------

    with st.container(border=True):

        st.subheader("📋 4. Additional Information Needed")

        for information in result["additional_information_needed"]:

            st.markdown(f"- {information}")




# ============================================================
# 8. GENERATE PDF BUSINESS ANALYSIS REPORT
# ============================================================

def create_analysis_pdf(
    report,
    business_problem,
    industry,
    created_at=None,
    report_id=None
):
    """
    Create a professional PDF for a current or historical analysis.

    ReportLab is imported inside this function so the rest of the
    Streamlit application can still start if the package is missing.
    """

    import io

    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        Table,
        TableStyle
    )

    pdf_buffer = io.BytesIO()

    document = SimpleDocTemplate(
        pdf_buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        title="Business Analysis Report",
        author="Business Intelligence Platform"
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=20,
        leading=25,
        textColor=colors.HexColor("#17365D"),
        alignment=0,
        spaceAfter=8
    )

    section_style = ParagraphStyle(
        "ReportSection",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=16,
        textColor=colors.HexColor("#17365D"),
        spaceBefore=12,
        spaceAfter=6
    )

    body_style = ParagraphStyle(
        "ReportBody",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=9.5,
        leading=14,
        textColor=colors.HexColor("#333333"),
        spaceAfter=5
    )

    metadata_style = ParagraphStyle(
        "ReportMetadata",
        parent=body_style,
        fontSize=9,
        leading=13
    )

    story = [Paragraph("Business Analysis Report", title_style)]

    if report_id is not None:
        story.append(
            Paragraph(
                f"<b>Report ID:</b> {escape(str(report_id))}",
                metadata_style
            )
        )

    report_created_at = (
        created_at or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )

    metadata = [[
        Paragraph(
            f"<b>Industry:</b> {escape(str(industry or 'Not specified'))}",
            metadata_style
        ),
        Paragraph(
            f"<b>Created:</b> {escape(str(report_created_at))}",
            metadata_style
        )
    ]]

    metadata_table = Table(metadata, colWidths=[82 * mm, 82 * mm])
    metadata_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#EEF3F8")),
        ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#D5DFEA")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8)
    ]))

    story.append(metadata_table)
    story.append(Spacer(1, 10))

    story.append(Paragraph("Business Problem", section_style))
    problem_text = escape(str(business_problem or "Not provided"))
    problem_text = problem_text.replace("\\n", "<br/>")
    story.append(Paragraph(problem_text, body_style))

    report_sections = [
        ("Possible Causes", "possible_causes"),
        ("Recommendations", "recommendations"),
        ("Expected Business Outcomes", "expected_outcomes"),
        ("Additional Information Needed", "additional_information_needed")
    ]

    for section_title, field_name in report_sections:
        story.append(Paragraph(escape(section_title), section_style))

        items = report.get(field_name, [])

        if not isinstance(items, list):
            items = [str(items)]

        if not items:
            story.append(Paragraph("No information provided.", body_style))
            continue

        for item in items:
            item_text = escape(str(item)).replace("\\n", "<br/>")
            story.append(
                Paragraph(f"&bull;&nbsp; {item_text}", body_style)
            )

    story.append(Spacer(1, 12))
    story.append(Paragraph(
        "Generated by the Business Intelligence Platform.",
        metadata_style
    ))

    document.build(story)

    pdf_buffer.seek(0)
    return pdf_buffer.getvalue()




# ============================================================
# 9. SIDEBAR NAVIGATION
# ============================================================

with st.sidebar:

    st.title("📊 BI Platform")

    st.caption("AI-Powered Business Intelligence")

    st.divider()

    # Business Analysis is the first/default page.

    page = st.radio(
        "Navigation",
        [
            "Business Analysis",
            "Dashboard",
            "Analysis History"
        ]
    )

    st.divider()

    st.subheader("About")

    st.write(
        "Analyze business challenges and generate "
        "AI-powered business recommendations."
    )

    st.divider()

    st.subheader("Analysis Features")

    st.write("🔍 Identify possible causes")

    st.write("💡 Generate recommendations")

    st.write("📈 Predict expected outcomes")

    st.write("📋 Identify additional data needs")

    st.divider()

    st.caption("Powered by FastAPI and OpenAI")


# Log page navigation only when the selected page changes.
if st.session_state.get("last_logged_page") != page:
    logger.info("Navigation selected: %s", page)
    st.session_state.last_logged_page = page


# ============================================================
# 10. DASHBOARD PAGE
# ============================================================

if page == "Dashboard":

    st.title("📊 Business Intelligence Dashboard")

    st.write(
        "Monitor business analysis activity and explore "
        "key statistics from your saved reports."
    )

    st.divider()


    # --------------------------------------------------------
    # LOAD DASHBOARD DATA
    # --------------------------------------------------------

    if not st.session_state.dashboard_stats_loaded:

        with st.spinner(
            "Loading dashboard statistics..."
        ):

            load_dashboard_statistics()


    if not st.session_state.dashboard_visualizations_loaded:

        with st.spinner(
            "Loading dashboard visualizations..."
        ):

            load_dashboard_visualizations()


    # --------------------------------------------------------
    # REFRESH DASHBOARD
    # --------------------------------------------------------

    if st.button(
        "🔄 Refresh Dashboard",
        use_container_width=False
    ):

        logger.info("User clicked Refresh Dashboard")

        with st.spinner(
            "Refreshing all dashboard data..."
        ):

            statistics_loaded = load_dashboard_statistics()

            visualizations_loaded = load_dashboard_visualizations()

            if statistics_loaded and visualizations_loaded:

                logger.info("Dashboard refresh completed successfully")
                st.success(
                    "Dashboard refreshed successfully!"
                )
            else:
                logger.warning("Dashboard refresh did not complete successfully")


    st.divider()


    # ========================================================
    # 10. DISPLAY KPI CARDS
    # ========================================================

    if st.session_state.dashboard_statistics is not None:

        statistics = st.session_state.dashboard_statistics

        total_analyses = statistics["total_analyses"]

        total_industries = statistics["total_industries"]

        todays_reports = statistics["todays_reports"]

        latest_analysis = statistics["latest_analysis"]


        # ----------------------------------------------------
        # FORMAT LATEST ANALYSIS TIMESTAMP
        # ----------------------------------------------------

        if latest_analysis == "No analyses yet":

            latest_date = "No records"

            latest_time = "No activity available"

        else:

            try:

                latest_datetime = datetime.fromisoformat(
                    latest_analysis
                )

                latest_date = latest_datetime.strftime(
                    "%d %b %Y"
                )

                latest_time = latest_datetime.strftime(
                    "%I:%M:%S %p"
                )

            except (ValueError, TypeError):

                latest_date = str(latest_analysis)

                latest_time = ""


        # ----------------------------------------------------
        # DISPLAY FOUR KPI CARDS
        # ----------------------------------------------------

        col1, col2, col3, col4 = st.columns(4)

        with col1:

            st.metric(
                label="Total Analyses",
                value=total_analyses,
                help="Total number of saved business analyses."
            )

        with col2:

            st.metric(
                label="Total Industries",
                value=total_industries,
                help="Number of unique industries represented in the database."
            )

        with col3:

            st.metric(
                label="Today's Reports",
                value=todays_reports,
                help="Number of analyses created today."
            )

        with col4:

            st.metric(
                label="Latest Analysis",
                value=latest_date,
                help="Date of the most recently saved analysis."
            )

            if latest_time:

                st.caption(
                    f"Time: {latest_time}"
                )


        st.divider()


    else:

        st.warning(
            "Dashboard statistics are currently unavailable. "
            "Check the backend and click Refresh Dashboard."
        )


    # ========================================================
    # 11. INDUSTRY DISTRIBUTION CHART
    # ========================================================

    st.header("🏭 Industry-wise Analysis Distribution")

    st.write(
        "Explore how business analysis reports are distributed "
        "across different industries."
    )

    industry_distribution = (
        st.session_state.industry_distribution
    )

    if industry_distribution:

        industry_df = pd.DataFrame(
            industry_distribution
        )

        col1, col2 = st.columns([2, 1])

        with col1:

            st.subheader("Analyses by Industry")

            st.bar_chart(
                data=industry_df,
                x="industry",
                y="total_analyses",
                use_container_width=True
            )

        with col2:

            st.subheader("Industry Summary")

            st.dataframe(
                industry_df.rename(
                    columns={
                        "industry": "Industry",
                        "total_analyses": "Total Analyses"
                    }
                ),
                use_container_width=True,
                hide_index=True
            )

    elif st.session_state.dashboard_visualizations_loaded:

        st.info(
            "No industry distribution data is available yet."
        )


    st.divider()


    # ========================================================
    # 12. ANALYSIS ACTIVITY TREND CHART
    # ========================================================

    st.header("📈 Business Analysis Activity Trend")

    st.write(
        "Track the number of business analysis reports "
        "generated over the last 30 days."
    )

    analysis_trend = st.session_state.analysis_trend

    if analysis_trend:

        trend_df = pd.DataFrame(
            analysis_trend
        )

        # Convert date strings into datetime values
        # for correct chronological chart display.

        trend_df["date"] = pd.to_datetime(
            trend_df["date"]
        )

        st.line_chart(
            data=trend_df,
            x="date",
            y="total_analyses",
            use_container_width=True
        )

        # Display total reports in the selected period.

        period_total = trend_df["total_analyses"].sum()

        st.metric(
            "Reports Generated During Last 30 Days",
            int(period_total)
        )

    elif st.session_state.dashboard_visualizations_loaded:

        st.info(
            "No analysis activity trend data is available yet."
        )


    st.divider()


    # ========================================================
    # 13. RECENT BUSINESS ANALYSES
    # ========================================================

    st.header("🕒 Recent Business Analyses")

    st.write(
        "Review the five most recently generated "
        "business analysis reports."
    )

    recent_analyses = st.session_state.recent_analyses

    if recent_analyses:

        recent_df = pd.DataFrame(
            recent_analyses
        )

        # Rename columns for a professional table display.

        recent_df = recent_df.rename(
            columns={
                "id": "Analysis ID",
                "business_problem": "Business Problem",
                "industry": "Industry",
                "created_at": "Created At"
            }
        )

        st.dataframe(
            recent_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Analysis ID": st.column_config.NumberColumn(
                    "Analysis ID",
                    format="%d"
                ),
                "Business Problem": st.column_config.TextColumn(
                    "Business Problem",
                    width="large"
                ),
                "Industry": st.column_config.TextColumn(
                    "Industry"
                ),
                "Created At": st.column_config.TextColumn(
                    "Created At"
                )
            }
        )

        st.caption(
            f"Showing {len(recent_analyses)} most recent records."
        )

    elif st.session_state.dashboard_visualizations_loaded:

        st.info(
            "No recent business analyses are available."
        )


    # ========================================================
    # 14. DASHBOARD FOOTER
    # ========================================================

    st.divider()

    st.caption(
        "Dashboard data is retrieved from SQLite through FastAPI. "
        "Use Refresh Dashboard to retrieve the latest information."
    )


# ============================================================
# 15. BUSINESS ANALYSIS PAGE
# ============================================================

elif page == "Business Analysis":

    st.title("Business Intelligence Platform")

    st.write(
        "Transform business challenges into actionable "
        "insights using Artificial Intelligence."
    )

    st.divider()

    st.header("Business Problem Analysis")

    st.write(
        "Describe your business challenge and select "
        "the industry to generate an AI-powered analysis."
    )


    # --------------------------------------------------------
    # BUSINESS INPUT FORM
    # --------------------------------------------------------

    with st.container(border=True):

        st.subheader("Enter Business Details")

        business_problem = st.text_area(
            "Business Problem",
            placeholder=(
                "Example: Customer retention has decreased "
                "by 20% over the last three months..."
            ),
            height=150
        )

        industry = st.selectbox(
            "Select Industry",
            [
                "Retail",
                "Healthcare",
                "Banking",
                "E-commerce",
                "Telecommunications",
                "Manufacturing",
                "Other"
            ]
        )

        analyze_button = st.button(
            "🔍 Analyze Business Problem",
            type="primary",
            use_container_width=True
        )


    # --------------------------------------------------------
    # SEND REQUEST TO FASTAPI
    # --------------------------------------------------------

    if analyze_button:

        logger.info("User clicked Analyze Business Problem")

        if not business_problem.strip():

            logger.warning("Analysis was not submitted because the business problem was empty")
            st.warning("Please enter a business problem.")

        else:

            request_data = {
                "business_problem": business_problem,
                "industry": industry
            }

            logger.info(
                "Submitting business analysis request to FastAPI (industry: %s)",
                industry
            )

            try:

                with st.spinner(
                    "AI is analyzing your business problem..."
                ):

                    response = requests.post(
                        API_URL,
                        json=request_data,
                        timeout=120
                    )

                    response.raise_for_status()

                    result = response.json()


                # Store the generated analysis in Session State.

                st.session_state.analysis_result = result

                st.session_state.business_problem = business_problem

                st.session_state.industry = industry


                # Mark history and all dashboard data
                # as needing a refresh.

                st.session_state.history_loaded = False

                st.session_state.dashboard_stats_loaded = False

                st.session_state.dashboard_visualizations_loaded = False

                logger.info("Business analysis generated successfully")
                st.success(
                    "Business analysis generated successfully!"
                )


            # ------------------------------------------------
            # REQUEST TIMEOUT
            # ------------------------------------------------

            except requests.exceptions.Timeout:

                logger.exception("Business analysis request timed out")
                st.error(
                    "The analysis request timed out. "
                    "Please try again."
                )


            # ------------------------------------------------
            # CONNECTION ERROR
            # ------------------------------------------------

            except requests.exceptions.ConnectionError:

                logger.exception("Business analysis request could not connect to FastAPI")
                st.error(
                    "Unable to connect to FastAPI. "
                    "Please check whether the backend is running."
                )


            # ------------------------------------------------
            # HTTP ERROR
            # ------------------------------------------------

            except requests.exceptions.HTTPError as error:

                logger.exception("Business analysis endpoint returned an HTTP error")
                st.error(f"Backend returned an error: {error}")

                st.write(
                    "HTTP Status:",
                    response.status_code
                )

                try:

                    st.json(response.json())

                except ValueError:

                    st.write(response.text)


            # ------------------------------------------------
            # INVALID RESPONSE
            # ------------------------------------------------

            except ValueError:

                logger.exception("Business analysis endpoint returned an invalid response")
                st.error(
                    "The backend returned an invalid response format."
                )


            # ------------------------------------------------
            # OTHER REQUEST ERRORS
            # ------------------------------------------------

            except requests.exceptions.RequestException as error:

                logger.exception("Business analysis request failed")
                st.error(f"Request failed: {error}")


    # --------------------------------------------------------
    # DISPLAY CURRENT ANALYSIS
    # --------------------------------------------------------

    if st.session_state.analysis_result is not None:

        result = st.session_state.analysis_result

        st.divider()

        st.success("Business analysis available!")

        st.header("Business Analysis Report")

        col1, col2 = st.columns(2)

        with col1:

            st.caption("BUSINESS PROBLEM")

            st.write(st.session_state.business_problem)

        with col2:

            st.caption("INDUSTRY")

            st.write(st.session_state.industry)

        st.divider()

        # Display all four analysis sections.

        display_analysis(result)

        # Download the currently displayed AI-generated report.

        try:

            current_pdf = create_analysis_pdf(
                report=result,
                business_problem=st.session_state.business_problem,
                industry=st.session_state.industry
            )

            st.download_button(
                label="📄 Download Analysis as PDF",
                data=current_pdf,
                file_name="business_analysis_report.pdf",
                mime="application/pdf",
                key="download_current_analysis_pdf",
                on_click=log_download_event,
                args=("Current analysis PDF", None)
            )

        except ImportError:

            st.error(
                "PDF export requires ReportLab. "
                "Install it with: pip install reportlab"
            )


        # ----------------------------------------------------
        # CLEAR CURRENT ANALYSIS
        # ----------------------------------------------------

        if st.button("Clear Analysis"):

            logger.info("User clicked Clear Analysis")
            st.session_state.analysis_result = None

            st.session_state.business_problem = ""

            st.session_state.industry = ""

            st.rerun()


# ============================================================
# 16. ANALYSIS HISTORY PAGE
# ============================================================

elif page == "Analysis History":

    st.title("📚 Analysis History")

    st.write(
        "View, search, filter and explore previously "
        "generated business intelligence reports."
    )

    if st.session_state.deletion_notice:
        st.success(st.session_state.deletion_notice)
        st.session_state.deletion_notice = ""

    st.divider()


    # --------------------------------------------------------
    # LOAD HISTORY FROM FASTAPI
    # --------------------------------------------------------

    if st.button(
        "🔄 Load Analysis History",
        type="primary"
    ):

        logger.info("User clicked Load Analysis History")

        try:

            with st.spinner("Retrieving saved analyses..."):

                response = requests.get(
                    HISTORY_API_URL,
                    timeout=30
                )

                response.raise_for_status()

                history_data = response.json()


            # Validate the history response.

            if not isinstance(history_data, dict):

                raise ValueError("Invalid history response.")

            if "history" not in history_data:

                raise ValueError(
                    "History field is missing from the response."
                )

            if not isinstance(history_data["history"], list):

                raise ValueError(
                    "History must be a list of records."
                )


            # Store retrieved records in Session State.

            st.session_state.analysis_history = history_data["history"]

            st.session_state.history_loaded = True

            # Start from the first page whenever history is reloaded.
            st.session_state.history_page = 1
            st.session_state.history_filter_signature = None

            logger.info(
                "Analysis history loaded successfully (%s records)",
                len(history_data["history"])
            )
            st.success(
                "Analysis history retrieved successfully!"
            )


        # ----------------------------------------------------
        # REQUEST TIMEOUT
        # ----------------------------------------------------

        except requests.exceptions.Timeout:

            logger.exception("Analysis history request timed out")
            st.error(
                "History request timed out. Please try again."
            )


        # ----------------------------------------------------
        # CONNECTION ERROR
        # ----------------------------------------------------

        except requests.exceptions.ConnectionError:

            logger.exception("Analysis history request could not connect to FastAPI")
            st.error(
                "Unable to connect to FastAPI. "
                "Please check whether the backend is running."
            )


        # ----------------------------------------------------
        # HTTP ERROR
        # ----------------------------------------------------

        except requests.exceptions.HTTPError as error:

            logger.exception("Analysis history endpoint returned an HTTP error")
            st.error(f"Backend returned an error: {error}")

            try:

                st.json(response.json())

            except ValueError:

                st.write(response.text)


        # ----------------------------------------------------
        # INVALID RESPONSE
        # ----------------------------------------------------

        except ValueError as error:

            logger.exception("Analysis history response was invalid")
            st.error(
                f"The backend returned an invalid history response: {error}"
            )


        # ----------------------------------------------------
        # OTHER REQUEST ERRORS
        # ----------------------------------------------------

        except requests.exceptions.RequestException as error:

            logger.exception("Analysis history request failed")
            st.error(f"Request failed: {error}")


    # ========================================================
    # 17. DISPLAY RETRIEVED ANALYSIS HISTORY
    # ========================================================

    if st.session_state.history_loaded:

        history = st.session_state.analysis_history


        # ----------------------------------------------------
        # CHECK WHETHER HISTORY EXISTS
        # ----------------------------------------------------

        if not history:

            st.info("No saved business analyses found.")

        else:

            # ------------------------------------------------
            # TOTAL SAVED ANALYSES
            # ------------------------------------------------

            st.metric(
                "Total Saved Analyses",
                len(history)
            )

            st.divider()

            st.subheader("Saved Business Analyses")


            # =================================================
            # 18. SEARCH BUSINESS PROBLEMS
            # =================================================

            search_text = st.text_input(
                "🔍 Search Business Problems",
                placeholder="Enter keywords to search..."
            )


            # =================================================
            # 19. INDUSTRY FILTER
            # =================================================

            # Extract all unique industries from history.

            available_industries = sorted({
                record["industry"]
                for record in history
                if record["industry"]
            })


            industry_filter = st.selectbox(
                "🏭 Filter by Industry",
                ["All Industries"] + available_industries
            )


            # =================================================
            # 20. APPLY SEARCH AND INDUSTRY FILTERS
            # =================================================

            filtered_history = history.copy()


            # ------------------------------------------------
            # SEARCH FILTER
            # ------------------------------------------------

            if search_text.strip():

                search_query = search_text.strip().lower()

                filtered_history = [
                    record
                    for record in filtered_history
                    if search_query in (
                        record["business_problem"] or ""
                    ).lower()
                ]


            # ------------------------------------------------
            # INDUSTRY FILTER
            # ------------------------------------------------

            if industry_filter != "All Industries":

                filtered_history = [
                    record
                    for record in filtered_history
                    if record["industry"] == industry_filter
                ]


            # =================================================
            # 21. PAGINATION FOR FILTERED ANALYSIS HISTORY
            # =================================================

            # Reset to page 1 whenever the search text or industry
            # filter changes. Pagination is applied after filtering.

            current_filter_signature = (
                search_text.strip().lower(),
                industry_filter
            )

            if (
                st.session_state.history_filter_signature
                != current_filter_signature
            ):
                if st.session_state.history_filter_signature is not None:
                    logger.info(
                        "Analysis history filters changed (search used: %s, industry: %s)",
                        bool(search_text.strip()),
                        industry_filter
                    )

                st.session_state.history_page = 1
                st.session_state.history_filter_signature = (
                    current_filter_signature
                )

            pagination_col1, pagination_col2 = st.columns([1, 2])

            with pagination_col1:

                st.selectbox(
                    "Records per page",
                    options=[5, 10, 20, 50],
                    key="history_page_size"
                )

            page_size = st.session_state.history_page_size
            total_filtered_records = len(filtered_history)

            total_pages = max(
                1,
                (total_filtered_records + page_size - 1) // page_size
            )

            # Keep the current page valid if records were deleted.
            st.session_state.history_page = min(
                max(1, st.session_state.history_page),
                total_pages
            )

            current_page = st.session_state.history_page

            start_index = (current_page - 1) * page_size
            end_index = start_index + page_size

            paginated_history = filtered_history[
                start_index:end_index
            ]

            with pagination_col2:

                st.caption(
                    f"Page {current_page} of {total_pages} "
                    f"• Showing {len(paginated_history)} of "
                    f"{total_filtered_records} matching records"
                )

            previous_col, page_info_col, next_col = st.columns(
                [1, 2, 1]
            )

            with previous_col:

                if st.button(
                    "⬅️ Previous",
                    disabled=(current_page <= 1),
                    use_container_width=True,
                    key="history_previous_page"
                ):
                    logger.info("User moved to previous history page")
                    st.session_state.history_page -= 1
                    st.rerun()

            with page_info_col:

                st.caption(
                    f"Displaying records "
                    f"{start_index + 1 if total_filtered_records else 0}"
                    f"–{min(end_index, total_filtered_records)} "
                    f"of {total_filtered_records}"
                )

            with next_col:

                if st.button(
                    "Next ➡️",
                    disabled=(current_page >= total_pages),
                    use_container_width=True,
                    key="history_next_page"
                ):
                    logger.info("User moved to next history page")
                    st.session_state.history_page += 1
                    st.rerun()


            # =================================================
            # 22. EXPORT FILTERED ANALYSIS HISTORY AS CSV
            # =================================================

            # CSV export intentionally uses all filtered records,
            # not just the records on the current page.

            if filtered_history:

                csv_records = []

                for record in filtered_history:

                    csv_record = {
                        "Analysis ID": record.get("id", ""),
                        "Business Problem": record.get("business_problem", ""),
                        "Industry": record.get("industry") or "Not specified",
                        "Created At": record.get("created_at", ""),
                        "Possible Causes": " | ".join(
                            str(item)
                            for item in record.get("possible_causes", [])
                        ),
                        "Recommendations": " | ".join(
                            str(item)
                            for item in record.get("recommendations", [])
                        ),
                        "Expected Business Outcomes": " | ".join(
                            str(item)
                            for item in record.get("expected_outcomes", [])
                        ),
                        "Additional Information Needed": " | ".join(
                            str(item)
                            for item in record.get("additional_information_needed", [])
                        )
                    }

                    csv_records.append(csv_record)

                export_df = pd.DataFrame(csv_records)

                csv_data = export_df.to_csv(
                    index=False,
                    encoding="utf-8-sig"
                )

                st.download_button(
                    label="📊 Download Filtered History as CSV",
                    data=csv_data,
                    file_name="business_analysis_history.csv",
                    mime="text/csv",
                    key="download_analysis_history_csv",
                    on_click=log_download_event,
                    args=("Filtered analysis history CSV", None)
                )

                st.caption(
                    f"CSV export includes {len(csv_records)} matching "
                    "analysis record(s), based on the current search "
                    "and industry filter."
                )


            # =================================================
            # 22. DISPLAY FILTERED RESULTS
            # =================================================

            st.divider()

            col1, col2 = st.columns(2)

            with col1:

                st.metric(
                    "Matching Analyses",
                    len(filtered_history)
                )

            with col2:

                st.metric(
                    "Available Industries",
                    len(available_industries)
                )


            # ------------------------------------------------
            # CHECK FILTER RESULTS
            # ------------------------------------------------

            if not filtered_history:

                st.info(
                    "No matching business analyses found. "
                    "Try another search keyword or industry."
                )

            else:

                st.subheader("Select an Analysis")


                # --------------------------------------------
                # CREATE ANALYSIS SELECTION DROPDOWN
                # --------------------------------------------

                def format_history_option(record_id):
                    """
                    Format each analysis in the dropdown.
                    """

                    for record in paginated_history:

                        if record["id"] == record_id:

                            problem = record["business_problem"] or ""

                            if len(problem) > 65:

                                problem = problem[:65] + "..."

                            return (
                                f"ID {record['id']} | "
                                f"{record['industry'] or 'Industry not specified'} | "
                                f"{problem}"
                            )

                    return f"Analysis ID {record_id}"


                selected_id = st.selectbox(
                    "Choose a saved business analysis",

                    options=[
                        record["id"]
                        for record in paginated_history
                    ],

                    format_func=format_history_option,

                    key=(
                        f"selected_history_id_"
                        f"{st.session_state.history_selection_version}"
                    )
                )


                # --------------------------------------------
                # FIND SELECTED ANALYSIS
                # --------------------------------------------

                selected_record = next(
                    record
                    for record in paginated_history
                    if record["id"] == selected_id
                )

                if st.session_state.get("last_logged_history_selection") != selected_id:
                    logger.info("Historical analysis selected: ID %s", selected_id)
                    st.session_state.last_logged_history_selection = selected_id


                # =================================================
                # 22. DISPLAY SELECTED HISTORICAL REPORT
                # =================================================

                st.divider()

                st.subheader(
                    f"Business Analysis Report #{selected_record['id']}"
                )


                # BUSINESS PROBLEM AND INDUSTRY

                col1, col2 = st.columns(2)

                with col1:

                    st.caption("BUSINESS PROBLEM")

                    st.write(
                        selected_record["business_problem"]
                    )

                with col2:

                    st.caption("INDUSTRY")

                    st.write(
                        selected_record["industry"]
                        or "Not specified"
                    )


                # CREATION TIMESTAMP

                st.caption("CREATED AT")

                st.write(
                    selected_record["created_at"]
                )

                st.divider()


                # DISPLAY ALL FOUR AI ANALYSIS SECTIONS.

                display_analysis(selected_record)

                # Download the selected historical report.

                try:

                    historical_pdf = create_analysis_pdf(
                        report=selected_record,
                        business_problem=selected_record.get("business_problem", ""),
                        industry=selected_record.get("industry", "Not specified"),
                        created_at=selected_record.get("created_at"),
                        report_id=selected_record.get("id")
                    )

                    st.download_button(
                        label="📄 Download Historical Report as PDF",
                        data=historical_pdf,
                        file_name=f"business_analysis_report_{selected_record['id']}.pdf",
                        mime="application/pdf",
                        key=f"download_history_pdf_{selected_record['id']}",
                        on_click=log_download_event,
                        args=("Historical analysis PDF", selected_record["id"])
                    )

                except ImportError:

                    st.error(
                        "PDF export requires ReportLab. "
                        "Install it with: pip install reportlab"
                    )


                # ------------------------------------------------
                # DELETE SELECTED HISTORICAL ANALYSIS
                # ------------------------------------------------

                st.divider()

                st.subheader("Manage This Analysis")

                if st.button(
                    "🗑️ Delete Analysis",
                    key=f"request_delete_{selected_record['id']}",
                    type="secondary"
                ):

                    logger.info(
                        "User requested deletion of analysis ID %s",
                        selected_record["id"]
                    )
                    st.session_state.pending_delete_id = selected_record["id"]
                    st.rerun()


                # ------------------------------------------------
                # CONFIRM OR CANCEL DELETION
                # ------------------------------------------------

                if (
                    st.session_state.pending_delete_id
                    == selected_record["id"]
                ):

                    st.warning(
                        f"Are you sure you want to permanently delete "
                        f"Analysis #{selected_record['id']}? "
                        "This action cannot be undone."
                    )

                    confirm_col, cancel_col = st.columns(2)

                    with confirm_col:

                        confirm_delete = st.button(
                            "Confirm Delete",
                            type="primary",
                            key=f"confirm_delete_{selected_record['id']}",
                            use_container_width=True
                        )

                    with cancel_col:

                        cancel_delete = st.button(
                            "Cancel",
                            key=f"cancel_delete_{selected_record['id']}",
                            use_container_width=True
                        )


                    if cancel_delete:

                        logger.info(
                            "User cancelled deletion of analysis ID %s",
                            selected_record["id"]
                        )
                        st.session_state.pending_delete_id = None
                        st.rerun()


                    if confirm_delete:

                        logger.info(
                            "User confirmed deletion of analysis ID %s",
                            selected_record["id"]
                        )

                        try:

                            with st.spinner("Deleting analysis..."):

                                delete_response = requests.delete(
                                    f"{DELETE_ANALYSIS_API_URL}/"
                                    f"{selected_record['id']}",
                                    timeout=30
                                )

                                delete_response.raise_for_status()


                            # Remove the deleted record from the
                            # currently loaded history immediately.

                            st.session_state.analysis_history = [
                                record
                                for record in st.session_state.analysis_history
                                if record["id"] != selected_record["id"]
                            ]

                            st.session_state.history_loaded = True

                            # Refresh dashboard data the next time
                            # the Dashboard page is opened.

                            st.session_state.dashboard_stats_loaded = False
                            st.session_state.dashboard_visualizations_loaded = False

                            # Clear the confirmation and reset the
                            # selection widget to the remaining records.

                            st.session_state.pending_delete_id = None
                            st.session_state.history_selection_version += 1

                            st.session_state.deletion_notice = (
                                f"Analysis #{selected_record['id']} "
                                "was deleted successfully."
                            )

                            logger.info(
                                "Analysis ID %s deleted successfully",
                                selected_record["id"]
                            )
                            st.rerun()


                        except requests.exceptions.Timeout:

                            logger.exception(
                                "Deletion request timed out for analysis ID %s",
                                selected_record["id"]
                            )
                            st.error(
                                "The delete request timed out. "
                                "Please check the history and try again."
                            )

                        except requests.exceptions.ConnectionError:

                            logger.exception(
                                "Deletion request could not connect to FastAPI for analysis ID %s",
                                selected_record["id"]
                            )
                            st.error(
                                "Unable to connect to FastAPI. "
                                "Please check whether the backend is running."
                            )

                        except requests.exceptions.HTTPError as error:

                            logger.exception(
                                "Deletion endpoint returned an HTTP error for analysis ID %s",
                                selected_record["id"]
                            )
                            st.error(
                                f"Backend returned an error: {error}"
                            )

                            try:
                                st.json(delete_response.json())
                            except ValueError:
                                st.write(delete_response.text)

                        except requests.exceptions.RequestException as error:

                            logger.exception(
                                "Deletion request failed for analysis ID %s",
                                selected_record["id"]
                            )
                            st.error(f"Delete request failed: {error}")


# ============================================================
# END OF STREAMLIT APPLICATION
# ============================================================
