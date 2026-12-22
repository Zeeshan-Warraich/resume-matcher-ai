
import json
import math
from collections import defaultdict
from pathlib import Path

from matcher.ranking.hybrid_matcher import HybridMatcher
from matcher.taxonomy.normalizer import extract_skills


PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATASET_PATH = (
    PROJECT_ROOT / "data" / "evaluation" / "golden_pairs.jsonl"
)


def load_dataset():
    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        return [json.loads(line) for line in file if line.strip()]


def baseline_keyword_score(record):
    """
    Baseline: required-skill keyword coverage only.

    Uses the existing taxonomy normalizer to identify
    canonical skills, then measures mandatory overlap.
    """

    required = set(record["required_skills"])

    extracted = extract_skills(record["resume_text"])
    candidate_skills = set(extracted["canonical_skills"])

    if not required:
        return 100.0

    matched = required.intersection(candidate_skills)

    return (len(matched) / len(required)) * 100.0


def group_by_job(records):
    groups = defaultdict(list)

    for record in records:
        groups[record["job_id"]].append(record)

    return groups


def dcg(relevances, k):
    """Calculate Discounted Cumulative Gain."""

    score = 0.0

    for index, relevance in enumerate(relevances[:k]):
        gain = (2 ** relevance) - 1
        discount = math.log2(index + 2)
        score += gain / discount

    return score


def precision_at_k(ranked_records, k=5):
    """
    A candidate is considered relevant when
    the golden relevance label is at least 2.
    """

    top_k = ranked_records[:k]

    if not top_k:
        return 0.0

    relevant = sum(
        1
        for record in top_k
        if record["relevance_label"] >= 2
    )

    return relevant / len(top_k)


def ndcg_at_k(ranked_records, k=10):
    relevances = [
        record["relevance_label"]
        for record in ranked_records
    ]

    actual_dcg = dcg(relevances, k)

    ideal_relevances = sorted(
        relevances,
        reverse=True,
    )

    ideal_dcg = dcg(ideal_relevances, k)

    if ideal_dcg == 0:
        return 0.0

    return actual_dcg / ideal_dcg


def evaluate_ranker(groups, score_function):
    precision_scores = []
    ndcg_scores = []

    for job_id in sorted(groups):
        records = groups[job_id]

        ranked = sorted(
            records,
            key=lambda record: (
                -score_function(record),
                record["candidate_id"],
                record["pair_id"],
            ),
        )

        precision_scores.append(
            precision_at_k(ranked, k=5)
        )

        ndcg_scores.append(
            ndcg_at_k(ranked, k=10)
        )

    return {
        "precision_at_5": (
            sum(precision_scores) / len(precision_scores)
        ),
        "ndcg_at_10": (
            sum(ndcg_scores) / len(ndcg_scores)
        ),
    }


def main():
    records = load_dataset()

    if not records:
        raise ValueError("Golden evaluation dataset is empty.")

    groups = group_by_job(records)

    matcher = HybridMatcher()

    def hybrid_score(record):
        result = matcher.match(
            resume_text=record["resume_text"],
            required_skills=record["required_skills"],
            preferred_skills=record["preferred_skills"],
            job_text=" ".join(
                record["required_skills"]
                + record["preferred_skills"]
            ),
            candidate_experience=record["experience_band"],
            required_experience=None,
        )

        return result["score"]

    baseline_results = evaluate_ranker(
        groups,
        baseline_keyword_score,
    )

    hybrid_results = evaluate_ranker(
        groups,
        hybrid_score,
    )

    print("\n========== GOLDEN BENCHMARK RESULTS ==========")
    print(f"Dataset records: {len(records)}")
    print(f"Job groups: {len(groups)}")

    print("\nRanking Metrics")
    print("-" * 55)
    print(
        f"{'Ranker':<22}"
        f"{'Precision@5':>15}"
        f"{'NDCG@10':>15}"
    )
    print("-" * 55)

    for name, results in [
        ("Baseline", baseline_results),
        ("Hybrid Matcher", hybrid_results),
    ]:
        print(
            f"{name:<22}"
            f"{results['precision_at_5']:>14.4f}"
            f"{results['ndcg_at_10']:>15.4f}"
        )

    print("-" * 55)

    print("\nImprovement (Hybrid - Baseline)")

    print(
        "Precision@5:",
        round(
            hybrid_results["precision_at_5"]
            - baseline_results["precision_at_5"],
            4,
        ),
    )

    print(
        "NDCG@10:",
        round(
            hybrid_results["ndcg_at_10"]
            - baseline_results["ndcg_at_10"],
            4,
        ),
    )

    print("\nEvaluation completed successfully.")


if __name__ == "__main__":
    main()
