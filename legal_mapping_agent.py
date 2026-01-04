def map_legal_sections(classification: dict) -> dict:
    laws = ["IT Act 66C", "IT Act 66D"]

    if classification["risk_hint"] in ["HIGH", "CRITICAL"]:
        laws.append("IPC 420")

    return {
        "applicable_laws": laws,
        "severity": classification["risk_hint"]
    }
