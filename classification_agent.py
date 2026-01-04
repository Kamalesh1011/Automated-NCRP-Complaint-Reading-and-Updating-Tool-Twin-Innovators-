def classify(summary: dict) -> dict:
    amount = summary.get("amount_lost", 0)

    if amount >= 100000:
        risk = "CRITICAL"
    elif amount >= 50000:
        risk = "HIGH"
    elif amount >= 20000:
        risk = "MEDIUM"
    else:
        risk = "LOW"

    return {
        "crime_category": "Financial Cyber Fraud",
        "fraud_type": summary.get("crime_type", "Unknown"),
        "risk_hint": risk
    }
