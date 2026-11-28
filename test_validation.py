
import pytest
from pydantic import ValidationError

from backend.models.business import BusinessAnalysis


def test_invalid_recommendations_type():
    """Verify that Pydantic rejects a string instead of a list."""

    invalid_data = {
        "possible_causes": ["Poor customer service"],
        "recommendations": "Improve customer service",
        "expected_outcomes": ["Better retention"],
        "additional_information_needed": ["Customer feedback"]
    }

    with pytest.raises(ValidationError):
        BusinessAnalysis.model_validate(invalid_data)


def test_valid_business_analysis():
    """Verify that valid business analysis data passes validation."""

    valid_data = {
        "possible_causes": ["Poor customer service"],
        "recommendations": ["Improve customer service"],
        "expected_outcomes": ["Better customer retention"],
        "additional_information_needed": ["Customer feedback"]
    }

    result = BusinessAnalysis.model_validate(valid_data)

    assert result.recommendations == ["Improve customer service"]
    assert len(result.possible_causes) == 1
