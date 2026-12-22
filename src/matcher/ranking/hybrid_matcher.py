
import json
from pathlib import Path
from typing import Optional

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from matcher.taxonomy.normalizer import extract_skills


PROJECT_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_CONFIG_PATH = PROJECT_ROOT / "config" / "ranking_weights.json"


class HybridMatcher:
    """Configurable hybrid resume-to-job ranking engine."""

    def __init__(self, config_path: Optional[str] = None):
        path = Path(config_path) if config_path else DEFAULT_CONFIG_PATH

        with open(path, "r", encoding="utf-8") as file:
            self.config = json.load(file)

        self.weights = self.config["weights"]
        self.guardrails = self.config["guardrails"]
        self.experience_config = self.config["experience"]

        self._validate_config()

    def _validate_config(self):
        expected = {
            "mandatory_skill_coverage",
            "preferred_skill_coverage",
            "text_similarity_cosine",
            "experience_alignment",
        }

        if set(self.weights) != expected:
            raise ValueError("Ranking configuration contains invalid weights.")

        if any(
            not isinstance(weight, (int, float)) or weight < 0
            for weight in self.weights.values()
        ):
            raise ValueError("Weights must be non-negative numbers.")

        if abs(sum(self.weights.values()) - 1.0) > 1e-9:
            raise ValueError("Ranking weights must sum to 1.0.")

        minimum = self.guardrails["minimum_mandatory_coverage"]
        maximum = self.guardrails["maximum_final_score"]

        if not 0 <= minimum <= 1:
            raise ValueError("Minimum mandatory coverage must be between 0 and 1.")

        if not 0 <= maximum <= 100:
            raise ValueError("Maximum final score must be between 0 and 100.")

    @staticmethod
    def _bounded_score(value):
        return max(0.0, min(100.0, float(value)))

    @staticmethod
    def _canonicalize_skills(skills):
        """Convert supplied skill names and aliases into canonical names."""

        if not skills:
            return set()

        if isinstance(skills, str):
            skills = [skills]

        canonical = set()

        for skill in skills:
            if not isinstance(skill, str) or not skill.strip():
                continue

            result = extract_skills(skill)
            extracted = result["canonical_skills"]

            if extracted:
                canonical.update(extracted)
            else:
                canonical.add(skill.strip().lower())

        return canonical

    def _skill_coverage(self, required, available):
        if not required:
            return 100.0, [], []

        matched = sorted(required.intersection(available))
        missing = sorted(required.difference(available))

        score = (len(matched) / len(required)) * 100.0

        return self._bounded_score(score), matched, missing

    def _text_similarity(self, resume_text, job_text):
        """Calculate TF-IDF cosine similarity on a 0–100 scale."""

        if not resume_text.strip() or not job_text.strip():
            return 0.0

        try:
            vectorizer = TfidfVectorizer(sublinear_tf=True)

            vectors = vectorizer.fit_transform([
                resume_text,
                job_text,
            ])

            similarity = cosine_similarity(
                vectors[0:1],
                vectors[1:2],
            )[0][0]

            return self._bounded_score(similarity * 100.0)

        except ValueError:
            # Handles text with no usable vocabulary.
            return 0.0

    def _experience_alignment(
        self,
        candidate_experience,
        required_experience,
    ):
        """Calculate experience alignment or use neutral scoring."""

        if not candidate_experience or not required_experience:
            return float(
                self.experience_config["unknown_alignment_score"]
            )

        candidate = candidate_experience.strip().lower()
        required = required_experience.strip().lower()

        if candidate == required:
            score = self.experience_config["exact_match_score"]

        elif candidate == "experienced" and required == "fresh_graduate":
            score = self.experience_config[
                "experienced_candidate_for_fresh_role"
            ]

        elif candidate == "fresh_graduate" and required == "experienced":
            score = self.experience_config[
                "fresh_candidate_for_experienced_role"
            ]

        else:
            score = self.experience_config["unknown_alignment_score"]

        return self._bounded_score(score)

    def match(
        self,
        resume_text,
        required_skills,
        preferred_skills=None,
        job_text="",
        candidate_experience=None,
        required_experience=None,
    ):
        """
        Rank one candidate against one job.

        Returns:
            Final score, matched/missing required skills,
            and component-level score breakdown.
        """

        resume_text = resume_text if isinstance(resume_text, str) else ""
        job_text = job_text if isinstance(job_text, str) else ""

        required = self._canonicalize_skills(required_skills)
        preferred = self._canonicalize_skills(preferred_skills)

        extracted = extract_skills(resume_text)
        available = set(extracted["canonical_skills"])

        mandatory_score, matched, missing = self._skill_coverage(
            required,
            available,
        )

        preferred_score, _, _ = self._skill_coverage(
            preferred,
            available,
        )

        # Use skill requirements as fallback job text.
        if not job_text.strip():
            job_text = " ".join(sorted(required | preferred))

        text_score = self._text_similarity(
            resume_text,
            job_text,
        )

        experience_score = self._experience_alignment(
            candidate_experience,
            required_experience,
        )

        components = {
            "mandatory_skill_coverage": mandatory_score,
            "preferred_skill_coverage": preferred_score,
            "text_similarity_cosine": text_score,
            "experience_alignment": experience_score,
        }

        weighted_components = {
            name: components[name] * weight
            for name, weight in self.weights.items()
        }

        raw_score = sum(weighted_components.values())

        final_score = raw_score
        capped = False

        minimum_coverage = self.guardrails[
            "minimum_mandatory_coverage"
        ]

        maximum_score = self.guardrails[
            "maximum_final_score"
        ]

        if mandatory_score / 100.0 < minimum_coverage:
            if final_score > maximum_score:
                final_score = maximum_score
                capped = True

        final_score = self._bounded_score(final_score)

        return {
            "score": round(final_score, 2),
            "matched_required_skills": matched,
            "missing_required_skills": missing,
            "breakdown": {
                "components": {
                    key: round(value, 2)
                    for key, value in components.items()
                },
                "weighted_components": {
                    key: round(value, 2)
                    for key, value in weighted_components.items()
                },
                "raw_score": round(raw_score, 2),
                "mandatory_cap_applied": capped,
            },
        }
