"""
OAuth2 Providers Integration
Supports Google, GitHub, Facebook OAuth2 authentication
"""
from fastapi import APIRouter, HTTPException, Depends, Query
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from typing import Optional
import httpx
import os
import secrets
import hashlib
from urllib.parse import urlencode
from datetime import datetime, timedelta
import logging

from backend.db import get_db
from backend.models import User
from backend.auth import create_access_token, get_password_hash
from backend.cache_service import get_cache_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth/oauth2", tags=["oauth2"])

# OAuth2 Providers Configuration
OAUTH2_PROVIDERS = {
    "google": {
        "authorize_url": "https://accounts.google.com/o/oauth2/v2/auth",
        "token_url": "https://oauth2.googleapis.com/token",
        "userinfo_url": "https://www.googleapis.com/oauth2/v2/userinfo",
        "scopes": ["openid", "email", "profile"]
    },
    "github": {
        "authorize_url": "https://github.com/login/oauth/authorize",
        "token_url": "https://github.com/login/oauth/access_token",
        "userinfo_url": "https://api.github.com/user",
        "scopes": ["user:email"]
    },
    "facebook": {
        "authorize_url": "https://www.facebook.com/v18.0/dialog/oauth",
        "token_url": "https://graph.facebook.com/v18.0/oauth/access_token",
        "userinfo_url": "https://graph.facebook.com/me",
        "scopes": ["email", "public_profile"]
    }
}

# State token storage (in production, use Redis)
_state_tokens = {}


def generate_state_token() -> str:
    """Generate CSRF protection token"""
    token = secrets.token_urlsafe(32)
    _state_tokens[token] = datetime.utcnow()
    return token


def verify_state_token(token: str) -> bool:
    """Verify and consume state token"""
    if token not in _state_tokens:
        return False
    
    # Check expiration (5 minutes)
    if datetime.utcnow() - _state_tokens[token] > timedelta(minutes=5):
        del _state_tokens[token]
        return False
    
    # Consume token (one-time use)
    del _state_tokens[token]
    return True


@router.get("/{provider}/authorize")
async def oauth2_authorize(provider: str):
    """
    Initiate OAuth2 flow - redirect to provider
    """
    if provider not in OAUTH2_PROVIDERS:
        raise HTTPException(status_code=400, detail=f"Provider {provider} not supported")
    
    config = OAUTH2_PROVIDERS[provider]
    client_id = os.environ.get(f"{provider.upper()}_CLIENT_ID")
    
    if not client_id:
        raise HTTPException(
            status_code=500,
            detail=f"{provider.upper()}_CLIENT_ID not configured"
        )
    
    frontend_url = os.environ.get("FRONTEND_URL", "http://localhost:5173")
    redirect_uri = f"{frontend_url}/auth/callback/{provider}"
    
    # Generate state token for CSRF protection
    state = generate_state_token()
    
    # Store state in cache (better than in-memory for production)
    cache = get_cache_service()
    cache.set(f"oauth2_state:{state}", provider, expire=300)  # 5 minutes
    
    params = {
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "response_type": "code",
        "scope": " ".join(config["scopes"]),
        "state": state
    }
    
    auth_url = f"{config['authorize_url']}?{urlencode(params)}"
    
    logger.info(f"OAuth2 authorization initiated for {provider}")
    return {"authorize_url": auth_url, "state": state}


