"""
Multi-Agent Cyber Crime Analysis System - Member 3
Processes enriched complaints from Member 2 and performs:
- Legal section mapping (IT Act & IPC)
- Digital Twin creation with historical data
- Trend analysis (District-wise, Platform-wise)
- Report generation for dashboards
"""

import json
import pandas as pd
from datetime import datetime
from typing import Dict, List, Any
from pathlib import Path
from collections import defaultdict
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils.dataframe import dataframe_to_rows


class Agent3_LegalMapper:
    """Agent 3A: Legal Section Mapping"""
    
    def __init__(self):
        self.legal_database = {
            'Financial Cyber Fraud': {
                'IT_Act': ['Section 66C (Identity Theft)', 'Section 66D (Cheating by personation)'],
                'IPC': ['Section 420 (Cheating)', 'Section 463 (Forgery)', 'Section 468 (Forgery for cheating)']
            },
            'Identity Theft': {
                'IT_Act': ['Section 66C (Identity Theft)', 'Section 66D (Cheating by personation)', 'Section 43 (Penalty for damage)'],
                'IPC': ['Section 419 (Cheating by personation)', 'Section 420 (Cheating)', 'Section 467 (Forgery of valuable security)']
            },
            'Online Harassment': {
                'IT_Act': ['Section 67 (Publishing obscene material)', 'Section 67A (Sexually explicit material)'],
                'IPC': ['Section 354D (Stalking)', 'Section 509 (Insulting modesty)', 'Section 506 (Criminal intimidation)']
            },
            'Cyber Extortion': {
                'IT_Act': ['Section 66 (Computer related offences)', 'Section 66F (Cyber terrorism)'],
                'IPC': ['Section 384 (Extortion)', 'Section 385 (Putting person in fear)', 'Section 506 (Criminal intimidation)']
            },
            'UPI Fraud': {
                'IT_Act': ['Section 66C (Identity Theft)', 'Section 66D (Cheating by personation)'],
                'IPC': ['Section 420 (Cheating)', 'Section 406 (Criminal breach of trust)']
            }
        }
        
        self.severity_matrix = {
            'HIGH': {
                'recommended_actions': [
                    'Immediate FIR registration',
                    'Freeze all related accounts within 24 hours',
                    'Fast-track investigation',
                    'Coordinate with cyber cell'
                ],
                'legal_notice_required': True,
                'escalation_level': 'DCP Cyber Crime'
            },
            'MEDIUM': {
                'recommended_actions': [
                    'Register FIR within 72 hours',
                    'Request transaction hold',
                    'Verify with financial institutions',
                    'Document evidence'
                ],
                'legal_notice_required': False,
                'escalation_level': 'ACP Cyber Crime'
            },
            'LOW': {
                'recommended_actions': [
                    'Register complaint',
                    'Standard documentation',
                    'Advisory to complainant',
                    'Follow standard procedure'
                ],
                'legal_notice_required': False,
                'escalation_level': 'Inspector Cyber Crime'
            }
        }
    
    def map_legal_sections(self, complaint: Dict) -> Dict:
        """Map complaint to IT Act and IPC sections"""
        crime_category = complaint.get('member2_outputs', {}).get('classification', {}).get('crime_category', 'Financial Cyber Fraud')
        risk_level = complaint.get('member2_outputs', {}).get('decision_twin', {}).get('risk_level', 'MEDIUM')
        
        legal_mapping = self.legal_database.get(crime_category, self.legal_database['Financial Cyber Fraud'])
        severity_info = self.severity_matrix.get(risk_level, self.severity_matrix['MEDIUM'])
        
        return {
            'crime_category': crime_category,
            'applicable_it_act': legal_mapping['IT_Act'],
            'applicable_ipc': legal_mapping['IPC'],
            'all_sections': legal_mapping['IT_Act'] + legal_mapping['IPC'],
            'severity_assessment': {
                'risk_level': risk_level,
                'recommended_actions': severity_info['recommended_actions'],
                'legal_notice_required': severity_info['legal_notice_required'],
                'escalation_level': severity_info['escalation_level']
            },
            'legal_mapping_timestamp': datetime.now().isoformat()
        }


