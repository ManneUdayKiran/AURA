"""
RAG (Retrieval-Augmented Generation) System for Document Processing
Uses Groq API for LLM and implements document-based question answering
"""

import os
import json
import uuid
import hashlib
import re
import nltk
import logging
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
from groq import Groq
from dotenv import load_dotenv
from nltk.tokenize import sent_tokenize, word_tokenize
from collections import defaultdict
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from app.database.document_db import get_document_database, initialize_document_database

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)

# Download required NLTK data
try:
    nltk.download('punkt', quiet=True)
    nltk.download('stopwords', quiet=True)
except Exception as e:
    logger.warning(f"Could not download NLTK data: {e}")

class DocumentChunk:
    """Represents a chunk of document text with metadata"""
    def __init__(self, text: str, chunk_id: str, start_pos: int, end_pos: int, metadata: Dict[str, Any] = None):
        self.text = text.strip()
        self.chunk_id = chunk_id
        self.start_pos = start_pos
        self.end_pos = end_pos
        self.metadata = metadata or {}
        self.word_count = len(word_tokenize(self.text))
        
    def to_dict(self) -> Dict[str, Any]:
        return {
            "chunk_id": self.chunk_id,
            "text": self.text,
            "start_pos": self.start_pos,
            "end_pos": self.end_pos,
            "word_count": self.word_count,
            "metadata": self.metadata
        }

