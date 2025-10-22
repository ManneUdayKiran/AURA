"""
Course Recommendation API Endpoints
"""

from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from pydantic import BaseModel
from app.services.coursera_service import coursera_service

router = APIRouter(prefix="/courses", tags=["courses"])


class CourseRecommendationRequest(BaseModel):
    """Request model for personalized course recommendations"""
    user_interests: List[str]
    career_goal: Optional[str] = None
    skill_level: str = "beginner"


class Course(BaseModel):
    """Course model"""
    id: str
    name: str
    description: str
    url: str
    image_url: Optional[str] = None
    workload: Optional[str] = None
    partner: str
    type: str
    certificates: Optional[List[str]] = []
    source: str = "coursera"
    recommended_at: str


@router.get("/search", response_model=List[Course])
async def search_courses(
    query: str = Query(..., description="Search query (e.g., 'machine learning', 'python programming')"),
    limit: int = Query(10, ge=1, le=50, description="Maximum number of courses to return")
):
    """
    Search for courses based on a query
    
    Example: /api/courses/search?query=machine learning&limit=10
    """
    try:
        courses = coursera_service.search_courses(query, limit)
        return courses
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to search courses: {str(e)}")


@router.post("/recommendations", response_model=List[Course])
async def get_recommendations(request: CourseRecommendationRequest):
    """
    Get personalized course recommendations based on user profile
    
    Request body:
    {
        "user_interests": ["machine learning", "python", "data science"],
        "career_goal": "data scientist",
        "skill_level": "beginner"
    }
    """
    try:
        courses = coursera_service.get_course_recommendations(
            user_interests=request.user_interests,
            career_goal=request.career_goal,
            skill_level=request.skill_level
        )
        return courses
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get recommendations: {str(e)}")


@router.get("/trending", response_model=List[Course])
async def get_trending_courses(
    category: Optional[str] = Query(None, description="Category filter (e.g., 'data-science', 'business')")
):
    """
    Get trending/popular courses
    
    Example: /api/courses/trending?category=data-science
    """
    try:
        courses = coursera_service.get_trending_courses(category)
        return courses
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get trending courses: {str(e)}")


@router.get("/auto-recommend", response_model=List[Course])
async def auto_recommend_from_query(
    query: str = Query(..., description="User's question or topic of interest"),
    limit: int = Query(5, ge=1, le=20, description="Maximum number of courses to return")
):
    """
    Automatically recommend courses based on a user's question or query
    This is perfect for integrating with the AI assistant
    
    Example: /api/courses/auto-recommend?query=How do I learn machine learning?
    """
    try:
        # Extract key terms and search for courses
        courses = coursera_service.search_courses(query, limit)
        return courses
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to auto-recommend courses: {str(e)}")