class Agent3_DigitalTwin:
    """Agent 3B: Digital Twin Builder"""
    
    def __init__(self):
        self.historical_data = []
    
    def load_historical_data(self, historical_file: str = None):
        """Load historical complaint data if available"""
        if historical_file and Path(historical_file).exists():
            with open(historical_file, 'r', encoding='utf-8') as f:
                self.historical_data = json.load(f)
            print(f"✓ Loaded {len(self.historical_data)} historical records")
        else:
            print("⚠ No historical data found, using current data only")
    
    def build_digital_twin(self, complaint: Dict, all_complaints: List[Dict]) -> Dict:
        """Build digital twin with real-time and historical context"""
        
        # Extract key identifiers
        district = complaint.get('complainant_details', {}).get('address', {}).get('district', 'Unknown')
        crime_type = complaint.get('crime_details', {}).get('sub_category', 'Unknown')
        platform = complaint.get('crime_type', 'Unknown')
        amount = complaint.get('financial_details', {}).get('total_fraud_amount', 0)
        
        # Find similar complaints in current batch
        similar_complaints = [
            c for c in all_complaints
            if c.get('complainant_details', {}).get('address', {}).get('district') == district
            or c.get('crime_type') == crime_type
        ]
        
        # Pattern analysis
        district_complaints = [c for c in all_complaints if c.get('complainant_details', {}).get('address', {}).get('district') == district]
        platform_complaints = [c for c in all_complaints if c.get('crime_type') == platform]
        
        district_avg = sum(c.get('financial_details', {}).get('total_fraud_amount', 0) for c in district_complaints) / max(len(district_complaints), 1)
        platform_avg = sum(c.get('financial_details', {}).get('total_fraud_amount', 0) for c in platform_complaints) / max(len(platform_complaints), 1)
        
        return {
            'complaint_profile': {
                'district': district,
                'crime_type': crime_type,
                'platform': platform,
                'amount': amount
            },
            'similarity_analysis': {
                'similar_complaints_count': len(similar_complaints),
                'district_complaints': len(district_complaints),
                'platform_complaints': len(platform_complaints)
            },
            'comparative_metrics': {
                'amount_vs_district_avg': round(amount - district_avg, 2),
                'amount_vs_platform_avg': round(amount - platform_avg, 2),
                'district_avg_loss': round(district_avg, 2),
                'platform_avg_loss': round(platform_avg, 2)
            },
            'risk_indicators': {
                'is_above_district_avg': amount > district_avg,
                'is_above_platform_avg': amount > platform_avg,
                'hotspot_district': len(district_complaints) > len(all_complaints) * 0.2,
                'trending_platform': len(platform_complaints) > len(all_complaints) * 0.15
            },
            'digital_twin_timestamp': datetime.now().isoformat()
        }


