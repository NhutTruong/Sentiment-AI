"""
WebSocket Endpoints for Real-time Notifications
"""
from fastapi import WebSocket, WebSocketDisconnect, HTTPException
from fastapi.routing import APIRoute
from typing import Callable
import logging
import asyncio

from backend.websocket_manager import manager
from backend.auth import get_current_user_optional
from backend.models import User

logger = logging.getLogger(__name__)


async def get_user_from_token(websocket: WebSocket) -> int:
    """
    Extract user_id from WebSocket query params or headers
    In production, verify JWT token
    """
    from jose import jwt
    import os
    
    # Get token from query params
    token = websocket.query_params.get("token")
    
    if not token:
        # Try to get from headers
        token = websocket.headers.get("Authorization", "").replace("Bearer ", "")
    
    if not token:
        await websocket.close(code=1008, reason="Authentication required")
        return None
    
    # Verify JWT token
    try:
        SECRET_KEY = os.environ.get("JWT_SECRET", "change-me")
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        user_id = payload.get("user_id") or payload.get("sub")
        
        if not user_id:
            await websocket.close(code=1008, reason="Invalid token payload")
            return None
        
        # If sub is email, need to get user_id from database
        if isinstance(user_id, str) and "@" in user_id:
            from backend.db import SessionLocal
            from backend.models import User
            db = SessionLocal()
            try:
                user = db.query(User).filter(User.email == user_id).first()
                if user:
                    return user.id
            finally:
                db.close()
        
        return int(user_id) if isinstance(user_id, (int, str)) and str(user_id).isdigit() else None
    except Exception as e:
        logger.warning(f"WebSocket token verification failed: {e}")
        await websocket.close(code=1008, reason="Invalid token")
        return None


async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time notifications
    """
    try:
        user_id = await get_user_from_token(websocket)
        if not user_id:
            return  # Connection already closed
        
        await manager.connect(websocket, user_id)
        
        logger.info(f"WebSocket connected for user {user_id}")
        
        # Keep connection alive and handle messages
        try:
            while True:
                # Wait for ping or message
                data = await asyncio.wait_for(websocket.receive_json(), timeout=30.0)
                
                if data.get("type") == "ping":
                    await websocket.send_json({"type": "pong"})
                elif data.get("type") == "subscribe":
                    # Handle subscription to specific channels
                    channel = data.get("channel")
                    # Store subscription in manager
                    logger.info(f"User {user_id} subscribed to channel {channel}")
                
        except asyncio.TimeoutError:
            # Send ping to keep connection alive
            await websocket.send_json({"type": "ping"})
        except WebSocketDisconnect:
            logger.info(f"WebSocket disconnected for user {user_id}")
        except Exception as e:
            logger.error(f"WebSocket error for user {user_id}: {e}")
            await websocket.close(code=1011, reason="Internal error")
    
    except HTTPException:
        # Already closed
        pass
    except Exception as e:
        logger.exception(f"WebSocket connection error: {e}")
        try:
            await websocket.close(code=1011, reason="Connection error")
        except:
            pass
    finally:
        manager.disconnect(websocket)


def register_websocket_endpoints(app):
    """Register WebSocket routes"""
    # Add WebSocket route
    app.add_api_route(
        "/ws",
        websocket_endpoint,
        methods=["GET"],
        name="websocket"
    )
    
    logger.info("WebSocket endpoint registered at /ws")

