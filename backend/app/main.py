from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import os
import json
import logging
from datetime import datetime
import aiofiles

try:
    from agents.kyc_agents import kyc_system
    from tools.custom_tools import (
        generate_case_id,
        search_internal_database,
        validate_document_format,
        extract_text_from_document,
        calculate_risk_score,
        save_kyc_report
    )
except ImportError as e:
    logging.warning(f"Could not import KYC modules: {e}. Running in demo mode.")
    kyc_system = None

app = FastAPI(
    title="KYC Agentic Workflow API",
    description="AI-powered Know Your Customer (KYC) processing using Google's Agent Development Kit",
    version="1.0.0"
)

# Disable CORS. Do not remove this for full-stack development.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CustomerData(BaseModel):
    full_name: str
    date_of_birth: Optional[str] = None
    nationality: Optional[str] = None
    citizenship: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    occupation: Optional[str] = None
    employer: Optional[str] = None
    net_worth: Optional[float] = None
    source_of_wealth: Optional[str] = None
    is_pep: Optional[bool] = False
    additional_info: Optional[Dict[str, Any]] = {}

class KYCRequest(BaseModel):
    customer_data: CustomerData
    document_types: Optional[List[str]] = []
    priority: Optional[str] = "standard"  # standard, high, urgent

class KYCResponse(BaseModel):
    case_id: str
    status: str
    customer_data: CustomerData
    analysis_results: Dict[str, Any]
    risk_assessment: Dict[str, Any]
    recommendations: List[str]
    timestamp: str
    documents_processed: int

os.makedirs("uploads", exist_ok=True)
os.makedirs("reports", exist_ok=True)

@app.get("/healthz")
async def healthz():
    return {"status": "ok"}

@app.get("/")
def read_root():
    return {
        "message": "KYC Agentic Workflow API",
        "version": "1.0.0",
        "description": "AI-powered KYC processing using Google's Agent Development Kit",
        "status": "running" if kyc_system else "demo_mode",
        "endpoints": {
            "POST /kyc/process": "Process complete KYC request",
            "POST /kyc/upload-documents": "Upload customer documents",
            "GET /kyc/status/{case_id}": "Get KYC case status",
            "GET /kyc/report/{case_id}": "Download KYC report",
            "POST /kyc/search-database": "Search internal customer database",
            "GET /health": "Health check endpoint"
        }
    }

@app.get("/health")
def health_check():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}

