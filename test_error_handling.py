
import json
import sqlite3

import pytest
from unittest.mock import patch
from fastapi import HTTPException

from config.settings import client
from backend.services import business_service


# ============================================================
# 1. MOCK OPENAI RESPONSES
# ============================================================

class FakeResponse:

    output_text = json.dumps({
        "possible_causes": ["Poor customer service"],
        "recommendations": ["Improve customer service"],
        "expected_outcomes": ["Better retention"],
        "additional_information_needed": ["Customer feedback"]
    })


class InvalidResponse:

    output_text = """
    {
        "possible_causes": ["Poor customer service"],
        "recommendations": "Improve customer service",
        "expected_outcomes": ["Better retention"],
        "additional_information_needed": ["Customer feedback"]
    }
    """


class EmptyResponse:

    output_text = ""


class InvalidJSONResponse:

    output_text = "This is not valid JSON"


# ============================================================
# 2. MOCK OPENAI EXCEPTIONS
# ============================================================

class FakeAuthenticationError(Exception):
    pass


class FakeRateLimitError(Exception):
    pass


class FakeAPIConnectionError(Exception):
    pass


class FakeAPIError(Exception):
    pass


# ============================================================
# 3. INVALID AI RESPONSE VALIDATION
# ============================================================

def test_invalid_ai_response_returns_http_exception():

    with patch.object(
        client.responses,
        "create",
        return_value=InvalidResponse()
    ):

        with pytest.raises(HTTPException) as error:

            business_service.analyze_business_problem(
                business_problem="Customer retention is decreasing",
                industry="Retail"
            )

    assert error.value.status_code == 502

    assert error.value.detail == (
        "AI service returned an invalid response."
    )


# ============================================================
# 4. OPENAI AUTHENTICATION ERROR
# ============================================================

def test_openai_authentication_error(monkeypatch):

    monkeypatch.setattr(
        business_service,
        "AuthenticationError",
        FakeAuthenticationError
    )

    with patch.object(
        client.responses,
        "create",
        side_effect=FakeAuthenticationError("Invalid API key")
    ):

        with pytest.raises(HTTPException) as error:

            business_service.analyze_business_problem(
                "Customer retention is decreasing",
                "Retail"
            )

    assert error.value.status_code == 502

    assert error.value.detail == (
        "AI service authentication failed. Please contact the administrator."
    )


# ============================================================
# 5. OPENAI RATE LIMIT ERROR
# ============================================================

def test_openai_rate_limit_error(monkeypatch):

    monkeypatch.setattr(
        business_service,
        "RateLimitError",
        FakeRateLimitError
    )

    with patch.object(
        client.responses,
        "create",
        side_effect=FakeRateLimitError("Rate limit exceeded")
    ):

        with pytest.raises(HTTPException) as error:

            business_service.analyze_business_problem(
                "Customer retention is decreasing",
                "Retail"
            )

    assert error.value.status_code == 503

    assert error.value.detail == (
        "AI service is temporarily rate limited. Please try again later."
    )


# ============================================================
# 6. OPENAI CONNECTION ERROR
# ============================================================

def test_openai_connection_error(monkeypatch):

    monkeypatch.setattr(
        business_service,
        "APIConnectionError",
        FakeAPIConnectionError
    )

    with patch.object(
        client.responses,
        "create",
        side_effect=FakeAPIConnectionError("Connection failed")
    ):

        with pytest.raises(HTTPException) as error:

            business_service.analyze_business_problem(
                "Customer retention is decreasing",
                "Retail"
            )

    assert error.value.status_code == 503

    assert error.value.detail == (
        "Unable to connect to the AI service. Please try again later."
    )


# ============================================================
# 7. GENERAL OPENAI API ERROR
# ============================================================

def test_openai_api_error(monkeypatch):

    monkeypatch.setattr(
        business_service,
        "APIError",
        FakeAPIError
    )

    with patch.object(
        client.responses,
        "create",
        side_effect=FakeAPIError("API request failed")
    ):

        with pytest.raises(HTTPException) as error:

            business_service.analyze_business_problem(
                "Customer retention is decreasing",
                "Retail"
            )

    assert error.value.status_code == 502

    assert error.value.detail == (
        "The AI service encountered an error."
    )


# ============================================================
# 8. UNEXPECTED OPENAI REQUEST ERROR
# ============================================================

def test_unexpected_openai_error():

    with patch.object(
        client.responses,
        "create",
        side_effect=RuntimeError("Unexpected failure")
    ):

        with pytest.raises(HTTPException) as error:

            business_service.analyze_business_problem(
                "Customer retention is decreasing",
                "Retail"
            )

    assert error.value.status_code == 500

    assert error.value.detail == (
        "An unexpected error occurred during business analysis."
    )


# ============================================================
# 9. EMPTY AI RESPONSE
# ============================================================

def test_empty_ai_response():

    with patch.object(
        client.responses,
        "create",
        return_value=EmptyResponse()
    ):

        with pytest.raises(HTTPException) as error:

            business_service.analyze_business_problem(
                "Customer retention is decreasing",
                "Retail"
            )

    assert error.value.status_code == 502

    assert error.value.detail == (
        "AI service returned an empty response."
    )


# ============================================================
# 10. INVALID JSON RESPONSE
# ============================================================

def test_invalid_json_response():

    with patch.object(
        client.responses,
        "create",
        return_value=InvalidJSONResponse()
    ):

        with pytest.raises(HTTPException) as error:

            business_service.analyze_business_problem(
                "Customer retention is decreasing",
                "Retail"
            )

    assert error.value.status_code == 502

    assert error.value.detail == (
        "AI service returned an invalid response."
    )


# ============================================================
# 11. DATABASE SAVE ERROR
# ============================================================

def test_database_save_error():

    with patch.object(
        client.responses,
        "create",
        return_value=FakeResponse()
    ), patch.object(
        business_service,
        "save_analysis",
        side_effect=sqlite3.OperationalError(
            "Database connection failed"
        )
    ):

        with pytest.raises(HTTPException) as error:

            business_service.analyze_business_problem(
                "Customer retention is decreasing",
                "Retail"
            )

    assert error.value.status_code == 500

    assert error.value.detail == (
        "Analysis was generated but could not be saved to the database."
    )
