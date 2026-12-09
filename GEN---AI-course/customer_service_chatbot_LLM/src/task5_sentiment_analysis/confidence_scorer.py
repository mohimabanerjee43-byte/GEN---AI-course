class ConfidenceScorer:

    def score(self, prediction, evidence_count=1):

        if not prediction:
            return 0.0

        confidence = prediction.get("confidence", 0.0)

        if evidence_count > 1:
            confidence += 0.05 * (evidence_count - 1)

        return round(min(confidence, 1.0), 2)


def calculate_confidence(prediction, evidence_count=1):
    return ConfidenceScorer().score(
        prediction,
        evidence_count
    )