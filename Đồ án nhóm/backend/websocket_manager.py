"""
WebSocket Manager for Real-time Notifications
"""
from fastapi import WebSocket, WebSocketDisconnect
from typing import Dict, List, Optional
import json
import asyncio
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class ConnectionManager:
    """
    Manage WebSocket connections for real-time notifications
    """
    
    def __init__(self):
        # user_id -> List[WebSocket]
        self.active_connections: Dict[int, List[WebSocket]] = {}
        # WebSocket -> user_id (for cleanup)
        self.connection_users: Dict[WebSocket, int] = {}
    
    async def connect(self, websocket: WebSocket, user_id: int):
        """Accept connection and register"""
        await websocket.accept()
        
        if user_id not in self.active_connections:
            self.active_connections[user_id] = []
        
        self.active_connections[user_id].append(websocket)
        self.connection_users[websocket] = user_id
        
        logger.info(f"WebSocket connected for user {user_id}. Total connections: {len(self.active_connections.get(user_id, []))}")
        
        # Send welcome message
        await self.send_personal_message({
            "type": "connected",
            "message": "Connected to real-time notifications",
            "timestamp": datetime.utcnow().isoformat()
        }, user_id)
    
    def disconnect(self, websocket: WebSocket):
        """Remove connection"""
        user_id = self.connection_users.get(websocket)
        if user_id and user_id in self.active_connections:
            try:
                self.active_connections[user_id].remove(websocket)
                if not self.active_connections[user_id]:
                    del self.active_connections[user_id]
            except ValueError:
                pass
        
        if websocket in self.connection_users:
            del self.connection_users[websocket]
        
        if user_id:
            logger.info(f"WebSocket disconnected for user {user_id}")
    
    async def send_personal_message(self, message: dict, user_id: int):
        """Send message to specific user (all their connections)"""
        if user_id not in self.active_connections:
            return
        
        disconnected = []
        for connection in self.active_connections[user_id]:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.warning(f"Failed to send message to user {user_id}: {e}")
                disconnected.append(connection)
        
        # Clean up disconnected connections
        for conn in disconnected:
            self.disconnect(conn)
    
    async def broadcast(self, message: dict, user_ids: Optional[List[int]] = None):
        """Broadcast message to multiple users"""
        target_users = user_ids or list(self.active_connections.keys())
        
        for user_id in target_users:
            await self.send_personal_message(message, user_id)
    
    async def send_notification(
        self,
        user_id: int,
        title: str,
        message: str,
        notification_type: str = "info",
        data: Optional[dict] = None
    ):
        """Send notification to user"""
        notification = {
            "type": "notification",
            "notification": {
                "title": title,
                "message": message,
                "type": notification_type,  # info, success, warning, error
                "data": data or {},
                "timestamp": datetime.utcnow().isoformat()
            }
        }
        
        await self.send_personal_message(notification, user_id)
    
    def get_connected_users(self) -> List[int]:
        """Get list of connected user IDs"""
        return list(self.active_connections.keys())
    
    def get_connection_count(self, user_id: Optional[int] = None) -> int:
        """Get connection count for user or total"""
        if user_id:
            return len(self.active_connections.get(user_id, []))
        return sum(len(conns) for conns in self.active_connections.values())


# Global instance
manager = ConnectionManager()


async def send_notification_to_user(
    user_id: int,
    title: str,
    message: str,
    notification_type: str = "info",
    data: Optional[dict] = None
):
    """
    Helper function to send notification
    Can be called from anywhere in the application
    """
    await manager.send_notification(user_id, title, message, notification_type, data)

