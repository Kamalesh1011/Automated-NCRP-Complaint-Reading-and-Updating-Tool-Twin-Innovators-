"""
NCRP Complaint Management System - Flask Application
Complete version with Excel and Google Sheets export
"""

from flask import Flask, render_template, request, jsonify, send_file
from werkzeug.utils import secure_filename
import json
import os
from pathlib import Path
from datetime import datetime
import pandas as pd
import hashlib
import re
from typing import Dict, List, Optional
import PyPDF2
from dateutil import parser as date_parser
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['OUTPUT_FOLDER'] = 'outputs'

Path(app.config['UPLOAD_FOLDER']).mkdir(exist_ok=True)
Path(app.config['OUTPUT_FOLDER']).mkdir(exist_ok=True)

ALLOWED_EXTENSIONS = {'csv', 'xlsx', 'xls', 'pdf'}

# ===================== AGENTS (Complete Implementation) =====================

class NCRPDataIngestionAgent:
    def __init__(self):
        self.processed_complaints = set()
        
    def process_file(self, file_path: str) -> Dict:
        try:
            file_path = Path(file_path)
            file_extension = file_path.suffix.lower()
            
            if file_extension == '.csv':
                raw_data = pd.read_csv(file_path, encoding='utf-8')
            elif file_extension in ['.xlsx', '.xls']:
                raw_data = pd.read_excel(file_path, sheet_name=0)
            elif file_extension == '.pdf':
                raw_data = self._load_pdf(file_path)
            else:
                raise ValueError(f"Unsupported format: {file_extension}")
            
            data = self._extract_and_validate(raw_data, file_path.name)
            return {"status": "success", "data": data}
            
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    def _load_pdf(self, file_path):
        with open(file_path, 'rb') as f:
            pdf = PyPDF2.PdfReader(f)
            text = "".join(page.extract_text() for page in pdf.pages)
        
        data = {}
        if m := re.search(r'Acknowledgement Number\s*:\s*(\d+)', text):
            data['acknowledgement_number'] = m.group(1)
            data['complaint_id'] = m.group(1)
        if m := re.search(r'Name\s*([^\n]+?)(?:\s*Mobile)', text):
            data['name'] = re.sub(r'\*+', '', m.group(1).strip())
        if m := re.search(r'Mobile\s*(\d+)', text):
            data['mobile'] = m.group(1)
        if m := re.search(r'District\s*([^\n]+?)(?:\s*State|\n)', text):
            data['district'] = m.group(1).strip()
        if m := re.search(r'Total Fraudulent Amount.*?:\s*([\d,]+\.?\d*)', text):
            data['total_fraud_amount'] = m.group(1).replace(',', '')
        if m := re.search(r'Category of complaint\s*([^\n]+)', text):
            data['category'] = m.group(1).strip()
        
        return data
    
    def _extract_and_validate(self, raw_data, source_file):
        schema = {
            'complaint_id': None, 'complainant_name': None, 'district': None,
            'crime_type': None, 'platform': 'Unknown', 'amount_lost': 0.0,
            'status': 'Under Process', 'date_time': None,
            'complainant_details': {'name': None, 'mobile': None, 'address': {'district': None}},
            'crime_details': {'category': None}, 'financial_details': {'total_fraud_amount': 0.0},
            'transactions': [], 'actions_taken': [], 'source_file': source_file,
            'metadata': {'processing_timestamp': datetime.now().isoformat(), 'data_quality_score': 0}
        }
        
        if isinstance(raw_data, pd.DataFrame) and len(raw_data) > 0:
            row = raw_data.iloc[0].to_dict()
            for key in ['complaint_id', 'id', 'ack_no']:
                if key in row and pd.notna(row[key]):
                    schema['complaint_id'] = str(row[key]).strip()
                    break
            for key in ['name', 'complainant_name']:
                if key in row and pd.notna(row[key]):
                    schema['complainant_name'] = str(row[key]).strip()
                    schema['complainant_details']['name'] = str(row[key]).strip()
                    break
            for key in ['district']:
                if key in row and pd.notna(row[key]):
                    schema['district'] = str(row[key]).strip()
                    schema['complainant_details']['address']['district'] = str(row[key]).strip()
                    break
            for key in ['amount', 'amount_lost']:
                if key in row and pd.notna(row[key]):
                    schema['amount_lost'] = float(str(row[key]).replace(',', ''))
                    schema['financial_details']['total_fraud_amount'] = float(str(row[key]).replace(',', ''))
                    break
        elif isinstance(raw_data, dict):
            schema['complaint_id'] = raw_data.get('complaint_id')
            schema['complainant_name'] = raw_data.get('name')
            schema['district'] = raw_data.get('district')
            schema['crime_type'] = raw_data.get('category')
            if raw_data.get('total_fraud_amount'):
                schema['amount_lost'] = float(raw_data['total_fraud_amount'])
                schema['financial_details']['total_fraud_amount'] = float(raw_data['total_fraud_amount'])
        
        # Quality score
        score = sum([20 if schema.get(k) else 0 for k in ['complaint_id', 'complainant_name', 'district', 'amount_lost']])
        schema['metadata']['data_quality_score'] = score
        
        return schema