class Agent3_TrendAnalyzer:
    """Agent 3C: Trend Analysis Engine"""
    
    def analyze_district_trends(self, complaints: List[Dict], focus_district: str = 'Nilgiris') -> Dict:
        """Perform district-wise trend analysis with Nilgiris focus"""
        
        district_data = defaultdict(lambda: {
            'count': 0,
            'total_amount': 0,
            'crime_types': defaultdict(int),
            'platforms': defaultdict(int),
            'risk_levels': {'HIGH': 0, 'MEDIUM': 0, 'LOW': 0},
            'avg_priority_score': []
        })
        
        for complaint in complaints:
            district = complaint.get('complainant_details', {}).get('address', {}).get('district', 'Unknown')
            amount = complaint.get('financial_details', {}).get('total_fraud_amount', 0)
            crime_type = complaint.get('crime_type', 'Unknown')
            platform = complaint.get('crime_type', 'Unknown')
            risk_level = complaint.get('member2_outputs', {}).get('decision_twin', {}).get('risk_level', 'LOW')
            priority_score = complaint.get('member2_outputs', {}).get('decision_twin', {}).get('priority_score', 0)
            
            district_data[district]['count'] += 1
            district_data[district]['total_amount'] += amount
            district_data[district]['crime_types'][crime_type] += 1
            district_data[district]['platforms'][platform] += 1
            district_data[district]['risk_levels'][risk_level] += 1
            district_data[district]['avg_priority_score'].append(priority_score)
        
        # Compile district analysis
        district_analysis = []
        for district, data in district_data.items():
            avg_amount = data['total_amount'] / data['count'] if data['count'] > 0 else 0
            avg_priority = sum(data['avg_priority_score']) / len(data['avg_priority_score']) if data['avg_priority_score'] else 0
            
            top_crime = max(data['crime_types'].items(), key=lambda x: x[1]) if data['crime_types'] else ('Unknown', 0)
            top_platform = max(data['platforms'].items(), key=lambda x: x[1]) if data['platforms'] else ('Unknown', 0)
            
            district_analysis.append({
                'district': district,
                'total_complaints': data['count'],
                'total_amount_lost': round(data['total_amount'], 2),
                'avg_amount_lost': round(avg_amount, 2),
                'avg_priority_score': round(avg_priority, 2),
                'high_risk_count': data['risk_levels']['HIGH'],
                'medium_risk_count': data['risk_levels']['MEDIUM'],
                'low_risk_count': data['risk_levels']['LOW'],
                'top_crime_type': top_crime[0],
                'top_crime_count': top_crime[1],
                'top_platform': top_platform[0],
                'top_platform_count': top_platform[1],
                'is_focus_district': district == focus_district,
                'hotspot_status': 'HIGH' if data['count'] > len(complaints) * 0.2 else 'MEDIUM' if data['count'] > len(complaints) * 0.1 else 'LOW'
            })
        
        # Sort by complaint count
        district_analysis.sort(key=lambda x: x['total_complaints'], reverse=True)
        
        return {
            'district_trends': district_analysis,
            'focus_district_analysis': next((d for d in district_analysis if d['district'] == focus_district), None),
            'total_districts': len(district_analysis),
            'hotspot_districts': [d['district'] for d in district_analysis if d['hotspot_status'] == 'HIGH']
        }
    
    def analyze_platform_trends(self, complaints: List[Dict]) -> Dict:
        """Analyze platform-wise crime patterns"""
        
        platform_data = defaultdict(lambda: {
            'count': 0,
            'total_amount': 0,
            'crime_types': defaultdict(int),
            'districts': defaultdict(int),
            'risk_levels': {'HIGH': 0, 'MEDIUM': 0, 'LOW': 0},
            'avg_priority_score': []
        })
        
        for complaint in complaints:
            platform = complaint.get('crime_type', 'Unknown')
            amount = complaint.get('financial_details', {}).get('total_fraud_amount', 0)
            crime_type = complaint.get('crime_type', 'Unknown')
            district = complaint.get('complainant_details', {}).get('address', {}).get('district', 'Unknown')
            risk_level = complaint.get('member2_outputs', {}).get('decision_twin', {}).get('risk_level', 'LOW')
            priority_score = complaint.get('member2_outputs', {}).get('decision_twin', {}).get('priority_score', 0)
            
            platform_data[platform]['count'] += 1
            platform_data[platform]['total_amount'] += amount
            platform_data[platform]['crime_types'][crime_type] += 1
            platform_data[platform]['districts'][district] += 1
            platform_data[platform]['risk_levels'][risk_level] += 1
            platform_data[platform]['avg_priority_score'].append(priority_score)
        
        # Compile platform analysis
        platform_analysis = []
        total_complaints = len(complaints)
        
        for platform, data in platform_data.items():
            avg_amount = data['total_amount'] / data['count'] if data['count'] > 0 else 0
            avg_priority = sum(data['avg_priority_score']) / len(data['avg_priority_score']) if data['avg_priority_score'] else 0
            percentage = (data['count'] / total_complaints * 100) if total_complaints > 0 else 0
            
            top_crime = max(data['crime_types'].items(), key=lambda x: x[1]) if data['crime_types'] else ('Unknown', 0)
            top_district = max(data['districts'].items(), key=lambda x: x[1]) if data['districts'] else ('Unknown', 0)
            
            platform_analysis.append({
                'platform': platform,
                'total_complaints': data['count'],
                'percentage_of_total': round(percentage, 2),
                'total_amount_lost': round(data['total_amount'], 2),
                'avg_amount_lost': round(avg_amount, 2),
                'avg_priority_score': round(avg_priority, 2),
                'high_risk_count': data['risk_levels']['HIGH'],
                'medium_risk_count': data['risk_levels']['MEDIUM'],
                'low_risk_count': data['risk_levels']['LOW'],
                'top_crime_type': top_crime[0],
                'top_affected_district': top_district[0],
                'risk_rating': 'HIGH' if percentage > 25 else 'MEDIUM' if percentage > 15 else 'LOW'
            })
        
        # Sort by complaint count
        platform_analysis.sort(key=lambda x: x['total_complaints'], reverse=True)
        
        return {
            'platform_trends': platform_analysis,
            'total_platforms': len(platform_analysis),
            'high_risk_platforms': [p['platform'] for p in platform_analysis if p['risk_rating'] == 'HIGH']
        }
    
    def generate_insights(self, district_trends: Dict, platform_trends: Dict, complaints: List[Dict]) -> List[Dict]:
        """Generate actionable insights from trends"""
        
        insights = []
        
        # District insights
        if district_trends['focus_district_analysis']:
            focus = district_trends['focus_district_analysis']
            insights.append({
                'type': 'DISTRICT_FOCUS',
                'priority': 'HIGH' if focus['hotspot_status'] == 'HIGH' else 'MEDIUM',
                'title': f"Nilgiris District Analysis",
                'insight': f"Nilgiris has {focus['total_complaints']} complaints with ₹{focus['total_amount_lost']:,.0f} total loss. Top crime: {focus['top_crime_type']}",
                'recommendations': [
                    f"Deploy additional resources to {focus['top_platform']} fraud cases",
                    f"Conduct awareness campaign targeting {focus['top_crime_type']}",
                    f"Coordinate with {focus['top_platform']} security team"
                ]
            })
        
        # Hotspot insights
        if district_trends['hotspot_districts']:
            insights.append({
                'type': 'HOTSPOT_ALERT',
                'priority': 'HIGH',
                'title': 'High-Activity Districts Identified',
                'insight': f"Districts with high complaint volume: {', '.join(district_trends['hotspot_districts'])}",
                'recommendations': [
                    'Increase cyber patrol in hotspot areas',
                    'Setup awareness kiosks in affected districts',
                    'Fast-track complaint processing in these regions'
                ]
            })
        
        # Platform insights
        if platform_trends['high_risk_platforms']:
            top_platform = platform_trends['platform_trends'][0]
            insights.append({
                'type': 'PLATFORM_RISK',
                'priority': 'HIGH',
                'title': f"{top_platform['platform']} Platform Alert",
                'insight': f"{top_platform['platform']} accounts for {top_platform['percentage_of_total']}% of complaints (₹{top_platform['total_amount_lost']:,.0f})",
                'recommendations': [
                    f"Urgent coordination with {top_platform['platform']} fraud team",
                    'Request enhanced transaction monitoring',
                    'Share modus operandi with platform security'
                ]
            })
        
        # High-risk case insights
        high_risk_count = sum(1 for c in complaints if c.get('member2_outputs', {}).get('decision_twin', {}).get('risk_level') == 'HIGH')
        if high_risk_count > 0:
            insights.append({
                'type': 'URGENT_CASES',
                'priority': 'CRITICAL',
                'title': 'High-Risk Cases Requiring Immediate Action',
                'insight': f"{high_risk_count} cases require immediate intervention within 24 hours",
                'recommendations': [
                    'Assign senior investigators immediately',
                    'Initiate account freezing procedures',
                    'Fast-track FIR registration',
                    'Notify all involved financial institutions'
                ]
            })
        
        return insights


