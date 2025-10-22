"""
Document Processing API - Handles PDF, text, and document analysis
"""

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, Form
from fastapi.responses import JSONResponse
from typing import List, Optional, Dict, Any
import os
import tempfile
import uuid
from datetime import datetime
import json
import aiofiles
import PyPDF2
import docx2txt
from groq import Groq

from app.core.config import settings
from app.models.base import BaseDocument
from app.services.ai_service import AIService
from app.services.rag_service import get_rag_system, RAGSystem

router = APIRouter()

# Document models
class DocumentAnalysisRequest(BaseDocument):
    content: str
    summary_type: str = "detailed"
    max_length: Optional[int] = None
    focus_areas: Optional[List[str]] = None

class TaskExtractionRequest(BaseDocument):
    content: str
    context: Optional[str] = None
    prioritization: bool = True

class DocumentUploadResponse(BaseDocument):
    id: str
    filename: str
    file_type: str
    file_size: int
    uploaded_at: datetime
    analysis: Dict[str, Any]
    extracted_text: str
    tasks: Optional[List[Dict[str, Any]]] = None

class SummaryResponse(BaseDocument):
    summary: str
    key_points: List[str]

# RAG-specific models
class DocumentQuestionRequest(BaseDocument):
    question: str
    context_chunks: int = 3

class DocumentQuestionResponse(BaseDocument):
    answer: str
    source: str
    confidence: float
    relevant_chunks: List[Dict[str, Any]]
    document_filename: Optional[str] = None

class DocumentChatRequest(BaseDocument):
    message: str
    doc_id: str
    context_chunks: int = 3

class DocumentListResponse(BaseDocument):
    documents: List[Dict[str, Any]]
    action_items: List[str]
    reading_time: int

class TaskExtractionResponse(BaseDocument):
    tasks: List[Dict[str, Any]]
    categories: List[str]
    total_estimated_time: int

class EmailAnalysisResponse(BaseDocument):
    summary: str
    action_items: List[str]
    urgency: str
    category: str
    suggested_response: Optional[str] = None
    follow_up_date: Optional[str] = None

class StudyNotesResponse(BaseDocument):
    notes: str
    flashcards: Optional[List[Dict[str, str]]] = None
    outline: Optional[List[Dict[str, Any]]] = None

# File processing utilities
async def extract_text_from_file(file: UploadFile) -> tuple[str, Dict[str, Any]]:
    """Extract text from various file formats"""
    text = ""
    metadata = {"word_count": 0, "page_count": 0}
    
    # Create temporary file
    with tempfile.NamedTemporaryFile(delete=False, suffix=f".{file.filename.split('.')[-1]}") as temp_file:
        content = await file.read()
        temp_file.write(content)
        temp_file_path = temp_file.name
    
    try:
        if file.content_type == "application/pdf":
            # Extract from PDF
            with open(temp_file_path, 'rb') as pdf_file:
                pdf_reader = PyPDF2.PdfReader(pdf_file)
                metadata["page_count"] = len(pdf_reader.pages)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
                    
        elif file.content_type in ["application/vnd.openxmlformats-officedocument.wordprocessingml.document"]:
            # Extract from DOCX
            text = docx2txt.process(temp_file_path)
            
        elif file.content_type == "text/plain":
            # Plain text file
            with open(temp_file_path, 'r', encoding='utf-8') as txt_file:
                text = txt_file.read()
        else:
            raise HTTPException(status_code=400, detail="Unsupported file format")
            
        # Calculate metadata
        metadata["word_count"] = len(text.split())
        metadata["language"] = "en"  # Could use language detection library
        
        return text, metadata
        
    finally:
        # Clean up temporary file
        os.unlink(temp_file_path)

