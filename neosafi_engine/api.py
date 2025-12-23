from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import sys
import os
import logging

# Ensure the project root is in the path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from neosafi_engine.modules.models import (
    Lead, RunRequest, RunResponse, ValidateRequest, ValidateResponse,
    ValidationReport, ResponseMetadata, SearchFilters, SearchResults,
    StatisticsResponse
)
from neosafi_engine.modules.scraper import GoogleMapsScraper
from neosafi_engine.modules.analyzer import DigitalNeedsAnalyzer
from neosafi_engine.modules.scorer import LeadScorer
from neosafi_engine.modules.generator import OfferGenerator
from neosafi_engine.modules.output import OutputManager

from fastapi.middleware.cors import CORSMiddleware

app: FastAPI = FastAPI(
    title="NeoSafi Engine API",
    description="Advanced lead generation and validation system",
    version="2.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Models
class RunRequest(BaseModel):
    category: str
    city: str
    limit: int = 5
    headless: bool = True
    real_data_only: bool = False  # If True, only return verified real data
    validation_enabled: bool = True  # If True, validate all leads

class Lead(BaseModel):
    name: str
    address: Optional[str] = None
    phone: Optional[str] = None
    website: Optional[str] = None
    rating: Optional[float] = None
    reviews: Optional[int] = None
    needs_profile: Optional[Dict[str, bool]] = None
    priority_score: Optional[float] = None
    offer: Optional[Dict[str, str]] = None
    source: Optional[str] = None
    is_real_data: Optional[bool] = None
    validation_score: Optional[float] = None

@app.post("/api/run", response_model=List[Lead])
async def run_engine(request: RunRequest):
    try:
        # Initialize Modules
        scraper = GoogleMapsScraper(headless=request.headless, real_data_only=request.real_data_only)
        analyzer = DigitalNeedsAnalyzer()
        scorer = LeadScorer()
        generator = OfferGenerator()
        validator = DataValidator(strict_mode=request.real_data_only) if request.validation_enabled else None
        # output_manager = OutputManager(output_dir="neosafi_engine/data") # We might not need to save to file if we return JSON, but let's keep it if needed or skip it.

        # 1. Scrape
        leads = scraper.scrape(request.category, request.city, request.limit)
        
        # 1.5 Validate leads if enabled
        if validator:
            leads = validator.filter_real_leads(leads)
            
            if not leads:
                raise HTTPException(
                    status_code=404,
                    detail=f"No real data found for '{request.category}' in '{request.city}'. Try with real_data_only=false"
                )
        
        processed_leads = []

        # Process each lead
        for lead in leads:
            # 2. Analyze Needs
            needs = analyzer.analyze(lead)
            lead['needs_profile'] = needs
            
            # 3. Score
            score = scorer.calculate_score(lead, needs)
            lead['priority_score'] = score
            
            # 4. Generate Offer
            offer = generator.generate_offer(lead, needs)
            lead['offer'] = offer
            
            processed_leads.append(lead)

        # Sort by Priority Score
        processed_leads.sort(key=lambda x: x['priority_score'], reverse=True)
        
        return processed_leads

    except Exception as e:
        logging.error(f"Error running engine: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/validate")
async def validate_leads(request: RunRequest):
    """Validate leads without processing them."""
    try:
        scraper = GoogleMapsScraper(headless=request.headless, real_data_only=request.real_data_only)
        validator = DataValidator(strict_mode=request.real_data_only)
        
        # 1. Scrape
        leads = scraper.scrape(request.category, request.city, request.limit)
        
        # 2. Validate
        validated_leads = validator.filter_real_leads(leads)
        
        # 3. Get report
        report = validator.get_validation_report(leads)
        
        return {
            "report": report,
            "valid_leads": validated_leads,
            "total_scraped": len(leads)
        }
    
    except Exception as e:
        logging.error(f"Error validating leads: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
def read_root():
    return {"message": "NeoSafi Engine API is running with Real Data Validation"}