class Agent3_ReportPreparation:
    """Agent 3D: Report-Ready Dataset Preparation"""
    
    def prepare_dashboard_data(self, enriched_complaints: List[Dict], trends: Dict, insights: List[Dict]) -> Dict:
        """Prepare structured data for dashboards and reports"""
        
        # Calculate summary metrics
        total_amount = sum(c.get('financial_details', {}).get('total_fraud_amount', 0) for c in enriched_complaints)
        total_complaints = len(enriched_complaints)
        
        high_risk = sum(1 for c in enriched_complaints if c.get('member2_outputs', {}).get('decision_twin', {}).get('risk_level') == 'HIGH')
        medium_risk = sum(1 for c in enriched_complaints if c.get('member2_outputs', {}).get('decision_twin', {}).get('risk_level') == 'MEDIUM')
        low_risk = sum(1 for c in enriched_complaints if c.get('member2_outputs', {}).get('decision_twin', {}).get('risk_level') == 'LOW')
        
        return {
            'summary_metrics': {
                'total_complaints': total_complaints,
                'total_amount_lost': round(total_amount, 2),
                'avg_amount_per_complaint': round(total_amount / total_complaints, 2) if total_complaints > 0 else 0,
                'high_risk_cases': high_risk,
                'medium_risk_cases': medium_risk,
                'low_risk_cases': low_risk,
                'report_generated_at': datetime.now().isoformat()
            },
            'district_trends': trends['district_trends'],
            'platform_trends': trends['platform_trends'],
            'insights': insights,
            'enriched_complaints': enriched_complaints
        }


