import React, { useState, useEffect } from 'react'
import { useToast } from './Toast'
import { getNotifications, getUnreadCount, markNotificationAsRead, markAllNotificationsAsRead, deleteNotification } from '../api'

export function NotificationCenter() {
  const [notifications, setNotifications] = useState([])
  const [isOpen, setIsOpen] = useState(false)
  const [unreadCount, setUnreadCount] = useState(0)
  const [loading, setLoading] = useState(false)
  const [polling, setPolling] = useState(true)

  // Load notifications from API
  async function loadNotifications() {
    try {
      setLoading(true)
      const [notifs, unread] = await Promise.all([
        getNotifications(0, 50).catch(() => []),
        getUnreadCount().catch(() => ({ count: 0 }))
      ])
      setNotifications(notifs || [])
      setUnreadCount(unread?.count || 0)
    } catch (e) {
      console.error('Failed to load notifications:', e)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    // Load notifications on mount
    loadNotifications()

    // Listen for custom notification events (for in-app notifications)
    const handleNotification = (e) => {
      // Reload notifications when a new one is created
      loadNotifications()
    }

    window.addEventListener('custom-notification', handleNotification)
    
    // Poll for new notifications every 30 seconds
    const pollInterval = setInterval(() => {
      if (polling && !isOpen) {
        loadNotifications()
      }
    }, 30000)

    return () => {
      window.removeEventListener('custom-notification', handleNotification)
      clearInterval(pollInterval)
    }
  }, [polling, isOpen])

  async function markAsRead(id) {
    try {
      await markNotificationAsRead(id)
      setNotifications(prev =>
        prev.map(n => n.id === id ? { ...n, read: true, read_at: new Date().toISOString() } : n)
      )
      setUnreadCount(prev => Math.max(0, prev - 1))
    } catch (e) {
      console.error('Failed to mark notification as read:', e)
    }
  }

  async function handleMarkAllAsRead() {
    try {
      await markAllNotificationsAsRead()
      setNotifications(prev => prev.map(n => ({ ...n, read: true, read_at: new Date().toISOString() })))
      setUnreadCount(0)
    } catch (e) {
      console.error('Failed to mark all as read:', e)
    }
  }

  async function removeNotification(id) {
    try {
      await deleteNotification(id)
      setNotifications(prev => prev.filter(n => n.id !== id))
      // Update unread count if it was unread
      const notif = notifications.find(n => n.id === id)
      if (notif && !notif.read) {
        setUnreadCount(prev => Math.max(0, prev - 1))
      }
    } catch (e) {
      console.error('Failed to delete notification:', e)
    }
  }

  return (
    <div className="notification-center">
      <button
        className="notification-center-toggle"
        onClick={() => setIsOpen(!isOpen)}
        aria-label="Notifications"
      >
        <span className="notification-icon">🔔</span>
        {unreadCount > 0 && (
          <span className="notification-badge">{unreadCount > 99 ? '99+' : unreadCount}</span>
        )}
      </button>

      {isOpen && (
        <>
          <div className="notification-center-overlay" onClick={() => setIsOpen(false)} />
          <div className="notification-center-panel">
            <div className="notification-center-header">
              <h3>Thông báo</h3>
              <div className="notification-center-actions">
                {unreadCount > 0 && (
                  <button
                    onClick={handleMarkAllAsRead}
                    className="btn-link btn-small"
                  >
                    Đánh dấu đã đọc
                  </button>
                )}
                <button
                  onClick={() => setIsOpen(false)}
                  className="btn-link btn-small"
                >
                  ✕
                </button>
              </div>
            </div>

            <div className="notification-center-list">
              {loading ? (
                <div className="notification-center-empty">
                  <div className="spinner-small"></div>
                  <p>Đang tải...</p>
                </div>
              ) : notifications.length === 0 ? (
                <div className="notification-center-empty">
                  <div className="notification-empty-icon">📭</div>
                  <p>Không có thông báo</p>
                </div>
              ) : (
                notifications.map(notification => (
                  <div
                    key={notification.id}
                    className={`notification-item ${notification.read ? 'read' : 'unread'} notification-${notification.type}`}
                    onClick={() => !notification.read && markAsRead(notification.id)}
                  >
                    <div className="notification-item-icon">
                      {notification.type === 'success' && '✅'}
                      {notification.type === 'error' && '❌'}
                      {notification.type === 'warning' && '⚠️'}
                      {notification.type === 'alert' && '🚨'}
                      {notification.type === 'info' && 'ℹ️'}
                    </div>
                    <div className="notification-item-content">
                      <div className="notification-item-title">{notification.title}</div>
                      <div className="notification-item-message">{notification.message}</div>
                      <div className="notification-item-time">
                        {new Date(notification.created_at).toLocaleString('vi-VN')}
                      </div>
                    </div>
                    <button
                      className="notification-item-close"
                      onClick={(e) => {
                        e.stopPropagation()
                        removeNotification(notification.id)
                      }}
                    >
                      ✕
                    </button>
                  </div>
                ))
              )}
            </div>
          </div>
        </>
      )}
    </div>
  )
}

// Helper function to show notifications
export function showNotification(type, title, message) {
  window.dispatchEvent(new CustomEvent('custom-notification', {
    detail: { type, title, message }
  }))
}

