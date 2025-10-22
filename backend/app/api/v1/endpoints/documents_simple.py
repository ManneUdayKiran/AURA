"""
Simplified Document Processing API for RAG System
"""

from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from fastapi.responses import JSONResponse
from typing import Dict, Any, Optional
import os
import tempfile
import uuid
from datetime import datetime
import json
import PyPDF2
import docx2txt
import requests
from bs4 import BeautifulSoup
import re
from pydantic import BaseModel

from app.services.rag_service import get_rag_system

router = APIRouter()

# Response models
class DocumentUploadResponse(BaseModel):
    id: str
    filename: str
    fileType: str
    fileSize: int
    uploadedAt: datetime
    message: str
    extractedText: str
    analysis: dict

class QuestionRequest(BaseModel):
    question: str
    context_chunks: int = 3

class QuestionResponse(BaseModel):
    answer: str
    source: str
    confidence: float
    relevant_chunks: list
    document_filename: Optional[str] = None

class UrlRequest(BaseModel):
    url: str

async def extract_text_from_file(file: UploadFile) -> str:
    """Extract text from uploaded file"""
    try:
        content = await file.read()
        
        if file.filename.lower().endswith('.pdf'):
            with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
                tmp_file.write(content)
                tmp_file_path = tmp_file.name
            
            try:
                with open(tmp_file_path, 'rb') as pdf_file:
                    reader = PyPDF2.PdfReader(pdf_file)
                    text = ""
                    for page in reader.pages:
                        text += page.extract_text() + "\n"
                return text.strip()
            finally:
                os.unlink(tmp_file_path)
                
        elif file.filename.lower().endswith(('.docx', '.doc')):
            with tempfile.NamedTemporaryFile(delete=False, suffix='.docx') as tmp_file:
                tmp_file.write(content)
                tmp_file_path = tmp_file.name
            
            try:
                text = docx2txt.process(tmp_file_path)
                return text.strip()
            finally:
                os.unlink(tmp_file_path)
                
        elif file.filename.lower().endswith('.txt'):
            return content.decode('utf-8').strip()
            
        else:
            raise HTTPException(status_code=400, detail=f"Unsupported file type: {file.filename}")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error extracting text from file: {str(e)}")

async def extract_text_from_url(url: str) -> tuple[str, str]:
    """Extract text content from a URL"""
    try:
        # Import here to avoid import errors if not installed
        import requests
        from bs4 import BeautifulSoup
        import re
        
        # Add headers to mimic a real browser
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        # Fetch the URL
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        
        # Parse HTML content
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style", "nav", "header", "footer", "aside"]):
            script.decompose()
        
        # Try to get title
        title = soup.find('title')
        title_text = title.get_text().strip() if title else "Web Content"
        
        # Extract main content - prioritize article, main, or body content
        content_selectors = [
            'article', 'main', '[role="main"]', '.content', '.post-content', 
            '.entry-content', '.article-content', '.story-body', 'body'
        ]
        
        text_content = ""
        for selector in content_selectors:
            elements = soup.select(selector)
            if elements:
                for element in elements:
                    text_content += element.get_text(separator=' ', strip=True) + "\n"
                break
        
        if not text_content:
            # Fallback: get all text from body
            text_content = soup.get_text(separator=' ', strip=True)
        
        # Clean up the text
        text_content = re.sub(r'\s+', ' ', text_content).strip()
        
        # Generate filename from URL and title
        from urllib.parse import urlparse
        domain = urlparse(url).netloc
        filename = f"{title_text} - {domain}.url"
        
        return text_content, filename
        
    except ImportError:
        raise HTTPException(
            status_code=500, 
            detail="URL processing requires 'requests' and 'beautifulsoup4' packages. Please install them: pip install requests beautifulsoup4"
        )
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=400, detail=f"Failed to fetch URL: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing URL content: {str(e)}")

