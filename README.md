# Business Intelligence Generation Platform

## 1. Project Overview

The Business Intelligence Generation Platform is an AI-powered application designed to analyze business problems and generate structured, actionable business insights.

The application accepts a business problem and its corresponding industry, processes the information using OpenAI, and generates a structured business analysis containing:

- Possible Causes
- Recommendations
- Expected Outcomes
- Additional Information Needed

The generated analysis is stored in an SQLite database and can be retrieved through the Analysis History section. The application also provides an interactive dashboard containing business analysis statistics, industry distribution, activity trends, and recent reports.

## 2. Project Objectives

1. Automate the initial analysis of business problems using Generative AI.
2. Generate structured and practical business recommendations.
3. Maintain persistent records of generated business reports.
4. Provide historical analysis retrieval and deletion.
5. Present business intelligence through interactive dashboards.
6. Implement input validation and structured AI responses.
7. Handle API, database, and application errors.
8. Maintain application logs for monitoring and troubleshooting.

## 3. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.11 |
| Frontend | Streamlit |
| Backend | FastAPI |
| AI Integration | OpenAI API |
| AI Model | gpt-4.1-mini |
| Data Validation | Pydantic |
| Database | SQLite |
| Environment Management | Python-dotenv |
| API Testing | FastAPI TestClient |
| Automated Testing | Pytest |
| Logging | Python Logging |
| Server | Uvicorn / FastAPI CLI |

## 4. Application Features

### 4.1 Business Analysis

Users can submit a business problem and select an industry.

The application sends the request to the backend, which communicates with the OpenAI API and generates a structured analysis.

The generated report contains four sections:

- Possible Causes
- Recommendations
- Expected Outcomes
- Additional Information Needed

### 4.2 Analysis History

The application maintains previously generated reports.

Features include:

- Retrieve historical reports.
- Search and filter analysis records.
- Paginate historical records.
- Export filtered records to CSV.
- Delete individual reports.

### 4.3 Interactive Dashboard

The dashboard provides an overview of business analysis activity.

It includes:

- Total Analyses
- Total Industries
- Today's Reports
- Latest Analysis
- Industry Distribution
- Analysis Trend
- Recent Analyses

### 4.4 Persistent Database

SQLite is used to store business analysis records.

Generated reports remain available after application restarts.

### 4.5 Error Handling

The application handles:

- OpenAI authentication failures.
- API rate limits.
- Network connection failures.
- OpenAI API errors.
- Invalid AI responses.
- JSON parsing errors.
- Pydantic validation errors.
- SQLite database errors.

### 4.6 Logging

The application supports:

- INFO-level application logging.
- Console logging.
- Rotating file logging.
- Exception logging with tracebacks.

Application logs are stored in:

`logs/bi_platform.log`

Log rotation is configured with a 5 MB maximum file size and three backup files.

## 5. Project Architecture

The application follows a modular architecture that separates the frontend, API layer, business logic, data models, and database operations.

### Project Directory Structure

```text
BI_Platform/
│
├── backend/
│   │
│   ├── database/
│   │   ├── __init__.py
│   │   └── database.py
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   └── business.py
│   │
│   ├── routers/
│   │   ├── __init__.py
│   │   └── business.py
│   │
│   └── services/
│       ├── __init__.py
│       └── business_service.py
│
├── config/
│   ├── __init__.py
│   ├── settings.py
│   └── logging_config.py
│
├── frontend/
│   └── app.py
│
├── logs/
│   └── bi_platform.log
│
├── main.py
│
├── test_database.py
├── test_error_handling.py
├── test_logging.py
├── test_openapi.py
├── test_router.py
├── test_validation.py
│
├── .env
├── .gitignore
└── README.md
```

### Backend Package Responsibilities

**1. Database — `backend/database/`**

Responsible for:

- Establishing SQLite connections.
- Creating database tables.
- Saving business analyses.
- Retrieving analysis history.
- Deleting analysis records.
- Generating dashboard statistics.
- Retrieving industry distributions.
- Generating daily analysis trends.
- Retrieving recent reports.

**2. Models — `backend/models/`**

Responsible for defining Pydantic models and validating incoming requests and structured business analysis responses.

**3. Routers — `backend/routers/`**

Responsible for exposing FastAPI endpoints and handling HTTP requests and responses.

**4. Services — `backend/services/`**

Responsible for:

- Business analysis logic.
- OpenAI API integration.
- Structured JSON Schema configuration.
- AI response parsing.
- Pydantic validation.
- Error handling.
- Saving generated analyses.

