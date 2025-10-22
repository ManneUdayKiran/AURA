"""
User Profile Model for AURA Application
Handles extended user information collected during onboarding
"""

from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime, date
from enum import Enum

class UserRole(str, Enum):
    STUDENT = "student"
    DEVELOPER = "developer"
    PROFESSIONAL = "professional"
    ENTREPRENEUR = "entrepreneur"
    RESEARCHER = "researcher"
    OTHER = "other"

class EducationLevel(str, Enum):
    HIGH_SCHOOL = "high_school"
    UNDERGRADUATE = "undergraduate"
    GRADUATE = "graduate"
    POSTGRADUATE = "postgraduate"
    PHD = "phd"
    PROFESSIONAL_CERTIFICATION = "professional_certification"
    SELF_TAUGHT = "self_taught"
    OTHER = "other"

class UserProfileBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    date_of_birth: Optional[date] = None
    phone_number: Optional[str] = Field(None, max_length=20)
    role: Optional[UserRole] = None
    education_level: Optional[EducationLevel] = None
    bio: Optional[str] = Field(None, max_length=500)
    interests: Optional[List[str]] = Field(default_factory=list)
    location: Optional[str] = Field(None, max_length=100)
    avatar_url: Optional[str] = None
    onboarding_completed: bool = False
    resume_file: Optional[str] = None  # Path to uploaded resume
    resume_skills: Optional[List[str]] = Field(default_factory=list)  # Extracted skills
    resume_education: Optional[List[str]] = Field(default_factory=list)  # Extracted education
    resume_experience: Optional[List[str]] = Field(default_factory=list)  # Extracted experience

    @validator('phone_number')
    def validate_phone_number(cls, v):
        if v and not v.replace('+', '').replace('-', '').replace(' ', '').replace('(', '').replace(')', '').isdigit():
            raise ValueError('Invalid phone number format')
        return v

    @validator('username')
    def validate_username(cls, v):
        if not v.replace('_', '').replace('-', '').isalnum():
            raise ValueError('Username can only contain letters, numbers, underscores and hyphens')
        return v

class UserProfileCreate(UserProfileBase):
    pass

class UserProfileUpdate(BaseModel):
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    date_of_birth: Optional[date] = None
    phone_number: Optional[str] = Field(None, max_length=20)
    role: Optional[UserRole] = None
    education_level: Optional[EducationLevel] = None
    bio: Optional[str] = Field(None, max_length=500)
    interests: Optional[List[str]] = None
    location: Optional[str] = Field(None, max_length=100)
    avatar_url: Optional[str] = None
    onboarding_completed: Optional[bool] = None
    resume_file: Optional[str] = None
    resume_skills: Optional[List[str]] = None
    resume_education: Optional[List[str]] = None
    resume_experience: Optional[List[str]] = None

    @validator('phone_number')
    def validate_phone_number(cls, v):
        if v and not v.replace('+', '').replace('-', '').replace(' ', '').replace('(', '').replace(')', '').isdigit():
            raise ValueError('Invalid phone number format')
        return v

    @validator('username')
    def validate_username(cls, v):
        if v and not v.replace('_', '').replace('-', '').isalnum():
            raise ValueError('Username can only contain letters, numbers, underscores and hyphens')
        return v

class UserProfileInDB(UserProfileBase):
    id: str = Field(..., alias="_id")
    user_id: str  # Reference to the main user account
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        populate_by_name = True

class UserProfileResponse(BaseModel):
    id: str = Field(..., alias="_id")
    user_id: str
    username: str
    date_of_birth: Optional[date] = None
    phone_number: Optional[str] = None
    role: Optional[UserRole] = None
    education_level: Optional[EducationLevel] = None
    bio: Optional[str] = None
    interests: Optional[List[str]] = Field(default_factory=list)
    location: Optional[str] = None
    avatar_url: Optional[str] = None
    onboarding_completed: bool = False
    resume_file: Optional[str] = None
    resume_skills: Optional[List[str]] = Field(default_factory=list)
    resume_education: Optional[List[str]] = Field(default_factory=list)
    resume_experience: Optional[List[str]] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime
    
    class Config:
        populate_by_name = True

class OnboardingStep(BaseModel):
    step: int
    data: dict
    completed: bool = True