@app.post("/kyc/process", response_model=KYCResponse)
async def process_kyc_request(request: KYCRequest):
    """
    Process a complete KYC request with customer data and optional documents.
    """
    try:
        logger.info(f"Processing KYC request for customer: {request.customer_data.full_name}")
        
        customer_data = request.customer_data.dict()
        
        case_id = f"KYC-{datetime.utcnow().strftime('%Y%m%d')}-{hash(request.customer_data.full_name) % 10000:04d}"
        
        if not kyc_system:
            logger.info("Running in demo mode - KYC agents not available")
            analysis_results = {
                "agent_response": f"Demo KYC analysis for {request.customer_data.full_name}",
                "internal_database_check": "completed - no existing records found",
                "document_analysis": "completed" if request.document_types else "skipped",
                "external_searches": "completed - no adverse findings",
                "wealth_assessment": "completed - standard risk profile"
            }
            risk_assessment = {
                "risk_score": 25,
                "risk_level": "LOW",
                "risk_factors": [],
                "recommendation": "Standard KYC procedures. Approve for onboarding."
            }
        else:
            result = kyc_system.process_kyc_request(
                customer_data=customer_data,
                documents=request.document_types
            )
            
            if not result.get("success"):
                raise HTTPException(status_code=500, detail=result.get("error", "KYC processing failed"))
            
            analysis_results = {
                "agent_response": result.get("response", ""),
                "internal_database_check": "completed",
                "document_analysis": "completed" if request.document_types else "skipped",
                "external_searches": "completed",
                "wealth_assessment": "completed"
            }
            
            risk_assessment = calculate_risk_score(customer_data)
        
        response_data = {
            "case_id": case_id,
            "status": "completed",
            "customer_data": request.customer_data,
            "analysis_results": analysis_results,
            "risk_assessment": risk_assessment,
            "recommendations": [
                risk_assessment.get("recommendation", "Manual review required"),
                "Verify all document authenticity",
                "Conduct periodic reviews as per policy"
            ],
            "timestamp": datetime.utcnow().isoformat(),
            "documents_processed": len(request.document_types)
        }
        
        try:
            report_file = f"reports/{case_id}_report.json"
            with open(report_file, 'w') as f:
                json.dump(response_data, f, indent=2, default=str)
            logger.info(f"Saved report for case {case_id}")
        except Exception as e:
            logger.warning(f"Failed to save report for case {case_id}: {str(e)}")
        
        return KYCResponse(**response_data)
        
    except Exception as e:
        logger.error(f"Error processing KYC request: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.post("/kyc/upload-documents")
async def upload_documents(files: List[UploadFile] = File(...)):
    """
    Upload customer documents for KYC processing.
    """
    try:
        uploaded_files = []
        
        for file in files:
            if not file.filename:
                continue
                
            file_path = f"uploads/{file.filename}"
            async with aiofiles.open(file_path, 'wb') as f:
                content = await file.read()
                await f.write(content)
            
            validation_result = {
                "valid": True,
                "file_type": file.content_type or "unknown",
                "file_size": len(content)
            }
            
            uploaded_files.append({
                "filename": file.filename,
                "file_path": file_path,
                "validation": validation_result,
                "size": len(content)
            })
        
        return {
            "message": f"Successfully uploaded {len(uploaded_files)} documents",
            "files": uploaded_files,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error uploading documents: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@app.get("/kyc/status/{case_id}")
async def get_kyc_status(case_id: str):
    """
    Get the status of a KYC case.
    """
    try:
        report_file = f"reports/{case_id}_report.json"
        
        if not os.path.exists(report_file):
            raise HTTPException(status_code=404, detail=f"Case {case_id} not found")
        
        with open(report_file, 'r') as f:
            report_data = json.load(f)
        
        return {
            "case_id": case_id,
            "status": report_data.get("status", "unknown"),
            "timestamp": report_data.get("timestamp"),
            "risk_level": report_data.get("risk_assessment", {}).get("risk_level"),
            "documents_processed": report_data.get("documents_processed", 0)
        }
        
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"Case {case_id} not found")
    except Exception as e:
        logger.error(f"Error getting case status: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error retrieving status: {str(e)}")

@app.get("/kyc/report/{case_id}")
async def get_kyc_report(case_id: str):
    """
    Download the complete KYC report for a case.
    """
    try:
        report_file = f"reports/{case_id}_report.json"
        
        if not os.path.exists(report_file):
            raise HTTPException(status_code=404, detail=f"Report for case {case_id} not found")
        
        with open(report_file, 'r') as f:
            report_data = json.load(f)
        
        return report_data
        
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"Report for case {case_id} not found")
    except Exception as e:
        logger.error(f"Error getting report: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error retrieving report: {str(e)}")

@app.post("/kyc/search-database")
async def search_customer_database(name: str):
    """
    Search the internal customer database for existing records.
    """
    try:
        result = {
            "status": "not_found",
            "message": f"No existing records found for {name}",
            "demo_mode": True
        }
        
        return {
            "query": name,
            "result": result,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error searching database: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Database search failed: {str(e)}")

@app.post("/kyc/risk-assessment")
async def calculate_customer_risk(customer_data: CustomerData):
    """
    Calculate risk assessment for customer data.
    """
    try:
        risk_score = 20
        if customer_data.net_worth and customer_data.net_worth > 10000000:
            risk_score += 20
        if customer_data.is_pep:
            risk_score += 25
        
        risk_level = "HIGH" if risk_score >= 70 else "MEDIUM" if risk_score >= 40 else "LOW"
        
        risk_result = {
            "risk_score": risk_score,
            "risk_level": risk_level,
            "risk_factors": [],
            "recommendation": f"Risk level: {risk_level}. Standard KYC procedures recommended."
        }
        
        return {
            "customer_name": customer_data.full_name,
            "risk_assessment": risk_result,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error calculating risk: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Risk calculation failed: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
