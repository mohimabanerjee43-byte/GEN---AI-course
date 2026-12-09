class SentimentClassifier:

    POSITIVE = [
        "happy", "good", "great", "excellent",
        "thank you", "thanks", "love", "wonderful"
    ]

    NEGATIVE = [
        "bad", "poor", "disappointed",
        "unhappy", "terrible", "wrong"
    ]

    FRUSTRATED = [
        "angry", "annoyed", "frustrated",
        "ridiculous", "useless", "fed up"
    ]

    URGENT = [
        "urgent", "immediately", "emergency",
        "asap", "critical", "right now"
    ]

    SARCASTIC = [
        "great job", "wonderful service",
        "just perfect", "thanks a lot"
    ]

    def classify(self, text):

        text = text.lower()

        scores = {
            "positive": 0,
            "neutral": 0,
            "negative": 0,
            "frustrated": 0,
            "urgent": 0,
            "sarcastic": 0
        }

        categories = {
            "positive": self.POSITIVE,
            "negative": self.NEGATIVE,
            "frustrated": self.FRUSTRATED,
            "urgent": self.URGENT,
            "sarcastic": self.SARCASTIC
        }

        for category, words in categories.items():
            scores[category] = sum(
                1 for word in words if word in text
            )

        if not text.strip():
            sentiment = "neutral"
            confidence = 0.0

        elif max(scores.values()) == 0:
            sentiment = "neutral"
            confidence = 0.5

        else:
            sentiment = max(scores, key=scores.get)
            confidence = min(
                0.95,
                0.65 + scores[sentiment] * 0.1
            )

        return {
            "sentiment": sentiment,
            "confidence": round(confidence, 2),
            "scores": scores
        }


def classify_sentiment(text):
    return SentimentClassifier().classify(text)