class Member2ClassificationAgent:
    def process(self, complaint):
        crime_type = complaint.get('crime_type', '').lower()
        amount = complaint.get('amount_lost', 0)
        
        category = 'Financial Cyber Fraud'
        if any(k in crime_type for k in ['upi', 'phonepe', 'gpay']):
            category = 'UPI Fraud'
        elif 'phishing' in crime_type:
            category = 'Phishing'
        
        risk = 'HIGH' if amount > 100000 else 'MEDIUM' if amount > 50000 else 'LOW'
        priority = 95 if amount > 100000 else 70 if amount > 50000 else 40
        
        complaint['member2_outputs'] = {
            'classification': {'crime_category': category, 'confidence': 0.85},
            'decision_twin': {
                'risk_level': risk,
                'priority_score': priority,
                'recommended_action': 'Immediate Investigation' if risk == 'HIGH' else 'Standard Process'
            },
            'processed_at': datetime.now().isoformat()
        }
        return complaint


class Member3LegalMappingAgent:
    def __init__(self):
        self.legal_db = {
            'Financial Cyber Fraud': {'IT_Act': ['Section 66C', 'Section 66D'], 'IPC': ['Section 420', 'Section 406']},
            'UPI Fraud': {'IT_Act': ['Section 66C', 'Section 66D'], 'IPC': ['Section 420']},
            'Phishing': {'IT_Act': ['Section 66C', 'Section 43'], 'IPC': ['Section 419', 'Section 420']}
        }
    
    def process(self, complaint):
        category = complaint.get('member2_outputs', {}).get('classification', {}).get('crime_category', 'Financial Cyber Fraud')
        sections = self.legal_db.get(category, self.legal_db['Financial Cyber Fraud'])
        
        complaint['member3_outputs'] = {
            'legal_mapping': {
                'crime_category': category,
                'applicable_it_act': sections['IT_Act'],
                'applicable_ipc': sections['IPC'],
                'all_sections': sections['IT_Act'] + sections['IPC']
            },
            'processed_at': datetime.now().isoformat()
        }
        return complaint


class Member4IntelligenceAgent:
    def process(self, complaint):
        risk = complaint.get('member2_outputs', {}).get('decision_twin', {}).get('risk_level', 'LOW')
        amount = complaint.get('amount_lost', 0)
        legal = complaint.get('member3_outputs', {}).get('legal_mapping', {})
        
        score = {'HIGH': 40, 'MEDIUM': 25, 'LOW': 10}.get(risk, 10)
        score += 30 if amount > 100000 else 20 if amount > 50000 else 10
        
        fir_text = f"""FIRST INFORMATION REPORT (FIR)

Complainant: {complaint.get('complainant_name', 'Unknown')}
District: {complaint.get('district', 'Unknown')}
Amount Lost: ₹{complaint.get('amount_lost', 0):,.2f}

Legal Sections:
IT Act: {', '.join(legal.get('applicable_it_act', []))}
IPC: {', '.join(legal.get('applicable_ipc', []))}

Date: {datetime.now().strftime('%d-%m-%Y')}"""
        
        complaint['member4_outputs'] = {
            'intelligence': {
                'intelligence_score': score,
                'threat_level': 'CRITICAL' if score >= 70 else 'HIGH' if score >= 50 else 'MEDIUM'
            },
            'fir_draft': {'fir_ready': True, 'fir_text': fir_text.strip()},
            'processed_at': datetime.now().isoformat()
        }
        return complaint


# Initialize agents
member1 = NCRPDataIngestionAgent()
member2 = Member2ClassificationAgent()
member3 = Member3LegalMappingAgent()
member4 = Member4IntelligenceAgent()

# ===================== ROUTES =====================

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index1.html')

@app.route('/api/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    if file.filename == '' or not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file'}), 400
    
    try:
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        result = member1.process_file(filepath)
        
        if result['status'] == 'success':
            complaint = result['data']
            complaint = member2.process(complaint)
            complaint = member3.process(complaint)
            complaint = member4.process(complaint)
            
            output_file = os.path.join(
                app.config['OUTPUT_FOLDER'],
                f"complaint_{complaint.get('complaint_id', 'unknown')}.json"
            )
            
            with open(output_file, 'w') as f:
                json.dump(complaint, f, indent=2)
            
            return jsonify({'success': True, 'complaint': complaint})
        else:
            return jsonify({'error': result.get('error')}), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/statistics')
