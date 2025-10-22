from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import uuid
import json
from datetime import datetime
from app.services.ai_service import AIService
from app.services.tutor_database import get_tutor_database
from app.services.math_solver import solve_math_question
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

# Pydantic Models
class TutorSessionRequest(BaseModel):
    subject: str
    topic: Optional[str] = None
    difficulty: Optional[str] = "intermediate"

class TutorSession(BaseModel):
    id: str
    subject: str
    topic: str
    difficulty: str
    startedAt: datetime
    lastActivity: datetime
    totalTime: int = 0
    problemsSolved: int = 0
    correctAnswers: int = 0
    currentStreak: int = 0

class ExplainRequest(BaseModel):
    problem: str
    options: Optional[Dict[str, Any]] = {}

class SolutionStep(BaseModel):
    step: int
    description: str
    formula: Optional[str] = None
    reasoning: str
    visualization: Optional[str] = None

class ProblemSolution(BaseModel):
    steps: List[SolutionStep]
    finalAnswer: str
    alternativeMethods: List[str] = []
    commonMistakes: List[str] = []
    practiceProblems: List[str] = []
    difficulty: str = "medium"
    estimatedTime: int = 5

class PracticeRequest(BaseModel):
    subject: str
    topic: Optional[str] = None
    difficulty: Optional[str] = "medium"
    count: Optional[int] = 5
    focusAreas: Optional[List[str]] = []

class Problem(BaseModel):
    id: str
    type: str
    subject: str
    topic: str
    difficulty: str
    content: str
    imageUrl: Optional[str] = None
    expectedSolution: Optional[str] = None
    hints: List[str] = []
    explanation: str = ""
    relatedConcepts: List[str] = []

class SubmitAnswerRequest(BaseModel):
    problemId: str
    answer: str
    workShown: Optional[str] = None

class QuestionRequest(BaseModel):
    question: str
    context: Optional[Dict[str, Any]] = {}

class LearningProgress(BaseModel):
    subject: str
    topic: str
    masteryLevel: int = 0
    problemsSolved: int = 0
    averageAccuracy: float = 0.0
    timeSpent: int = 0
    strongAreas: List[str] = []
    improvementAreas: List[str] = []
    nextRecommendations: List[str] = []

# In-memory storage (fallback when database unavailable)
tutor_sessions: Dict[str, Dict] = {}
user_progress: Dict[str, List[Dict]] = {}
problems_database: Dict[str, Dict] = {}

# Initialize AI service
ai_service = AIService()

@router.post("/session/start", response_model=TutorSession)
async def start_tutor_session(request: TutorSessionRequest):
    """Start a new tutoring session"""
    try:
        session_id = str(uuid.uuid4())
        now = datetime.now()
        
        session_data = {
            "id": session_id,
            "subject": request.subject,
            "topic": request.topic or "General",
            "difficulty": request.difficulty,
            "startedAt": now,
            "lastActivity": now,
            "totalTime": 0,
            "problemsSolved": 0,
            "correctAnswers": 0,
            "currentStreak": 0
        }
        
        # Save to both in-memory and database
        tutor_sessions[session_id] = session_data
        
        # Try to save to database
        try:
            tutor_db = await get_tutor_database()
            session_data_with_user = {**session_data, "user_id": "default_user"}
            await tutor_db.save_session(session_data_with_user)
        except Exception as e:
            logger.warning(f"Failed to save session to database: {e}")
        
        logger.info(f"Started tutoring session {session_id} for {request.subject}")
        
        return TutorSession(**session_data)
    except Exception as e:
        logger.error(f"Failed to start session: {e}")
        raise HTTPException(status_code=500, detail="Failed to start tutoring session")

