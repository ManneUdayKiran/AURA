"""
User Profile Service
Handles user profile CRUD operations and onboarding flow
"""

import logging
from typing import Optional, Dict, Any, List
from datetime import datetime
from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId

from app.models.user_profile import UserProfileCreate, UserProfileUpdate, UserProfileInDB
from app.database.mongodb import get_database

logger = logging.getLogger(__name__)

class UserProfileService:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db
        self.collection = db.user_profiles

    async def create_profile(self, user_id: str, profile_data: UserProfileCreate) -> UserProfileInDB:
        """Create a new user profile"""
        try:
            # Check if profile already exists
            existing_profile = await self.collection.find_one({"user_id": user_id})
            if existing_profile:
                raise ValueError("User profile already exists")

            # Create new profile
            profile_dict = profile_data.dict()
            profile_dict["user_id"] = user_id
            profile_dict["_id"] = str(ObjectId())
            profile_dict["created_at"] = datetime.utcnow()
            profile_dict["updated_at"] = datetime.utcnow()

            result = await self.collection.insert_one(profile_dict)
            if not result.inserted_id:
                raise Exception("Failed to create profile")

            profile_dict["_id"] = str(result.inserted_id)
            return UserProfileInDB(**profile_dict)

        except Exception as e:
            logger.error(f"Error creating user profile: {str(e)}")
            raise

    async def get_profile_by_user_id(self, user_id: str) -> Optional[UserProfileInDB]:
        """Get user profile by user ID"""
        try:
            profile = await self.collection.find_one({"user_id": user_id})
            if profile:
                profile["_id"] = str(profile["_id"])
                return UserProfileInDB(**profile)
            return None
        except Exception as e:
            logger.error(f"Error getting user profile: {str(e)}")
            raise

    async def update_profile(self, user_id: str, profile_data: UserProfileUpdate) -> Optional[UserProfileInDB]:
        """Update user profile"""
        try:
            # Only update fields that are provided
            update_data = {k: v for k, v in profile_data.dict().items() if v is not None}
            if not update_data:
                # If no data to update, just return existing profile
                return await self.get_profile_by_user_id(user_id)

            update_data["updated_at"] = datetime.utcnow()

            result = await self.collection.update_one(
                {"user_id": user_id},
                {"$set": update_data}
            )

            if result.modified_count == 0:
                return None

            return await self.get_profile_by_user_id(user_id)

        except Exception as e:
            logger.error(f"Error updating user profile: {str(e)}")
            raise

    async def delete_profile(self, user_id: str) -> bool:
        """Delete user profile"""
        try:
            result = await self.collection.delete_one({"user_id": user_id})
            return result.deleted_count > 0
        except Exception as e:
            logger.error(f"Error deleting user profile: {str(e)}")
            raise

    async def check_username_availability(self, username: str, exclude_user_id: Optional[str] = None) -> bool:
        """Check if username is available"""
        try:
            query = {"username": {"$regex": f"^{username}$", "$options": "i"}}  # Case insensitive
            if exclude_user_id:
                query["user_id"] = {"$ne": exclude_user_id}
            
            profile = await self.collection.find_one(query)
            return profile is None
        except Exception as e:
            logger.error(f"Error checking username availability: {str(e)}")
            raise

    async def update_onboarding_step(self, user_id: str, step_data: Dict[str, Any]) -> bool:
        """Update specific onboarding step data"""
        try:
            update_data = {
                **step_data,
                "updated_at": datetime.utcnow()
            }

            result = await self.collection.update_one(
                {"user_id": user_id},
                {"$set": update_data},
                upsert=True  # Create if doesn't exist
            )

            return result.modified_count > 0 or result.upserted_id is not None
        except Exception as e:
            logger.error(f"Error updating onboarding step: {str(e)}")
            raise

    async def complete_onboarding(self, user_id: str) -> bool:
        """Mark onboarding as completed"""
        try:
            result = await self.collection.update_one(
                {"user_id": user_id},
                {
                    "$set": {
                        "onboarding_completed": True,
                        "updated_at": datetime.utcnow()
                    }
                }
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"Error completing onboarding: {str(e)}")
            raise

    async def is_onboarding_completed(self, user_id: str) -> bool:
        """Check if user has completed onboarding"""
        try:
            profile = await self.collection.find_one({"user_id": user_id})
            if profile:
                return profile.get("onboarding_completed", False)
            return False  # If no profile exists, onboarding not completed
        except Exception as e:
            logger.error(f"Error checking onboarding status: {str(e)}")
            return False  # Default to not completed on error

    async def get_user_interests_suggestions(self) -> List[str]:
        """Get common interests for suggestions"""
        try:
            # Aggregate common interests
            pipeline = [
                {"$unwind": "$interests"},
                {"$group": {"_id": "$interests", "count": {"$sum": 1}}},
                {"$sort": {"count": -1}},
                {"$limit": 20},
                {"$project": {"interest": "$_id", "_id": 0}}
            ]

            cursor = self.collection.aggregate(pipeline)
            results = await cursor.to_list(length=20)
            
            suggestions = [item["interest"] for item in results]
            
            # Add default suggestions if not enough from database
            default_suggestions = [
                "Programming", "Web Development", "Machine Learning", "AI",
                "Data Science", "Mobile Development", "Design", "Photography",
                "Music", "Gaming", "Reading", "Writing", "Fitness", "Travel",
                "Cooking", "Art", "Technology", "Science", "Business", "Education"
            ]
            
            # Combine and remove duplicates
            all_suggestions = list(dict.fromkeys(suggestions + default_suggestions))
            return all_suggestions[:20]

        except Exception as e:
            logger.error(f"Error getting interest suggestions: {str(e)}")
            # Return default suggestions if error
            return [
                "Programming", "Web Development", "Machine Learning", "AI",
                "Data Science", "Mobile Development", "Design", "Photography",
                "Music", "Gaming", "Reading", "Writing", "Fitness", "Travel"
            ]

def get_user_profile_service() -> UserProfileService:
    """Dependency to get user profile service"""
    db = get_database()
    return UserProfileService(db)