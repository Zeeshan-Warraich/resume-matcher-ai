
import pytest

from matcher.ranking.hybrid_matcher import HybridMatcher


@pytest.fixture
def matcher():
    return HybridMatcher()



def test_mandatory_skill_cap_applied(matcher):
    result = matcher.match(
        resume_text="Python Docker Git developer",
        required_skills=[
            "python",
            "fastapi",
            "sql",
            "pytest",
        ],
        preferred_skills=[
            "docker",
            "git",
        ],
        job_text="Python Docker Git developer",
        candidate_experience="experienced",
        required_experience="experienced",
    )

    assert (
        result["breakdown"]["components"]["mandatory_skill_coverage"]
        == 25.0
    )
    assert result["breakdown"]["raw_score"] > 55.0
    assert result["breakdown"]["mandatory_cap_applied"] is True
    assert result["score"] == 55.0


def test_mandatory_cap_not_applied_when_coverage_is_sufficient(matcher):
    result = matcher.match(
        resume_text=(
            "Python FastAPI SQL Pytest Docker Git developer"
        ),
        required_skills=[
            "python",
            "fastapi",
            "sql",
            "pytest",
        ],
        preferred_skills=["docker", "git"],
        job_text="Python FastAPI SQL Pytest Docker Git developer",
    )

    assert result["breakdown"]["mandatory_cap_applied"] is False
    assert result["score"] >= 55.0


def test_component_scores_are_bounded(matcher):
    result = matcher.match(
        resume_text="Python developer with SQL experience.",
        required_skills=["python", "fastapi", "sql"],
        preferred_skills=["docker", "git"],
        job_text="Python FastAPI SQL Docker Git developer",
    )

    components = result["breakdown"]["components"]

    for score in components.values():
        assert 0.0 <= score <= 100.0

    assert 0.0 <= result["score"] <= 100.0


def test_matched_and_missing_required_skills(matcher):
    result = matcher.match(
        resume_text="Python developer with SQL experience.",
        required_skills=["python", "fastapi", "sql"],
        preferred_skills=["docker"],
    )

    assert result["matched_required_skills"] == ["python", "sql"]
    assert result["missing_required_skills"] == ["fastapi"]


def test_unknown_experience_uses_neutral_score(matcher):
    result = matcher.match(
        resume_text="Python developer with SQL experience.",
        required_skills=["python"],
        candidate_experience="fresh_graduate",
        required_experience=None,
    )

    assert (
        result["breakdown"]["components"]["experience_alignment"]
        == 50.0
    )


def test_empty_resume_returns_valid_scores(matcher):
    result = matcher.match(
        resume_text="",
        required_skills=["python", "fastapi"],
        preferred_skills=["docker"],
    )

    assert 0.0 <= result["score"] <= 100.0

    for score in result["breakdown"]["components"].values():
        assert 0.0 <= score <= 100.0


def test_empty_required_skills_get_full_coverage(matcher):
    result = matcher.match(
        resume_text="Python developer",
        required_skills=[],
    )

    assert (
        result["breakdown"]["components"]["mandatory_skill_coverage"]
        == 100.0
    )