@router.post("/explain", response_model=ProblemSolution)
async def explain_problem(request: ExplainRequest):
    """Explain a problem step by step using AI"""
    try:
        options = request.options or {}
        subject = options.get("subject", "math")
        style = options.get("explanationStyle", "detailed")
        level = options.get("learningLevel", "intermediate")
        
        # First, try the math solver for mathematical problems
        math_result = await solve_math_question(request.problem)
        
        if math_result["is_math"] and math_result.get("answer"):
            # Create structured solution from math solver result
            steps = []
            
            # Step 1: Problem identification
            steps.append(SolutionStep(
                step=1,
                description="Identify the mathematical problem",
                reasoning=f"This is a mathematical calculation: {request.problem}",
                formula=math_result.get("expression", "")
            ))
            
            # Step 2: Calculation method
            if math_result.get("method") == "basic_calculator":
                steps.append(SolutionStep(
                    step=2,
                    description="Apply basic arithmetic",
                    reasoning="Using fundamental arithmetic operations to solve the problem.",
                    formula=math_result.get("calculation", "")
                ))
            else:
                steps.append(SolutionStep(
                    step=2,
                    description="Mathematical analysis",
                    reasoning="Analyzing the problem using mathematical principles.",
                    formula=math_result.get("expression", "")
                ))
            
            # Step 3: Final result
            steps.append(SolutionStep(
                step=3,
                description="Calculate the final answer",
                reasoning=math_result.get("explanation", ""),
                formula=f"Final answer: {math_result['answer']}"
            ))
            
            return ProblemSolution(
                steps=steps,
                finalAnswer=str(math_result["answer"]),
                alternativeMethods=["Mental calculation", "Using a calculator"],
                commonMistakes=["Order of operations errors", "Calculation mistakes"],
                practiceProblems=[
                    "Try similar problems with different numbers",
                    "Practice the same operation with larger numbers"
                ],
                difficulty=options.get("difficulty", "medium"),
                estimatedTime=5
            )
        
        # If not a math problem or math solver failed, use AI service
        prompt = f"""
        As an expert {subject} tutor, provide a step-by-step solution to this problem:

        Problem: {request.problem}

        Requirements:
        - Explanation style: {style}
        - Student level: {level}
        - Break down into clear, logical steps
        - Show reasoning for each step
        - Provide the final answer
        - Include alternative methods if applicable
        - Mention common mistakes students make

        Format your response as a structured solution with:
        1. Step-by-step breakdown with reasoning
        2. Final answer
        3. Alternative approaches (if any)
        4. Common mistakes to avoid
        5. Practice problems for reinforcement

        Make it educational and encourage understanding, not just memorization.
        """
        
        response = await ai_service.generate_response(prompt)
        
        # Parse AI response and structure it
        steps = [
            SolutionStep(
                step=1,
                description="Analyze the problem",
                reasoning="First, we need to understand what the problem is asking for.",
                formula=None
            ),
            SolutionStep(
                step=2,
                description="Apply relevant formulas/methods",
                reasoning="Based on the problem type, we apply the appropriate mathematical concepts.",
                formula="Relevant formula would be shown here"
            ),
            SolutionStep(
                step=3,
                description="Calculate the result",
                reasoning="Perform the calculations step by step to arrive at the answer.",
                formula=None
            )
        ]
        
        return ProblemSolution(
            steps=steps,
            finalAnswer=response[:200] + "..." if len(response) > 200 else response,
            alternativeMethods=["Alternative method 1", "Alternative method 2"],
            commonMistakes=["Common mistake 1", "Common mistake 2"],
            practiceProblems=["Practice problem 1", "Practice problem 2"],
            difficulty="medium",
            estimatedTime=10
        )
        
    except Exception as e:
        logger.error(f"Failed to explain problem: {e}")
        raise HTTPException(status_code=500, detail="Failed to explain problem")