def get_statistics():
    output_dir = Path(app.config['OUTPUT_FOLDER'])
    complaints = []
    
    for file in output_dir.glob('complaint_*.json'):
        with open(file) as f:
            complaints.append(json.load(f))
    
    total_amount = sum(c.get('amount_lost', 0) for c in complaints)
    risk_dist = {}
    for c in complaints:
        risk = c.get('member2_outputs', {}).get('decision_twin', {}).get('risk_level', 'UNKNOWN')
        risk_dist[risk] = risk_dist.get(risk, 0) + 1
    
    return jsonify({
        'total_complaints': len(complaints),
        'total_amount': total_amount,
        'risk_distribution': risk_dist,
        'recent_complaints': complaints[-5:]
    })

@app.route('/api/export/excel')
def export_excel():
    try:
        output_dir = Path(app.config['OUTPUT_FOLDER'])
        complaints = []
        
        for file in output_dir.glob('complaint_*.json'):
            with open(file) as f:
                complaints.append(json.load(f))
        
        if not complaints:
            return jsonify({'error': 'No complaints to export'}), 404
        
        excel_data = []
        for c in complaints:
            m2 = c.get('member2_outputs', {})
            m3 = c.get('member3_outputs', {})
            m4 = c.get('member4_outputs', {})
            
            excel_data.append({
                'Complaint ID': c.get('complaint_id', ''),
                'Date & Time': c.get('date_time', ''),
                'Complainant Name': c.get('complainant_name', ''),
                'District': c.get('district', ''),
                'Crime Type': c.get('crime_type', ''),
                'Platform': c.get('platform', ''),
                'Amount Lost (₹)': c.get('amount_lost', 0),
                'Status': c.get('status', ''),
                'Data Quality Score': c.get('metadata', {}).get('data_quality_score', 0),
                'Crime Category': m2.get('classification', {}).get('crime_category', ''),
                'Risk Level': m2.get('decision_twin', {}).get('risk_level', ''),
                'Priority Score': m2.get('decision_twin', {}).get('priority_score', 0),
                'IT Act Sections': ', '.join(m3.get('legal_mapping', {}).get('applicable_it_act', [])),
                'IPC Sections': ', '.join(m3.get('legal_mapping', {}).get('applicable_ipc', [])),
                'Intelligence Score': m4.get('intelligence', {}).get('intelligence_score', 0),
                'Threat Level': m4.get('intelligence', {}).get('threat_level', ''),
                'Source File': c.get('source_file', '')
            })
        
        df = pd.DataFrame(excel_data)
        excel_path = os.path.join(app.config['OUTPUT_FOLDER'], 'NCRP_Export.xlsx')
        
        with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Complaints', index=False)
            ws = writer.sheets['Complaints']
            for idx, col in enumerate(df.columns):
                max_len = max(df[col].astype(str).apply(len).max(), len(col))
                ws.column_dimensions[chr(65 + idx)].width = min(max_len + 2, 50)
        
        return send_file(
            excel_path,
            as_attachment=True,
            download_name=f'NCRP_Complaints_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx',
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        
    except Exception as e:
        logger.error(f"Excel export error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/export/google-sheet', methods=['POST'])
def export_google_sheet():
    try:
        output_dir = Path(app.config['OUTPUT_FOLDER'])
        complaints = []
        
        for file in output_dir.glob('complaint_*.json'):
            with open(file) as f:
                complaints.append(json.load(f))
        
        if not complaints:
            return jsonify({'error': 'No complaints to export'}), 404
        
        csv_data = []
        for c in complaints:
            m2 = c.get('member2_outputs', {})
            m3 = c.get('member3_outputs', {})
            m4 = c.get('member4_outputs', {})
            
            csv_data.append({
                'Complaint ID': c.get('complaint_id', ''),
                'Date & Time': c.get('date_time', ''),
                'Complainant Name': c.get('complainant_name', ''),
                'District': c.get('district', ''),
                'Crime Type': c.get('crime_type', ''),
                'Platform': c.get('platform', ''),
                'Amount Lost (₹)': c.get('amount_lost', 0),
                'Status': c.get('status', ''),
                'Crime Category': m2.get('classification', {}).get('crime_category', ''),
                'Risk Level': m2.get('decision_twin', {}).get('risk_level', ''),
                'IT Act': ', '.join(m3.get('legal_mapping', {}).get('applicable_it_act', [])),
                'IPC': ', '.join(m3.get('legal_mapping', {}).get('applicable_ipc', [])),
                'Threat Level': m4.get('intelligence', {}).get('threat_level', '')
            })
        
        csv_path = os.path.join(app.config['OUTPUT_FOLDER'], 'NCRP_GoogleSheet.csv')
        pd.DataFrame(csv_data).to_csv(csv_path, index=False)
        
        return jsonify({
            'success': True,
            'message': 'CSV generated',
            'total_records': len(complaints)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/download/csv')
def download_csv():
    try:
        csv_path = os.path.join(app.config['OUTPUT_FOLDER'], 'NCRP_GoogleSheet.csv')
        
        if not os.path.exists(csv_path):
            return jsonify({'error': 'CSV not found'}), 404
        
        return send_file(
            csv_path,
            as_attachment=True,
            download_name=f'NCRP_GoogleSheet_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv',
            mimetype='text/csv'
        )
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)