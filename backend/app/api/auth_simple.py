"""
Simplified Auth API for development
"""

from fastapi import APIRouter, HTTPException, status, Depends, Header
from fastapi.security import HTTPBearer
from pydantic import BaseModel
from typing import Optional
import logging
import jwt

from app.models.user import UserInDB

logger = logging.getLogger(__name__)
router = APIRouter()

# Simple auth models
class LoginRequest(BaseModel):
    email: str
    password: str

class AuthResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: dict
    needs_onboarding: bool = False

class UserResponse(BaseModel):
    id: str
    email: str
    full_name: str
    is_active: bool = True

@router.post("/login", response_model=AuthResponse)
async def login(credentials: LoginRequest):
    """Simple login that accepts any credentials for development
    
    Note: This endpoint does NOT send greeting emails - emails are only sent during registration
    """
    try:
        # For development, accept any non-empty credentials
        if not credentials.email or not credentials.password:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email and password are required"
            )
        
        # Mock user data - use consistent ID format with get_current_user
        user_id = "mock_user_" + credentials.email.replace("@", "_at_")
        user_data = {
            "id": user_id,
            "email": credentials.email,
            "full_name": "Development User",
            "is_active": True,
            "role": "user"
        }
        
        # Mock tokens (not secure, just for development)
        mock_token = "mock_access_token_" + credentials.email.replace("@", "_at_")
        
        # Check if user needs onboarding by checking their profile
        needs_onboarding = True  # Default for development users
        try:
            from app.services.user_profile_service import UserProfileService
            from app.database.mongodb import get_database
            
            # Get user ID from email for mock system
            user_id = user_data["id"]
            
            # Check if user has completed onboarding
            profile_service = UserProfileService(get_database())
            onboarding_completed = await profile_service.is_onboarding_completed(user_id)
            needs_onboarding = not onboarding_completed
            
            logger.debug(f"User {credentials.email} onboarding status: completed={onboarding_completed}, needs={needs_onboarding}")
            
        except Exception as e:
            logger.warning(f"Failed to check onboarding status for {credentials.email}: {e}")
            # Default to needs onboarding if check fails
            needs_onboarding = True
        
        return AuthResponse(
            access_token=mock_token,
            refresh_token="mock_refresh_token",
            token_type="bearer",
            user=user_data,
            needs_onboarding=needs_onboarding
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Authentication service error"
        )

