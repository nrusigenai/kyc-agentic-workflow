import uuid
import json
from typing import Dict, Any, List
from google.cloud import bigquery
from config.constants import PROJECT_ID, TABLE_NAME
import logging

logger = logging.getLogger(__name__)

def generate_case_id() -> str:
    """Generate a unique case ID for KYC requests."""
    return f"KYC-{uuid.uuid4().hex[:8].upper()}"

def search_internal_database(input_name: str) -> Dict[str, Any]:
    """
    Finds names in an internal BigQuery table to check for existing customer profiles.
    
    Args:
        input_name: Customer name to search for
        
    Returns:
        Dictionary containing search results or error message
    """
    try:
        client = bigquery.Client(project=PROJECT_ID)
        query = f"""
        SELECT `Full Name`, `UID`, `Risk Level`, `Citizenship`, `Networth`
        FROM `{TABLE_NAME}`
        WHERE LOWER(`Full Name`) LIKE LOWER('%{input_name}%')
        """
        
        query_job = client.query(query)
        results = query_job.result()
        df = results.to_dataframe()
        
        if df.empty:
            return {"status": "not_found", "message": f"No existing records found for {input_name}"}
        
        return {
            "status": "found",
            "records": df.to_dict('records'),
            "count": len(df)
        }
        
    except Exception as e:
        error_message = f"An error occurred with BigQuery: {e}"
        logger.error(error_message)
        return {"status": "error", "error": error_message}

def validate_document_format(file_path: str, expected_type: str) -> Dict[str, Any]:
    """
    Validate document format and extract basic metadata.
    
    Args:
        file_path: Path to the document file
        expected_type: Expected document type (id, proof_of_address, bank_statement, etc.)
        
    Returns:
        Dictionary containing validation results
    """
    try:
        import magic
        import os
        
        if not os.path.exists(file_path):
            return {"valid": False, "error": "File not found"}
        
        file_type = magic.from_file(file_path, mime=True)
        file_size = os.path.getsize(file_path)
        
        allowed_types = [
            'application/pdf',
            'image/jpeg',
            'image/png',
            'image/tiff'
        ]
        
        if file_type not in allowed_types:
            return {
                "valid": False,
                "error": f"Unsupported file type: {file_type}",
                "allowed_types": allowed_types
            }
        
        if file_size > 10 * 1024 * 1024:  # 10MB limit
            return {"valid": False, "error": "File size exceeds 10MB limit"}
        
        return {
            "valid": True,
            "file_type": file_type,
            "file_size": file_size,
            "document_type": expected_type
        }
        
    except Exception as e:
        return {"valid": False, "error": f"Validation error: {str(e)}"}

def extract_text_from_document(file_path: str) -> Dict[str, Any]:
    """
    Extract text content from various document formats.
    
    Args:
        file_path: Path to the document file
        
    Returns:
        Dictionary containing extracted text and metadata
    """
    try:
        import PyPDF2
        import magic
        from PIL import Image
        import pytesseract
        
        file_type = magic.from_file(file_path, mime=True)
        extracted_text = ""
        
        if file_type == 'application/pdf':
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    extracted_text += page.extract_text() + "\n"
        
        elif file_type in ['image/jpeg', 'image/png', 'image/tiff']:
            image = Image.open(file_path)
            extracted_text = pytesseract.image_to_string(image)
        
        else:
            return {"success": False, "error": f"Unsupported file type: {file_type}"}
        
        return {
            "success": True,
            "text": extracted_text.strip(),
            "file_type": file_type,
            "character_count": len(extracted_text)
        }
        
    except Exception as e:
        return {"success": False, "error": f"Text extraction error: {str(e)}"}

def calculate_risk_score(customer_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Calculate a basic risk score based on customer information.
    
    Args:
        customer_data: Dictionary containing customer information
        
    Returns:
        Dictionary containing risk score and factors
    """
    try:
        risk_factors = []
        risk_score = 0
        
        high_risk_countries = ['AF', 'IR', 'KP', 'SY']  # Example high-risk countries
        if customer_data.get('citizenship') in high_risk_countries:
            risk_score += 30
            risk_factors.append("High-risk jurisdiction")
        
        net_worth = customer_data.get('net_worth', 0)
        if net_worth > 10000000:  # $10M+
            risk_score += 20
            risk_factors.append("High net worth individual")
        
        if customer_data.get('is_pep', False):
            risk_score += 25
            risk_factors.append("Politically Exposed Person")
        
        if customer_data.get('adverse_media_found', False):
            risk_score += 35
            risk_factors.append("Adverse media found")
        
        if customer_data.get('sanctions_match', False):
            risk_score += 50
            risk_factors.append("Sanctions list match")
        
        if risk_score >= 70:
            risk_level = "HIGH"
        elif risk_score >= 40:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"
        
        return {
            "risk_score": min(risk_score, 100),  # Cap at 100
            "risk_level": risk_level,
            "risk_factors": risk_factors,
            "recommendation": get_risk_recommendation(risk_level)
        }
        
    except Exception as e:
        return {"error": f"Risk calculation error: {str(e)}"}

def get_risk_recommendation(risk_level: str) -> str:
    """Get recommendation based on risk level."""
    recommendations = {
        "LOW": "Standard KYC procedures. Approve for onboarding.",
        "MEDIUM": "Enhanced due diligence required. Additional documentation needed.",
        "HIGH": "Extensive due diligence required. Senior management approval needed."
    }
    return recommendations.get(risk_level, "Manual review required.")

def save_kyc_report(case_id: str, report_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Save KYC report to storage system.
    
    Args:
        case_id: Unique case identifier
        report_data: Complete KYC report data
        
    Returns:
        Dictionary containing save status
    """
    try:
        import json
        import os
        
        reports_dir = "reports"
        os.makedirs(reports_dir, exist_ok=True)
        
        report_file = f"{reports_dir}/{case_id}_report.json"
        
        with open(report_file, 'w') as f:
            json.dump(report_data, f, indent=2, default=str)
        
        return {
            "success": True,
            "case_id": case_id,
            "report_path": report_file,
            "timestamp": report_data.get('timestamp')
        }
        
    except Exception as e:
        return {"success": False, "error": f"Report save error: {str(e)}"}
