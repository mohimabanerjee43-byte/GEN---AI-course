from datetime import datetime


class EscalationRules:

    ESCALATION_TIME = 15

    def evaluate(
        self,
        conversation_history,
        created_at=None,
        now=None,
        risk_result=None
    ):

        now = now or datetime.now()

        history = conversation_history or []

        messages = [
            item if isinstance(item, str)
            else item.get("message", "")
            for item in history
        ]

        reasons = []

        if risk_result and risk_result.get("high_risk"):
            reasons.append("High-risk complaint detected")

        negative_words = [
            "bad", "angry", "terrible",
            "frustrated", "disappointed",
            "useless", "annoyed"
        ]

        negative_count = sum(
            1 for message in messages
            if any(
                word in message.lower()
                for word in negative_words
            )
        )

        if negative_count >= 2:
            reasons.append("Repeated negative messages")

        if created_at and negative_count > 0:

            elapsed = (
                now - created_at
            ).total_seconds() / 60

            if elapsed >= self.ESCALATION_TIME:
                reasons.append(
                    "Negative conversation unresolved for 15 minutes"
                )

        return {
            "escalation_required": bool(reasons),
            "reasons": reasons,
            "conversation_summary": " | ".join(messages[-5:]),
            "activated_conditions": reasons,
            "timestamp": now.isoformat()
        }