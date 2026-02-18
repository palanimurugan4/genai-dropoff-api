from pydantic import BaseModel, Field
from pydantic_ai import Agent, RunContext
from pydantic_ai.models.bedrock import BedrockConverseModel
import boto3
from config.settings import settings
import pandas as pd
from typing import List, Dict, Any, Optional
import os
import json

# Define the structured output for intent extraction
class ParsedQuery(BaseModel):
    intent: Optional[str] = Field(description="The intent of the query, e.g., 'root_cause' or 'summary'")
    page: Optional[str] = Field(description="The specific page name found in the query, mapped to: Address Entry, Plans, Accessories, Contact Info, Credit Check, Shipping, Order Review, Order Confirmation")
    device: Optional[str] = Field(description="The device type: Mobile or Desktop")
# Set AWS credentials for boto3/pydantic-ai
if settings.aws_access_key_id:
    os.environ['AWS_ACCESS_KEY_ID'] = settings.aws_access_key_id
if settings.aws_secret_access_key:
    os.environ['AWS_SECRET_ACCESS_KEY'] = settings.aws_secret_access_key
os.environ['AWS_DEFAULT_REGION'] = settings.aws_region

# Initialize Bedrock Model
# In this version of pydantic-ai, we use it without explicit client/region args
model = BedrockConverseModel(settings.bedrock_model_id)

# Define the Extraction Agent
extraction_agent = Agent(
    model,
    output_type=ParsedQuery,
    system_prompt=(
        "You are a helpful assistant that extracts intent and entities from user queries about website analytics. "
        "Extract the intent, page, and device. "
        "Map page names strictly to: Address Entry, Plans, Accessories, Contact Info, Credit Check, Shipping, Order Review, Order Confirmation. "
        "Map device to: Mobile or Desktop."
    )
)

# Define the Analysis Agent
analysis_agent = Agent(
    model,
    system_prompt=(
        "You are an expert user experience and technical analyst. "
        "Your goal is to identify the root cause of user drop-offs on a specific page of an order flow. "
        "You will be provided with a summary of technical logs (Kibana) and friction logs (Quantum Metric). "
        "Analyze the correlation between technical errors, rage clicks, friction scores, and high latency to "
        "determine why users are dropping off. Be concise and actionable in your response."
    )
)

class BedrockAnalytics:
    def __init__(self):
        self.extraction_agent = extraction_agent
        self.analysis_agent = analysis_agent

    async def extract_intent(self, query: str) -> ParsedQuery:
        try:
            result = await self.extraction_agent.run(query)
            return result.output
        except Exception as e:
            # Fallback to simple keyword parsing if AI is throttled or fails
            return self.fallback_extract(query)

    def fallback_extract(self, query: str) -> ParsedQuery:
        query_l = query.lower()
        
        # Determine intent
        intent = None
        if any(kw in query_l for kw in ["drop", "why", "cause", "issue"]):
            intent = "root_cause"
        elif any(kw in query_l for kw in ["show", "list", "summary", "rate", "sessions"]):
            intent = "summary"
        
        page = None
        page_mapping = {
            "address": "Address Entry",
            "entry": "Address Entry",
            "plan": "Plans",
            "accessory": "Accessories",
            "accessories": "Accessories",
            "contact": "Contact Info",
            "info": "Contact Info",
            "credit": "Credit Check",
            "payment": "Credit Check",
            "shipping": "Shipping",
            "review": "Order Review",
            "order": "Order Review",
            "confirm": "Order Confirmation",
            "confirmation": "Order Confirmation"
        }
        
        for keyword, full_name in page_mapping.items():
            if keyword in query_l:
                page = full_name
                break
        
        device = None
        if "mobile" in query_l:
            device = "Mobile"
        elif "desktop" in query_l:
            device = "Desktop"
            
        return ParsedQuery(intent=intent, page=page, device=device)

    async def analyze_drop_off(self, page_name: str, stats: Dict[str, Any], data_summary: str) -> str:
        analytics_result = {
            "page_context": stats,
            "data_summary_logs": data_summary
        }
        
        prompt = f"""
        You are a senior telecom product analytics consultant.

        Analyze the drop-off data and provide:

        1. Key observation
        2. Likely root cause
        3. Business impact
        4. Recommended action

        Analytics Data:
        {json.dumps(analytics_result, indent=2)}

        Be data-driven. Do not guess beyond the provided metrics.
        Keep answer under 6 bullet points.
        """
        
        result = await self.analysis_agent.run(prompt)
        return result.output

ai_analytics = BedrockAnalytics()
