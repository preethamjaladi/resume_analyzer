
"""Human review, deterministic rescoring, and edit proposal tests.

These tests do not call Groq or execute the complete LangGraph
workflow. They test the underlying business logic directly.
"""

import pytest

from resume_analyzer.schemas import (
    HumanReview,
    JobDescriptionData,
    JobRequirement,
    RequirementMatch,
    RequirementReview,
    ResumeSuggestion,
    ResumeSuggestions,
)
from resume_analyzer.human_review import apply_human_review
from resume_analyzer.scoring import calculate_match_score
from resume_analyzer.edit_proposals import generate_edit_proposals


@pytest.fixture
def sample_state():
    resume = (
        "Python developer with experience building "
        "FastAPI applications."
    )

    jd = JobDescriptionData(
        job_title="Backend Python Developer",
        company=None,
        requirements=[
            JobRequirement(
                requirement_id="REQ_001",
                description="Proficiency in Python",
                category="technical_skill",
                importance="required",
                is_hard_requirement=True,
            ),
            JobRequirement(
                requirement_id="REQ_002",
                description="Experience with FastAPI",
                category="technical_skill",
                importance="required",
                is_hard_requirement=False,
            ),
        ],
    )

    matches = [
        RequirementMatch(
            requirement_id="REQ_001",
            status="met",
            evidence="Python developer",
            match_type="exact",
            explanation="Python experience is documented.",
        ),
        RequirementMatch(
            requirement_id="REQ_002",
            status="met",
            evidence="FastAPI applications",
            match_type="exact",
            explanation="FastAPI experience is documented.",
        ),
    ]

    review = HumanReview(
        reviews=[
            RequirementReview(
                requirement_id="REQ_001",
                decision="correct",
                corrected_status="not_met",
                reason="User corrected this requirement.",
            )
        ],
        additional_information=[],
        approved_for_optimization=False,
    )

    return {
        "resume": resume,
        "job_description": "Python and FastAPI required",
        "jd_requirements": jd,
        "requirement_matches": matches,
        "human_review": review,
    }


def test_initial_score(sample_state):
    score = calculate_match_score(sample_state)

    assert score["match_score"] == 100.0
    assert score["hard_gaps"] == []


def test_human_correction_applied(sample_state):
    result = apply_human_review(sample_state)

    corrected = result["requirement_matches"]

    assert corrected[0].status == "not_met"
    assert corrected[1].status == "met"


def test_original_matches_not_mutated(sample_state):
    original_matches = sample_state["requirement_matches"]

    apply_human_review(sample_state)

    assert original_matches[0].status == "met"
    assert original_matches[1].status == "met"


def test_score_decreases_after_correction(sample_state):
    original_score = calculate_match_score(sample_state)

    correction = apply_human_review(sample_state)

    updated_state = {
        **sample_state,
        **correction,
    }

    updated_score = calculate_match_score(updated_state)

    assert (
        updated_score["match_score"]
        < original_score["match_score"]
    )

    assert updated_score["match_score"] == 50.0


def test_hard_gap_updated(sample_state):
    correction = apply_human_review(sample_state)

    updated_state = {
        **sample_state,
        **correction,
    }

    result = calculate_match_score(updated_state)

    assert "Proficiency in Python" in result["hard_gaps"]


def test_optimization_disabled(sample_state):
    review = sample_state["human_review"]

    assert review.approved_for_optimization is False

    # The deterministic review stage should not
    # generate optimization suggestions.
    result = apply_human_review(sample_state)

    assert "resume_suggestions" not in result


def test_edit_proposal_source_positions(sample_state):
    state = {
        **sample_state,
        "resume_suggestions": ResumeSuggestions(
            suggestions=[
                ResumeSuggestion(
                    requirement_id="REQ_002",
                    section="summary",
                    action="rewrite",
                    priority="high",
                    current_text="FastAPI applications",
                    suggested_text=(
                        "REST APIs using FastAPI"
                    ),
                    reason="Improves clarity.",
                )
            ]
        ),
    }

    result = generate_edit_proposals(state)
    proposals = result["edit_proposals"]

    assert len(proposals) == 1

    proposal = proposals[0]

    assert (
        sample_state["resume"][
            proposal.start_index:proposal.end_index
        ]
        == proposal.original_text
    )

    assert proposal.operation == "replace"
    assert proposal.supporting_evidence
    assert proposal.proposed_text == "REST APIs using FastAPI"
