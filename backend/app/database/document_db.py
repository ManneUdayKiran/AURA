"""
Database service for RAG document persistence
"""

import os
import json
import pickle
import logging
from typing import List, Dict, Any, Optional
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime

from app.models.document import StoredDocument, DocumentVector, DocumentChunk
from app.core.config import get_settings

logger = logging.getLogger(__name__)

class DocumentDatabase:
    """Database service for persistent document storage"""
    
    def __init__(self):
        self.client = None
        self.database = None
        self.documents_collection = None
        self.vectors_collection = None
        
    async def connect(self):
        """Connect to MongoDB"""
        try:
            settings = get_settings()
            self.client = AsyncIOMotorClient(settings.MONGODB_URL)
            self.database = self.client[settings.DATABASE_NAME]
            self.documents_collection = self.database["rag_documents"]
            self.vectors_collection = self.database["rag_vectors"]
            
            # Create indexes for better performance
            await self.documents_collection.create_index("doc_id")
            await self.documents_collection.create_index("user_id")
            await self.vectors_collection.create_index("doc_id")
            
            logger.info("Connected to MongoDB for RAG document storage")
        except Exception as e:
            logger.error(f"Failed to connect to MongoDB: {e}")
            raise
    
    async def disconnect(self):
        """Disconnect from MongoDB"""
        if self.client:
            self.client.close()
    
    async def save_document(self, doc_id: str, content: str, filename: str, 
                          chunks: List[Any], metadata: Dict[str, Any] = None,
                          user_id: str = None) -> bool:
        """Save document to database"""
        try:
            # Convert chunks to serializable format
            chunk_data = []
            for chunk in chunks:
                chunk_dict = {
                    "chunk_id": chunk.chunk_id,
                    "text": chunk.text,
                    "start_pos": chunk.start_pos,
                    "end_pos": chunk.end_pos,
                    "word_count": chunk.word_count,
                    "metadata": chunk.metadata
                }
                chunk_data.append(chunk_dict)
            
            document = StoredDocument(
                doc_id=doc_id,
                content=content,
                filename=filename,
                metadata=metadata or {},
                content_length=len(content),
                chunks=chunk_data,
                user_id=user_id
            )
            
            # Upsert document (update if exists, insert if not)
            await self.documents_collection.replace_one(
                {"doc_id": doc_id},
                document.dict(by_alias=True),
                upsert=True
            )
            
            logger.info(f"Saved document {doc_id} to database")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save document {doc_id}: {e}")
            return False
    
    async def load_document(self, doc_id: str) -> Optional[StoredDocument]:
        """Load document from database"""
        try:
            doc_data = await self.documents_collection.find_one({"doc_id": doc_id})
            if doc_data:
                return StoredDocument(**doc_data)
            return None
            
        except Exception as e:
            logger.error(f"Failed to load document {doc_id}: {e}")
            return None
    
    async def load_user_documents(self, user_id: str) -> List[StoredDocument]:
        """Load all documents for a specific user"""
        try:
            cursor = self.documents_collection.find({"user_id": user_id})
            documents = []
            async for doc_data in cursor:
                documents.append(StoredDocument(**doc_data))
            return documents
            
        except Exception as e:
            logger.error(f"Failed to load documents for user {user_id}: {e}")
            return []
    
    async def list_all_documents(self) -> List[Dict[str, Any]]:
        """List all documents with basic info"""
        try:
            cursor = self.documents_collection.find(
                {},
                {"doc_id": 1, "filename": 1, "created_at": 1, "content_length": 1, "user_id": 1}
            )
            documents = []
            async for doc_data in cursor:
                documents.append({
                    "doc_id": doc_data["doc_id"],
                    "filename": doc_data["filename"], 
                    "created_at": doc_data["created_at"],
                    "content_length": doc_data["content_length"],
                    "user_id": doc_data.get("user_id"),
                    "chunk_count": len(doc_data.get("chunks", []))
                })
            return documents
            
        except Exception as e:
            logger.error(f"Failed to list documents: {e}")
            return []
    
    async def delete_document(self, doc_id: str) -> bool:
        """Delete document from database"""
        try:
            await self.documents_collection.delete_one({"doc_id": doc_id})
            await self.vectors_collection.delete_one({"doc_id": doc_id})
            logger.info(f"Deleted document {doc_id} from database")
            return True
            
        except Exception as e:
            logger.error(f"Failed to delete document {doc_id}: {e}")
            return False
    
    async def save_vectors(self, doc_id: str, vectorizer, vectors) -> bool:
        """Save TF-IDF vectorizer and vectors"""
        try:
            vectorizer_data = pickle.dumps(vectorizer)
            vectors_data = pickle.dumps(vectors)
            
            vector_doc = DocumentVector(
                doc_id=doc_id,
                vectorizer_data=vectorizer_data,
                vectors_data=vectors_data
            )
            
            await self.vectors_collection.replace_one(
                {"doc_id": doc_id},
                vector_doc.dict(by_alias=True),
                upsert=True
            )
            
            logger.info(f"Saved vectors for document {doc_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save vectors for {doc_id}: {e}")
            return False
    
    async def load_vectors(self, doc_id: str):
        """Load TF-IDF vectorizer and vectors"""
        try:
            vector_data = await self.vectors_collection.find_one({"doc_id": doc_id})
            if vector_data:
                vectorizer = pickle.loads(vector_data["vectorizer_data"])
                vectors = pickle.loads(vector_data["vectors_data"])
                return vectorizer, vectors
            return None, None
            
        except Exception as e:
            logger.error(f"Failed to load vectors for {doc_id}: {e}")
            return None, None

# Global database instance
document_db = DocumentDatabase()

async def get_document_database() -> DocumentDatabase:
    """Get document database instance"""
    return document_db

async def initialize_document_database():
    """Initialize document database connection"""
    await document_db.connect()
    logger.info("Document database initialized")