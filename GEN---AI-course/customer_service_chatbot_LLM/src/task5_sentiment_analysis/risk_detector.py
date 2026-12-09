class RiskDetector:

    RISK_KEYWORDS = {
        "account_compromise": [
            "hacked",
            "account compromised",
            "unauthorized login",
            "unauthorised login",
            "stolen account"
        ],

        "duplicate_payment": [
            "charged twice",
            "duplicate payment",
            "double payment",
            "paid twice",
            "payment deducted twice",
            "amount deducted twice",
            "deducted twice",
            "debited twice",
            "charged two times",
            "same payment twice"
        ],

        "legal_threat": [
            "lawsuit",
            "legal action",
            "court",
            "lawyer"
        ],

        "security_issue": [
            "data breach",
            "security breach",
            "stolen data",
            "privacy breach"
        ]
    }

    def detect(self, text):

        if not isinstance(text, str):
            raise ValueError("Text must be a string.")

        text = text.lower()

        detected_risks = []

        for category, keywords in self.RISK_KEYWORDS.items():

            for keyword in keywords:

                if keyword in text:
                    detected_risks.append(category)
                    break

        return {
            "high_risk": len(detected_risks) > 0,
            "risk_categories": detected_risks,
            "escalation_required": len(detected_risks) > 0
        }


def detect_risk(text):
    return RiskDetector().detect(text)