## 6. Business Analysis Workflow

1. The user enters a business problem in the Streamlit frontend.
2. The frontend sends the request to the FastAPI backend.
3. The router receives and validates the request using Pydantic.
4. The business service prepares the AI instructions and user input.
5. The service sends a request to the OpenAI Responses API.
6. OpenAI generates a structured JSON response.
7. The response is parsed and validated using Pydantic.
8. The validated analysis is saved in SQLite.
9. The backend returns the structured analysis.
10. Streamlit displays the generated business report.

## 7. Database

The application uses SQLite for persistent storage.

Database file:

`analysis_history.db`

The database contains the `analysis_history` table.

The stored information includes:

- Analysis ID
- Business problem
- Industry
- Possible causes
- Recommendations
- Expected outcomes
- Additional information needed
- Creation timestamp

Analysis result arrays are stored as JSON text and converted back into Python lists when retrieved.

## 8. API Documentation

The FastAPI backend exposes the following endpoints.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Application health check |
| GET | `/business` | Business router health check |
| POST | `/analyze` | Generate business analysis |
| GET | `/history` | Retrieve analysis history |
| DELETE | `/history/{analysis_id}` | Delete an analysis |
| GET | `/dashboard/statistics` | Retrieve dashboard statistics |
| GET | `/dashboard/industry-distribution` | Retrieve industry distribution |
| GET | `/dashboard/analysis-trend` | Retrieve daily analysis trends |
| GET | `/dashboard/recent-analyses` | Retrieve recent reports |

Interactive API documentation is available through FastAPI Swagger UI.

`http://127.0.0.1:8000/docs`

## 9. Environment Configuration

The application uses environment variables to manage sensitive configuration.

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=your_openai_api_key
```

The application loads the API key using `python-dotenv`.

The API key must never be committed to GitHub or shared publicly.

## 10. Installation and Execution

### Step 1: Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd BI_Platform
```

### Step 2: Create a Virtual Environment

```bash
python3 -m venv venv
```

### Step 3: Activate the Virtual Environment

macOS / Linux:

```bash
source venv/bin/activate
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Configure Environment Variables

Create `.env` and add your OpenAI API key.

### Step 6: Start the Backend

```bash
fastapi dev main.py
```

Backend address:

`http://127.0.0.1:8000`

### Step 7: Start the Frontend

Open another terminal, activate the virtual environment, and execute:

```bash
streamlit run frontend/app.py
```

Frontend address:

`http://localhost:8501`

## 11. Automated Testing

The application uses Pytest for automated testing.

The test suite covers:

- Database operations.
- Business analysis validation.
- API endpoint functionality.
- OpenAI error handling.
- Database error handling.
- Structured response validation.
- Logging levels.
- File logging.
- Exception logging.

### Test Execution

Run the complete test suite:

```bash
python -m pytest -v
```

### Latest Test Results

**47 automated tests passed successfully.**

| Test File | Tests Passed |
|---|---:|
| test_database.py | 19 |
| test_error_handling.py | 9 |
| test_logging.py | 3 |
| test_openapi.py | 1 |
| test_router.py | 13 |
| test_validation.py | 2 |
| **Total** | **47** |

The OpenAI integration test uses a mocked response for automated testing. A separate real application workflow was also manually verified.

### End-to-End Verification

The following application workflow was manually verified:

1. Submit a business problem.
2. Generate an AI-powered business analysis.
3. Save the generated report in SQLite.
4. Retrieve the report through Analysis History.
5. Display the report in dashboard metrics and charts.
6. Delete the report through the frontend.
7. Verify that history and dashboard statistics reflect the deletion.

## 12. Security and Configuration

- API credentials are loaded from environment variables.
- `.env` is excluded from Git.
- Virtual environment files are excluded.
- SQLite databases are excluded from Git.
- Application logs are excluded from Git.
- Pydantic validation is used for incoming requests and AI responses.

## 13. Future Enhancements

Potential future improvements include:

- User authentication and role-based access control.
- Advanced business analytics.
- More industry-specific analysis templates.
- Downloadable PDF business reports.
- Additional AI model support.
- Automated report scheduling.
- Enhanced monitoring and observability.
- Cloud database integration.
- Deployment using Docker and cloud hosting.

## 14. Conclusion

The Business Intelligence Generation Platform demonstrates the integration of Generative AI with a modular Python backend, interactive frontend, structured data validation, persistent database storage, and automated testing.

The platform provides an end-to-end workflow for generating, storing, retrieving, visualizing, and managing AI-powered business analysis reports.
