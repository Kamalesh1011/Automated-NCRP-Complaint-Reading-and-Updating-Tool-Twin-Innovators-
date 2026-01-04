"""
Member 3: Legal Mapping & Trend Analysis Module
Digital Twin feature REMOVED safely (no runtime usage)
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List
import pandas as pd
from collections import defaultdict
import logging

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class Member3LegalMappingAgent:
    """Agent for legal section mapping and trend analysis"""

    def __init__(self):
        self.historical_complaints = []
        self.legal_database = self._initialize_legal_database()
        self.processed_count = 0

    def _initialize_legal_database(self) -> Dict:
        return {
            'Financial Cyber Fraud': {
                'IT_Act': [
                    'Section 66C - Identity Theft',
                    'Section 66D - Cheating by personation using computer resource',
                    'Section 43 - Penalty for damage to computer system'
                ],
                'IPC': [
                    'Section 420 - Cheating',
                    'Section 463 - Forgery',
                    'Section 468 - Forgery for cheating',
                    'Section 406 - Criminal breach of trust'
                ]
            },
            'UPI Fraud': {
                'IT_Act': ['Section 66C', 'Section 66D'],
                'IPC': ['Section 420', 'Section 406']
            },
            'Phishing': {
                'IT_Act': ['Section 66C', 'Section 66D', 'Section 43'],
                'IPC': ['Section 419', 'Section 420', 'Section 463']
            },
            'Investment Fraud': {
                'IT_Act': ['Section 66D'],
                'IPC': ['Section 420', 'Section 120B', 'Section 406']
            }
        }

    def load_historical_data(self, historical_file: str = None):
        if historical_file and Path(historical_file).exists():
            with open(historical_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.historical_complaints = data if isinstance(data, list) else []
            logger.info(f"✓ Loaded {len(self.historical_complaints)} historical records")
        else:
            logger.info("⚠ No historical data file found")

    def process_complaint(self, enriched_complaint: Dict) -> Dict:
        logger.info(f"Processing complaint: {enriched_complaint.get('complaint_id', 'Unknown')}")

        # Step 1: Legal Mapping
        legal_mapping = self._map_legal_sections(enriched_complaint)
        enriched_complaint['legal_mapping'] = legal_mapping
        logger.info(f"✓ Legal sections mapped: {len(legal_mapping['all_sections'])}")

        # ❌ Digital Twin REMOVED HERE (INTENTIONALLY)

        self.historical_complaints.append(enriched_complaint)
        self.processed_count += 1

        return enriched_complaint

    def _map_legal_sections(self, complaint: Dict) -> Dict:
        crime_category = complaint.get('member2_outputs', {}).get(
            'classification', {}).get('crime_category', 'Financial Cyber Fraud')
        risk_level = complaint.get('member2_outputs', {}).get(
            'decision_twin', {}).get('risk_level', 'MEDIUM')
        amount = complaint.get('financial_details', {}).get('total_fraud_amount', 0)

        legal_sections = self.legal_database.get(
            crime_category, self.legal_database['Financial Cyber Fraud'])

        severity = self._determine_severity(risk_level, amount)

        return {
            'crime_category': crime_category,
            'applicable_it_act': legal_sections['IT_Act'],
            'applicable_ipc': legal_sections['IPC'],
            'all_sections': legal_sections['IT_Act'] + legal_sections['IPC'],
            'severity_assessment': severity,
            'case_strength': self._assess_case_strength(complaint),
            'legal_mapping_timestamp': datetime.now().isoformat()
        }

    def _determine_severity(self, risk_level: str, amount: float) -> Dict:
        matrix = {
            'HIGH': {'priority': 'P1', 'escalation_level': 'DCP Cyber Crime'},
            'MEDIUM': {'priority': 'P2', 'escalation_level': 'ACP Cyber Crime'},
            'LOW': {'priority': 'P3', 'escalation_level': 'Inspector'}
        }
        return matrix.get(risk_level, matrix['MEDIUM'])

    def _assess_case_strength(self, complaint: Dict) -> Dict:
        score = 0
        if complaint.get('transactions'):
            score += 40
        if complaint.get('actions_taken'):
            score += 20
        if complaint.get('incident_datetime'):
            score += 20
        if complaint.get('financial_details', {}).get('total_fraud_amount', 0) > 50000:
            score += 20

        rating = 'Strong' if score >= 70 else 'Moderate' if score >= 50 else 'Weak'

        return {
            'strength_score': score,
            'rating': rating,
            'prosecution_likelihood': 'High' if score >= 70 else 'Medium'
        }

    # ⚠ Digital Twin method KEPT but NOT USED (safe)
    def _build_digital_twin(self, complaint: Dict) -> Dict:
        return {}

    # ===================== TREND ANALYSIS =====================

    def perform_trend_analysis(self, complaints: List[Dict], focus_district: str) -> Dict:
        return {
            'district_trends': self._analyze_district_trends(complaints, focus_district),
            'platform_trends': self._analyze_platform_trends(complaints),
            'crime_trends': self._analyze_crime_trends(complaints),
            'analysis_timestamp': datetime.now().isoformat()
        }

    def _analyze_district_trends(self, complaints, focus_district):
        district_data = defaultdict(int)
        for c in complaints:
            d = c.get('complainant_details', {}).get('address', {}).get('district', 'Unknown')
            district_data[d] += 1
        return {
            'district_trends': [{'district': k, 'total_complaints': v}
                                for k, v in district_data.items()],
            'total_districts': len(district_data)
        }

    def _analyze_platform_trends(self, complaints):
        platform_data = defaultdict(int)
        for c in complaints:
            platform_data[c.get('platform', 'Unknown')] += 1
        return {
            'platform_trends': [{'platform': k, 'total_complaints': v}
                                for k, v in platform_data.items()],
            'total_platforms': len(platform_data)
        }

    def _analyze_crime_trends(self, complaints):
        crime_data = defaultdict(int)
        for c in complaints:
            crime_data[c.get('crime_type', 'Unknown')] += 1
        return {
            'crime_type_trends': [{'crime_type': k, 'total_complaints': v}
                                  for k, v in crime_data.items()],
            'total_crime_types': len(crime_data)
        }

    def generate_report_dataset(self, complaints, trends):
        total_amount = sum(c.get('financial_details', {}).get(
            'total_fraud_amount', 0) for c in complaints)
        return {
            'executive_summary': {
                'report_generated_at': datetime.now().isoformat(),
                'total_complaints': len(complaints),
                'total_amount_lost': total_amount
            },
            'enriched_complaints': complaints,
            'trend_analysis': trends
        }

    def save_output(self, result: Dict, output_path: str):
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2)
        logger.info(f"✓ Output saved to {output_path}")


def export_to_excel(report_data: Dict, excel_path: str):
    Path(excel_path).parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
        pd.DataFrame([report_data['executive_summary']]).to_excel(
            writer, sheet_name='Executive Summary', index=False)

        complaints_df = pd.DataFrame(report_data['enriched_complaints'])
        complaints_df.to_excel(writer, sheet_name='Complaints', index=False)

    logger.info(f"✓ Excel report saved: {excel_path}")


# ===================== MAIN =====================

if __name__ == "__main__":

    INPUT_JSON = r"E:\projects\Ai\Ai\mem2_agents\data\output\enriched_complaint.json"
    JSON_OUTPUT = "data/output/analysis.json"
    EXCEL_OUTPUT = "data/output/legal_analysis.xlsx"

    agent = Member3LegalMappingAgent()

    with open(INPUT_JSON, 'r', encoding='utf-8') as f:
        data = json.load(f)

    complaints = [data['data']] if isinstance(data, dict) and 'data' in data else [data]

    processed = [agent.process_complaint(c) for c in complaints]

    trends = agent.perform_trend_analysis(processed, focus_district='Nilgiris')

    report = agent.generate_report_dataset(processed, trends)

    agent.save_output(report, JSON_OUTPUT)
    export_to_excel(report, EXCEL_OUTPUT)

    print("\n✅ MEMBER 3 EXECUTION COMPLETED SUCCESSFULLY\n")
