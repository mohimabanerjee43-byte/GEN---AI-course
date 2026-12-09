def calculate_priority(
    severity="medium",
    sentiment="neutral",
    waiting_minutes=0,
    customer_impact="low",
    sla_breached=False
):

    severity = str(severity).lower()
    sentiment = str(sentiment).lower()
    customer_impact = str(customer_impact).lower()

    if severity == "critical" or sla_breached:
        return {
            "score": 20,
            "priority": "critical"
        }

    score = 0

    severity_scores = {
        "low": 1,
        "medium": 2,
        "high": 3
    }

    impact_scores = {
        "low": 1,
        "medium": 2,
        "high": 3
    }

    score += severity_scores.get(severity, 2) * 3
    score += impact_scores.get(customer_impact, 1) * 2

    if sentiment in ["negative", "angry", "frustrated"]:
        score += 3

    if waiting_minutes >= 60:
        score += 2

    if score >= 13:
        priority = "high"
    elif score >= 8:
        priority = "medium"
    else:
        priority = "low"

    return {
        "score": score,
        "priority": priority
    }


def analyze_ticket_priority(message):
    """Estimate severity, sentiment and impact from ticket text."""

    text = str(message).lower()

    critical_words = [
        "critical", "completely blocked",
        "all users", "security breach"
    ]

    high_words = [
        "urgent", "urgently", "unable to access",
        "not working", "very frustrated",
        "payment failed", "cannot access"
    ]

    negative_words = [
        "frustrated", "angry", "upset",
        "disappointed", "unhappy"
    ]

    if any(word in text for word in critical_words):
        severity = "critical"
    elif any(word in text for word in high_words):
        severity = "high"
    else:
        severity = "medium"

    sentiment = (
        "negative"
        if any(word in text for word in negative_words)
        else "neutral"
    )

    customer_impact = (
        "high" if severity in ["high", "critical"]
        else "low"
    )

    return calculate_priority(
        severity=severity,
        sentiment=sentiment,
        customer_impact=customer_impact
    )