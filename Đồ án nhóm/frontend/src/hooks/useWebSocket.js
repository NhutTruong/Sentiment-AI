/**
 * WebSocket Hook for Real-time Notifications
 * Manages WebSocket connection and notifications
 */
import { useEffect, useRef, useState, useCallback } from 'react';
import { useToast } from '../components/Toast';

const BASE_WS_URL = import.meta.env.VITE_WS_URL || 'ws://localhost:8000';

export const useWebSocket = (userId, enabled = true) => {
  const [notifications, setNotifications] = useState([]);
  const [isConnected, setIsConnected] = useState(false);
  const wsRef = useRef(null);
  const reconnectTimeoutRef = useRef(null);
  const { showToast } = useToast();
  
  const connect = useCallback(() => {
    if (!userId || !enabled || wsRef.current?.readyState === WebSocket.OPEN) {
      return;
    }
    
    try {
      const token = localStorage.getItem('AUTH_TOKEN');
      const wsUrl = `${BASE_WS_URL}/ws?token=${token || userId}`;
      
      const ws = new WebSocket(wsUrl);
      wsRef.current = ws;
      
      ws.onopen = () => {
        setIsConnected(true);
        console.log('WebSocket connected');
        
        // Clear any pending reconnect
        if (reconnectTimeoutRef.current) {
          clearTimeout(reconnectTimeoutRef.current);
          reconnectTimeoutRef.current = null;
        }
      };
      
      ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          
          if (data.type === 'pong') {
            // Keep-alive response
            return;
          }
          
          if (data.type === 'notification') {
            const notification = data.notification || data;
            
            // Add to notifications list
            setNotifications(prev => [
              {
                id: Date.now(),
                ...notification,
                read: false
              },
              ...prev
            ]);
            
            // Show toast notification
            showToast(
              notification.message || notification.title,
              notification.type || 'info',
              5000
            );
          } else if (data.type === 'connected') {
            console.log('WebSocket connection confirmed');
          }
        } catch (e) {
          console.error('Failed to parse WebSocket message:', e);
        }
      };
      
      ws.onerror = (error) => {
        console.error('WebSocket error:', error);
        setIsConnected(false);
      };
      
      ws.onclose = (event) => {
        setIsConnected(false);
        console.log('WebSocket closed:', event.code, event.reason);
        
        // Auto-reconnect after 3 seconds (unless closed normally)
        if (event.code !== 1000 && enabled) {
          reconnectTimeoutRef.current = setTimeout(() => {
            console.log('Attempting to reconnect WebSocket...');
            connect();
          }, 3000);
        }
      };
    } catch (error) {
      console.error('Failed to create WebSocket connection:', error);
      setIsConnected(false);
    }
  }, [userId, enabled, showToast]);
  
  const disconnect = useCallback(() => {
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
      reconnectTimeoutRef.current = null;
    }
    
    if (wsRef.current) {
      wsRef.current.close(1000, 'User disconnected');
      wsRef.current = null;
    }
    
    setIsConnected(false);
  }, []);
  
  const sendMessage = useCallback((message) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify(message));
    } else {
      console.warn('WebSocket is not connected');
    }
  }, []);
  
  const markAsRead = useCallback((notificationId) => {
    setNotifications(prev =>
      prev.map(n =>
        n.id === notificationId ? { ...n, read: true } : n
      )
    );
  }, []);
  
  const clearNotifications = useCallback(() => {
    setNotifications([]);
  }, []);
  
  useEffect(() => {
    if (enabled && userId) {
      connect();
    }
    
    return () => {
      disconnect();
    };
  }, [userId, enabled, connect, disconnect]);
  
  return {
    notifications,
    isConnected,
    sendMessage,
    markAsRead,
    clearNotifications,
    unreadCount: notifications.filter(n => !n.read).length
  };
};