@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    options: str = Form("{}")
):
    """Upload and process a document for RAG"""
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")
    
    try:
        print(f"Processing file: {file.filename}")
        
        # Extract text from the file
        text_content = await extract_text_from_file(file)
        print(f"Extracted text length: {len(text_content)}")
        
        if not text_content:
            raise HTTPException(status_code=400, detail="No text content found in the file")
        
        print("Getting RAG system...")
        # Get RAG system and add document
        rag_system = get_rag_system()
        print("RAG system obtained, adding document...")
        
        doc_id = await rag_system.add_document(
            content=text_content,
            filename=file.filename
        )
        print(f"Document added with ID: {doc_id}")
        
        # Calculate word count
        word_count = len(text_content.split())
        
        return DocumentUploadResponse(
            id=doc_id,
            filename=file.filename,
            fileType=file.content_type or "application/octet-stream",
            fileSize=len(text_content),
            uploadedAt=datetime.now(),
            message="Document uploaded and processed successfully",
            extractedText=text_content[:500] + "..." if len(text_content) > 500 else text_content,
            analysis={
                "summary": f"Document '{file.filename}' has been successfully uploaded and processed for RAG-based question answering.",
                "keyPoints": ["Document ready for RAG queries", "Text extracted successfully", "Available for chat interface"],
                "actionItems": [],
                "topics": ["Document Processing", "RAG System"],
                "difficulty": "medium",
                "estimatedReadTime": max(1, word_count // 200),  # Rough estimate: 200 words per minute
                "wordCount": word_count
            }
        )
        
    except Exception as e:
        print(f"Error in upload_document: {str(e)}")
        print(f"Error type: {type(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error processing document: {str(e)}")

@router.post("/ask/{doc_id}", response_model=QuestionResponse)
async def ask_document_question(
    doc_id: str,
    question_data: QuestionRequest
):
    """Ask a question about a specific document"""
    try:
        print(f"Asking question about doc {doc_id}: {question_data.question}")
        rag_system = get_rag_system()
        result = await rag_system.ask_question(
            doc_id=doc_id,
            question=question_data.question,
            context_chunks=question_data.context_chunks
        )
        
        print(f"RAG result: {result}")
        return QuestionResponse(**result)
        
    except Exception as e:
        print(f"Error in ask_document_question: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error processing question: {str(e)}")

@router.post("/chat/{doc_id}")
async def chat_with_document(
    doc_id: str,
    message_data: dict
):
    """Chat with a document using RAG"""
    try:
        print(f"Chat with doc {doc_id}: {message_data}")
        rag_system = get_rag_system()
        result = await rag_system.ask_question(
            doc_id=doc_id,
            question=message_data.get("message", ""),
            context_chunks=message_data.get("context_chunks", 3)
        )
        
        print(f"Chat RAG result: {result}")
        return {
            "response": result["answer"],
            "confidence": result["confidence"],
            "source_chunks": len(result["relevant_chunks"]),
            "document_filename": result.get("document_filename"),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error in chat: {str(e)}")

@router.get("/rag/list")
async def list_rag_documents():
    """List all documents in RAG system"""
    try:
        rag_system = get_rag_system()
        documents = await rag_system.list_documents()
        return {"documents": documents}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing documents: {str(e)}")

@router.post("/process-url", response_model=DocumentUploadResponse)
async def process_url(url_data: UrlRequest):
    """Process content from a URL and add to RAG system"""
    try:
        print(f"Processing URL: {url_data.url}")
        
        # Extract content from URL
        text_content, filename = await extract_text_from_url(url_data.url)
        print(f"Extracted text length: {len(text_content)}")
        
        if not text_content or len(text_content.strip()) < 50:
            raise HTTPException(status_code=400, detail="No meaningful content found at the URL")
        
        print("Getting RAG system...")
        # Get RAG system and add document
        rag_system = get_rag_system()
        print("RAG system obtained, adding URL content...")
        
        doc_id = await rag_system.add_document(
            content=text_content,
            filename=filename
        )
        print(f"URL content added with ID: {doc_id}")
        
        # Calculate word count
        word_count = len(text_content.split())
        
        return DocumentUploadResponse(
            id=doc_id,
            filename=filename,
            fileType="text/html",
            fileSize=len(text_content),
            uploadedAt=datetime.now(),
            message=f"URL content processed successfully from {url_data.url}",
            extractedText=text_content[:500] + "..." if len(text_content) > 500 else text_content,
            analysis={
                "summary": f"Content from '{url_data.url}' has been successfully processed and is ready for RAG-based question answering.",
                "keyPoints": ["URL content processed", "Text extracted successfully", "Available for chat interface"],
                "actionItems": [],
                "topics": ["Web Content", "RAG System", "URL Processing"],
                "difficulty": "medium",
                "estimatedReadTime": max(1, word_count // 200),
                "wordCount": word_count
            }
        )
        
    except Exception as e:
        print(f"Error in process_url: {str(e)}")
        print(f"Error type: {type(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error processing URL: {str(e)}")

@router.get("/rag/document/{doc_id}/info")
async def get_document_info(doc_id: str):
    """Get document information from RAG system"""
    try:
        rag_system = get_rag_system()
        doc_info = await rag_system.get_document_info(doc_id)
        return doc_info
        
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Document not found: {str(e)}")