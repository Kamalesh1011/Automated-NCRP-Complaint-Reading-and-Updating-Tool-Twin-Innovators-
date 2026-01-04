import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List
import logging
import pandas as pd

# ================= FEATURE FLAGS =================

FEATURE_FLAGS = {
    "ENABLE_DIGITAL_TWIN": False
}

# ================= LOGGING =================

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# =================================================
# ================= MEMBER 3 ======================
# =================================================

class Member3LegalMappingAgent:

    def __init__(self):
        self.legal_db = self._init_legal_db()

    def _init_legal_db(self):
        return {
            "Financial Cyber Fraud": {
                "IT": ["66C", "66D"],
                "IPC": ["420", "406"]
            },
            "UPI Fraud": {
                "IT": ["66C", "66D"],
                "IPC": ["420"]
            },
            "Phishing": {
                "IT": ["66C", "66D", "43"],
                "IPC": ["419", "420"]
            }
        }

    def process_complaint(self, complaint: Dict) -> Dict:
        logger.info(f"Member-3 processing complaint: {complaint.get('complaint_id')}")

        complaint["legal_mapping"] = self._map_legal_sections(complaint)

        if FEATURE_FLAGS["ENABLE_DIGITAL_TWIN"]:
            complaint["digital_twin"] = {
                "enabled": True,
                "generated_at": datetime.now().isoformat()
            }

        return complaint

    def _map_legal_sections(self, complaint: Dict) -> Dict:
        crime = complaint.get("crime_type", "Financial Cyber Fraud")
        risk = complaint.get("member2_outputs", {}).get(
            "decision_twin", {}).get("risk_level", "MEDIUM")

        sections = self.legal_db.get(crime, self.legal_db["Financial Cyber Fraud"])

        return {
            "crime_category": crime,
            "applicable_it_act": sections["IT"],
            "applicable_ipc": sections["IPC"],
            "all_sections": sections["IT"] + sections["IPC"],
            "risk_level": risk,
            "mapped_at": datetime.now().isoformat()
        }

# =================================================
# ================= MEMBER 4 ======================
# =================================================

class Member4IntelligenceAgent:

    def process_case(self, complaint: Dict) -> Dict:
        logger.info(f"Member-4 intelligence processing: {complaint.get('complaint_id')}")

        complaint["member4_outputs"] = {
            "intelligence": self._intelligence_score(complaint),
            "fir_draft": self._generate_fir(complaint),
            "action_plan": self._action_plan(complaint),
            "generated_at": datetime.now().isoformat()
        }

        return complaint

    # ------------ Intelligence ------------

    def _intelligence_score(self, c: Dict) -> Dict:
        score = 0
        risk = c.get("member2_outputs", {}).get(
            "decision_twin", {}).get("risk_level", "LOW")
        amount = c.get("financial_details", {}).get("total_fraud_amount", 0)

        score += {"HIGH": 40, "MEDIUM": 25, "LOW": 10}.get(risk, 10)
        score += 30 if amount > 100000 else 20 if amount > 50000 else 10 if amount > 10000 else 0

        threat = "CRITICAL" if score >= 80 else "HIGH" if score >= 60 else "MEDIUM"

        return {
            "intelligence_score": score,
            "threat_level": threat,
            "suspected_organized_crime": score >= 70
        }

    # ------------ FIR Draft ------------

    def _generate_fir(self, c: Dict) -> Dict:
        legal = c.get("legal_mapping", {})
        amount = c.get("financial_details", {}).get("total_fraud_amount", 0)

        fir_text = f"""
FIRST INFORMATION REPORT (FIR)

Complainant Name:
{c.get('complainant_name', 'Unknown')}

District:
{c.get('complainant_details', {}).get('address', {}).get('district', 'Unknown')}

Nature of Offence:
Cyber offence involving {c.get('crime_type')} resulting in loss of ₹{amount:,.2f}

Legal Sections Invoked:
IT Act: {', '.join(legal.get('applicable_it_act', []))}
IPC: {', '.join(legal.get('applicable_ipc', []))}

Prayer:
Kindly register FIR and initiate investigation.

Date:
{datetime.now().strftime('%d-%m-%Y')}
"""

        return {
            "fir_ready": True,
            "fir_text": fir_text.strip(),
            "sections_invoked": legal.get("all_sections", [])
        }

    # ------------ Action Plan ------------

    def _action_plan(self, c: Dict) -> Dict:
        risk = c.get("member2_outputs", {}).get(
            "decision_twin", {}).get("risk_level", "LOW")

        timeline = [
            "Register FIR",
            "Collect bank transaction records",
            "Preserve digital evidence"
        ]

        if risk == "HIGH":
            timeline.insert(0, "Freeze bank accounts within 6 hours")

        return {
            "officer_level": "DCP Cyber Crime" if risk == "HIGH" else "Inspector",
            "timeline": timeline,
            "evidence_checklist": [
                "Bank statements",
                "Transaction IDs",
                "Screenshots",
                "SMS / Email headers",
                "Platform account metadata"
            ]
        }

# =================================================
# ================= EXCEL EXPORT ==================
# =================================================

def export_to_excel_json(cases: List[Dict], excel_path: str):
    Path(excel_path).parent.mkdir(parents=True, exist_ok=True)

    summary = {
        "Total Complaints": len(cases),
        "Total Loss Amount": sum(
            c.get("financial_details", {}).get("total_fraud_amount", 0)
            for c in cases
        ),
        "Generated At": datetime.now().isoformat()
    }

    complaints_rows = []
    fir_rows = []

    for c in cases:
        complaints_rows.append({
            "Complaint ID": c.get("complaint_id"),
            "Created At": c.get("complaint_datetime") or c.get("incident_datetime"),
            "FULL_COMPLAINT_JSON": json.dumps(c, indent=2, ensure_ascii=False)
        })

        fir = c.get("member4_outputs", {}).get("fir_draft")
        if fir:
            fir_rows.append({
                "Complaint ID": c.get("complaint_id"),
                "FIR_JSON": json.dumps(fir, indent=2, ensure_ascii=False)
            })

    with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
        pd.DataFrame([summary]).to_excel(
            writer, sheet_name="Executive Summary", index=False
        )
        pd.DataFrame(complaints_rows).to_excel(
            writer, sheet_name="Complaints_JSON", index=False
        )
        pd.DataFrame(fir_rows).to_excel(
            writer, sheet_name="FIR_JSON", index=False
        )

    logger.info(f"📊 Excel JSON report generated at: {excel_path}")

# =================================================
# ================= MAIN ==========================
# =================================================

if __name__ == "__main__":

    INPUT_JSON = "E:\projects\Ai\Ai\mem2_agents\data\output\enriched_complaint.json"
    OUTPUT_JSON = "final_output.json"
    EXCEL_OUTPUT = "report.xlsx"

    with open(INPUT_JSON, "r", encoding="utf-8") as f:
        data = json.load(f)

    complaints = data if isinstance(data, list) else [data]

    member3 = Member3LegalMappingAgent()
    member4 = Member4IntelligenceAgent()

    final_cases = []
    for complaint in complaints:
        complaint = member3.process_complaint(complaint)
        complaint = member4.process_case(complaint)
        final_cases.append(complaint)

    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(final_cases, f, indent=2, ensure_ascii=False)

    export_to_excel_json(final_cases, EXCEL_OUTPUT)

    print("\n✅ PIPELINE COMPLETED SUCCESSFULLY")
    print(f"📁 JSON Output  : {OUTPUT_JSON}")
    print(f"📊 Excel Report: {EXCEL_OUTPUT}\n")