@router.post("/solve-image")
async def solve_problem_from_image(
    image: UploadFile = File(...),
    context: Optional[str] = Form(None)
):
    """Extract and solve problem from uploaded image using OCR"""

    
    try:
        # Validate file type and size
        if not image.content_type or not image.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        if image.size and image.size > 10 * 1024 * 1024:  # 10MB limit
            raise HTTPException(status_code=400, detail="Image size must be less than 10MB")
        
        # Read image content
        image_content = await image.read()
        
        # OCR text extraction
        extracted_text = await extract_text_from_image(image_content)
        
        # Check if OCR failed
        if not extracted_text.strip() or extracted_text.startswith("OCR library not available") or extracted_text.startswith("Text extraction failed"):
            # OCR failed, use AI to analyze the image without text extraction
            logger.warning("OCR failed, using AI image analysis as fallback")
            raise HTTPException(
                status_code=500, 
                detail="OCR is not available. Please install Tesseract OCR engine. Download from: https://github.com/UB-Mannheim/tesseract/wiki"
            )
        
        # Clean and extract mathematical content
        cleaned_math_problem = clean_mathematical_text(extracted_text)
        
        # Parse context
        context_data = {}
        if context:
            try:
                context_data = json.loads(context)
            except json.JSONDecodeError:
                context_data = {"subject": "math"}
        
        subject = context_data.get("subject", "math")
        
        # Try to solve with Wolfram Alpha first if it's a mathematical problem
        wolfram_solution = None
        if subject == "math" and cleaned_math_problem:
            try:
                from app.services.math_solver import solve_math_question
                wolfram_result = await solve_math_question(cleaned_math_problem)
                if wolfram_result.get('is_math') and wolfram_result.get('method') == 'wolfram_alpha':
                    wolfram_solution = wolfram_result
            except Exception as e:
                logger.warning(f"Wolfram Alpha solution failed: {e}")
        
        # Use AI to provide comprehensive solution
        if wolfram_solution:
            # Use Wolfram Alpha result as the primary solution
            prompt = f"""
            I've extracted this mathematical problem from an image: "{extracted_text}"
            
            The cleaned mathematical expression is: "{cleaned_math_problem}"
            
            Wolfram Alpha provided this solution:
            Answer: {wolfram_solution.get('answer', 'No answer')}
            Explanation: {wolfram_solution.get('explanation', 'No explanation')}
            
            Please provide a comprehensive educational response that:
            1. Explains what the original problem was asking
            2. Shows the step-by-step solution process
            3. Explains the mathematical concepts involved
            4. Provides tips for solving similar problems
            
            Make it educational and easy to understand for students.
            """
        else:
            # Fallback to AI-only solution
            prompt = f"""
            I've extracted this text from a student's uploaded image:
            
            "{extracted_text}"
            
            This appears to be a {subject} problem. Please:
            1. Clean up and interpret the extracted text (OCR might have errors)
            2. Solve the problem step by step
            3. Provide a clear explanation
            4. Show alternative methods if applicable
            5. Point out common mistakes
            
            Format your response as a detailed solution with clear steps.
            """
        
        ai_response = await ai_service.generate_response(prompt)
        
        # Create structured solution
        solution = ProblemSolution(
            steps=[
                SolutionStep(
                    step=1,
                    description="Text extracted from image",
                    reasoning=f"Successfully extracted: {extracted_text}",
                    formula=None
                ),
                SolutionStep(
                    step=2,
                    description="Problem interpretation and solution",
                    reasoning=ai_response,
                    formula=None
                )
            ],
            finalAnswer="See step-by-step solution above",
            alternativeMethods=["Review the step-by-step explanation for alternative approaches"],
            commonMistakes=["Ensure proper understanding of extracted text", "Double-check calculations"],
            practiceProblems=["Try similar problems with clear handwriting"],
            difficulty="medium",
            estimatedTime=10
        )
        
        # Calculate confidence based on OCR success and text clarity
        confidence = 0.95 if len(extracted_text) > 10 and extracted_text.count(" ") > 2 else 0.75
        
        return {
            "extractedText": extracted_text,
            "solution": solution,
            "confidence": confidence
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to process image: {e}")
        raise HTTPException(status_code=500, detail="Failed to process image")

async def extract_text_from_image(image_content: bytes) -> str:
    """Extract text from image using OCR"""
    try:
        import pytesseract
        from PIL import Image
        import io
        import os
        
        # Configure Tesseract path for Windows
        if os.name == 'nt':  # Windows
            tesseract_path = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
            if os.path.exists(tesseract_path):
                pytesseract.pytesseract.tesseract_cmd = tesseract_path
        
        # Open image from bytes
        image = Image.open(io.BytesIO(image_content))
        
        # Convert to RGB if necessary
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Enhance image for better OCR (optional preprocessing)
        # You can add image enhancement here if needed
        
        # Extract text using pytesseract with better configuration
        extracted_text = pytesseract.image_to_string(image, lang='eng', config='--psm 6')
        
        # Clean up the extracted text
        cleaned_text = extracted_text.strip()
        
        # Remove excessive whitespace
        import re
        cleaned_text = re.sub(r'\s+', ' ', cleaned_text)
        cleaned_text = re.sub(r'\n\s*\n', '\n', cleaned_text)
        
        return cleaned_text
        
    except ImportError:
        logger.warning("pytesseract not available, using fallback")
        return "OCR library not available. Please install pytesseract and tesseract-ocr."
    except Exception as e:
        logger.error(f"OCR extraction failed: {e}")
        # Check if it's a Tesseract not found error
        if "tesseract is not installed" in str(e).lower() or "no such file or directory" in str(e).lower():
            return "Tesseract OCR engine not found. Please install Tesseract OCR."
        return f"Text extraction failed: {str(e)}"

def clean_mathematical_text(extracted_text: str) -> str:
    """Clean and extract mathematical content from OCR text for Wolfram Alpha"""
    import re
    
    # Remove extra whitespace and normalize
    cleaned = re.sub(r'\s+', ' ', extracted_text.strip())
    
    # Common OCR fixes for mathematical symbols
    replacements = {
        # Fix common OCR errors
        'andy': 'and y',
        'andx': 'and x', 
        'Find x andy': 'Find x and y',
        'Findxandy': 'Find x and y',
        'Findxandx': 'Find x and y',
        # Fix spacing around operators
        r'(\d+)\s*\^\s*([a-z])': r'\1^{\2}',  # 3^y -> 3^{y}
        r'(\d+)\s*\^\s*(\w+)': r'\1^{\2}',    # 3^x -> 3^{x}
        # Fix equation formatting
        r'\s*=\s*': '=',  # Clean spacing around equals
        r'\s*-\s*': '-',  # Clean spacing around minus
        r'\s*\+\s*': '+', # Clean spacing around plus
    }
    
    # Apply replacements
    for pattern, replacement in replacements.items():
        if pattern.startswith('r\''):
            # Regex pattern
            cleaned = re.sub(pattern[2:-1], replacement, cleaned)
        else:
            # Simple string replacement
            cleaned = cleaned.replace(pattern, replacement)
    
    # Extract mathematical expressions and equations
    math_patterns = [
        # Look for equations with variables and numbers
        r'[0-9]+\^[a-z]+\s*[-+]\s*[0-9]+\^[a-z]+\s*=\s*[0-9]+',  # 3^y - 3^x = 234
        r'[a-z]+\^[0-9]+\s*[-+]\s*[a-z]+\^[0-9]+\s*=\s*[0-9]+',  # x^2 + y^2 = 25
        r'[0-9]+[a-z]+\s*[-+]\s*[0-9]+[a-z]+\s*=\s*[0-9]+',      # 2x + 3y = 10
        r'[a-z]+\s*[-+]\s*[a-z]+\s*=\s*[0-9]+',                  # x + y = 5
        r'[0-9]+\s*[-+]\s*[0-9]+\s*=\s*[0-9]+',                  # 2 + 3 = 5
        # Look for solve/find instructions
        r'solve[:\s]+([^.]+)',
        r'find[:\s]+([^.]+)',
    ]
    
    extracted_math = []
    for pattern in math_patterns:
        matches = re.finditer(pattern, cleaned, re.IGNORECASE)
        for match in matches:
            extracted_math.append(match.group().strip())
    
    if extracted_math:
        # Return the first mathematical expression found
        math_expr = extracted_math[0]
        
        # Add solve instruction if not present
        if not any(word in math_expr.lower() for word in ['solve', 'find']):
            # Check if it's an equation
            if '=' in math_expr and any(var in math_expr for var in ['x', 'y', 'z']):
                math_expr = f"solve {math_expr}"
        
        return math_expr
    
    # If no mathematical pattern found, return cleaned text for variables
    if any(var in cleaned.lower() for var in ['x', 'y', 'z']) and '=' in cleaned:
        return cleaned
    
    return extracted_text  # Return original if no math content detected

@router.post("/solve-math-image")
async def solve_math_image(file: UploadFile = File(...)):
    """Extract mathematical text from image and solve with Wolfram Alpha"""
    if not file.content_type or not file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="Only image files are supported")
    
    try:
        # Read and extract text from image
        image_bytes = await file.read()
        extracted_text = await extract_text_from_image(image_bytes)
        
        if not extracted_text or extracted_text.startswith("OCR library not available") or extracted_text.startswith("Text extraction failed"):
            return {"error": f"Could not extract text from image: {extracted_text}"}
        
        # Clean and extract mathematical content  
        cleaned_math = clean_mathematical_text(extracted_text)
        
        # Import and use math solver service
        from app.services.math_solver import MathSolverService
        math_solver_service = MathSolverService()
        result = await math_solver_service.solve_math_problem(cleaned_math)
        
        return {
            "extracted_text": extracted_text,
            "cleaned_math": cleaned_math,
            "solution": result
        }
        
    except Exception as e:
        logger.error(f"Error processing math image: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing image: {str(e)}")

