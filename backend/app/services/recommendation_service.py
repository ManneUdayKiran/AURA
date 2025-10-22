"""
Recommendation Service for Jobs and Courses
Handles skill gap analysis and personalized recommendations
"""

import logging
from typing import List, Dict, Optional, Any
from app.services.coursera_service import coursera_service

logger = logging.getLogger(__name__)

# In-demand skills for various job roles (simplified for demo)
IN_DEMAND_SKILLS = {
    "data_scientist": ["python", "machine learning", "sql", "pandas", "numpy", "data science", "deep learning", "statistics"],
    "software_engineer": ["python", "java", "javascript", "react", "node", "git", "sql", "aws", "docker"],
    "web_developer": ["html", "css", "javascript", "react", "node", "git", "sql"],
    "machine_learning_engineer": ["python", "machine learning", "deep learning", "tensorflow", "pytorch", "nlp", "aws"],
    "devops_engineer": ["docker", "kubernetes", "aws", "azure", "linux", "git", "ci/cd"],
    "project_manager": ["project management", "leadership", "communication", "teamwork"],
    "general": ["python", "javascript", "sql", "git", "communication", "teamwork", "problem solving"]
}

# Mock job listings (in production, fetch from real job APIs)
MOCK_JOB_LISTINGS = [
    {
        "id": "job-1",
        "title": "Data Scientist",
        "company": "Tech Corp",
        "location": "Remote",
        "description": "Looking for a data scientist with Python, ML, and SQL skills",
        "required_skills": ["python", "machine learning", "sql", "pandas", "data science"],
        "url": "https://example.com/jobs/data-scientist"
    },
    {
        "id": "job-2",
        "title": "Software Engineer",
        "company": "StartupXYZ",
        "location": "San Francisco, CA",
        "description": "Full-stack developer needed with React and Node.js experience",
        "required_skills": ["javascript", "react", "node", "git", "sql"],
        "url": "https://example.com/jobs/software-engineer"
    },
    {
        "id": "job-3",
        "title": "Machine Learning Engineer",
        "company": "AI Solutions",
        "location": "New York, NY",
        "description": "ML engineer to build and deploy ML models",
        "required_skills": ["python", "machine learning", "deep learning", "tensorflow", "aws"],
        "url": "https://example.com/jobs/ml-engineer"
    },
    {
        "id": "job-4",
        "title": "DevOps Engineer",
        "company": "Cloud Systems",
        "location": "Remote",
        "description": "DevOps engineer with Docker, Kubernetes, and AWS experience",
        "required_skills": ["docker", "kubernetes", "aws", "linux", "git"],
        "url": "https://example.com/jobs/devops-engineer"
    }
]


