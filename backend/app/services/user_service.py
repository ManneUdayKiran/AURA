from typing import Optional, List
from datetime import datetime
from pymongo import DESCENDING
from bson import ObjectId
import logging

from app.models.user import UserInDB, UserCreate, UserUpdate, UserRole
from app.core.security import get_password_hash, verify_password

logger = logging.getLogger(__name__)

class UserService:
    def __init__(self, database):
        self.database = database
        self.collection = database.users

    async def create_user(self, user_data: UserCreate) -> UserInDB:
        """Create a new user"""
        # Check if user already exists
        existing_user = await self.get_user_by_email(user_data.email)
        if existing_user:
            raise ValueError("User with this email already exists")

        # Hash password
        hashed_password = get_password_hash(user_data.password)
        
        # Create user document
        user_doc = {
            "email": user_data.email,
            "full_name": user_data.full_name,
            "hashed_password": hashed_password,
            "role": user_data.role or UserRole.USER,
            "is_active": True,
            "is_verified": False,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "last_login": None,
            "preferences": {
                "theme": "light",
                "notifications": True,
                "language": "en"
            },
            "profile": {
                "avatar_url": None,
                "bio": None,
                "timezone": "UTC"
            }
        }

        result = await self.collection.insert_one(user_doc)
        user_doc["_id"] = str(result.inserted_id)  # Convert ObjectId to string
        
        logger.info(f"Created new user: {user_data.email}")
        return UserInDB(**user_doc)

    async def get_user_by_id(self, user_id: str) -> Optional[UserInDB]:
        """Get user by ID"""
        try:
            user_doc = await self.collection.find_one({"_id": ObjectId(user_id)})
            if user_doc:
                # Convert ObjectId to string for Pydantic validation
                user_doc["_id"] = str(user_doc["_id"])
                return UserInDB(**user_doc)
            return None
        except Exception as e:
            logger.error(f"Error getting user by ID {user_id}: {e}")
            return None

    async def get_user_by_email(self, email: str) -> Optional[UserInDB]:
        """Get user by email"""
        try:
            user_doc = await self.collection.find_one({"email": email})
            if user_doc:
                # Convert ObjectId to string for Pydantic validation
                user_doc["_id"] = str(user_doc["_id"])
                return UserInDB(**user_doc)
            return None
        except Exception as e:
            logger.error(f"Error getting user by email {email}: {e}")
            return None



    async def update_user(self, user_id: str, user_data: UserUpdate) -> Optional[UserInDB]:
        """Update user"""
        try:
            update_data = user_data.dict(exclude_unset=True)
            if not update_data:
                return await self.get_user_by_id(user_id)

            update_data["updated_at"] = datetime.utcnow()

            # Handle password update
            if "password" in update_data:
                update_data["hashed_password"] = get_password_hash(update_data.pop("password"))

            result = await self.collection.update_one(
                {"_id": ObjectId(user_id)},
                {"$set": update_data}
            )

            if result.modified_count:
                return await self.get_user_by_id(user_id)
            return None
        except Exception as e:
            logger.error(f"Error updating user {user_id}: {e}")
            return None

    async def delete_user(self, user_id: str) -> bool:
        """Delete user (soft delete)"""
        try:
            result = await self.collection.update_one(
                {"_id": ObjectId(user_id)},
                {"$set": {"is_active": False, "updated_at": datetime.utcnow()}}
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"Error deleting user {user_id}: {e}")
            return False

    async def authenticate_user(self, email: str, password: str) -> Optional[UserInDB]:
        """Authenticate user with email and password"""
        user = await self.get_user_by_email(email)
        if not user or not user.is_active:
            return None
        
        if not verify_password(password, user.hashed_password):
            return None
            
        # Update last login
        await self.collection.update_one(
            {"_id": ObjectId(user.id)},
            {"$set": {"last_login": datetime.utcnow()}}
        )
        
        return user

    async def update_last_login(self, user_id: str) -> None:
        """Update user's last login time"""
        try:
            await self.collection.update_one(
                {"_id": ObjectId(user_id)},
                {"$set": {"last_login": datetime.utcnow()}}
            )
        except Exception as e:
            logger.error(f"Error updating last login for user {user_id}: {e}")

    async def verify_user(self, user_id: str) -> bool:
        """Verify user email"""
        try:
            result = await self.collection.update_one(
                {"_id": ObjectId(user_id)},
                {"$set": {"is_verified": True, "updated_at": datetime.utcnow()}}
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"Error verifying user {user_id}: {e}")
            return False

    async def get_users(self, 
                       skip: int = 0, 
                       limit: int = 100,
                       role: Optional[UserRole] = None,
                       is_active: Optional[bool] = None) -> List[UserInDB]:
        """Get users with pagination and filters"""
        try:
            query = {}
            if role:
                query["role"] = role
            if is_active is not None:
                query["is_active"] = is_active

            cursor = self.collection.find(query).skip(skip).limit(limit).sort("created_at", DESCENDING)
            users = []
            async for user_doc in cursor:
                # Convert ObjectId to string for Pydantic validation
                user_doc["_id"] = str(user_doc["_id"])
                users.append(UserInDB(**user_doc))
            
            return users
        except Exception as e:
            logger.error(f"Error getting users: {e}")
            return []

    async def count_users(self, 
                         role: Optional[UserRole] = None,
                         is_active: Optional[bool] = None) -> int:
        """Count users with filters"""
        try:
            query = {}
            if role:
                query["role"] = role
            if is_active is not None:
                query["is_active"] = is_active

            return await self.collection.count_documents(query)
        except Exception as e:
            logger.error(f"Error counting users: {e}")
            return 0

    async def search_users(self, search_term: str, limit: int = 20) -> List[UserInDB]:
        """Search users by email or full name"""
        try:
            query = {
                "$or": [
                    {"email": {"$regex": search_term, "$options": "i"}},
                    {"full_name": {"$regex": search_term, "$options": "i"}}
                ],
                "is_active": True
            }
            
            cursor = self.collection.find(query).limit(limit)
            users = []
            async for user_doc in cursor:
                # Convert ObjectId to string for Pydantic validation
                user_doc["_id"] = str(user_doc["_id"])
                users.append(UserInDB(**user_doc))
            
            return users
        except Exception as e:
            logger.error(f"Error searching users: {e}")
            return []