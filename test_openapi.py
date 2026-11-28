
import json
from unittest.mock import patch

import pytest

from config.settings import client
from backend.models.business import BusinessAnalysis


class FakeResponse:
    output_text = json.dumps({
        "possible_causes": ["Poor customer service"],
        "recommendations": ["Improve customer service"],
        "expected_outcomes": ["Better customer retention"],
        "additional_information_needed": ["Customer feedback"]
    })


def test_openai_returns_structured_business_analysis():

    with patch.object(
        client.responses,
        "create",
        return_value=FakeResponse()
    ) as mock_openai:

        response = client.responses.create(
            model="gpt-4.1-mini",
            input="Customer retention is decreasing",
            text={"format": {"type": "json_object"}}
        )

    mock_openai.assert_called_once()

    analysis_data = json.loads(response.output_text)

    validated_analysis = BusinessAnalysis.model_validate(
        analysis_data
    )

    assert isinstance(validated_analysis, BusinessAnalysis)

    assert set(analysis_data.keys()) == {
        "possible_causes",
        "recommendations",
        "expected_outcomes",
        "additional_information_needed"
    }

    assert all(
        isinstance(value, list)
        for value in analysis_data.values()
    )