class DocumentStore:
    """Stores and manages document chunks with retrieval capabilities"""
    
    def __init__(self):
        self.documents: Dict[str, Dict[str, Any]] = {}
        self.chunks: Dict[str, List[DocumentChunk]] = {}
        self.vectorizers: Dict[str, TfidfVectorizer] = {}
        self.chunk_vectors: Dict[str, Any] = {}
        
    async def add_document(self, doc_id: str, content: str, filename: str, metadata: Dict[str, Any] = None, user_id: str = None):
        """Add a document and create chunks"""
        # Store document metadata in memory for current session
        self.documents[doc_id] = {
            "content": content,
            "filename": filename,
            "metadata": metadata or {},
            "created_at": datetime.now().isoformat(),
            "content_length": len(content)
        }
        
        # Create chunks
        chunks = self._create_chunks(content, doc_id)
        self.chunks[doc_id] = chunks
        
        # Create TF-IDF vectors for retrieval
        if chunks:
            self._create_vectors(doc_id, chunks)
        
        # Save to database for persistence
        try:
            db = await get_document_database()
            await db.save_document(doc_id, content, filename, chunks, metadata, user_id)
            
            # Save vectors to database
            if doc_id in self.vectorizers and doc_id in self.chunk_vectors:
                await db.save_vectors(doc_id, self.vectorizers[doc_id], self.chunk_vectors[doc_id])
                
        except Exception as e:
            logger.warning(f"Failed to save document {doc_id} to database: {e}")
            # Continue execution - document is still available in memory for current session
        
        logger.info(f"Added document {doc_id} with {len(chunks)} chunks")
    
    async def load_from_database(self, user_id: str = None):
        """Load documents from database into memory"""
        try:
            db = await get_document_database()
            
            if user_id:
                documents = await db.load_user_documents(user_id)
            else:
                # Load all documents if no user specified
                doc_list = await db.list_all_documents()
                documents = []
                for doc_info in doc_list:
                    doc = await db.load_document(doc_info["doc_id"])
                    if doc:
                        documents.append(doc)
            
            for doc in documents:
                # Load document into memory
                self.documents[doc.doc_id] = {
                    "content": doc.content,
                    "filename": doc.filename,
                    "metadata": doc.metadata,
                    "created_at": doc.created_at.isoformat(),
                    "content_length": doc.content_length
                }
                
                # Recreate chunks from stored data
                if doc.chunks:
                    chunks = []
                    for chunk_data in doc.chunks:
                        chunk = DocumentChunk(
                            text=chunk_data["text"],
                            chunk_id=chunk_data["chunk_id"], 
                            start_pos=chunk_data["start_pos"],
                            end_pos=chunk_data["end_pos"],
                            metadata=chunk_data.get("metadata", {})
                        )
                        chunks.append(chunk)
                    self.chunks[doc.doc_id] = chunks
                    
                    # Load vectors from database
                    vectorizer, vectors = await db.load_vectors(doc.doc_id)
                    if vectorizer and vectors:
                        self.vectorizers[doc.doc_id] = vectorizer
                        self.chunk_vectors[doc.doc_id] = vectors
                    else:
                        # Recreate vectors if not found in database
                        if chunks:
                            self._create_vectors(doc.doc_id, chunks)
                            
            logger.info(f"Loaded {len(documents)} documents from database")
            
        except Exception as e:
            logger.warning(f"Failed to load documents from database: {e}")
        
    def _create_chunks(self, content: str, doc_id: str, chunk_size: int = 500, overlap: int = 50) -> List[DocumentChunk]:
        """Create overlapping text chunks from document content"""
        chunks = []
        
        # Clean and preprocess text
        content = re.sub(r'\s+', ' ', content.strip())
        
        # Split into sentences
        sentences = sent_tokenize(content)
        
        current_chunk = ""
        current_start = 0
        chunk_num = 0
        
        for sentence in sentences:
            # If adding this sentence would exceed chunk size, create a chunk
            if len(current_chunk) + len(sentence) > chunk_size and current_chunk:
                chunk_id = f"{doc_id}_chunk_{chunk_num}"
                chunk_end = current_start + len(current_chunk)
                
                chunk = DocumentChunk(
                    text=current_chunk,
                    chunk_id=chunk_id,
                    start_pos=current_start,
                    end_pos=chunk_end,
                    metadata={"doc_id": doc_id, "chunk_number": chunk_num}
                )
                chunks.append(chunk)
                
                # Handle overlap
                overlap_text = current_chunk[-overlap:] if len(current_chunk) > overlap else current_chunk
                current_chunk = overlap_text + " " + sentence
                current_start = chunk_end - len(overlap_text)
                chunk_num += 1
            else:
                if current_chunk:
                    current_chunk += " " + sentence
                else:
                    current_chunk = sentence
        
        # Add final chunk
        if current_chunk:
            chunk_id = f"{doc_id}_chunk_{chunk_num}"
            chunk = DocumentChunk(
                text=current_chunk,
                chunk_id=chunk_id,
                start_pos=current_start,
                end_pos=current_start + len(current_chunk),
                metadata={"doc_id": doc_id, "chunk_number": chunk_num}
            )
            chunks.append(chunk)
            
        return chunks
    
    def _create_vectors(self, doc_id: str, chunks: List[DocumentChunk]):
        """Create TF-IDF vectors for document chunks"""
        chunk_texts = [chunk.text for chunk in chunks]
        
        vectorizer = TfidfVectorizer(
            stop_words='english',
            max_features=5000,
            ngram_range=(1, 2)
        )
        
        try:
            vectors = vectorizer.fit_transform(chunk_texts)
            self.vectorizers[doc_id] = vectorizer
            self.chunk_vectors[doc_id] = vectors
        except Exception as e:
            logger.error(f"Error creating vectors for document {doc_id}: {e}")
    
    def retrieve_relevant_chunks(self, doc_id: str, query: str, top_k: int = 3) -> List[Tuple[DocumentChunk, float]]:
        """Retrieve most relevant chunks for a query"""
        logger.info(f"Retrieving chunks for doc_id: {doc_id}, query: '{query}'")
        
        if doc_id not in self.chunks or doc_id not in self.vectorizers:
            logger.warning(f"Document {doc_id} not found in chunks or vectorizers")
            logger.info(f"Available documents: {list(self.chunks.keys())}")
            return []
        
        try:
            # Vectorize query
            vectorizer = self.vectorizers[doc_id]
            query_vector = vectorizer.transform([query])
            
            # Calculate similarities
            chunk_vectors = self.chunk_vectors[doc_id]
            similarities = cosine_similarity(query_vector, chunk_vectors)[0]
            
            logger.info(f"Similarity scores: {similarities}")
            logger.info(f"Max similarity: {max(similarities) if len(similarities) > 0 else 'No chunks'}")
            
            # Get top-k most similar chunks - lower threshold for better retrieval
            top_indices = np.argsort(similarities)[-top_k:][::-1]
            
            results = []
            for idx in top_indices:
                if similarities[idx] > 0.05:  # Lower minimum similarity threshold
                    chunk = self.chunks[doc_id][idx]
                    results.append((chunk, similarities[idx]))
                    logger.info(f"Selected chunk {idx} with similarity {similarities[idx]}")
            
            # If no chunks meet threshold but we have chunks, return the best one anyway
            if not results and len(similarities) > 0:
                best_idx = np.argmax(similarities)
                chunk = self.chunks[doc_id][best_idx]
                results.append((chunk, similarities[best_idx]))
                logger.info(f"No chunks met threshold, returning best chunk {best_idx} with similarity {similarities[best_idx]}")
            
            logger.info(f"Returning {len(results)} chunks")
            return results
        except Exception as e:
            logger.error(f"Error retrieving chunks: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def get_document_info(self, doc_id: str) -> Optional[Dict[str, Any]]:
        """Get document metadata"""
        return self.documents.get(doc_id)
    
    def list_documents(self) -> List[Dict[str, Any]]:
        """List all stored documents"""
        return [
            {
                "doc_id": doc_id,
                "filename": doc_info["filename"],
                "created_at": doc_info["created_at"],
                "content_length": doc_info["content_length"],
                "chunk_count": len(self.chunks.get(doc_id, []))
            }
            for doc_id, doc_info in self.documents.items()
        ]

class RAGSystem:
    """RAG system for document-based question answering"""
    
    def __init__(self, groq_api_key: str):
        self.groq_client = Groq(api_key=groq_api_key)
        self.document_store = DocumentStore()
        self.model_name = "llama-3.1-8b-instant"  # Updated to current Groq model
        self.initialized = False
    
    async def initialize(self, user_id: str = None):
        """Initialize RAG system and load documents from database"""
        if not self.initialized:
            try:
                await initialize_document_database()
                await self.document_store.load_from_database(user_id)
                self.initialized = True
                logger.info("RAG system initialized with database documents")
            except Exception as e:
                logger.warning(f"Failed to initialize from database: {e}")
                self.initialized = True  # Still allow operation without database
        
    async def add_document(self, content: str, filename: str, doc_id: str = None, user_id: str = None) -> str:
        """Add a document to the RAG system"""
        if not doc_id:
            doc_id = str(uuid.uuid4())
        
        # Ensure system is initialized
        await self.initialize(user_id)
        
        # Add to document store (with database persistence)
        await self.document_store.add_document(
            doc_id=doc_id,
            content=content,
            filename=filename,
            metadata={"upload_time": datetime.now().isoformat()},
            user_id=user_id
        )
        
        return doc_id
    
    async def ask_question(self, doc_id: str, question: str, context_chunks: int = 3, user_id: str = None) -> Dict[str, Any]:
        """Ask a question about a specific document"""
        
        # Ensure system is initialized
        await self.initialize(user_id)
        
        # Check if document exists
        doc_info = self.document_store.get_document_info(doc_id)
        if not doc_info:
            return {
                "answer": "Document not found. Please upload a document first.",
                "source": "system",
                "confidence": 0.0,
                "relevant_chunks": []
            }
        
        # For general questions like "what is the document about", use broader retrieval
        expanded_query = question
        if any(phrase in question.lower() for phrase in ["what is", "about", "document about", "summary", "main topic"]):
            # Add document filename and key terms for broader matching
            expanded_query = f"{question} {doc_info['filename']} content summary main topic"
            logger.info(f"Expanded general query: {expanded_query}")
        
        # Retrieve relevant chunks
        relevant_chunks = self.document_store.retrieve_relevant_chunks(
            doc_id=doc_id,
            query=expanded_query,
            top_k=context_chunks
        )
        
        # If no relevant chunks found, try with the original question
        if not relevant_chunks and expanded_query != question:
            logger.info("Retrying with original question")
            relevant_chunks = self.document_store.retrieve_relevant_chunks(
                doc_id=doc_id,
                query=question,
                top_k=context_chunks
            )
        
        # If still no chunks, try to get any chunks from the document
        if not relevant_chunks:
            logger.warning("No relevant chunks found, trying to get first few chunks")
            if doc_id in self.document_store.chunks and self.document_store.chunks[doc_id]:
                # Return first few chunks for general questions
                first_chunks = self.document_store.chunks[doc_id][:context_chunks]
                relevant_chunks = [(chunk, 0.1) for chunk in first_chunks]
                logger.info(f"Using first {len(relevant_chunks)} chunks as fallback")
        
        if not relevant_chunks:
            return {
                "answer": "I couldn't find relevant information in the document to answer your question.",
                "source": "retrieval_failure",
                "confidence": 0.0,
                "relevant_chunks": []
            }
        
        # Prepare context from retrieved chunks
        context_text = "\n\n".join([chunk.text for chunk, _ in relevant_chunks])
        
        # Create prompt for Groq
        prompt = self._create_rag_prompt(question, context_text, doc_info["filename"])
        
        try:
            # Call Groq API
            response = await self._call_groq(prompt)
            
            # Extract confidence score (simple heuristic)
            confidence = self._calculate_confidence(response, relevant_chunks)
            
            return {
                "answer": response,
                "source": "document_analysis",
                "confidence": confidence,
                "relevant_chunks": [
                    {
                        "text": chunk.text,
                        "chunk_id": chunk.chunk_id,
                        "similarity_score": float(score),
                        "start_pos": chunk.start_pos,
                        "end_pos": chunk.end_pos
                    }
                    for chunk, score in relevant_chunks
                ],
                "document_filename": doc_info["filename"]
            }
            
        except Exception as e:
            logger.error(f"Error in RAG question answering: {e}")
            return {
                "answer": "I encountered an error while processing your question. Please try again.",
                "source": "error",
                "confidence": 0.0,
                "relevant_chunks": []
            }
    
    def _create_rag_prompt(self, question: str, context: str, filename: str) -> str:
        """Create a prompt for RAG-based question answering"""
        
        # Determine if this is a general question about the document
        is_general_question = any(phrase in question.lower() for phrase in 
                                ["what is", "about", "document about", "summary", "main topic", "content"])
        
        if is_general_question:
            prompt = f"""You are an AI assistant that answers questions based solely on the provided document content. 

The user is asking about the general content or topic of the document. Based on the document context provided below, give a comprehensive answer about what the document is about, its main topics, and key information.

FORMATTING REQUIREMENTS:
- Use simple, clean formatting without any special characters like asterisks or markdown
- Start each main point on a new line
- Use simple bullet points with dashes (-)
- Use numbered lists with simple numbers (1. 2. 3.)
- Put each bullet point on its own line
- Use clear section headings without formatting characters
- Make the response easy to read with proper line breaks

DOCUMENT: {filename}

DOCUMENT CONTEXT:
{context}

QUESTION: {question}

Please provide a clean, well-structured answer about what this document covers. Format it like this example:

Document Overview:
- Title: [document title]
- Author: [author name]
- Date: [date]

Main Topics:
1. [First main topic]
   - [Supporting detail]
   - [Supporting detail]
2. [Second main topic]
   - [Supporting detail]
   - [Supporting detail]

Key Points:
- [Key point 1]
- [Key point 2]
- [Key point 3]

CRITICAL FORMATTING RULES:
- Each numbered item (1., 2., 3.) must be on its own separate line
- Each bullet point (-) must be on its own separate line  
- Add blank lines between main sections
- Never put multiple points on the same line

Please format your answer clearly without any asterisks, bold formatting, or special characters:"""
        else:
            prompt = f"""You are an AI assistant that answers questions based solely on the provided document content. 

IMPORTANT INSTRUCTIONS:
1. Only answer based on the information provided in the DOCUMENT CONTEXT below
2. If the answer is not in the document context, say "This information is not included in the document"
3. Be precise and cite specific parts of the document when possible
4. Do not use external knowledge or make assumptions beyond what's in the document
5. If you're unsure, clearly state your uncertainty

FORMATTING GUIDELINES:
- Use simple, clean formatting without asterisks, bold formatting, or special characters
- Start each main point on a new line
- Use simple dashes (-) for bullet points
- Use numbered lists with simple numbers (1. 2. 3.)
- Put each point on its own line for easy reading
- Keep responses well-structured with proper line breaks
- Avoid long paragraphs when possible

CRITICAL FORMATTING RULES:
- Each numbered item (1., 2., 3.) must be on its own separate line
- Each bullet point (-) must be on its own separate line  
- Add blank lines between main sections
- Never put multiple points on the same line

DOCUMENT: {filename}

DOCUMENT CONTEXT:
{context}

QUESTION: {question}

ANSWER (format with clean structure, proper line breaks, and simple formatting based only on the document context above):"""

        return prompt
    
    async def _call_groq(self, prompt: str) -> str:
        """Call Groq API for completion"""
        try:
            response = self.groq_client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a helpful document analysis assistant. Answer questions based only on the provided document context. Use clean, simple formatting with dashes for bullet points and numbers for lists. Avoid asterisks, bold text, or markdown formatting. Put each point on a new line for readability. Never use external knowledge."
                    },
                    {
                        "role": "user", 
                        "content": prompt
                    }
                ],
                temperature=0.1,  # Low temperature for consistency
                max_tokens=1024,
                top_p=0.8
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            logger.error(f"Groq API error: {e}")
            raise e
    
    def _calculate_confidence(self, response: str, relevant_chunks: List[Tuple[DocumentChunk, float]]) -> float:
        """Calculate confidence score for the response"""
        # Simple heuristic based on similarity scores and response indicators
        if "not included in the document" in response.lower():
            return 0.1
        
        if not relevant_chunks:
            return 0.0
            
        # Average similarity score of retrieved chunks
        avg_similarity = sum(score for _, score in relevant_chunks) / len(relevant_chunks)
        
        # Adjust based on response length and certainty indicators
        certainty_indicators = ["according to the document", "the document states", "as mentioned", "specifically"]
        uncertainty_indicators = ["might", "possibly", "unclear", "not certain"]
        
        certainty_boost = sum(1 for indicator in certainty_indicators if indicator in response.lower()) * 0.1
        uncertainty_penalty = sum(1 for indicator in uncertainty_indicators if indicator in response.lower()) * 0.1
        
        confidence = min(1.0, max(0.0, avg_similarity + certainty_boost - uncertainty_penalty))
        
        return round(confidence, 2)
    
    async def summarize_document(self, doc_id: str, summary_type: str = "comprehensive") -> Dict[str, Any]:
        """Generate a summary of the entire document"""
        doc_info = self.document_store.get_document_info(doc_id)
        if not doc_info:
            return {"error": "Document not found"}
        
        # For summarization, we use the full document content
        content = doc_info["content"]
        
        # Create summarization prompt
        if summary_type == "brief":
            prompt = f"""Provide a brief summary (2-3 sentences) of the following document:

DOCUMENT: {doc_info['filename']}

CONTENT:
{content[:4000]}  # Limit content to avoid token limits

BRIEF SUMMARY:"""
        
        elif summary_type == "key_points":
            prompt = f"""Extract the key points from the following document as a bulleted list:

DOCUMENT: {doc_info['filename']}

CONTENT:
{content[:4000]}

KEY POINTS:"""
        
        else:  # comprehensive
            prompt = f"""Provide a comprehensive summary of the following document, including main topics, key findings, and important details:

DOCUMENT: {doc_info['filename']}

CONTENT:
{content[:4000]}

COMPREHENSIVE SUMMARY:"""
        
        try:
            summary = await self._call_groq(prompt)
            return {
                "summary": summary,
                "document_filename": doc_info["filename"],
                "summary_type": summary_type,
                "generated_at": datetime.now().isoformat()
            }
        except Exception as e:
            logger.error(f"Error generating summary: {e}")
            return {"error": f"Failed to generate summary: {str(e)}"}
    
    async def list_documents(self) -> List[Dict[str, Any]]:
        """List all documents in the RAG system"""
        return self.document_store.list_documents()
    
    async def get_document_info(self, doc_id: str) -> Optional[Dict[str, Any]]:
        """Get information about a specific document"""
        return self.document_store.get_document_info(doc_id)

# Global RAG system instance
rag_system = None

def get_rag_system() -> RAGSystem:
    """Get or create RAG system instance"""
    global rag_system
    if rag_system is None:
        # Try to get API key from different sources
        groq_api_key = os.getenv("GROQ_API_KEY")
        
        # If not found, try importing from config
        if not groq_api_key:
            try:
                from app.core.config import settings
                groq_api_key = getattr(settings, 'GROQ_API_KEY', None)
            except Exception:
                pass
                
        if not groq_api_key:
            raise ValueError("GROQ_API_KEY environment variable is required")
            
        rag_system = RAGSystem(groq_api_key)
    return rag_system

async def initialize_rag_system():
    """Initialize the RAG system"""
    get_rag_system()
    logger.info("RAG system initialized")