async def analyze_document_with_ai(text: str, filename: str) -> Dict[str, Any]:
    """Analyze document content using AI"""
    ai_service = AIService()
    
    # Generate comprehensive analysis
    analysis_prompt = f"""
    Analyze the following document titled "{filename}":

    {text[:4000]}  # Limit text to avoid token limits

    Provide a comprehensive analysis including:
    1. A clear summary (2-3 paragraphs)
    2. Key points (5-10 bullet points)
    3. Action items or tasks mentioned
    4. Main topics/themes
    5. Estimated reading time in minutes
    6. Difficulty level (easy/medium/hard)

    Return the response in JSON format with keys: summary, key_points, action_items, topics, estimated_read_time, difficulty
    """
    
    try:
        response = await ai_service.generate_response(analysis_prompt)
        
        # Parse AI response (assuming it returns JSON)
        try:
            analysis = json.loads(response)
        except json.JSONDecodeError:
            # Fallback parsing if AI doesn't return proper JSON
            analysis = {
                "summary": response[:500] + "..." if len(response) > 500 else response,
                "key_points": [],
                "action_items": [],
                "topics": [],
                "estimated_read_time": max(1, len(text.split()) // 200),  # ~200 words per minute
                "difficulty": "medium"
            }
        
        analysis["word_count"] = len(text.split())
        return analysis
        
    except Exception as e:
        # Fallback analysis
        word_count = len(text.split())
        return {
            "summary": f"Document contains {word_count} words. AI analysis temporarily unavailable.",
            "key_points": [],
            "action_items": [],
            "topics": [],
            "estimated_read_time": max(1, word_count // 200),
            "word_count": word_count,
            "difficulty": "medium"
        }

async def extract_tasks_from_text(text: str, context: Optional[str] = None) -> Dict[str, Any]:
    """Extract actionable tasks from text"""
    ai_service = AIService()
    
    task_prompt = f"""
    Extract actionable tasks and to-do items from the following text:
    
    {text[:2000]}
    
    Context: {context or "General document"}
    
    For each task, provide:
    1. Title (clear, concise)
    2. Description (brief explanation)
    3. Priority (low/medium/high)
    4. Estimated duration in minutes
    5. Category (if applicable)
    6. Due date (if mentioned)
    
    Return as JSON with array of tasks and summary of categories and total time.
    """
    
    try:
        response = await ai_service.generate_response(task_prompt)
        
        try:
            result = json.loads(response)
        except json.JSONDecodeError:
            # Fallback task extraction
            result = {
                "tasks": [],
                "categories": ["general"],
                "total_estimated_time": 0
            }
        
        return result
        
    except Exception:
        return {
            "tasks": [],
            "categories": [],
            "total_estimated_time": 0
        }

@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    options: str = Form("{}")
):
    """Upload and analyze a document"""
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")
    
    # Parse options
    try:
        upload_options = json.loads(options) if options != "{}" else {}
    except json.JSONDecodeError:
        upload_options = {}
    
    # Validate file size (50MB limit)
    if file.size and file.size > 50 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File too large (max 50MB)")
    
    try:
        # Extract text from file
        extracted_text, metadata = await extract_text_from_file(file)
        
        if not extracted_text.strip():
            raise HTTPException(status_code=400, detail="No text could be extracted from the file")
        
        # Analyze document
        analysis = await analyze_document_with_ai(extracted_text, file.filename)
        
        # Extract tasks if requested
        tasks = None
        if upload_options.get("extract_tasks", True):
            task_result = await extract_tasks_from_text(extracted_text)
            tasks = task_result.get("tasks", [])
        
        # Generate unique document ID
        doc_id = str(uuid.uuid4())
        
        # Add document to RAG system (for now, use a default user_id since auth is not fully implemented)
        user_id = "default_user"  # TODO: Replace with actual user authentication
        rag_system = get_rag_system()
        await rag_system.add_document(
            content=extracted_text,
            filename=file.filename,
            doc_id=doc_id,
            user_id=user_id
        )
        
        # Prepare response
        response_data = {
            "id": doc_id,
            "filename": file.filename,
            "file_type": file.content_type or "unknown",
            "file_size": file.size or 0,
            "uploaded_at": datetime.now(),
            "analysis": analysis,
            "extracted_text": extracted_text,
            "tasks": tasks
        }
        
        # TODO: Store document in database
        # await document_service.save_document(response_data, current_user.id)
        
        return DocumentUploadResponse(**response_data)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Document processing failed: {str(e)}")

@router.post("/summarize", response_model=SummaryResponse)
async def generate_summary(
    request: DocumentAnalysisRequest,
    current_user: User = Depends(get_current_user)
):
    """Generate custom summary from text content"""
    ai_service = AIService()
    
    # Build summary prompt based on type
    type_prompts = {
        "brief": "Provide a brief 2-3 sentence summary",
        "detailed": "Provide a detailed 1-2 paragraph summary with key insights",
        "bullet_points": "Summarize as bullet points of main ideas",
        "academic": "Provide an academic-style abstract with methodology and conclusions"
    }
    
    base_prompt = type_prompts.get(request.summary_type, type_prompts["detailed"])
    
    prompt = f"""
    {base_prompt} of the following content:
    
    {request.content[:3000]}
    
    Focus areas: {', '.join(request.focus_areas) if request.focus_areas else 'General overview'}
    Maximum length: {request.max_length or 'No limit'}
    
    Also extract:
    1. Key points (5-8 main ideas)
    2. Action items (specific tasks or next steps)
    
    Return as JSON with keys: summary, key_points, action_items
    """
    
    try:
        response = await ai_service.generate_response(prompt)
        
        try:
            result = json.loads(response)
        except json.JSONDecodeError:
            result = {
                "summary": response[:1000] if len(response) > 1000 else response,
                "key_points": [],
                "action_items": []
            }
        
        # Calculate reading time
        word_count = len(request.content.split())
        reading_time = max(1, word_count // 200)  # 200 words per minute
        
        return SummaryResponse(
            summary=result.get("summary", ""),
            key_points=result.get("key_points", []),
            action_items=result.get("action_items", []),
            reading_time=reading_time
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Summary generation failed: {str(e)}")

@router.post("/extract-tasks", response_model=TaskExtractionResponse)
async def extract_tasks(
    request: TaskExtractionRequest,
    current_user: User = Depends(get_current_user)
):
    """Extract tasks and to-do items from content"""
    try:
        result = await extract_tasks_from_text(request.content, request.context)
        
        return TaskExtractionResponse(**result)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Task extraction failed: {str(e)}")

@router.post("/analyze-email", response_model=EmailAnalysisResponse)
async def analyze_email(
    email_data: Dict[str, Any],
    current_user: User = Depends(get_current_user)
):
    """Analyze email content for summary and action items"""
    content = email_data.get("content", "")
    headers = email_data.get("headers", {})
    
    ai_service = AIService()
    
    prompt = f"""
    Analyze this email:
    
    From: {headers.get('from', 'Unknown')}
    Subject: {headers.get('subject', 'No Subject')}
    
    Content:
    {content[:2000]}
    
    Provide:
    1. Summary (2-3 sentences)
    2. Action items required
    3. Urgency level (low/medium/high)
    4. Email category (meeting, project, personal, etc.)
    5. Suggested response (if appropriate)
    6. Follow-up date (if needed)
    
    Return as JSON format.
    """
    
    try:
        response = await ai_service.generate_response(prompt)
        
        try:
            result = json.loads(response)
        except json.JSONDecodeError:
            result = {
                "summary": "Email analysis temporarily unavailable",
                "action_items": [],
                "urgency": "medium",
                "category": "general"
            }
        
        return EmailAnalysisResponse(**result)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Email analysis failed: {str(e)}")

@router.get("/history")
async def get_document_history(
    current_user: User = Depends(get_current_user)
):
    """Get document analysis history for the user"""
    # TODO: Implement database retrieval
    # documents = await document_service.get_user_documents(current_user.id)
    
    # Placeholder return
    return []

@router.delete("/{document_id}")
async def delete_document(
    document_id: str,
    current_user: User = Depends(get_current_user)
):
    """Delete a document analysis"""
    # TODO: Implement document deletion
    # await document_service.delete_document(document_id, current_user.id)
    
    return {"message": "Document deleted successfully"}

@router.post("/generate-notes", response_model=StudyNotesResponse)
async def generate_study_notes(
    request: Dict[str, Any],
    current_user: User = Depends(get_current_user)
):
    """Generate study notes from content"""
    content = request.get("content", "")
    options = request.get("options", {})
    
    style = options.get("style", "outline")
    difficulty = options.get("difficulty", "intermediate")
    subject = options.get("subject", "general")
    
    ai_service = AIService()
    
    style_prompts = {
        "outline": "Create a detailed outline with main topics and subtopics",
        "flashcards": "Create question-answer flashcards for key concepts",
        "mind_map": "Create a mind map structure showing relationships between concepts",
        "summary": "Create comprehensive study summary with examples"
    }
    
    prompt = f"""
    Create {style} study notes for {difficulty} level students studying {subject}:
    
    {content[:2500]}
    
    {style_prompts.get(style, style_prompts["outline"])}
    
    Include key concepts, definitions, and examples where appropriate.
    Return as JSON format with appropriate structure.
    """
    
    try:
        response = await ai_service.generate_response(prompt)
        
        try:
            result = json.loads(response)
        except json.JSONDecodeError:
            result = {
                "notes": response,
                "flashcards": [],
                "outline": []
            }
        
        return StudyNotesResponse(**result)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Study notes generation failed: {str(e)}")

# RAG System Endpoints

@router.post("/ask/{doc_id}", response_model=DocumentQuestionResponse)
async def ask_document_question(
    doc_id: str,
    request: DocumentQuestionRequest
):
    """Ask a question about a specific document using RAG"""
    try:
        user_id = "default_user"  # TODO: Replace with actual user authentication
        rag_system = get_rag_system()
        result = await rag_system.ask_question(
            doc_id=doc_id,
            question=request.question,
            context_chunks=request.context_chunks,
            user_id=user_id
        )
        
        return DocumentQuestionResponse(**result)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing question: {str(e)}")

@router.post("/chat/{doc_id}")
async def chat_with_document(
    doc_id: str,
    request: DocumentChatRequest
):
    """Interactive chat with a document using RAG"""
    try:
        user_id = "default_user"  # TODO: Replace with actual user authentication
        rag_system = get_rag_system()
        result = await rag_system.ask_question(
            doc_id=doc_id,
            question=request.message,
            context_chunks=request.context_chunks,
            user_id=user_id
        )
        
        return {
            "response": result["answer"],
            "confidence": result["confidence"],
            "source_chunks": len(result["relevant_chunks"]),
            "document_filename": result.get("document_filename"),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat error: {str(e)}")

@router.get("/rag/list", response_model=DocumentListResponse)
async def list_rag_documents():
    """List all documents available in the RAG system"""
    try:
        user_id = "default_user"  # TODO: Replace with actual user authentication
        rag_system = get_rag_system()
        # Initialize with user_id to load user-specific documents
        await rag_system.initialize(user_id)
        documents = rag_system.document_store.list_documents()
        
        return DocumentListResponse(documents=documents)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing documents: {str(e)}")

@router.post("/rag/summarize/{doc_id}")
async def summarize_document_rag(
    doc_id: str,
    summary_type: str = "comprehensive"
):
    """Generate a summary of a document using RAG"""
    try:
        user_id = "default_user"  # TODO: Replace with actual user authentication
        rag_system = get_rag_system()
        await rag_system.initialize(user_id)
        result = await rag_system.summarize_document(
            doc_id=doc_id,
            summary_type=summary_type
        )
        
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating summary: {str(e)}")

@router.get("/rag/document/{doc_id}/info")
async def get_document_info(
    doc_id: str
):
    """Get information about a specific document in the RAG system"""
    try:
        user_id = "default_user"  # TODO: Replace with actual user authentication
        rag_system = get_rag_system()
        await rag_system.initialize(user_id)
        doc_info = rag_system.document_store.get_document_info(doc_id)
        
        if not doc_info:
            raise HTTPException(status_code=404, detail="Document not found")
        
        # Get chunk information
        chunks = rag_system.document_store.chunks.get(doc_id, [])
        
        return {
            "doc_id": doc_id,
            "filename": doc_info["filename"],
            "created_at": doc_info["created_at"],
            "content_length": doc_info["content_length"],
            "chunk_count": len(chunks),
            "metadata": doc_info.get("metadata", {}),
            "chunks": [chunk.to_dict() for chunk in chunks[:5]]  # First 5 chunks as preview
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting document info: {str(e)}")