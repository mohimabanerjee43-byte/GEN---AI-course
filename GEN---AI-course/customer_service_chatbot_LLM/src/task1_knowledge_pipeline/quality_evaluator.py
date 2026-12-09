def evaluate_quality(
    candidate_score,
    baseline_score,
    minimum_score=0.80,
    allowed_regression=0.0,
):
    """
    Accept an update only when it passes the quality threshold
    and does not regress beyond the permitted amount.

    Scores must come from an actual evaluation process.
    """

    if not isinstance(candidate_score, (int, float)):
        return {
            "approved": False,
            "reason": "invalid_candidate_score",
        }

    if not isinstance(baseline_score, (int, float)):
        return {
            "approved": False,
            "reason": "invalid_baseline_score",
        }

    if not 0 <= candidate_score <= 1:
        return {
            "approved": False,
            "reason": "candidate_score_out_of_range",
        }

    if not 0 <= baseline_score <= 1:
        return {
            "approved": False,
            "reason": "baseline_score_out_of_range",
        }

    if candidate_score < minimum_score:
        return {
            "approved": False,
            "reason": "below_minimum_quality",
        }

    if candidate_score < baseline_score - allowed_regression:
        return {
            "approved": False,
            "reason": "quality_regression",
        }

    return {
        "approved": True,
        "reason": None,
        "candidate_score": candidate_score,
        "baseline_score": baseline_score,
    }