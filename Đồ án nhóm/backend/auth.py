from fastapi import APIRouter, Depends, HTTPException, status, Header
from starlette.requests import Request
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from datetime import datetime, timedelta
from jose import JWTError, jwt
from typing import Optional
import os
from sqlalchemy.orm import Session

from backend.db import get_db
from backend.models import User
from backend.schemas import UserCreate, UserOut

# Try to import bcrypt, fallback to passlib if not available
try:
    import bcrypt
    USE_BCRYPT_DIRECT = True
except ImportError:
    # Fallback to passlib if bcrypt is not available directly
    from passlib.context import CryptContext
    USE_BCRYPT_DIRECT = False
    _pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

router = APIRouter(prefix="/auth", tags=["auth"])

# Use bcrypt directly if available, otherwise use passlib
# We handle truncation ourselves before calling bcrypt

SECRET_KEY = os.environ.get("JWT_SECRET", "change-me")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.environ.get("ACCESS_TOKEN_EXPIRE_MINUTES", 60 * 24))

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")


def _truncate_password(password: str) -> bytes:
    """
    Truncate password to 72 bytes (bcrypt limit).
    Returns bytes to pass directly to bcrypt.
    """
    password_bytes = password.encode('utf-8')
    
    # Truncate to 72 bytes if necessary
    if len(password_bytes) > 72:
        truncated_bytes = password_bytes[:72]
        # Remove trailing continuation bytes (0b10xxxxxx) to avoid invalid UTF-8
        while truncated_bytes and (truncated_bytes[-1] & 0b11000000) == 0b10000000:
            truncated_bytes = truncated_bytes[:-1]
        return truncated_bytes
    
    return password_bytes


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify password with bcrypt.
    Truncate password to 72 bytes if necessary (bcrypt limit).
    """
    # Truncate password to 72 bytes
    password_bytes = _truncate_password(plain_password)
    
    if USE_BCRYPT_DIRECT:
        # Verify using bcrypt directly
        # hashed_password is already a string from database
        try:
            # bcrypt.checkpw expects bytes for both password and hash
            return bcrypt.checkpw(password_bytes, hashed_password.encode('utf-8'))
        except Exception as e:
            # Fallback: try with original password
            try:
                return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))
            except Exception:
                # If both fail, return False
                import logging
                logging.getLogger(__name__).warning(f"Password verification failed: {e}")
                return False
    else:
        # Use passlib as fallback
        password_str = password_bytes.decode('utf-8', errors='replace')
        return _pwd_context.verify(password_str, hashed_password)


def get_password_hash(password: str) -> str:
    """
    Hash password with bcrypt.
    Truncate password to 72 bytes if necessary (bcrypt limit).
    """
    try:
        # Truncate password to 72 bytes
        password_bytes = _truncate_password(password)
        
        if USE_BCRYPT_DIRECT:
            # Hash using bcrypt directly
            # Generate salt and hash
            salt = bcrypt.gensalt()
            hashed = bcrypt.hashpw(password_bytes, salt)
            # Return as string (bcrypt hash is already a string when decoded)
            return hashed.decode('utf-8')
        else:
            # Use passlib as fallback
            # Convert bytes back to string for passlib
            password_str = password_bytes.decode('utf-8', errors='replace')
            return _pwd_context.hash(password_str)
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Password hashing failed: {e}", exc_info=True)
        raise ValueError(f"Failed to hash password: {str(e)}")


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta if expires_delta else timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    
    # Store session in Redis if available
    try:
        from backend.cache_service import get_cache_service
        cache = get_cache_service()
        if cache.enabled:
            # Create session ID from token (use first 16 chars of token hash)
            import hashlib
            session_id = hashlib.md5(encoded_jwt.encode()).hexdigest()[:16]
            session_data = {
                "user_email": data.get("sub"),
                "created_at": datetime.utcnow().isoformat(),
                "expires_at": expire.isoformat(),
                "token_preview": encoded_jwt[:20] + "..."
            }
            # Store session with TTL matching token expiration
            ttl_seconds = int((expire - datetime.utcnow()).total_seconds())
            cache.set_session(session_id, session_data, ttl=ttl_seconds)
    except Exception:
        # Session storage is optional, don't fail if Redis is unavailable
        pass
    
    return encoded_jwt


@router.post("/register", response_model=UserOut)
def register(
    user: UserCreate,
    request: Request,
    db: Session = Depends(get_db)
):
    import logging
    logger = logging.getLogger(__name__)
    
    # Check if user already exists
    existing = db.query(User).filter(User.email == user.email).first()
    if existing:
        logger.warning(f"Registration attempt with existing email: {user.email}")
        raise HTTPException(
            status_code=400, 
            detail="Email đã được sử dụng. Vui lòng đăng nhập hoặc sử dụng email khác."
        )
    
    # Password validation is already done in Pydantic schema (UserCreate.validate_password)
    # No need to validate again here - Pydantic will raise ValidationError if invalid
    
    try:
        # Hash password - truncation is handled in get_password_hash
        hashed = get_password_hash(user.password)
        
        # Create user with all required fields
        db_user = User(
            email=user.email, 
            hashed_password=hashed,
            is_active=True,
            is_admin=False
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        
        # Update last_login on registration
        db_user.last_login = datetime.utcnow()
        db.commit()
        
        logger.info(f"User registered successfully: {user.email} (ID: {db_user.id})")
        
        # Log registration activity (after user is created)
        try:
            from backend.activity_logging import ActivityLogger
            ActivityLogger.log_activity(
                db=db,
                user=db_user,
                activity_type=ActivityLogger.ACTIVITY_REGISTER,
                endpoint="/auth/register",
                method="POST",
                request=request,
                response_status=200
            )
        except Exception as e:
            # Don't fail registration if logging fails
            logger.warning(f"Failed to log registration: {e}")
        
        # Return UserOut - schema will handle datetime conversion
        from backend.schemas import UserOut
        return UserOut.from_orm(db_user)
    except HTTPException:
        # Re-raise HTTP exceptions (like 400 for existing user)
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Registration failed: {e}", exc_info=True)
        
        # Provide more specific error messages
        error_msg = str(e)
        if "UNIQUE constraint" in error_msg or "duplicate key" in error_msg.lower():
            raise HTTPException(
                status_code=400,
                detail="Email đã được sử dụng. Vui lòng sử dụng email khác."
            )
        elif "NOT NULL constraint" in error_msg:
            raise HTTPException(
                status_code=400,
                detail="Thiếu thông tin bắt buộc. Vui lòng kiểm tra lại."
            )
        else:
            raise HTTPException(
                status_code=500,
                detail=f"Đăng ký thất bại: {error_msg}"
            )


@router.post("/token")
def login_for_access_token(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.email == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect username or password")
    
    try:
        # Update last_login
        user.last_login = datetime.utcnow()
        db.commit()
        
        access_token = create_access_token({"sub": user.email})
        
        # Log login activity
        try:
            from backend.activity_logging import ActivityLogger
            ActivityLogger.log_activity(
                db=db,
                user=user,
                activity_type=ActivityLogger.ACTIVITY_LOGIN,
                endpoint="/auth/token",
                method="POST",
                request=request,
                response_status=200
            )
        except Exception as e:
            # Don't fail login if logging fails
            import logging
            logging.getLogger(__name__).warning(f"Failed to log login: {e}")
        
        return {"access_token": access_token, "token_type": "bearer"}
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Login failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Login failed: {str(e)}"
        )


async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED, 
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError as e:
        raise credentials_exception
    user = db.query(User).filter(User.email == email).first()
    if user is None:
        raise credentials_exception
    return user


async def get_current_user_optional(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
) -> Optional[User]:
    """Optional authentication - returns None if no token or invalid token"""
    if not authorization:
        return None
    
    # Extract token from "Bearer <token>" format
    try:
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            return None
    except ValueError:
        return None
    
    if not token:
        return None
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            return None
        user = db.query(User).filter(User.email == email).first()
        return user
    except (JWTError, Exception):
        return None


async def get_current_admin(current_user: User = Depends(get_current_user)) -> User:
    if not getattr(current_user, "is_admin", False):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin privileges required")
    return current_user


async def get_api_key(x_api_key: Optional[str] = Header(None)) -> Optional[str]:
    """Dependency to validate API key if configured. Imported from app_api for consistency."""
    from backend import config
    if config.API_KEY:
        if not x_api_key or x_api_key != config.API_KEY:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or missing API key")
    return x_api_key


@router.get("/me", response_model=Optional[UserOut])
async def me(current_user: Optional[User] = Depends(get_current_user_optional)) -> Optional[UserOut]:
    """
    Get current user information. Returns None if not authenticated.
    This endpoint allows optional authentication to avoid 401 errors when checking login status.
    """
    if current_user is None:
        return None
    
    # Convert to UserOut with datetime conversion
    from backend.schemas import UserOut
    return UserOut.from_orm(current_user)


@router.post("/logout")
async def logout(
    request: Request,
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    """
    Logout endpoint - clears session from Redis and logs activity
    Client should remove the token from storage
    """
    # Try to invalidate session in Redis
    try:
        from backend.cache_service import get_cache_service
        cache = get_cache_service()
        
        # Extract token from Authorization header
        authorization = request.headers.get("Authorization", "")
        if authorization.startswith("Bearer "):
            token = authorization.split()[1]
            import hashlib
            session_id = hashlib.md5(token.encode()).hexdigest()[:16]
            cache.delete_session(session_id)
    except Exception:
        # Session invalidation is optional
        pass
    
    # Log logout activity if user is authenticated
    if current_user:
        try:
            from backend.activity_logging import ActivityLogger
            ActivityLogger.log_activity(
                db=db,
                user=current_user,
                activity_type=ActivityLogger.ACTIVITY_LOGOUT,
                endpoint="/auth/logout",
                method="POST",
                request=request,
                response_status=200
            )
        except Exception:
            pass
    
    return {"message": "Logged out successfully", "detail": "Session cleared"}


# Profile endpoints
from backend.schemas import ProfileUpdate, PasswordChange


@router.put("/me", response_model=UserOut)
async def update_profile(
    profile: ProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update user profile"""
    if profile.full_name is not None:
        current_user.full_name = profile.full_name
    if profile.phone is not None:
        current_user.phone = profile.phone
    
    db.commit()
    db.refresh(current_user)
    
    from backend.schemas import UserOut
    return UserOut.from_orm(current_user)


@router.put("/me/password", response_model=dict)
async def change_password(
    password_data: PasswordChange,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Change user password"""
    # Verify current password
    if not verify_password(password_data.current_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect"
        )
    
    # Hash new password
    new_hashed = get_password_hash(password_data.new_password)
    current_user.hashed_password = new_hashed
    current_user.password_changed_at = datetime.utcnow()
    
    db.commit()
    
    return {"message": "Password changed successfully"}


@router.post("/me/avatar", response_model=dict)
async def upload_avatar(
    avatar_url: str = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update user avatar URL"""
    from fastapi import Query
    # Get avatar_url from query parameter
    if avatar_url is None:
        raise HTTPException(status_code=400, detail="avatar_url is required")
    
    # In production, you would upload the file and get the URL
    # For now, we accept the URL directly
    current_user.avatar_url = avatar_url
    db.commit()
    db.refresh(current_user)
    
    return {"message": "Avatar updated successfully", "avatar_url": current_user.avatar_url}