"""
Math Solver Service using SymPy, Wolfram Alpha, and Basic Calculator
High-performance mathematical problem solver with symbolic computation capabilities
"""

import logging
import re
from typing import Optional, Dict, Any
import asyncio
from concurrent.futures import ThreadPoolExecutor
import wolframalpha
import os
from dotenv import load_dotenv
import requests
import xml.etree.ElementTree as ET

logger = logging.getLogger(__name__)

class MathSolverService:
    def __init__(self):
        # Removed HuggingFace model components - using SymPy + Wolfram Alpha + Calculator only
        self.executor = ThreadPoolExecutor(max_workers=1)  # Reduced workers since no model loading
        self.is_initialized = False
        
        # Wolfram Alpha integration
        self.wolfram_client = None
        self._init_wolfram()
    
    def _init_wolfram(self):
        """Initialize Wolfram Alpha client"""
        try:
           
            
            # Load environment variables from .env file
            load_dotenv()
            
            # Get API key from environment
            wolfram_api_key = os.getenv('WOLFRAME_APP_ID')
            if wolfram_api_key:
                self.wolfram_client = wolframalpha.Client(wolfram_api_key)
                logger.info(f"Wolfram Alpha client initialized successfully with key: {wolfram_api_key[:5]}...")
            else:
                logger.warning("No Wolfram Alpha API key found in environment")
        except ImportError:
            logger.info("Wolfram Alpha library not available")
        except Exception as e:
            logger.error(f"Failed to initialize Wolfram Alpha client: {e}")
    
    async def _solve_with_wolfram(self, question: str) -> Optional[Dict[str, Any]]:
        """Solve math problem using Wolfram Alpha"""
        if not self.wolfram_client:
            return None
        
        try:
            # Clean up the question for Wolfram Alpha
            wolfram_query = question
            if wolfram_query.lower().startswith(('what is ', 'calculate ', 'solve ')):
                # Remove conversational prefixes for better Wolfram results
                for prefix in ['what is ', 'calculate ', 'solve ']:
                    if wolfram_query.lower().startswith(prefix):
                        wolfram_query = wolfram_query[len(prefix):]
                        break
            
            logger.info(f"Querying Wolfram Alpha: {wolfram_query}")
            
            # Run Wolfram query in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                self.executor,
                self._run_wolfram_query,
                wolfram_query
            )
            
            return result
            
        except Exception as e:
            logger.error(f"Wolfram Alpha query failed: {e}")
            return None
    
    def _run_wolfram_query(self, query: str) -> Optional[Dict[str, Any]]:
        """Run Wolfram Alpha query in thread pool with enhanced error handling"""
        try:
            # Load environment variables to ensure we have the API key
            load_dotenv()
            api_key = os.getenv('WOLFRAME_APP_ID')
            
            if not api_key:
                logger.warning("No Wolfram Alpha API key found")
                return None
            
            # Try direct HTTP request first to bypass client library content-type issues
            try:
                import requests
                import xml.etree.ElementTree as ET
                
                # Construct URL with step-by-step solution request
                url = f"https://api.wolframalpha.com/v2/query?appid={api_key}&input={requests.utils.quote(query)}&format=plaintext&output=XML&podstate=Step-by-step%20solution"
                
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                    'Accept': 'application/xml, text/xml, */*'
                }
                
                response = requests.get(url, headers=headers, timeout=15)
                
                if response.status_code == 200:
                    # Parse XML response
                    try:
                        root = ET.fromstring(response.content)
                        
                        if root.get('success') == 'true':
                            # Extract results from XML
                            answer = None
                            step_by_step = []
                            
                            for pod in root.findall('.//pod'):
                                pod_title = pod.get('title', '').lower()
                                
                                # Look for step-by-step solutions
                                if any(step_word in pod_title for step_word in 
                                       ['step-by-step', 'steps', 'solution steps', 'possible intermediate steps']):
                                    for subpod in pod.findall('.//subpod'):
                                        step_text = subpod.find('.//plaintext')
                                        if step_text is not None and step_text.text:
                                            step_by_step.append(step_text.text.strip())
                                
                                # Look for results
                                elif any(result_word in pod_title for result_word in 
                                       ['result', 'decimal approximation', 'exact result', 'solution', 'answer', 'derivative', 'integral']):
                                    subpod = pod.find('.//plaintext')
                                    if subpod is not None and subpod.text:
                                        answer = subpod.text.strip()
                            
                            # If no direct result, get first non-input pod
                            if not answer:
                                for pod in root.findall('.//pod'):
                                    pod_title = pod.get('title', '').lower()
                                    if pod_title not in ['input interpretation', 'input', '']:
                                        subpod = pod.find('.//plaintext')
                                        if subpod is not None and subpod.text:
                                            answer = subpod.text.strip()
                                            break
                            
                            if answer or step_by_step:
                                final_answer = answer if answer else "\n".join([f"Step {i+1}: {step}" for i, step in enumerate(step_by_step)])
                                explanation = "Step-by-step solution:\n" + "\n".join([f"Step {i+1}: {step}" for i, step in enumerate(step_by_step)]) if step_by_step else f"Solved using Wolfram Alpha: {final_answer}"
                                
                                return {
                                    "is_math": True,
                                    "question": query,
                                    "answer": final_answer,
                                    "calculation": f"Wolfram Alpha: {query} = {final_answer}",
                                    "explanation": explanation,
                                    "method": "wolfram_alpha"
                                }
                    
                    except ET.ParseError:
                        logger.debug(f"XML parsing error for query '{query}', trying client library")
                
            except Exception as direct_error:
                logger.debug(f"Direct HTTP request failed for '{query}': {direct_error}, trying client library")
            
            # Fall back to original client library with error handling
            try:
                # Try with step-by-step podstate
                res = self.wolfram_client.query(query, podstate="Step-by-step solution")
                
                # Extract the answer from client response
                answer = None
                step_by_step = []
                
                # Try to get the primary result
                if res and hasattr(res, 'success') and res.success:
                    # Look for step-by-step solutions first
                    for pod in res.pods:
                        pod_title = pod.title.lower() if pod.title else ''
                        if any(step_word in pod_title for step_word in 
                               ['step-by-step', 'steps', 'solution steps', 'possible intermediate steps']):
                            if pod.subpods:
                                for subpod in pod.subpods:
                                    if subpod.plaintext:
                                        step_by_step.append(subpod.plaintext.strip())
                    
                    # Look for result pods
                    for pod in res.pods:
                        pod_title = pod.title.lower() if pod.title else ''
                        
                        # Check for direct result pods
                        if any(result_word in pod_title for result_word in 
                               ['result', 'decimal approximation', 'exact result', 'solution', 'answer', 'derivative', 'integral']):
                            if hasattr(pod, 'text') and pod.text:
                                answer = pod.text
                            elif pod.subpods:
                                answer = pod.subpods[0].plaintext
                            break
                    
                    # If no direct result, try the first non-input pod
                    if not answer:
                        for pod in res.pods:
                            pod_title = pod.title.lower() if pod.title else ''
                            if pod_title not in ['input interpretation', 'input', '']:
                                if hasattr(pod, 'text') and pod.text:
                                    answer = pod.text
                                    break
                                elif pod.subpods and len(pod.subpods) > 0:
                                    if pod.subpods[0].plaintext:
                                        answer = pod.subpods[0].plaintext
                                        break
                
                if answer or step_by_step:
                    final_answer = answer if answer else "\n".join([f"Step {i+1}: {step}" for i, step in enumerate(step_by_step)])
                    explanation = "Step-by-step solution:\n" + "\n".join([f"Step {i+1}: {step}" for i, step in enumerate(step_by_step)]) if step_by_step else f"Solved using Wolfram Alpha: {final_answer}"
                    
                    return {
                        "is_math": True,
                        "question": query,
                        "answer": final_answer,
                        "calculation": f"Wolfram Alpha: {query} = {final_answer}",
                        "explanation": explanation,
                        "method": "wolfram_alpha"
                    }
                else:
                    logger.debug(f"No usable answer found in Wolfram Alpha client response for: {query}")
                    return None
                    
            except AssertionError as ae:
                # Handle content-type assertion error (common with Wolfram API)
                logger.warning(f"Wolfram Alpha content-type error for query '{query}': {ae}")
                return None
            except Exception as query_error:
                logger.error(f"Wolfram Alpha client query error for '{query}': {query_error}")
                return None
                
        except Exception as e:
            logger.error(f"Wolfram Alpha query execution failed: {e}")
            return None
        
    async def initialize(self):
        """Initialize the math solver service with SymPy, Wolfram Alpha, and basic calculator only"""
        if self.is_initialized:
            return
        
        logger.info("Initializing math solver service...")
        
        # Ensure basic calculator works as fallback
        try:
            test_result = self.basic_calculator("2+2")
            if test_result != "4":
                logger.error("Basic calculator test failed")
                return
        except Exception as e:
            logger.error(f"Basic calculator failed: {e}")
            return
        
        # Skip loading HuggingFace models - we rely on SymPy + Wolfram Alpha + Calculator
        logger.info("Skipping HuggingFace model loading - using SymPy, Wolfram Alpha, and Calculator")
        
        # Mark as initialized since we have functional solvers
        self.is_initialized = True
        logger.info("Math solver service ready (SymPy + Wolfram Alpha + Basic Calculator)")
    

    
    def is_math_question(self, question: str) -> bool:
        """
        Detect if a question is mathematical
        """
        question_lower = question.lower().strip()
        
        # Non-math exclusions (check first)
        non_math_keywords = [
            'weather', 'temperature', 'forecast', 'rain', 'sunny', 'cloudy',
            'capital', 'country', 'city', 'geography', 'location', 'where',
            'hello', 'hi', 'how are you', 'good morning', 'good evening',
            'name', 'age', 'birthday', 'color', 'favourite', 'favorite',
            'programming', 'code', 'python', 'javascript', 'html', 'css',
            'recipe', 'cooking', 'food', 'restaurant', 'movie', 'music'
        ]
        
        # Check for non-math content first
        if any(exclusion in question_lower for exclusion in non_math_keywords):
            return False
        
        # Mathematical operators and patterns (check first for strong indicators)
        math_patterns = [
            r'\d+\s*[\+\-\*\/\^]\s*\d+',  # Basic operations like 2+3, 5*4
            r'\d+\s*[\+\-\*\/]\s*\d+\s*[\+\-\*\/]\s*\d+',  # Multiple operations
            r'^\s*\d+[\+\-\*\/\^]\d+\s*=?\s*$',  # Simple equation format
            r'\b\d+\s*\+\s*\d+\b',  # Addition patterns
            r'\b\d+\s*\-\s*\d+\b',  # Subtraction patterns
            r'\b\d+\s*\*\s*\d+\b',  # Multiplication patterns
            r'\b\d+\s*\/\s*\d+\b',  # Division patterns
            r'\b\d+\s*\^\s*\d+\b',  # Exponentiation patterns
            r'[a-z]\s*[\+\-\*\/\^]\s*[a-z0-9]',  # Algebraic expressions like x+y, x^2
            r'[a-z]\^?\d*\s*[\+\-]\s*\d*[a-z]?\^?\d*',  # Algebraic like x^2+2x+1
            r'solve\s+[a-z0-9\+\-\*\/\^=\s]+',  # "solve x^2+2x+1"
            r'factor\s+[a-z0-9\+\-\*\/\^=\s]+',  # "factor x^2+5x+6"
            r'expand\s+[a-z0-9\+\-\*\/\^=\(\)\s]+',  # "expand (x+1)^2"
            # Trigonometric functions
            r'\b(sin|cos|tan|cot|sec|csc)\d+',  # sin90, cos45, tan60, etc.
            r'\b(sin|cos|tan|cot|sec|csc)\(\d+\)',  # sin(90), cos(45), etc.
            r'\b(sin|cos|tan|cot|sec|csc)\s*\d+',  # sin 90, cos 45, etc.
            r'(sin|cos|tan|cot|sec|csc)\d+[\+\-\*\/](sin|cos|tan|cot|sec|csc)\d+',  # sin90+cos45
            r'(arcsin|arccos|arctan|asin|acos|atan)',  # Inverse trig functions
            # Logarithmic functions
            r'\b(log|ln|lg)\d+',  # log10, ln2, etc.
            r'\b(log|ln|lg)\(\d+\)',  # log(10), ln(2), etc.
            # Square roots and powers
            r'sqrt\(\d+\)',  # sqrt(16)
            r'\b\d+\s*\^\s*\(.*\)',  # 2^(1/2)
        ]
        
        # Check for mathematical patterns first (strong indicators)
        for pattern in math_patterns:
            if re.search(pattern, question):
                return True
        
        # Math keywords (only check if we have numbers or mathematical context)
        math_keywords = [
            'calculate', 'solve', 'compute', 'find', 
            'add', 'subtract', 'multiply', 'divide', 'sum', 'difference',
            'product', 'quotient', 'equals', '='
        ]
        
        # Check for math keywords combined with numbers
        if any(keyword in question_lower for keyword in math_keywords):
            # Must have numbers to be considered math
            if re.search(r'\d+', question):
                return True
        
        # Special case for "what is" - only if followed by mathematical expression
        if 'what is' in question_lower:
            # Must have numbers and operators
            if re.search(r'what is\s+\d+.*[\+\-\*\/\^].*\d+', question_lower):
                return True
                
        return False
    
    def extract_calculation(self, question: str) -> Optional[str]:
        """
        Extract mathematical expression from question
        """
        # Patterns to extract mathematical expressions (including algebraic and trigonometric)
        patterns = [
            # Trigonometric expressions first (more specific)
            r'((sin|cos|tan|cot|sec|csc|arcsin|arccos|arctan|asin|acos|atan|log|ln|lg|sqrt)\d+[\+\-\*\/](sin|cos|tan|cot|sec|csc|arcsin|arccos|arctan|asin|acos|atan|log|ln|lg|sqrt)\d+)',  # sin90+cos45
            r'((sin|cos|tan|cot|sec|csc|arcsin|arccos|arctan|asin|acos|atan|log|ln|lg)\d+)',  # sin90, cos45, etc.
            r'((sin|cos|tan|cot|sec|csc|arcsin|arccos|arctan|asin|acos|atan|log|ln|lg)\(\d+\))',  # sin(90), cos(45)
            r'(sqrt\(\d+\))',  # sqrt(16)
            # Algebraic expressions
            r'solve\s+([a-z0-9\+\-\*\/\^=\s\(\)\.]+)',  # "solve x^2+2x+1"
            r'factor\s+([a-z0-9\+\-\*\/\^=\s\(\)\.]+)',  # "factor x^2+5x+6" 
            r'expand\s+([a-z0-9\+\-\*\/\^=\s\(\)\.]+)',  # "expand (x+1)^2"
            r'simplify\s+([a-z0-9\+\-\*\/\^=\s\(\)\.]+)',  # "simplify 2x+3x"
            r'([a-z]\^?\d*[\+\-\*\/][a-z0-9\+\-\*\/\^=\s\(\)\.]*)',  # General algebraic like x^2+2x+1
            # Numerical expressions
            r'(\d+\s*[\+\-\*\/\^]\s*\d+(?:\s*[\+\-\*\/\^]\s*\d+)*)',  # Multiple operations
            r'(\d+[\+\-\*\/\^]\d+)',  # Simple operations
            r'what\s+is\s+([a-z0-9\+\-\*\/\^=\s\(\)\.]+)',  # "what is x^2+2x+1" or "what is 2+3"
            r'calculate\s+([a-z0-9\+\-\*\/\^=\s\(\)\.]+)',  # "calculate x^2+2x+1"
            r'find\s+([a-z0-9\+\-\*\/\^=\s\(\)\.]+)',  # "find x^2+2x+1"
        ]
        
        for pattern in patterns:
            match = re.search(pattern, question, re.IGNORECASE)
            if match:
                extracted = match.group(1).strip()
                # Clean up the expression
                extracted = re.sub(r'\s+', '', extracted)  # Remove spaces
                return extracted
        
        return None
    
    def basic_calculator(self, expression: str) -> Optional[str]:
        """
        Fallback basic calculator for simple arithmetic
        """
        try:
            # Clean the expression
            expression = expression.replace('x', '*').replace('X', '*')
            expression = expression.replace('^', '**')  # Handle exponentiation
            
            # Validate that expression only contains safe characters
            allowed_chars = set('0123456789+-*/.() ')
            if not all(c in allowed_chars for c in expression):
                return None
            
            # Evaluate the expression safely
            result = eval(expression)
            
            # Format the result nicely
            if isinstance(result, float) and result.is_integer():
                return str(int(result))
            elif isinstance(result, float):
                return f"{result:.6g}"  # Remove trailing zeros
            else:
                return str(result)
                
        except Exception as e:
            logger.warning(f"Basic calculation failed for '{expression}': {e}")
            return None
    
    def solve_algebraic_expression(self, expression: str, original_question: str) -> Optional[Dict[str, Any]]:
        """
        Solve common algebraic expressions using symbolic math
        """
        try:
            # Import sympy for symbolic mathematics
            import sympy as sp
            import re
            
            # Define the variable
            x = sp.Symbol('x')
            
            # Clean and prepare the expression for SymPy
            clean_expr = expression.replace('^', '**')
            
            # Fix implicit multiplication, but preserve trigonometric functions
            # Don't add * between letters and numbers if it's a trig function
            trig_functions = ['sin', 'cos', 'tan', 'cot', 'sec', 'csc', 'arcsin', 'arccos', 'arctan', 'asin', 'acos', 'atan', 'log', 'ln', 'sqrt']
            
            # Skip the implicit multiplication fix for trigonometric expressions
            if not any(func in clean_expr.lower() for func in trig_functions):
                # Fix implicit multiplication (2x -> 2*x, 3x -> 3*x, etc.) only for non-trig expressions
                clean_expr = re.sub(r'(\d)([a-zA-Z])', r'\1*\2', clean_expr)
                # Handle cases like x2 -> x*2
                clean_expr = re.sub(r'([a-zA-Z])(\d)', r'\1*\2', clean_expr)
            
            # Handle different types of algebraic problems
            lower_question = original_question.lower()
            
            # Handle equations (contains =)
            if '=' in clean_expr:
                # Split equation into left and right sides
                if clean_expr.count('=') == 1:
                    left, right = clean_expr.split('=')
                    left_expr = sp.sympify(left.strip())
                    right_expr = sp.sympify(right.strip()) if right.strip() else 0
                    
                    # Solve the equation
                    equation = sp.Eq(left_expr, right_expr)
                    solutions = sp.solve(equation, x)
                    
                    if solutions:
                        if len(solutions) == 1:
                            answer = f"x = {solutions[0]}"
                            explanation = f"Solving the equation {expression}: x = {solutions[0]}"
                        else:
                            formatted_sols = ", ".join([f"x = {sol}" for sol in solutions])
                            answer = formatted_sols
                            explanation = f"Solving the equation {expression}: {formatted_sols}"
                        
                        return {
                            "is_math": True,
                            "question": original_question,
                            "expression": expression,
                            "answer": answer,
                            "calculation": f"{expression} → {answer}",
                            "explanation": explanation,
                            "method": "symbolic_algebra"
                        }
            
            # Handle factoring requests
            elif 'factor' in lower_question:
                expr = sp.sympify(clean_expr)
                factored = sp.factor(expr)
                
                return {
                    "is_math": True,
                    "question": original_question,
                    "expression": expression,
                    "answer": str(factored),
                    "calculation": f"factor({expression}) = {factored}",
                    "explanation": f"Factoring {expression} gives us: {factored}",
                    "method": "symbolic_algebra"
                }
            
            # Handle expansion requests
            elif 'expand' in lower_question:
                expr = sp.sympify(clean_expr)
                expanded = sp.expand(expr)
                
                return {
                    "is_math": True,
                    "question": original_question,
                    "expression": expression,
                    "answer": str(expanded),
                    "calculation": f"expand({expression}) = {expanded}",
                    "explanation": f"Expanding {expression} gives us: {expanded}",
                    "method": "symbolic_algebra"
                }
            
            # Handle simplification requests
            elif 'simplify' in lower_question:
                expr = sp.sympify(clean_expr)
                simplified = sp.simplify(expr)
                
                return {
                    "is_math": True,
                    "question": original_question,
                    "expression": expression,
                    "answer": str(simplified),
                    "calculation": f"simplify({expression}) = {simplified}",
                    "explanation": f"Simplifying {expression} gives us: {simplified}",
                    "method": "symbolic_algebra"
                }
            
            # Handle derivative requests
            elif 'derivative' in lower_question or 'differentiate' in lower_question:
                expr = sp.sympify(clean_expr)
                derivative = sp.diff(expr, x)
                
                return {
                    "is_math": True,
                    "question": original_question,
                    "expression": expression,
                    "answer": str(derivative),
                    "calculation": f"d/dx({expression}) = {derivative}",
                    "explanation": f"The derivative of {expression} with respect to x is: {derivative}",
                    "method": "symbolic_algebra"
                }
            
            # Handle integral requests  
            elif 'integral' in lower_question or 'integrate' in lower_question:
                expr = sp.sympify(clean_expr)
                integral = sp.integrate(expr, x)
                
                return {
                    "is_math": True,
                    "question": original_question,
                    "expression": expression,
                    "answer": str(integral),
                    "calculation": f"∫({expression}) dx = {integral}",
                    "explanation": f"The integral of {expression} with respect to x is: {integral}",
                    "method": "symbolic_algebra"
                }
            
            # Handle trigonometric expressions (check this before returning None)
            elif self._contains_trig_functions(clean_expr):
                result = self._evaluate_trigonometric_expression(clean_expr)
                if result is not None:
                    return {
                        "is_math": True,
                        "question": original_question,
                        "expression": expression,
                        "answer": str(result),
                        "calculation": f"{expression} = {result}",
                        "explanation": f"Evaluating the trigonometric expression {expression}: {result}",
                        "method": "symbolic_algebra"
                    }
            
            # Handle general expressions that contain functions
            else:
                # Try to evaluate any mathematical expression with SymPy
                try:
                    expr = sp.sympify(clean_expr)
                    result = sp.N(expr, 10)  # Numerical evaluation
                    
                    return {
                        "is_math": True,
                        "question": original_question,
                        "expression": expression,
                        "answer": str(result),
                        "calculation": f"{expression} = {result}",
                        "explanation": f"Evaluating the mathematical expression {expression}: {result}",
                        "method": "symbolic_algebra"
                    }
                except Exception:
                    pass  # Fall through to return None
            
            return None
            
        except ImportError:
            logger.info("SymPy not available for algebraic solving")
            return None
        except Exception as e:
            logger.debug(f"Algebraic solving failed for '{expression}': {e}")
            return None
    
    def _contains_trig_functions(self, expression: str) -> bool:
        """Check if expression contains trigonometric functions"""
        trig_functions = ['sin', 'cos', 'tan', 'cot', 'sec', 'csc', 'arcsin', 'arccos', 'arctan', 'asin', 'acos', 'atan']
        return any(func in expression.lower() for func in trig_functions)
    
    def _evaluate_trigonometric_expression(self, expression: str) -> Optional[str]:
        """Evaluate trigonometric expressions like sin90+cos45"""
        try:
            import sympy as sp
            import re
            
            # Convert trigonometric expressions to SymPy format
            expr_str = expression.lower()
            
            # Handle common degree values and convert to radians for calculation
            # But first, let's check if we have degree notation
            degree_trig_patterns = [
                (r'sin(\d+)', lambda m: f'sin(pi*{m.group(1)}/180)'),
                (r'cos(\d+)', lambda m: f'cos(pi*{m.group(1)}/180)'),
                (r'tan(\d+)', lambda m: f'tan(pi*{m.group(1)}/180)'),
                (r'cot(\d+)', lambda m: f'cot(pi*{m.group(1)}/180)'),
                (r'sec(\d+)', lambda m: f'sec(pi*{m.group(1)}/180)'),
                (r'csc(\d+)', lambda m: f'csc(pi*{m.group(1)}/180)'),
            ]
            
            # Replace degree notation with radian notation
            for pattern, replacement in degree_trig_patterns:
                expr_str = re.sub(pattern, replacement, expr_str)
            
            # Parse and evaluate using SymPy
            expr = sp.sympify(expr_str)
            result = sp.N(expr, 10)  # Numerical evaluation with 10 digits precision
            
            # Format the result nicely
            if result.is_real:
                # Convert to float and format
                float_result = float(result)
                if abs(float_result) < 1e-10:  # Very close to zero
                    return "0"
                elif abs(float_result - round(float_result)) < 1e-10:  # Very close to integer
                    return str(int(round(float_result)))
                else:
                    # Round to reasonable precision
                    return f"{float_result:.6f}".rstrip('0').rstrip('.')
            else:
                return str(result)
                
        except Exception as e:
            logger.debug(f"Trigonometric evaluation failed for '{expression}': {e}")
            return None
    
    async def solve_math_problem(self, question: str) -> Dict[str, Any]:
        """
        Solve a mathematical problem using the HF model or fallback calculator
        """
        if not self.is_math_question(question):
            return {
                "is_math": False,
                "answer": None,
                "explanation": "This doesn't appear to be a mathematical question."
            }
        
        # Extract mathematical expression
        expression = self.extract_calculation(question)
        
        # Check if this is a simple numerical expression or algebraic
        is_algebraic = bool(expression and re.search(r'[a-z]', expression))
        
        # For simple numerical expressions, try basic calculator first
        if expression and not is_algebraic:
            basic_result = self.basic_calculator(expression)
            if basic_result:
                return {
                    "is_math": True,
                    "question": question,
                    "expression": expression,
                    "answer": basic_result,
                    "calculation": f"{expression} = {basic_result}",
                    "explanation": f"I calculated {expression} and the result is {basic_result}.",
                    "method": "basic_calculator"
                }
        
        # Check if this is a problem that Wolfram Alpha should handle first
        wolfram_priority_keywords = [
            'integral', 'integrate', 'derivative', 'differentiate', 
            'limit', 'series', 'factorial', 'convert', 'distance',
            'prime', 'factor of', 'sqrt', 'square root',
            'log', 'logarithm', 'exponential', 'degrees', 'radians'
        ]
        
        should_try_wolfram_first = any(keyword in question.lower() for keyword in wolfram_priority_keywords)
        
        if should_try_wolfram_first and self.wolfram_client:
            try:
                wolfram_result = await self._solve_with_wolfram(question)
                if wolfram_result:
                    return wolfram_result
            except Exception as e:
                logger.error(f"Wolfram Alpha priority solving failed: {e}")
        
        # For algebraic expressions, try SymPy (reliable for basic algebra)
        if expression and is_algebraic:
            algebraic_result = self.solve_algebraic_expression(expression, question)
            if algebraic_result:
                return algebraic_result
        
        # If SymPy can't solve it, try Wolfram Alpha as fallback
        if not should_try_wolfram_first and self.wolfram_client:
            try:
                wolfram_result = await self._solve_with_wolfram(question)
                if wolfram_result:
                    return wolfram_result
            except Exception as e:
                logger.error(f"Wolfram Alpha fallback solving failed: {e}")
        
        # Final fallback - no HuggingFace models
        return {
            "is_math": True,
            "question": question,
            "expression": expression,
            "answer": "I couldn't solve this problem with the available mathematical engines (SymPy, Wolfram Alpha, Basic Calculator). Please try rephrasing the question or breaking it into simpler steps.",
            "explanation": "This mathematical expression couldn't be processed by SymPy symbolic mathematics, Wolfram Alpha, or the basic calculator.",
            "method": "no_solution_found"
        }
    


# Global math solver instance
math_solver = MathSolverService()

async def get_math_solver() -> MathSolverService:
    """Get the initialized math solver service"""
    if not math_solver.is_initialized:
        await math_solver.initialize()
    return math_solver

async def solve_math_question(question: str) -> Dict[str, Any]:
    """
    Public interface to solve mathematical questions
    """
    solver = await get_math_solver()
    return await solver.solve_math_problem(question)

# Initialize math solver on module import
async def initialize_math_solver():
    """Initialize the math solver service"""
    try:
        await math_solver.initialize()
        logger.info("Math solver service initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize math solver service: {e}")