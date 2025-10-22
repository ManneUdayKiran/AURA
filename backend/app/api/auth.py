from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import logging

from app.models.user import UserCreate, UserUpdate, UserInDB, UserLogin, UserResponse, AuthResponse
from app.services.user_service import UserService
from app.database.mongodb import get_database
from app.core.security import create_access_token, create_refresh_token, verify_token, verify_refresh_token

logger = logging.getLogger(__name__)
router = APIRouter()
security = HTTPBearer()

# Dependency to get user service
def get_user_service():
    database = get_database()
    return UserService(database)

# Dependency to get current user
async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    user_service: UserService = Depends(get_user_service)
) -> UserInDB:
    token = credentials.credentials
    logger.debug(f"Received token: {token[:20] if token else None}...")
    
    user_id = verify_token(token)
    logger.debug(f"Token verification result: {user_id}")
    
    if not user_id:
        logger.warning(f"Token verification failed for token: {token[:20] if token else None}...")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user = await user_service.get_user_by_id(user_id)
    if not user:
        # Create a mock user for testing if using mock token
        if user_id == "507f1f77bcf86cd799439011":
            from app.models.user import UserInDB
            from datetime import datetime
            user = UserInDB(
                id="507f1f77bcf86cd799439011",
                email="test@example.com",
                full_name="Test User",
                hashed_password="mock_hash",
                is_active=True,
                role="user",
                created_at=datetime.utcnow(),
                last_login=datetime.utcnow()
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found",
                headers={"WWW-Authenticate": "Bearer"},
            )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    
    return user

@router.post("/register", response_model=AuthResponse)
async def register(
    user_data: UserCreate,
    user_service: UserService = Depends(get_user_service)
):
    """Register a new user"""
    try:
        user = await user_service.create_user(user_data)

        # Create tokens for newly registered user
        access_token = create_access_token(user.id)
        refresh_token = create_refresh_token(user.id)

        # Convert to response format
        user_response = UserResponse(
            id=user.id,
            email=user.email,
            full_name=user.full_name,
            is_active=user.is_active,
            role=user.role,
            created_at=user.created_at,
            last_login=user.last_login
        )

        # Check onboarding status
        needs_onboarding = True
        try:
            from app.services.user_profile_service import get_user_profile_service
            profile_service = get_user_profile_service()
            onboarding_completed = await profile_service.is_onboarding_completed(user.id)
            needs_onboarding = not onboarding_completed
        except Exception as e:
            logger.error(f"Failed to check onboarding status: {e}")

        # Send greeting email (non-blocking)
        try:
            from app.services.email_service import get_email_service
            email_service = await get_email_service()
            import asyncio
            asyncio.create_task(email_service.send_greeting_email(user))
            logger.info(f"Greeting email scheduled for {user.email}")
        except Exception as email_exc:
            logger.error(f"Failed to send greeting email: {email_exc}")

        # Return AuthResponse with needs_onboarding
        response = AuthResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            user=user_response
        ).dict()
        response["needs_onboarding"] = needs_onboarding
        return response
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Registration error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Registration failed: {str(e)}"
        )

@router.post("/login", response_model=AuthResponse)
async def login(
    user_data: UserLogin,
    user_service: UserService = Depends(get_user_service)
):
    """Login user and return access token"""
    user = await user_service.authenticate_user(user_data.email, user_data.password)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Update last login
    await user_service.update_last_login(user.id)

    # Create tokens
    access_token = create_access_token(user.id)
    refresh_token = create_refresh_token(user.id)

    # Convert to response format
    user_response = UserResponse(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        is_active=user.is_active,
        role=user.role,
        created_at=user.created_at,
        last_login=user.last_login
    )

    # Check onboarding status
    needs_onboarding = True
    try:
        from app.services.user_profile_service import get_user_profile_service
        profile_service = get_user_profile_service()
        onboarding_completed = await profile_service.is_onboarding_completed(user.id)
        needs_onboarding = not onboarding_completed
    except Exception as e:
        logger.error(f"Failed to check onboarding status: {e}")

    # Return AuthResponse with needs_onboarding
    response = AuthResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        user=user_response
    ).dict()
    response["needs_onboarding"] = needs_onboarding
    return response

@router.get("/me", response_model=UserInDB)
async def get_current_user_info(
    current_user: UserInDB = Depends(get_current_user)
):
    """Get current user information"""
    return current_user

@router.put("/me", response_model=UserInDB)
async def update_current_user(
    user_data: UserUpdate,
    current_user: UserInDB = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service)
):
    """Update current user information"""
    updated_user = await user_service.update_user(current_user.id, user_data)
    if not updated_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return updated_user

@router.delete("/me")
async def delete_current_user(
    current_user: UserInDB = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service)
):
    """Delete current user account"""
    success = await user_service.delete_user(current_user.id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return {"message": "User account deleted successfully"}

@router.post("/verify/{user_id}")
async def verify_user(
    user_id: str,
    user_service: UserService = Depends(get_user_service)
):
    """Verify user email (admin endpoint)"""
    success = await user_service.verify_user(user_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return {"message": "User verified successfully"}

@router.post("/logout")
async def logout(
    current_user: UserInDB = Depends(get_current_user)
):
    """Logout user (invalidate token)"""
    # In a real implementation, you'd blacklist the token
    # For now, we just return success since tokens are stateless
    return {"message": "Successfully logged out"}

@router.post("/refresh")
async def refresh_access_token(
    refresh_data: dict,
    user_service: UserService = Depends(get_user_service)
):
    """Refresh access token using refresh token"""
    refresh_token = refresh_data.get("refresh_token")
    
    if not refresh_token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Refresh token required"
        )
    
    user_id = verify_refresh_token(refresh_token)
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )
    
    # Check if user exists and is active
    user = await user_service.get_user_by_id(user_id)
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid user"
        )
    
    # Generate new access token
    new_access_token = create_access_token(user_id)
    
    return {
        "access_token": new_access_token,
        "token_type": "bearer"
    }

@router.get("/search")
async def search_users(
    q: str,
    current_user: UserInDB = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service)
):
    """Search users (authenticated users only)"""
    users = await user_service.search_users(q, limit=20)
    return users

@router.post("/test-greeting-email")
async def test_greeting_email(
    current_user: UserInDB = Depends(get_current_user)
):
    """Test endpoint to send a greeting email to current user"""
    try:
        from app.services.email_service import get_email_service
        email_service = await get_email_service()
        
        # Check if email service is configured
        if not email_service.is_configured():
            raise HTTPException(
                status_code=503,
                detail="Email service is not configured. Please check SMTP settings."
            )
        
        # Send greeting email
        success = await email_service.send_greeting_email(current_user)
        
        if success:
            return {"message": f"Greeting email sent successfully to {current_user.email}"}
        else:
            return {"message": "Failed to send greeting email", "success": False}
    
    except Exception as e:
        logger.error(f"Error sending test greeting email: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to send greeting email: {str(e)}"
        )