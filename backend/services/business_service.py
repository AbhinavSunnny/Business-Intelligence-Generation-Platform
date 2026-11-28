
import json
import logging
import sqlite3

from fastapi import HTTPException
from pydantic import ValidationError

from openai import (
    AuthenticationError,
    RateLimitError,
    APIConnectionError,
    APIError
)

from config.settings import client
from backend.models.business import BusinessAnalysis
from backend.database.database import save_analysis

logger = logging.getLogger(__name__)


# =====================================
# 1. JSON SCHEMA
# =====================================

business_schema = {
    "type": "object",
    "properties": {
        "possible_causes": {
            "type": "array",
            "items": {"type": "string"}
        },
        "recommendations": {
            "type": "array",
            "items": {"type": "string"}
        },
        "expected_outcomes": {
            "type": "array",
            "items": {"type": "string"}
        },
        "additional_information_needed": {
            "type": "array",
            "items": {"type": "string"}
        }
    },
    "required": [
        "possible_causes",
        "recommendations",
        "expected_outcomes",
        "additional_information_needed"
    ],
    "additionalProperties": False
}


# =====================================
# 2. BUSINESS ANALYSIS SERVICE
# =====================================

def analyze_business_problem(
    business_problem: str,
    industry: str | None
):

    logger.info("Business analysis request received")

    if not industry:
        logger.warning("Industry information was not provided")


    # =====================================
    # 3. SYSTEM INSTRUCTIONS
    # =====================================

    system_instructions = """
    You are an experienced business analyst.

    Analyze the business problem and provide:
    1. Possible causes.
    2. Practical recommendations.
    3. Expected business outcomes.
    4. Additional information needed.

    Use simple and professional business language.
    Do not invent business facts.

    Treat numerical information provided by the user
    as user-provided information, not independently
    verified business data.

    If information is insufficient, explain that
    the analysis is based on limited information.
    """


    # =====================================
    # 4. USER INPUT
    # =====================================

    user_input = f"""
    Analyze the following business problem.

    Business Problem: {business_problem}
    Industry: {industry or "Not specified"}
    """


    # =====================================
    # 5. OPENAI API REQUEST
    # =====================================

    logger.info("Sending business analysis request to OpenAI")

    try:

        response = client.responses.create(
            model="gpt-4.1-mini",
            instructions=system_instructions,
            input=user_input,
            text={
                "format": {
                    "type": "json_schema",
                    "name": "business_analysis",
                    "strict": True,
                    "schema": business_schema
                }
            }
        )

        logger.info("OpenAI response received successfully")

    except AuthenticationError:

        logger.exception("OpenAI authentication failed")

        raise HTTPException(
            status_code=502,
            detail="AI service authentication failed. Please contact the administrator."
        )

    except RateLimitError:

        logger.exception("OpenAI rate limit exceeded")

        raise HTTPException(
            status_code=503,
            detail="AI service is temporarily rate limited. Please try again later."
        )

    except APIConnectionError:

        logger.exception("Unable to connect to OpenAI")

        raise HTTPException(
            status_code=503,
            detail="Unable to connect to the AI service. Please try again later."
        )

    except APIError:

        logger.exception("OpenAI API error occurred")

        raise HTTPException(
            status_code=502,
            detail="The AI service encountered an error."
        )

    except Exception:

        logger.exception("Unexpected error during OpenAI request")

        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred during business analysis."
        )


    # =====================================
    # 6. VALIDATE OPENAI RESPONSE
    # =====================================

    try:

        if not response.output_text:

            logger.error("OpenAI returned an empty response")

            raise HTTPException(
                status_code=502,
                detail="AI service returned an empty response."
            )

        analysis_data = json.loads(response.output_text)

        logger.info("OpenAI JSON response parsed successfully")

        validated_analysis = BusinessAnalysis.model_validate(
            analysis_data
        )

        logger.info("Pydantic validation successful")

    except json.JSONDecodeError:

        logger.exception("Invalid JSON received from OpenAI")

        raise HTTPException(
            status_code=502,
            detail="AI service returned an invalid response."
        )

    except ValidationError:

        logger.exception("Pydantic validation failed")

        raise HTTPException(
            status_code=502,
            detail="AI service returned an invalid response."
        )


    # =====================================
    # 7. SAVE ANALYSIS IN SQLITE DATABASE
    # =====================================

    try:

        save_analysis(
            business_problem=business_problem,
            industry=industry,
            analysis=validated_analysis.model_dump()
        )

        logger.info("Business analysis saved to SQLite database")

    except sqlite3.Error:

        logger.exception("Failed to save analysis in SQLite database")

        raise HTTPException(
            status_code=500,
            detail="Analysis was generated but could not be saved to the database."
        )


    # =====================================
    # 8. RETURN ANALYSIS
    # =====================================

    logger.info("Business analysis completed successfully")

    return validated_analysis.model_dump()