@router.post("/register", response_model=AuthResponse)
async def register(credentials: LoginRequest):
    """Simple registration that accepts any credentials for development
    
    Note: This endpoint sends a welcome greeting email ONLY ONCE during user registration
    """
    try:
        if not credentials.email or not credentials.password:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email and password are required"
            )
        
        # Mock user data - use consistent ID format with get_current_user
        user_id = "mock_user_" + credentials.email.replace("@", "_at_")
        user_data = {
            "id": user_id,
            "email": credentials.email,
            "full_name": "New User",
            "is_active": True,
            "role": "user"
        }
        
        # Send greeting email to new user ONLY (once during registration)
        try:
            from app.services.email_service import get_email_service
            from app.models.user import UserInDB
            from datetime import datetime
            
            # Create a mock user object for email service
            new_user = UserInDB(
                id=user_data["id"],
                email=credentials.email,
                full_name="New User",
                hashed_password="mock_hash",
                is_active=True,
                role="user",
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            
            email_service = await get_email_service()
            
            # Check if email service is configured
            if email_service.is_configured():
                # Send greeting email synchronously to ensure it's sent during registration
                email_success = await email_service.send_greeting_email(new_user)
                if email_success:
                    logger.info(f"✅ Welcome email sent successfully to new user: {credentials.email}")
                else:
                    logger.warning(f"⚠️ Welcome email failed to send to new user: {credentials.email}")
            else:
                logger.warning("⚠️ Email service not configured - greeting email not sent")
                
        except Exception as email_exc:
            logger.error(f"❌ Failed to send welcome email to new user {credentials.email}: {email_exc}")
        
        # Mock tokens
        mock_token = "mock_access_token_" + credentials.email.replace("@", "_at_")
        
        # New users always need onboarding
        needs_onboarding = True
        
        return AuthResponse(
            access_token=mock_token,
            refresh_token="mock_refresh_token",
            token_type="bearer",
            user=user_data,
            needs_onboarding=needs_onboarding
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Registration error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Registration service error"
        )

@router.get("/me", response_model=UserResponse)
async def get_current_user_info():
    """Get current user info - mock response for development"""
    return UserResponse(
        id="mock_user_123",
        email="dev@example.com",
        full_name="Development User",
        is_active=True
    )

@router.post("/logout")
async def logout():
    """Logout endpoint - returns success for development"""
    return {"message": "Logged out successfully"}

@router.post("/refresh")
async def refresh_token():
    """Refresh token endpoint - returns new mock token"""
    return {
        "access_token": "mock_refreshed_token",
        "refresh_token": "mock_new_refresh_token",
        "token_type": "bearer"
    }

@router.post("/test-greeting-email")
async def test_greeting_email():
    """Test endpoint to send a greeting email"""
    try:
        from app.services.email_service import get_email_service
        from app.models.user import UserInDB
        from datetime import datetime
        
        # Create a test user
        test_user = UserInDB(
            id="test_user_123",
            email="test@example.com",
            full_name="Test User",
            hashed_password="mock_hash",
            is_active=True,
            role="user",
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        email_service = await get_email_service()
        
        # Check if email service is configured
        if not email_service.is_configured():
            raise HTTPException(
                status_code=503,
                detail="Email service is not configured. Please check SMTP settings."
            )
        
        # Send greeting email
        success = await email_service.send_greeting_email(test_user)
        
        if success:
            return {"message": f"Greeting email sent successfully to {test_user.email}"}
        else:
            return {"message": "Failed to send greeting email", "success": False}
    
    except Exception as e:
        logger.error(f"Error sending test greeting email: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to send greeting email: {str(e)}"
        )


# Dependency to get current user from token
security = HTTPBearer()

# Dependency to get user service
def get_user_service():
    from app.database.mongodb import get_database
    from app.services.user_service import UserService
    database = get_database()
    return UserService(database)

async def get_current_user(
    credentials = Depends(security),
    user_service = Depends(get_user_service)
) -> UserInDB:
    """
    Dependency to get current user from Bearer token (supports mock tokens)
    """
    try:
        # Extract token from HTTPBearer credentials
        token = credentials.credentials
        logger.debug(f"Received token for validation: {token[:20] if token else 'None'}...")
        
        # Check if this is a mock token (for development)
        if token and token.startswith("mock_access_token_"):
            # Extract email from mock token
            email = token.replace("mock_access_token_", "").replace("_at_", "@")
            logger.debug(f"Mock token email: {email}")
            
            # For mock tokens, create a mock user since we don't have a real database entry
            mock_user = UserInDB(
                id="mock_user_" + email.replace("@", "_at_"),
                email=email,
                full_name="Development User",
                hashed_password="mock_hash",  # Required field
                is_active=True,
                is_verified=True,
                role="user",
                created_at="2024-01-01T00:00:00",
                updated_at="2024-01-01T00:00:00"
            )
            logger.debug(f"Successfully authenticated mock user: {email}")
            return mock_user
        else:
            # Try to decode as JWT token (for real auth)
            from app.core.config import get_settings
            
            settings = get_settings()
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
            email: str = payload.get("sub")
            logger.debug(f"JWT token payload email: {email}")
            
            if email is None:
                logger.warning("Token payload missing 'sub' field")
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Could not validate credentials - missing email",
                    headers={"WWW-Authenticate": "Bearer"},
                )
            
            user = await user_service.get_user_by_email(email)
            if user is None:
                logger.warning(f"User not found for email: {email}")
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="User not found",
                    headers={"WWW-Authenticate": "Bearer"},
                )
            logger.debug(f"Successfully authenticated JWT user: {email}")
            return user
            
    except jwt.PyJWTError as e:
        logger.warning(f"JWT validation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Could not validate credentials - {str(e)}",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except Exception as e:
        logger.error(f"Authentication error: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication failed",
            headers={"WWW-Authenticate": "Bearer"},
        )