"""
Data models for job posting structure using Pydantic
"""

from pydantic import BaseModel, Field, validator
from typing import List, Optional, Literal
import re


class JobPosting(BaseModel):
    """A structured representation of a job posting"""
    
    # Basic job information
    job_title: str = Field(
        description="The official job title (e.g., 'Senior Python Developer')"
    )
    
    company_name: str = Field(
        description="The name of the hiring company"
    )
    
    # Experience and skills
    experience_years_min: int = Field(
        description="Minimum years of experience required",
        ge=0,  # Greater than or equal to 0
        le=50  # Less than or equal to 50 (sanity check)
    )
    
    required_skills: List[str] = Field(
        description="List of required technical skills, programming languages, or tools",
        min_items=1,  # At least one skill required
        max_items=20  # Maximum 20 skills (sanity check)
    )
    
    preferred_skills: Optional[List[str]] = Field(
        default=None,
        description="List of preferred but not required skills"
    )
    
    # Compensation
    salary_min: Optional[int] = Field(
        default=None,
        description="Minimum salary in USD (annual)",
        ge=0
    )
    
    salary_max: Optional[int] = Field(
        default=None, 
        description="Maximum salary in USD (annual)",
        ge=0
    )
    
    # Work arrangement
    location_type: Literal["remote", "hybrid", "onsite"] = Field(
        description="Work location arrangement"
    )
    
    location_city: Optional[str] = Field(
        default=None,
        description="City location if not fully remote"
    )
    
    # Contact information
    contact_email: Optional[str] = Field(
        default=None,
        description="Email address for applications"
    )
    
    # Additional validation
    @validator('salary_max')
    def salary_max_greater_than_min(cls, v, values):
        """Ensure max salary is greater than min salary"""
        if v is not None and 'salary_min' in values and values['salary_min'] is not None:
            if v < values['salary_min']:
                raise ValueError('Maximum salary must be greater than minimum salary')
        return v
    
    @validator('contact_email')
    def validate_email(cls, v):
        """Basic email validation"""
        if v is not None:
            email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
            if not re.match(email_pattern, v):
                raise ValueError('Invalid email format')
        return v