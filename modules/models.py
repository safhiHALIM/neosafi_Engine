"""
Data models with Pydantic - Type-safe data structures
"""

from pydantic import BaseModel, Field, HttpUrl, field_validator
from typing import Optional, List, Dict, Any
from datetime import datetime


class Offer(BaseModel):
    """Business service offering"""
    name: str = Field(..., description="Service name")
    description: Optional[str] = Field(None, description="Service description")
    price: Optional[float] = Field(None, description="Service price", ge=0)


class NeedsProfile(BaseModel):
    """Customer needs and preferences"""
    budget_min: Optional[float] = Field(None, description="Minimum budget", ge=0)
    budget_max: Optional[float] = Field(None, description="Maximum budget", ge=0)
    preferred_time: Optional[str] = Field(None, description="Preferred service time")
    urgency: Optional[str] = Field(None, description="Service urgency level")
    notes: Optional[str] = Field(None, description="Additional notes")

    @field_validator('urgency')
    @classmethod
    def validate_urgency(cls, v: Optional[str]) -> Optional[str]:
        """Validate urgency level"""
        if v and v not in ['low', 'medium', 'high', 'critical']:
            raise ValueError('Urgency must be: low, medium, high, or critical')
        return v


class Lead(BaseModel):
    """Business lead information"""
    name: str = Field(..., description="Business name")
    category: Optional[str] = Field(None, description="Business category")
    location: Optional[str] = Field(None, description="Business location")
    address: Optional[str] = Field(None, description="Full street address")
    phone: Optional[str] = Field(None, description="Contact phone number")
    website: Optional[HttpUrl] = Field(None, description="Business website URL")
    email: Optional[str] = Field(None, description="Contact email")
    rating: Optional[float] = Field(None, description="Customer rating", ge=0, le=5)
    reviews: Optional[int] = Field(None, description="Number of reviews", ge=0)
    source: Optional[str] = Field(None, description="Data source (OpenStreetMap, Yelp, etc.)")
    is_real_data: Optional[bool] = Field(None, description="Whether data is real or synthetic")
    validation_score: Optional[float] = Field(None, description="Data quality score", ge=0, le=1)
    offers: Optional[List[Offer]] = Field(default_factory=list, description="Services offered")
    needs_profile: Optional[NeedsProfile] = Field(None, description="Customer needs")
    created_at: Optional[datetime] = Field(default_factory=datetime.now, description="Creation timestamp")
    updated_at: Optional[datetime] = Field(default_factory=datetime.now, description="Last update timestamp")

    class Config:
        """Pydantic config"""
        json_schema_extra = {
            "example": {
                "name": "John's Dental Clinic",
                "category": "Dentist",
                "location": "Paris",
                "address": "123 Rue de Paris",
                "phone": "+33123456789",
                "rating": 4.5,
                "reviews": 42,
                "is_real_data": True,
                "validation_score": 0.95
            }
        }


class ResponseMetadata(BaseModel):
    """Response metadata"""
    total: int = Field(..., description="Total leads found", ge=0)
    real_data_count: int = Field(..., description="Count of real data leads", ge=0)
    average_score: Optional[float] = Field(None, description="Average validation score", ge=0, le=1)
    sources: Dict[str, int] = Field(default_factory=dict, description="Count by source")
    categories: Dict[str, int] = Field(default_factory=dict, description="Count by category")


class ValidationReport(BaseModel):
    """Data validation report"""
    total_leads: int = Field(..., description="Total leads analyzed")
    real_data_leads: int = Field(..., description="Real data leads count")
    real_data_percentage: float = Field(..., description="Real data percentage", ge=0, le=100)
    average_rating: Optional[float] = Field(None, description="Average rating")
    average_quality_score: float = Field(..., description="Average quality score", ge=0, le=1)
    leads_by_source: Dict[str, int] = Field(default_factory=dict, description="Leads by source")
    leads_by_category: Dict[str, int] = Field(default_factory=dict, description="Leads by category")
    timestamp: datetime = Field(default_factory=datetime.now, description="Report timestamp")
    validation_issues: Optional[List[str]] = Field(default_factory=list, description="Validation issues found")


class RunRequest(BaseModel):
    """Lead generation request"""
    category: str = Field(..., description="Business category to search")
    location: str = Field(..., description="Location to search in")
    limit: Optional[int] = Field(10, description="Max leads to return", ge=1, le=100)
    headless: Optional[bool] = Field(True, description="Use headless browser")
    real_data_only: Optional[bool] = Field(False, description="Only return real data")
    validation_enabled: Optional[bool] = Field(True, description="Enable data validation")
    timeout: Optional[int] = Field(30, description="Request timeout in seconds", ge=1)


class RunResponse(BaseModel):
    """Lead generation response"""
    leads: List[Lead] = Field(..., description="Generated leads")
    metadata: Optional[ResponseMetadata] = Field(None, description="Response metadata")
    success: bool = Field(..., description="Whether request succeeded")
    error: Optional[str] = Field(None, description="Error message if failed")
    warning: Optional[str] = Field(None, description="Warning message if any")


class ValidateRequest(BaseModel):
    """Data validation request"""
    leads: List[Lead] = Field(..., description="Leads to validate")
    strict_mode: Optional[bool] = Field(False, description="Use strict validation")
    check_real_data: Optional[bool] = Field(True, description="Check for mock data")


class ValidateResponse(BaseModel):
    """Data validation response"""
    report: ValidationReport = Field(..., description="Validation report")
    leads_with_scores: List[Lead] = Field(..., description="Leads with validation scores")
    success: bool = Field(..., description="Whether validation succeeded")


class SearchFilters(BaseModel):
    """Search filter options"""
    min_rating: Optional[float] = Field(None, description="Minimum rating", ge=0, le=5)
    min_reviews: Optional[int] = Field(None, description="Minimum reviews", ge=0)
    min_quality_score: Optional[float] = Field(None, description="Minimum quality score", ge=0, le=1)
    has_website: Optional[bool] = Field(None, description="Must have website")
    has_phone: Optional[bool] = Field(None, description="Must have phone")
    real_data_only: Optional[bool] = Field(None, description="Only real data")


class SearchResults(BaseModel):
    """Search results"""
    query: str = Field(..., description="Search query")
    filters: Optional[SearchFilters] = Field(None, description="Applied filters")
    results: List[Lead] = Field(..., description="Search results")
    total: int = Field(..., description="Total results found")
    execution_time: float = Field(..., description="Execution time in ms")


class StatisticsResponse(BaseModel):
    """Statistics response"""
    total_leads: int = Field(..., description="Total leads")
    real_data_percentage: float = Field(..., description="Real data %", ge=0, le=100)
    average_rating: Optional[float] = Field(None, description="Average rating")
    average_quality_score: float = Field(..., description="Average quality score")
    sources_distribution: Dict[str, int] = Field(default_factory=dict, description="By source")
    categories_distribution: Dict[str, int] = Field(default_factory=dict, description="By category")
    timestamp: datetime = Field(default_factory=datetime.now, description="Timestamp")
