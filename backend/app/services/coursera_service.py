"""
Coursera API Integration Service
Automatically recommends courses based on user interests, queries, and career goals
"""

import os
import requests
from typing import List, Dict, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class CourseraService:
    """Service for fetching and recommending Coursera courses"""
    
    def __init__(self):
        self.api_key = os.getenv("coursera_api_key")
        self.secret_key = os.getenv("coursera_secret_key")
        self.app_id = os.getenv("course_app_id")
        self.base_url = "https://api.coursera.org/api"
        
    def search_courses(
        self, 
        query: str, 
        limit: int = 10,
        language: str = "en"
    ) -> List[Dict]:
        """
        Search for courses based on a query
        
        Args:
            query: Search query (e.g., "machine learning", "python programming")
            limit: Maximum number of courses to return
            language: Language code (default: "en")
            
        Returns:
            List of course dictionaries with details
        """
        try:
            # Coursera Catalog API endpoint
            url = f"{self.base_url}/courses.v1"
            
            params = {
                "q": "search",
                "query": query,
                "limit": limit,
                "fields": "name,description,workload,photoUrl,partnerIds,courseType,certificates,partners.v1(name,logo)",
                "includes": "partners.v1"
            }
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            response = requests.get(url, params=params, headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                courses = self._format_courses(data)
                return courses
            else:
                logger.error(f"Coursera API error: {response.status_code} - {response.text}")
                return self._get_fallback_courses(query)
                
        except Exception as e:
            logger.error(f"Error searching Coursera courses: {str(e)}")
            return self._get_fallback_courses(query)
    
    def get_course_recommendations(
        self,
        user_interests: List[str],
        career_goal: Optional[str] = None,
        skill_level: str = "beginner"
    ) -> List[Dict]:
        """
        Get personalized course recommendations based on user profile
        
        Args:
            user_interests: List of topics user is interested in
            career_goal: User's career objective (optional)
            skill_level: beginner, intermediate, or advanced
            
        Returns:
            List of recommended courses
        """
        all_recommendations = []
        
        # Search for each interest
        for interest in user_interests[:3]:  # Limit to top 3 interests
            courses = self.search_courses(interest, limit=5)
            all_recommendations.extend(courses)
        
        # If career goal specified, search for that too
        if career_goal:
            career_courses = self.search_courses(career_goal, limit=5)
            all_recommendations.extend(career_courses)
        
        # Remove duplicates and sort by relevance
        unique_courses = self._remove_duplicates(all_recommendations)
        
        return unique_courses[:10]  # Return top 10 recommendations
    
    def get_trending_courses(self, category: Optional[str] = None) -> List[Dict]:
        """
        Get trending/popular courses
        
        Args:
            category: Optional category filter (e.g., "data-science", "business")
            
        Returns:
            List of trending courses
        """
        query = category if category else "popular courses"
        return self.search_courses(query, limit=10)
    
    def _format_courses(self, api_response: Dict) -> List[Dict]:
        """Format Coursera API response into standardized course objects"""
        courses = []
        
        elements = api_response.get("elements", [])
        partners = api_response.get("linked", {}).get("partners.v1", [])
        
        # Create partner lookup
        partner_lookup = {p.get("id"): p.get("name", "Unknown") for p in partners}
        
        for element in elements:
            course = {
                "id": element.get("id"),
                "name": element.get("name"),
                "description": element.get("description", "No description available"),
                "url": f"https://www.coursera.org/learn/{element.get('slug', '')}",
                "image_url": element.get("photoUrl", ""),
                "workload": element.get("workload", "Self-paced"),
                "partner": partner_lookup.get(element.get("partnerIds", [None])[0], "Coursera"),
                "type": element.get("courseType", "Course"),
                "certificates": element.get("certificates", []),
                "source": "coursera",
                "recommended_at": datetime.now().isoformat()
            }
            courses.append(course)
        
        return courses
    
    def _remove_duplicates(self, courses: List[Dict]) -> List[Dict]:
        """Remove duplicate courses based on course ID"""
        seen_ids = set()
        unique_courses = []
        
        for course in courses:
            course_id = course.get("id")
            if course_id and course_id not in seen_ids:
                seen_ids.add(course_id)
                unique_courses.append(course)
        
        return unique_courses
    
    def _get_fallback_courses(self, query: str) -> List[Dict]:
        """Return curated fallback courses when API fails"""
        
        # Curated course recommendations for common topics
        fallback_database = {
            "machine learning": [
                {
                    "id": "ml-stanford",
                    "name": "Machine Learning by Stanford University",
                    "description": "Learn about the most effective machine learning techniques, and gain practice implementing them.",
                    "url": "https://www.coursera.org/learn/machine-learning",
                    "image_url": "https://d3njjcbhbojbot.cloudfront.net/api/utilities/v1/imageproxy/https://coursera-course-photos.s3.amazonaws.com/fb/689050d3ba11e59e07bfcc9ba1a766/Icon.png",
                    "workload": "54 hours",
                    "partner": "Stanford University",
                    "type": "Course",
                    "source": "coursera",
                    "recommended_at": datetime.now().isoformat()
                }
            ],
            "python": [
                {
                    "id": "python-for-everybody",
                    "name": "Python for Everybody Specialization",
                    "description": "Learn to Program and Analyze Data with Python. Develop programs to gather, clean, analyze, and visualize data.",
                    "url": "https://www.coursera.org/specializations/python",
                    "image_url": "https://d3njjcbhbojbot.cloudfront.net/api/utilities/v1/imageproxy/https://coursera-course-photos.s3.amazonaws.com/3b/c2c740f67f11e5b361df671c42a772/icon_python4everybody.png",
                    "workload": "8 months",
                    "partner": "University of Michigan",
                    "type": "Specialization",
                    "source": "coursera",
                    "recommended_at": datetime.now().isoformat()
                }
            ],
            "data science": [
                {
                    "id": "data-science-specialization",
                    "name": "Data Science Specialization",
                    "description": "Launch Your Career in Data Science. Master data science skills with R.",
                    "url": "https://www.coursera.org/specializations/jhu-data-science",
                    "image_url": "https://d3njjcbhbojbot.cloudfront.net/api/utilities/v1/imageproxy/https://coursera-course-photos.s3.amazonaws.com/6d/2fb5d0afc311e5be8cb1db2f5ed195/Data-Science.png",
                    "workload": "11 months",
                    "partner": "Johns Hopkins University",
                    "type": "Specialization",
                    "source": "coursera",
                    "recommended_at": datetime.now().isoformat()
                }
            ]
        }
        
        # Find matching courses
        query_lower = query.lower()
        for topic, courses in fallback_database.items():
            if topic in query_lower:
                return courses
        
        # Return general recommendation if no match
        return [
            {
                "id": "learning-how-to-learn",
                "name": "Learning How to Learn",
                "description": "Learn powerful mental tools to help you master tough subjects",
                "url": "https://www.coursera.org/learn/learning-how-to-learn",
                "image_url": "https://d3njjcbhbojbot.cloudfront.net/api/utilities/v1/imageproxy/https://coursera-course-photos.s3.amazonaws.com/86/f6d270f7f311e5b60303611ab4e0ce/Learning_How_to_Learn_Logo_with_text.png",
                "workload": "15 hours",
                "partner": "McMaster University",
                "type": "Course",
                "source": "coursera",
                "recommended_at": datetime.now().isoformat()
            }
        ]


# Singleton instance
coursera_service = CourseraService()