@router.post("/{provider}/callback")
async def oauth2_callback(
    provider: str,
    code: str = Query(...),
    state: str = Query(...),
    db: Session = Depends(get_db)
):
    """
    Handle OAuth2 callback và tạo user/login
    """
    if provider not in OAUTH2_PROVIDERS:
        raise HTTPException(status_code=400, detail=f"Provider {provider} not supported")
    
    # Verify state token (CSRF protection)
    cache = get_cache_service()
    cached_provider = cache.get(f"oauth2_state:{state}")
    if not cached_provider or cached_provider != provider:
        raise HTTPException(status_code=400, detail="Invalid state token")
    
    cache.delete(f"oauth2_state:{state}")
    
    config = OAUTH2_PROVIDERS[provider]
    client_id = os.environ.get(f"{provider.upper()}_CLIENT_ID")
    client_secret = os.environ.get(f"{provider.upper()}_CLIENT_SECRET")
    
    if not client_id or not client_secret:
        raise HTTPException(
            status_code=500,
            detail=f"{provider.upper()}_CLIENT_ID or CLIENT_SECRET not configured"
        )
    
    frontend_url = os.environ.get("FRONTEND_URL", "http://localhost:5173")
    redirect_uri = f"{frontend_url}/auth/callback/{provider}"
    
    try:
        # Exchange code for access token
        async with httpx.AsyncClient() as client:
            token_data = {
                "client_id": client_id,
                "client_secret": client_secret,
                "code": code,
                "redirect_uri": redirect_uri
            }
            
            if provider == "github":
                token_data["grant_type"] = "authorization_code"
                headers = {"Accept": "application/json"}
            else:
                token_data["grant_type"] = "authorization_code"
                headers = {}
            
            token_response = await client.post(
                config["token_url"],
                data=token_data,
                headers=headers
            )
            
            if token_response.status_code != 200:
                logger.error(f"Token exchange failed: {token_response.text}")
                raise HTTPException(status_code=400, detail="Failed to exchange code for token")
            
            token_result = token_response.json()
            access_token = token_result.get("access_token")
            
            if not access_token:
                raise HTTPException(status_code=400, detail="No access token received")
            
            # Get user info
            if provider == "github":
                user_response = await client.get(
                    config["userinfo_url"],
                    headers={"Authorization": f"Bearer {access_token}"}
                )
                user_data = user_response.json()
                
                # GitHub needs separate call for email
                email_response = await client.get(
                    "https://api.github.com/user/emails",
                    headers={"Authorization": f"Bearer {access_token}"}
                )
                emails = email_response.json()
                primary_email = next((e["email"] for e in emails if e.get("primary")), emails[0]["email"] if emails else None)
                user_data["email"] = primary_email
                
            elif provider == "facebook":
                user_response = await client.get(
                    config["userinfo_url"],
                    params={"fields": "id,name,email", "access_token": access_token}
                )
                user_data = user_response.json()
            else:  # Google
                user_response = await client.get(
                    config["userinfo_url"],
                    headers={"Authorization": f"Bearer {access_token}"}
                )
                user_data = user_response.json()
            
            if user_response.status_code != 200:
                raise HTTPException(status_code=400, detail="Failed to get user info")
        
        # Extract user information
        email = user_data.get("email")
        if not email:
            raise HTTPException(status_code=400, detail="Email not provided by OAuth2 provider")
        
        name = user_data.get("name") or user_data.get("login") or email.split("@")[0]
        oauth_id = str(user_data.get("id") or user_data.get("sub"))
        
        # Find or create user
        user = db.query(User).filter(User.email == email).first()
        
        if not user:
            # Create new user
            user = User(
                email=email,
                full_name=name,
                oauth_provider=provider,
                oauth_id=oauth_id,
                is_active=True
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            logger.info(f"Created new user via OAuth2: {email} ({provider})")
        else:
            # Update existing user with OAuth2 info
            if not user.oauth_provider:
                user.oauth_provider = provider
                user.oauth_id = oauth_id
                db.commit()
                logger.info(f"Linked OAuth2 to existing user: {email} ({provider})")
        
        # Generate JWT token
        access_token_jwt = create_access_token(
            {"sub": user.email, "user_id": user.id}
        )
        
        # Redirect to frontend with token
        frontend_redirect = f"{frontend_url}/auth/success?token={access_token_jwt}"
        return RedirectResponse(url=frontend_redirect)
        
    except httpx.HTTPError as e:
        logger.error(f"OAuth2 HTTP error: {e}")
        raise HTTPException(status_code=500, detail="OAuth2 provider error")
    except Exception as e:
        logger.exception(f"OAuth2 callback error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/providers")
async def list_oauth2_providers():
    """List available OAuth2 providers"""
    available = []
    for provider in OAUTH2_PROVIDERS.keys():
        client_id = os.environ.get(f"{provider.upper()}_CLIENT_ID")
        if client_id:
            available.append({
                "provider": provider,
                "name": provider.capitalize(),
                "enabled": True
            })
    
    return {"providers": available}

