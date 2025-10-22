"""
Base models for the AURA application
"""

from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class BaseDocument(BaseModel):
    """Base class for all document models"""
    
    class Config:
        # Allow extra fields to be ignored
        extra = "ignore"
        # Use enum values instead of enum objects
        use_enum_values = True
        # Allow population by field name or alias
        populate_by_name = True
        # Validate assignment
        validate_assignment = True

class TimestampedModel(BaseDocument):
    """Base model with timestamp fields"""
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

class IdentifiedModel(TimestampedModel):
    """Base model with ID and timestamp fields"""
    id: Optional[str] = None