class RecommendationService:
    """Service for generating job and course recommendations"""

    def analyze_skill_gap(
        self, 
        user_skills: List[str], 
        target_role: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Analyze skill gaps based on user's current skills and target role
        
        Args:
            user_skills: List of skills user currently has
            target_role: Target job role (e.g., "data_scientist")
            
        Returns:
            Dict with missing_skills, matching_skills, and gap_percentage
        """
        # Normalize skills to lowercase
        user_skills_lower = [skill.lower() for skill in user_skills]
        
        # Determine required skills based on target role
        if target_role and target_role in IN_DEMAND_SKILLS:
            required_skills = IN_DEMAND_SKILLS[target_role]
        else:
            required_skills = IN_DEMAND_SKILLS["general"]
        
        # Find matching and missing skills
        matching_skills = [skill for skill in required_skills if skill in user_skills_lower]
        missing_skills = [skill for skill in required_skills if skill not in user_skills_lower]
        
        # Calculate gap percentage
        gap_percentage = (len(missing_skills) / len(required_skills)) * 100 if required_skills else 0
        
        return {
            "matching_skills": matching_skills,
            "missing_skills": missing_skills,
            "required_skills": required_skills,
            "gap_percentage": round(gap_percentage, 2),
            "skill_match_count": len(matching_skills),
            "total_required": len(required_skills)
        }

    def recommend_jobs(
        self, 
        user_skills: List[str],
        location_preference: Optional[str] = None,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Recommend jobs based on user skills
        
        Args:
            user_skills: List of skills user has
            location_preference: Preferred job location
            limit: Maximum number of jobs to return
            
        Returns:
            List of job recommendations with match scores
        """
        user_skills_lower = [skill.lower() for skill in user_skills]
        job_recommendations = []
        
        for job in MOCK_JOB_LISTINGS:
            # Calculate skill match score
            required_skills = job["required_skills"]
            matching_skills = [skill for skill in required_skills if skill in user_skills_lower]
            match_score = (len(matching_skills) / len(required_skills)) * 100 if required_skills else 0
            
            # Only recommend if at least 30% match
            if match_score >= 30:
                job_rec = {
                    **job,
                    "match_score": round(match_score, 2),
                    "matching_skills": matching_skills,
                    "missing_skills": [skill for skill in required_skills if skill not in user_skills_lower]
                }
                job_recommendations.append(job_rec)
        
        # Sort by match score (highest first)
        job_recommendations.sort(key=lambda x: x["match_score"], reverse=True)
        
        return job_recommendations[:limit]

    def recommend_courses_for_skill_gaps(
        self,
        missing_skills: List[str],
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Recommend Coursera courses to fill skill gaps
        
        Args:
            missing_skills: List of skills user needs to learn
            limit: Maximum number of courses to return
            
        Returns:
            List of course recommendations
        """
        all_courses = []
        
        # Search for courses for each missing skill
        for skill in missing_skills[:5]:  # Limit to top 5 missing skills
            try:
                courses = coursera_service.search_courses(skill, limit=3)
                for course in courses:
                    course["fills_skill_gap"] = skill
                all_courses.extend(courses)
            except Exception as e:
                logger.error(f"Error fetching courses for skill {skill}: {e}")
        
        # Remove duplicates
        unique_courses = []
        seen_ids = set()
        for course in all_courses:
            if course["id"] not in seen_ids:
                seen_ids.add(course["id"])
                unique_courses.append(course)
        
        return unique_courses[:limit]

    def get_personalized_recommendations(
        self,
        user_profile: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Get comprehensive recommendations (jobs + courses) for a user
        
        Args:
            user_profile: User profile dict with skills, interests, role, etc.
            
        Returns:
            Dict with job recommendations, course recommendations, and skill gap analysis
        """
        # Extract user data
        resume_skills = user_profile.get("resume_skills", [])
        interests = user_profile.get("interests", [])
        role = user_profile.get("role")
        location = user_profile.get("location")
        
        # Combine resume skills and interests
        all_skills = list(set(resume_skills + interests))
        
        # Fallback: if no resume skills, use interests and trending courses
        if not resume_skills:
            logger.info("No resume skills found, using interests and trending courses")
            trending_courses = coursera_service.get_trending_courses()
            interest_courses = []
            for interest in interests[:3]:
                interest_courses.extend(coursera_service.search_courses(interest, limit=3))
            
            return {
                "skill_gap_analysis": None,
                "job_recommendations": [],
                "course_recommendations": trending_courses + interest_courses[:10],
                "fallback_mode": True,
                "message": "Upload your resume to get personalized job recommendations and skill gap analysis"
            }
        
        # Perform skill gap analysis
        skill_gap = self.analyze_skill_gap(all_skills, role)
        
        # Recommend jobs
        job_recommendations = self.recommend_jobs(all_skills, location)
        
        # Recommend courses for skill gaps
        course_recommendations = self.recommend_courses_for_skill_gaps(
            skill_gap["missing_skills"]
        )
        
        return {
            "skill_gap_analysis": skill_gap,
            "job_recommendations": job_recommendations,
            "course_recommendations": course_recommendations,
            "fallback_mode": False
        }


# Singleton instance
recommendation_service = RecommendationService()
