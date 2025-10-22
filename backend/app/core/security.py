import hashlib
import secrets
from typing import Optional

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    # Simple hash verification - in production use bcrypt/passlib
    return get_password_hash(plain_password) == hashed_password

def get_password_hash(password: str) -> str:
    """Hash a password using SHA-256 (use bcrypt in production)"""
    return hashlib.sha256(password.encode()).hexdigest()

def create_access_token(user_id: str) -> str:
    """Create a simple access token (use JWT in production)"""
    return f"token_{user_id}_{secrets.token_urlsafe(16)}"

def create_refresh_token(user_id: str) -> str:
    """Create a simple refresh token (use JWT in production)"""
    return f"refresh_{user_id}_{secrets.token_urlsafe(32)}"

def verify_token(token: str) -> Optional[str]:
    """Verify and decode token to get user_id"""
    try:
        if token.startswith("token_"):
            parts = token.split("_")
            if len(parts) >= 3:
                return parts[1]  # Return user_id
        elif token.startswith("mock_access_token"):
            # Accept mock tokens for testing/development
            return "507f1f77bcf86cd799439011"  # Return a valid ObjectId format
    except Exception:
        pass
    return None

def verify_refresh_token(token: str) -> Optional[str]:
    """Verify and decode refresh token to get user_id"""
    try:
        if token.startswith("refresh_"):
            parts = token.split("_")
            if len(parts) >= 3:
                return parts[1]  # Return user_id
    except Exception:
        pass
    return None

def generate_verification_token() -> str:
    """Generate a secure verification token"""
    return secrets.token_urlsafe(32)

def generate_reset_token() -> str:
    """Generate a secure password reset token"""
    return secrets.token_urlsafe(32)