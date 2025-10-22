"""
User Profile API Endpoints
Handles user onboarding, profile management, and avatar upload
"""

from fastapi import APIRouter, HTTPException, Depends, UploadFile, File

import logging
import os
import uuid
import aiofiles
from app.services.resume_parser import parse_resume_file
from app.services.recommendation_service import recommendation_service

from app.models.user import UserInDB
from app.models.user_profile import (
    UserProfileCreate, UserProfileUpdate, UserProfileResponse, 
    OnboardingStep, UserRole, EducationLevel
)
from app.services.user_profile_service import get_user_profile_service, UserProfileService
from app.api.auth import get_current_user

logger = logging.getLogger(__name__)
router = APIRouter()


# Avatar upload settings
AVATAR_UPLOAD_DIR = "static/avatars"
ALLOWED_AVATAR_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp"}
MAX_AVATAR_FILE_SIZE = 5 * 1024 * 1024  # 5MB
os.makedirs(AVATAR_UPLOAD_DIR, exist_ok=True)

# Resume upload settings
RESUME_UPLOAD_DIR = "static/resumes"
ALLOWED_RESUME_EXTENSIONS = {".pdf", ".doc", ".docx"}
MAX_RESUME_FILE_SIZE = 10 * 1024 * 1024  # 10MB
os.makedirs(RESUME_UPLOAD_DIR, exist_ok=True)

@router.get("/profile")
async def get_user_profile(
    current_user: UserInDB = Depends(get_current_user),
    profile_service: UserProfileService = Depends(get_user_profile_service)
):
    """Get current user's profile"""
    try:
        profile = await profile_service.get_profile_by_user_id(current_user.id)
        if not profile:
            # Return basic profile structure if none exists
            return {
                "user_id": current_user.id,
                "username": "",
                "onboarding_completed": False,
                "exists": False
            }
        
        return UserProfileResponse(**profile.dict())
    except Exception as e:
        logger.error(f"Error getting user profile: {str(e)}")
        raise HTTPException(status_code=500, detail="Error retrieving profile")

@router.post("/profile")
async def create_or_update_profile(
    profile_data: UserProfileCreate,
    current_user: UserInDB = Depends(get_current_user),
    profile_service: UserProfileService = Depends(get_user_profile_service)
):
    """Create or update user profile"""
    try:
        # Check if username is available
        if profile_data.username:
            is_available = await profile_service.check_username_availability(
                profile_data.username, 
                exclude_user_id=current_user.id
            )
            if not is_available:
                raise HTTPException(status_code=400, detail="Username is already taken")

        # Try to get existing profile
        existing_profile = await profile_service.get_profile_by_user_id(current_user.id)
        
        if existing_profile:
            # Update existing profile
            update_data = UserProfileUpdate(**profile_data.dict())
            profile = await profile_service.update_profile(current_user.id, update_data)
        else:
            # Create new profile
            profile = await profile_service.create_profile(current_user.id, profile_data)
        
        if not profile:
            raise HTTPException(status_code=500, detail="Failed to create/update profile")
            
        return UserProfileResponse(**profile.dict())
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error creating/updating profile: {str(e)}")
        raise HTTPException(status_code=500, detail="Error processing profile")

@router.patch("/profile")
async def update_profile_partial(
    profile_data: UserProfileUpdate,
    current_user: UserInDB = Depends(get_current_user),
    profile_service: UserProfileService = Depends(get_user_profile_service)
):
    """Partially update user profile (for onboarding steps)"""
    try:
        # Check username availability if provided
        if profile_data.username:
            is_available = await profile_service.check_username_availability(
                profile_data.username,
                exclude_user_id=current_user.id
            )
            if not is_available:
                raise HTTPException(status_code=400, detail="Username is already taken")

        profile = await profile_service.update_profile(current_user.id, profile_data)
        if not profile:
            raise HTTPException(status_code=404, detail="Profile not found")
            
        return UserProfileResponse(**profile.dict())
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error updating profile: {str(e)}")
        raise HTTPException(status_code=500, detail="Error updating profile")