def load_json(filepath: str) -> Dict:
    """Load JSON data from file"""
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)


def write_excel(data: Dict, filepath: str):
    """Write comprehensive Excel report"""
    
    Path(filepath).parent.mkdir(parents=True, exist_ok=True)
    
    with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
        
        # Sheet 1: Summary Metrics
        summary_df = pd.DataFrame([data['summary_metrics']])
        summary_df.to_excel(writer, sheet_name='Summary', index=False)
        
        # Sheet 2: Legally Tagged Complaints
        complaints_flat = []
        for complaint in data['enriched_complaints']:
            flat = {
                'complaint_id': complaint.get('complaint_id'),
                'complainant_name': complaint.get('complainant_name'),
                'district': complaint.get('complainant_details', {}).get('address', {}).get('district'),
                'crime_type': complaint.get('crime_type'),
                'amount_lost': complaint.get('financial_details', {}).get('total_fraud_amount'),
                'status': complaint.get('status'),
                'risk_level': complaint.get('member2_outputs', {}).get('decision_twin', {}).get('risk_level'),
                'priority_score': complaint.get('member2_outputs', {}).get('decision_twin', {}).get('priority_score'),
                'applicable_it_act': ', '.join(complaint.get('legal_mapping', {}).get('applicable_it_act', [])),
                'applicable_ipc': ', '.join(complaint.get('legal_mapping', {}).get('applicable_ipc', [])),
                'escalation_level': complaint.get('legal_mapping', {}).get('severity_assessment', {}).get('escalation_level'),
                'recommended_action': complaint.get('member2_outputs', {}).get('decision_twin', {}).get('recommended_action')
            }
            complaints_flat.append(flat)
        
        complaints_df = pd.DataFrame(complaints_flat)
        complaints_df.to_excel(writer, sheet_name='Legally Tagged Complaints', index=False)
        
        # Sheet 3: District Analysis
        district_df = pd.DataFrame(data['district_trends']['district_trends'])
        district_df.to_excel(writer, sheet_name='District Trends', index=False)
        
        # Sheet 4: Platform Analysis
        platform_df = pd.DataFrame(data['platform_trends']['platform_trends'])
        platform_df.to_excel(writer, sheet_name='Platform Trends', index=False)
        
        # Sheet 5: Insights & Recommendations
        insights_df = pd.DataFrame(data['insights'])
        if not insights_df.empty and 'recommendations' in insights_df.columns:
            insights_df['recommendations'] = insights_df['recommendations'].apply(
                lambda x: '\n'.join(x) if isinstance(x, list) else str(x)
            )
        insights_df.to_excel(writer, sheet_name='Insights', index=False)
        
        # Format all sheets
        workbook = writer.book
        for sheet_name in workbook.sheetnames:
            worksheet = workbook[sheet_name]
            
            # Header formatting
            header_fill = PatternFill(start_color='1F4788', end_color='1F4788', fill_type='solid')
            header_font = Font(bold=True, color='FFFFFF', size=11)
            
            for cell in worksheet[1]:
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            
            # Auto-adjust column width
            for column in worksheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 60)
                worksheet.column_dimensions[column_letter].width = adjusted_width
            
            # Freeze top row
            worksheet.freeze_panes = 'A2'