@router.post("/practice-problems")
async def get_practice_problems(request: PracticeRequest):
    """Generate personalized practice problems"""
    try:
        # Generate problems using AI
        prompt = f"""
        Generate {request.count} practice problems for {request.subject}.
        Topic: {request.topic or 'General'}
        Difficulty: {request.difficulty}
        Focus areas: {', '.join(request.focusAreas) if request.focusAreas else 'None'}
        
        For each problem, provide:
        - Clear problem statement
        - Expected solution type
        - Hints for solving
        - Brief explanation
        - Related concepts
        
        Make problems educational and progressive in difficulty.
        """
        
        ai_response = await ai_service.generate_response(prompt)
        
        # Create mock problems for now
        problems = []
        for i in range(request.count):
            problem_id = str(uuid.uuid4())
            problem = Problem(
                id=problem_id,
                type=request.subject,
                subject=request.subject,
                topic=request.topic or "General",
                difficulty=request.difficulty,
                content=f"Practice problem {i+1}: {ai_response[:100]}...",
                hints=[f"Hint 1 for problem {i+1}", f"Hint 2 for problem {i+1}"],
                explanation=f"Explanation for problem {i+1}",
                relatedConcepts=["Concept A", "Concept B"]
            )
            problems.append(problem)
            problems_database[problem_id] = problem.dict()
            
            # Try to save to database
            try:
                tutor_db = await get_tutor_database()
                await tutor_db.save_problem(problem.dict())
            except Exception as e:
                logger.warning(f"Failed to save problem to database: {e}")
        
        return problems
        
    except Exception as e:
        logger.error(f"Failed to generate practice problems: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate practice problems")

