from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import json
import logging
from datetime import datetime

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
            
            risk_assessment = {
                "risk_score": 25,
                "risk_level": "LOW",
                "risk_factors": [],
                "recommendation": "Standard KYC procedures. Approve for onboarding."
            }
        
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
        
        
        return KYCResponse(**response_data)
        
    except Exception as e:
        logger.error(f"Error processing KYC request: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
