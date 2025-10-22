"""
Dependency injection for FastAPI endpoints
"""

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.core.database import get_database
from app.core.security import verify_token
from app.models.user import UserInDB
from app.services.task_service import TaskService
from app.services.ai_service import AIService

security = HTTPBearer()

async def get_current_user(
    db=Depends(get_database),
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> UserInDB:
    """Get the current authenticated user"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        # Verify the token
        user_id = verify_token(credentials.credentials)
        if user_id is None:
            raise credentials_exception
    except Exception:
        raise credentials_exception
    
    # Get user from database
    user_doc = await db.users.find_one({"_id": user_id})
    if user_doc is None:
        raise credentials_exception
    
    # Convert to UserInDB model
    user_doc["id"] = str(user_doc["_id"])
    return UserInDB(**user_doc)

def get_task_service(db=Depends(get_database)) -> TaskService:
    """Get task service instance"""
    return TaskService(db)

def get_ai_service() -> AIService:
    """Get AI service instance"""
    return AIService()