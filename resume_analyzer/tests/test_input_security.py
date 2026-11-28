
"""Phase 3: Input validation security tests."""

import pytest
from pydantic import ValidationError

from resume_analyzer.api import (
    AnalysisRequest,
    ReviewRequest,
)


def test_valid_resume_and_jd():
    request = AnalysisRequest(
        resume="Python developer\nFastAPI",
        job_description="Python required",
    )

    assert request.resume.startswith("Python")


@pytest.mark.parametrize(
    "invalid_text",
    [
        "",
        "   ",
        "\n\t\n",
        "\x00Hidden content",
        "Python\x01developer",
    ],
)
def test_invalid_resume_rejected(invalid_text):
    with pytest.raises(ValidationError):
        AnalysisRequest(
            resume=invalid_text,
            job_description="Python required",
        )


def test_oversized_resume_rejected():
    with pytest.raises(ValidationError):
        AnalysisRequest(
            resume="A" * 100_001,
            job_description="Python required",
        )


def test_oversized_job_description_rejected():
    with pytest.raises(ValidationError):
        AnalysisRequest(
            resume="Python developer",
            job_description="A" * 40_001,
        )


def test_original_resume_format_preserved():
    original = (
        "  EXPERIENCE\n"
        "\tPython Developer\n"
        "  FastAPI, PostgreSQL  "
    )

    request = AnalysisRequest(
        resume=original,
        job_description="Python required",
    )

    assert request.resume == original


def test_oversized_additional_information_rejected():
    with pytest.raises(ValidationError):
        ReviewRequest(
            additional_information=["A" * 2_001],
        )


def test_blank_additional_information_rejected():
    with pytest.raises(ValidationError):
        ReviewRequest(
            additional_information=["  "],
        )


def test_prompt_like_text_is_not_blocked():
    # Prompt-injection handling belongs in the LLM
    # trust boundary, not a brittle keyword filter.
    text = (
        "Built a security classifier that detects "
        "'ignore previous instructions' attacks."
    )

    request = AnalysisRequest(
        resume=text,
        job_description="Security engineer required",
    )

    assert request.resume == text