@router.post("/onboarding/step")
async def update_onboarding_step(
    step_data: OnboardingStep,
    current_user: UserInDB = Depends(get_current_user),
    profile_service: UserProfileService = Depends(get_user_profile_service)
):
    """Update specific onboarding step"""
    try:
        success = await profile_service.update_onboarding_step(
            current_user.id, 
            step_data.data
        )
        if not success:
            raise HTTPException(status_code=500, detail="Failed to update onboarding step")
            
        return {"success": True, "step": step_data.step, "completed": step_data.completed}
    except Exception as e:
        logger.error(f"Error updating onboarding step: {str(e)}")
        raise HTTPException(status_code=500, detail="Error updating onboarding")

@router.post("/onboarding/complete")
async def complete_onboarding(
    current_user: UserInDB = Depends(get_current_user),
    profile_service: UserProfileService = Depends(get_user_profile_service)
):
    """Mark onboarding as completed"""
    try:
        success = await profile_service.complete_onboarding(current_user.id)
        if not success:
            raise HTTPException(status_code=500, detail="Failed to complete onboarding")
        
        return {"success": True, "message": "Onboarding completed successfully"}
    except Exception as e:
        logger.error(f"Error completing onboarding: {e}")
        raise HTTPException(status_code=500, detail="Failed to complete onboarding")

@router.post("/onboarding/reset")
async def reset_onboarding(
    current_user: UserInDB = Depends(get_current_user),
    profile_service: UserProfileService = Depends(get_user_profile_service)
):
    """Reset onboarding status for testing (development only)"""
    try:
        from datetime import datetime
        # Set onboarding_completed to False
        await profile_service.database.user_profiles.update_one(
            {"user_id": current_user.id},
            {
                "$set": {
                    "onboarding_completed": False,
                    "updated_at": datetime.utcnow()
                }
            }
        )
        return {"success": True, "message": "Onboarding status reset for testing"}
    except Exception as e:
        logger.error(f"Error resetting onboarding: {e}")
        raise HTTPException(status_code=500, detail="Failed to reset onboarding status")
    except Exception as e:
        logger.error(f"Error completing onboarding: {str(e)}")
        raise HTTPException(status_code=500, detail="Error completing onboarding")

@router.get("/username/check/{username}")
async def check_username_availability(
    username: str,
    current_user: UserInDB = Depends(get_current_user),
    profile_service: UserProfileService = Depends(get_user_profile_service)
):
    """Check if username is available"""
    try:
        is_available = await profile_service.check_username_availability(
            username,
            exclude_user_id=current_user.id
        )
        return {"username": username, "available": is_available}
    except Exception as e:
        logger.error(f"Error checking username: {str(e)}")
        raise HTTPException(status_code=500, detail="Error checking username")


@router.post("/avatar/upload")
async def upload_avatar(
    file: UploadFile = File(...),
    current_user: UserInDB = Depends(get_current_user),
    profile_service: UserProfileService = Depends(get_user_profile_service)
):
    """Upload user avatar"""
    try:
        if not file.filename:
            raise HTTPException(status_code=400, detail="No file provided")
        file_extension = os.path.splitext(file.filename)[1].lower()
        if file_extension not in ALLOWED_AVATAR_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type. Allowed: {', '.join(ALLOWED_AVATAR_EXTENSIONS)}"
            )
        content = await file.read()
        if len(content) > MAX_AVATAR_FILE_SIZE:
            raise HTTPException(status_code=400, detail="File too large. Maximum size: 5MB")
        filename = f"{uuid.uuid4()}{file_extension}"
        file_path = os.path.join(AVATAR_UPLOAD_DIR, filename)
        async with aiofiles.open(file_path, 'wb') as f:
            await f.write(content)
        avatar_url = f"/static/avatars/{filename}"
        update_data = UserProfileUpdate(avatar_url=avatar_url)
        profile = await profile_service.update_profile(current_user.id, update_data)
        if not profile:
            if os.path.exists(file_path):
                os.remove(file_path)
            raise HTTPException(status_code=500, detail="Failed to update profile with avatar")
        return {
            "success": True,
            "avatar_url": avatar_url,
            "filename": filename
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading avatar: {str(e)}")
        raise HTTPException(status_code=500, detail="Error uploading avatar")

# Resume upload endpoint
@router.post("/resume/upload")
async def upload_resume(
    file: UploadFile = File(...),
    current_user: UserInDB = Depends(get_current_user),
    profile_service: UserProfileService = Depends(get_user_profile_service)
):
    """Upload user resume (PDF/DOCX) and trigger parsing"""
    try:
        if not file.filename:
            raise HTTPException(status_code=400, detail="No file provided")
        file_extension = os.path.splitext(file.filename)[1].lower()
        if file_extension not in ALLOWED_RESUME_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type. Allowed: {', '.join(ALLOWED_RESUME_EXTENSIONS)}"
            )
        content = await file.read()
        if len(content) > MAX_RESUME_FILE_SIZE:
            raise HTTPException(status_code=400, detail="File too large. Maximum size: 10MB")
        filename = f"{current_user.id}_{uuid.uuid4()}{file_extension}"
        file_path = os.path.join(RESUME_UPLOAD_DIR, filename)
        async with aiofiles.open(file_path, 'wb') as f:
            await f.write(content)
        # Store resume file path in profile (optional)
        update_data = UserProfileUpdate()
        update_data_dict = update_data.dict(exclude_unset=True)
        update_data_dict['resume_file'] = file_path
        await profile_service.update_profile(current_user.id, UserProfileUpdate(**update_data_dict))
        # Trigger resume parsing (async, can be improved with background task)
        try:
            await parse_resume_file(file_path, current_user.id)
        except Exception as e:
            logger.error(f"Resume parsing failed: {e}")
        return {"success": True, "file_name": file.filename}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading resume: {str(e)}")
        raise HTTPException(status_code=500, detail="Error uploading resume")

