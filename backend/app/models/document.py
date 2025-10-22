"""
MongoDB models for RAG document storage
"""

from pydantic import BaseModel, Field
from typing import Dict, List, Any, Optional
from datetime import datetime
import uuid

class DocumentChunk(BaseModel):
    """Document chunk model"""
    chunk_id: str
    text: str
    start_pos: int
    end_pos: int
    word_count: int
    metadata: Dict[str, Any] = {}

class StoredDocument(BaseModel):
    """Document storage model"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), alias="_id")
    doc_id: str
    content: str
    filename: str
    metadata: Dict[str, Any] = {}
    created_at: datetime = Field(default_factory=datetime.now)
    content_length: int
    chunks: List[DocumentChunk] = []
    user_id: Optional[str] = None  # Associate with user for persistence
    
    class Config:
        populate_by_name = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class DocumentVector(BaseModel):
    """Document vectorization data"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), alias="_id")
    doc_id: str
    vectorizer_data: bytes  # Serialized TF-IDF vectorizer
    vectors_data: bytes     # Serialized vectors
    created_at: datetime = Field(default_factory=datetime.now)
    
    class Config:
        populate_by_name = True