def orchestrate_member3(input_data: Dict or List[Dict]) -> Dict:
    """Main orchestration for Member 3 processing"""
    
    print("\n" + "="*70)
    print("🚨 MEMBER 3: LEGAL MAPPING & TREND ANALYSIS")
    print("="*70)
    
    # Handle single complaint or list
    if isinstance(input_data, dict):
        complaints = [input_data]
    else:
        complaints = input_data
    
    print(f"\n📥 Processing {len(complaints)} enriched complaint(s)...")
    
    # Initialize agents
    legal_mapper = Agent3_LegalMapper()
    digital_twin_builder = Agent3_DigitalTwin()
    trend_analyzer = Agent3_TrendAnalyzer()
    report_prep = Agent3_ReportPreparation()
    
    # Process each complaint
    print("\n⚖️  Agent 3A: Legal Section Mapping")
    for i, complaint in enumerate(complaints, 1):
        legal_mapping = legal_mapper.map_legal_sections(complaint)
        complaint['legal_mapping'] = legal_mapping
        print(f"  ✓ Mapped {i}/{len(complaints)}: {len(legal_mapping['all_sections'])} sections applied")
    
    print("\n🔄 Agent 3B: Building Digital Twins")
    for i, complaint in enumerate(complaints, 1):
        digital_twin = digital_twin_builder.build_digital_twin(complaint, complaints)
        complaint['digital_twin'] = digital_twin
        print(f"  ✓ Digital twin {i}/{len(complaints)}: {digital_twin['similarity_analysis']['similar_complaints_count']} similar cases found")
    
    print("\n📊 Agent 3C: Trend Analysis")
    district_trends = trend_analyzer.analyze_district_trends(complaints, 'Nilgiris')
    print(f"  ✓ District analysis: {district_trends['total_districts']} districts analyzed")
    if district_trends['focus_district_analysis']:
        print(f"  ✓ Nilgiris: {district_trends['focus_district_analysis']['total_complaints']} complaints")
    
    platform_trends = trend_analyzer.analyze_platform_trends(complaints)
    print(f"  ✓ Platform analysis: {platform_trends['total_platforms']} platforms analyzed")
    
    insights = trend_analyzer.generate_insights(district_trends, platform_trends, complaints)
    print(f"  ✓ Generated {len(insights)} actionable insights")
    
    print("\n📄 Agent 3D: Preparing Report Data")
    dashboard_data = report_prep.prepare_dashboard_data(
        complaints,
        {'district_trends': district_trends, 'platform_trends': platform_trends},
        insights
    )
    print(f"  ✓ Dashboard data prepared with {len(dashboard_data['enriched_complaints'])} records")
    
    print("\n✅ Member 3 processing completed successfully")
    print("="*70 + "\n")
    
    return dashboard_data


# Main execution
INPUT_JSON = "data/output/enriched_complaint.json"
JSON_OUTPUT = "data/output/member3_analysis.json"
EXCEL_OUTPUT = "data/output/member3_analysis.xlsx"


def main():
    """Main entry point"""
    
    # Load enriched complaint from Member 2
    print(f"📂 Loading enriched complaint from: {INPUT_JSON}")
    enriched_complaint = load_json(INPUT_JSON)
    
    # Process through Member 3 agents
    member3_output = orchestrate_member3(enriched_complaint)
    
    # Create output directory
    Path(JSON_OUTPUT).parent.mkdir(parents=True, exist_ok=True)
    
    # Save JSON output
    with open(JSON_OUTPUT, "w", encoding="utf-8") as f:
        json.dump(member3_output, f, indent=2, ensure_ascii=False)
    print(f"\n💾 JSON saved: {JSON_OUTPUT}")
    
    # Save Excel output
    write_excel(member3_output, EXCEL_OUTPUT)
    print(f"📊 Excel saved: {EXCEL_OUTPUT}")
    
    # Print summary
    print("\n" + "="*70)
    print("📊 MEMBER 3 OUTPUT SUMMARY")
    print("="*70)
    print(f"Total Complaints: {member3_output['summary_metrics']['total_complaints']}")
    print(f"Total Loss: ₹{member3_output['summary_metrics']['total_amount_lost']:,.2f}")
    print(f"High Risk Cases: {member3_output['summary_metrics']['high_risk_cases']}")
    print(f"Districts Analyzed: {len(member3_output['district_trends']['district_trends'])}")
    print(f"Platforms Analyzed: {len(member3_output['platform_trends']['platform_trends'])}")
    print(f"Insights Generated: {len(member3_output['insights'])}")
    
    print("\n💡 KEY INSIGHTS:")
    for i, insight in enumerate(member3_output['insights'], 1):
        print(f"\n{i}. [{insight['priority']}] {insight['title']}")
        print(f"   {insight['insight']}")
    
    print("\n" + "="*70)
    print("✅ Member 3 analysis complete!")
    print("="*70 + "\n")


if __name__ == "__main__":
    main()