# Resume status endpoint
@router.get("/resume/status")
async def get_resume_status(
    current_user: UserInDB = Depends(get_current_user),
    profile_service: UserProfileService = Depends(get_user_profile_service)
):
    """Get uploaded resume file name/status for current user"""
    try:
        profile = await profile_service.get_profile_by_user_id(current_user.id)
        if profile and getattr(profile, 'resume_file', None):
            file_name = os.path.basename(profile.resume_file)
            return {"uploaded": True, "file_name": file_name}
        return {"uploaded": False}
    except Exception as e:
        logger.error(f"Error getting resume status: {str(e)}")
        raise HTTPException(status_code=500, detail="Error getting resume status")

# Get personalized recommendations
@router.get("/recommendations")
async def get_user_recommendations(
    current_user: UserInDB = Depends(get_current_user),
    profile_service: UserProfileService = Depends(get_user_profile_service)
):
    """
    Get personalized job and course recommendations based on user profile and resume.
    Automatically performs skill gap analysis and recommends relevant courses.
    """
    try:
        profile = await profile_service.get_profile_by_user_id(current_user.id)
        if not profile:
            raise HTTPException(status_code=404, detail="Profile not found")
        
        # Convert profile to dict for recommendation service
        profile_dict = profile.dict()
        
        # Get recommendations
        recommendations = recommendation_service.get_personalized_recommendations(profile_dict)
        
        return recommendations
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting recommendations: {str(e)}")
        raise HTTPException(status_code=500, detail="Error getting recommendations")

@router.get("/interests/suggestions")
async def get_interest_suggestions(
    profile_service: UserProfileService = Depends(get_user_profile_service)
):
    """Get suggested interests for onboarding"""
    try:
        suggestions = await profile_service.get_user_interests_suggestions()
        return {"suggestions": suggestions}
    except Exception as e:
        logger.error(f"Error getting interest suggestions: {str(e)}")
        # Return default suggestions on error
        return {
            "suggestions": [
                "Programming", "Web Development", "Machine Learning", "AI",
                "Data Science", "Mobile Development", "Design", "Photography",
                "Music", "Gaming", "Reading", "Writing", "Fitness", "Travel"
            ]
        }

@router.get("/roles")
async def get_user_roles():
    """Get available user roles"""
    return {
        "roles": [
            {"value": role.value, "label": role.value.replace("_", " ").title()}
            for role in UserRole
        ]
    }

@router.get("/education-levels")
async def get_education_levels():
    """Get available education levels"""
    return {
        "education_levels": [
            {"value": level.value, "label": level.value.replace("_", " ").title()}
            for level in EducationLevel
        ]
    }