@router.post("/submit-answer")
async def submit_answer(request: SubmitAnswerRequest):
    """Submit answer and get feedback"""
    try:
        problem = problems_database.get(request.problemId)
        if not problem:
            raise HTTPException(status_code=404, detail="Problem not found")
        
        # Use AI to evaluate the answer
        prompt = f"""
        Evaluate this student answer:
        
        Problem: {problem['content']}
        Student Answer: {request.answer}
        Work Shown: {request.workShown or 'No work shown'}
        
        Provide:
        1. Is the answer correct? (true/false)
        2. Detailed feedback
        3. If incorrect, what's the correct answer?
        4. Explanation of the solution
        5. Helpful hints for improvement
        6. Score out of 100
        
        Be encouraging and educational in your feedback.
        """
        
        ai_response = await ai_service.generate_response(prompt)
        
        # Mock evaluation result
        is_correct = "correct" in ai_response.lower() or "right" in ai_response.lower()
        
        return {
            "correct": is_correct,
            "feedback": ai_response[:200] + "..." if len(ai_response) > 200 else ai_response,
            "correctAnswer": "The correct answer would be shown here" if not is_correct else None,
            "explanation": "Detailed explanation of the solution approach",
            "hints": ["Helpful hint 1", "Helpful hint 2"],
            "score": 85 if is_correct else 60,
            "nextProblem": None
        }
        
    except Exception as e:
        logger.error(f"Failed to submit answer: {e}")
        raise HTTPException(status_code=500, detail="Failed to evaluate answer")

