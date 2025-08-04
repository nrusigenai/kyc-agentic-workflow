from typing import Dict, Any, List
import vertexai
from vertexai.generative_models import GenerativeModel
from adk import Agent, AgentTool, GenerateContentConfig
from tools.custom_tools import (
    generate_case_id,
    search_internal_database,
    validate_document_format,
    extract_text_from_document,
    calculate_risk_score,
    save_kyc_report
)
from tools.search_tools import google_search
from agents.instructions import instructions_dict
from config.constants import PROJECT_ID, LOCATION, MODEL_NAME, TEMPERATURE

vertexai.init(project=PROJECT_ID, location=LOCATION)

MODEL = GenerativeModel(MODEL_NAME)

class KYCAgentSystem:
    def __init__(self):
        self.setup_agents()
    
    def setup_agents(self):
        """Initialize all agents in the KYC system."""
        
        self.document_checker_agent = Agent(
            model=MODEL,
            name="Document_Checker",
            description="Analyzes documents and finds discrepancies across multiple document types",
            instruction=instructions_dict['Document_Checker'],
            generate_content_config=GenerateContentConfig(temperature=TEMPERATURE),
        )
        
        self.resume_crosschecker_agent = Agent(
            model=MODEL,
            name="Resume_Crosschecker",
            description="Uses google_search tool for verifying resume information against public sources",
            instruction=instructions_dict['Resume_Crosschecker'],
            tools=[google_search],
            generate_content_config=GenerateContentConfig(temperature=TEMPERATURE),
        )
        
        self.external_search_agent = Agent(
            model=MODEL,
            name="External_Search",
            description="Uses google_search tool to find negative news, sanctions, and PEP status",
            instruction=instructions_dict['External_Search'],
            tools=[google_search],
            generate_content_config=GenerateContentConfig(temperature=TEMPERATURE),
        )
        
        self.wealth_calculator_agent = Agent(
            model=MODEL,
            name="Wealth_Calculator",
            description="Assesses the client's financial position and calculates wealth metrics",
            instruction=instructions_dict['Wealth_Calculator'],
            generate_content_config=GenerateContentConfig(temperature=TEMPERATURE),
        )
        
        self.resume_crosschecker_tool = AgentTool(agent=self.resume_crosschecker_agent)
        self.external_search_tool = AgentTool(agent=self.external_search_agent)
        
        self.root_agent = Agent(
            model=MODEL,
            name="KYC_Agent",
            description="KYC Onboarding Assistant that orchestrates the complete workflow",
            tools=[
                generate_case_id,
                search_internal_database,
                validate_document_format,
                extract_text_from_document,
                calculate_risk_score,
                save_kyc_report,
                self.resume_crosschecker_tool,
                self.external_search_tool
            ],
            sub_agents=[
                self.document_checker_agent,
                self.wealth_calculator_agent
            ],
            generate_content_config=GenerateContentConfig(temperature=TEMPERATURE),
            instruction=instructions_dict['KYC_Agent'],
            global_instruction='You will always give detailed responses and follow instructions. Provide comprehensive analysis with clear reasoning and source citations.'
        )
    
    def process_kyc_request(self, customer_data: Dict[str, Any], documents: List[str] = None) -> Dict[str, Any]:
        """
        Process a complete KYC request.
        
        Args:
            customer_data: Dictionary containing customer information
            documents: List of document file paths
            
        Returns:
            Complete KYC analysis results
        """
        try:
            request_message = f"""
            Please process a KYC request for the following customer:
            
            Customer Information:
            {customer_data}
            
            Documents provided: {len(documents) if documents else 0} files
            
            Please follow the complete KYC workflow:
            1. Generate case ID
            2. Check internal database
            3. Analyze documents
            4. Verify employment/education
            5. Conduct external searches
            6. Calculate wealth assessment
            7. Generate final report with recommendations
            """
            
            response = self.root_agent.send_message(request_message)
            
            return {
                "success": True,
                "response": response,
                "customer_data": customer_data,
                "documents_processed": len(documents) if documents else 0
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"KYC processing error: {str(e)}"
            }
    
    def get_agent_by_name(self, agent_name: str) -> Agent:
        """Get a specific agent by name."""
        agents = {
            "KYC_Agent": self.root_agent,
            "Document_Checker": self.document_checker_agent,
            "Resume_Crosschecker": self.resume_crosschecker_agent,
            "External_Search": self.external_search_agent,
            "Wealth_Calculator": self.wealth_calculator_agent
        }
        return agents.get(agent_name)

kyc_system = KYCAgentSystem()