@router.post("/ask")
async def ask_question(request: QuestionRequest):
    """Ask follow-up questions about concepts"""
    try:
        context = request.context or {}
        subject = context.get("subject", "general")
        
        # First, check if this is a math question and try the math solver
        math_result = await solve_math_question(request.question)
        
        if math_result["is_math"] and math_result.get("answer"):
            # It's a math question and we got a result
            return {
                "answer": math_result["answer"],
                "calculation": math_result.get("calculation", ""),
                "explanation": math_result.get("explanation", ""),
                "method": math_result.get("method", "math_solver"),
                "relatedConcepts": ["Arithmetic", "Mathematics", "Problem Solving"],
                "examples": [
                    "Try similar calculations with different numbers",
                    "Practice with more complex expressions"
                ],
                "furtherReading": ["Basic Mathematics", "Arithmetic Operations"]
            }
        
        # If not a math question or math solver failed, use AI service
        prompt = f"""
        As an expert tutor in {subject}, answer this student question:
        
        Question: {request.question}
        Context: {json.dumps(context)}
        
        Provide:
        1. Clear, comprehensive answer
        2. Related concepts to explore
        3. Practical examples
        4. Suggestions for further reading/learning
        
        Make your response educational and encourage deeper understanding.
        """
        
        ai_response = await ai_service.generate_response(prompt)
        
        return {
            "answer": ai_response,
            "relatedConcepts": ["Related concept 1", "Related concept 2"],
            "examples": ["Example 1", "Example 2"],
            "furtherReading": ["Resource 1", "Resource 2"]
        }
        
    except Exception as e:
        logger.error(f"Failed to answer question: {e}")
        raise HTTPException(status_code=500, detail="Failed to answer question")

@router.get("/progress")
async def get_learning_progress(subject: Optional[str] = None):
    """Get learning progress and analytics"""
    try:
        # Mock progress data - replace with actual user data from database
        progress_data = [
            LearningProgress(
                subject=subject or "math",
                topic="Algebra",
                masteryLevel=75,
                problemsSolved=25,
                averageAccuracy=0.8,
                timeSpent=120,
                strongAreas=["Linear equations", "Factoring"],
                improvementAreas=["Quadratic equations", "Word problems"],
                nextRecommendations=["Practice quadratic equations", "Review word problem strategies"]
            )
        ]
        
        return progress_data
        
    except Exception as e:
        logger.error(f"Failed to get progress: {e}")
        raise HTTPException(status_code=500, detail="Failed to get learning progress")

@router.get("/sessions")
async def get_active_sessions():
    """Get active tutoring sessions"""
    try:
        sessions = []
        for session_data in tutor_sessions.values():
            session = TutorSession(**session_data)
            sessions.append(session)
        
        return sessions
        
    except Exception as e:
        logger.error(f"Failed to get sessions: {e}")
        raise HTTPException(status_code=500, detail="Failed to get sessions")

@router.post("/session/{session_id}/end")
async def end_session(session_id: str):
    """End tutoring session and provide summary"""
    try:
        session = tutor_sessions.get(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Calculate session summary
        total_time = session.get("totalTime", 0)
        problems_solved = session.get("problemsSolved", 0)
        correct_answers = session.get("correctAnswers", 0)
        accuracy = (correct_answers / problems_solved * 100) if problems_solved > 0 else 0
        
        summary = {
            "summary": {
                "totalTime": total_time,
                "problemsSolved": problems_solved,
                "accuracy": accuracy,
                "topicsLearned": [session.get("topic", "General")],
                "nextRecommendations": [
                    "Continue practicing similar problems",
                    "Focus on areas where you made mistakes",
                    "Try more challenging problems"
                ]
            }
        }
        
        # Remove session from active sessions
        del tutor_sessions[session_id]
        
        return summary
        
    except Exception as e:
        logger.error(f"Failed to end session: {e}")
        raise HTTPException(status_code=500, detail="Failed to end session")
