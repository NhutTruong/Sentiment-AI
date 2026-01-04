/**
 * Enhanced Dashboard với Real-time Analytics
 * Sử dụng React Query cho data fetching và caching
 */
import React, { useState, useEffect } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Line, Bar, Doughnut } from 'react-chartjs-2';
import axios from 'axios';
import { useWebSocket } from '../hooks/useWebSocket';
import StatCard from '../components/StatCard';
import { useToast } from '../components/Toast';

const BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

// Get user ID from localStorage or context
const getUserId = () => {
  const token = localStorage.getItem('AUTH_TOKEN');
  // In production, decode JWT to get user_id
  // For now, use a placeholder
  return 1; // Replace with actual user ID
};

export default function DashboardEnhanced() {
  const [days, setDays] = useState(30);
  const userId = getUserId();
  const { notifications, isConnected, unreadCount } = useWebSocket(userId, true);
  const { showToast } = useToast();
  
  // Fetch dashboard stats với React Query
  const { data: stats, isLoading, error, refetch } = useQuery({
    queryKey: ['dashboard-stats', days, userId],
    queryFn: async () => {
      const response = await axios.get(`${BASE}/analytics/dashboard`, {
        params: { days },
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('AUTH_TOKEN') || ''}`
        }
      });
      return response.data.data;
    },
    refetchInterval: 60000, // Auto-refresh mỗi 60s
    staleTime: 30000, // Consider data fresh for 30s
  });
  
  // Fetch insights
  const { data: insights } = useQuery({
    queryKey: ['user-insights', days, userId],
    queryFn: async () => {
      const response = await axios.get(`${BASE}/analytics/insights`, {
        params: { days },
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('AUTH_TOKEN') || ''}`
        }
      });
      return response.data.data;
    },
    enabled: !!userId, // Only fetch if user is logged in
  });
  
  // Chart data
  const trendChartData = stats?.trends ? {
    labels: stats.trends.map(t => new Date(t.date).toLocaleDateString('vi-VN')),
    datasets: [{
      label: 'Sentiment Score',
      data: stats.trends.map(t => t.avg_score),
      borderColor: 'rgb(51, 154, 240)',
      backgroundColor: 'rgba(51, 154, 240, 0.1)',
      tension: 0.4,
      fill: true
    }]
  } : null;
  
  const platformChartData = stats?.platforms ? {
    labels: stats.platforms.map(p => p.platform),
    datasets: [{
      data: stats.platforms.map(p => p.count),
      backgroundColor: [
        'rgba(51, 154, 240, 0.8)',
        'rgba(81, 207, 102, 0.8)',
        'rgba(255, 212, 59, 0.8)',
        'rgba(224, 49, 49, 0.8)',
      ]
    }]
  } : null;
  
  const sentimentChartData = stats?.sentiment_distribution ? {
    labels: ['Tích cực', 'Tiêu cực', 'Trung tính'],
    datasets: [{
      data: [
        stats.sentiment_distribution.positive,
        stats.sentiment_distribution.negative,
        stats.sentiment_distribution.neutral
      ],
      backgroundColor: ['#2F9E44', '#E03131', '#868E96']
    }]
  } : null;
  
  if (isLoading) {
    return (
      <div className="dashboard-loading">
        <div className="spinner-modern"></div>
        <p>Đang tải dữ liệu...</p>
      </div>
    );
  }
  
  if (error) {
    return (
      <div className="dashboard-error">
        <p>Lỗi khi tải dữ liệu: {error.message}</p>
        <button onClick={() => refetch()} className="btn-primary">
          Thử lại
        </button>
      </div>
    );
  }
  
  return (
    <div className="dashboard-enhanced">
      {/* Header */}
      <div className="dashboard-header">
        <div>
          <h1>📊 Dashboard Analytics</h1>
          <p>Phân tích dữ liệu real-time</p>
        </div>
        <div className="dashboard-controls">
          <select
            value={days}
            onChange={e => setDays(Number(e.target.value))}
            className="form-input"
          >
            <option value={7}>7 ngày</option>
            <option value={30}>30 ngày</option>
            <option value={90}>90 ngày</option>
            <option value={365}>1 năm</option>
          </select>
          <div className="connection-status">
            <span className={`status-indicator ${isConnected ? 'connected' : 'disconnected'}`}></span>
            {isConnected ? 'Đã kết nối' : 'Mất kết nối'}
          </div>
          {unreadCount > 0 && (
            <div className="notification-badge">
              {unreadCount} thông báo mới
            </div>
          )}
        </div>
      </div>
      
      {/* Summary Stats */}
      {stats?.summary && (
        <div className="stats-grid">
          <StatCard
            title="Tổng Phân Tích"
            value={stats.summary.total_analyses}
            subtitle={`${days} ngày qua`}
            icon="📊"
            variant="info"
          />
          <StatCard
            title="Điểm TB"
            value={stats.summary.avg_sentiment_score.toFixed(2)}
            subtitle="Sentiment score"
            icon="😊"
            variant="success"
          />
          <StatCard
            title="Tích Cực"
            value={`${stats.summary.positive_percentage.toFixed(1)}%`}
            subtitle={`${stats.summary.positive_count} analyses`}
            icon="✅"
            variant="success"
          />
          <StatCard
            title="Platforms"
            value={stats.summary.platform_count}
            subtitle="Nguồn dữ liệu"
            icon="🌐"
            variant="info"
          />
        </div>
      )}
      
      {/* Charts */}
      <div className="charts-grid">
        {trendChartData && (
          <div className="chart-card">
            <h3>📈 Xu Hướng Sentiment</h3>
            <Line
              data={trendChartData}
              options={{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                  legend: { display: false },
                  tooltip: { mode: 'index', intersect: false }
                },
                scales: {
                  y: { beginAtZero: true, max: 1 }
                }
              }}
            />
          </div>
        )}
        
        {platformChartData && (
          <div className="chart-card">
            <h3>🌐 Phân Bố Platform</h3>
            <Doughnut
              data={platformChartData}
              options={{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                  legend: { position: 'bottom' }
                }
              }}
            />
          </div>
        )}
        
        {sentimentChartData && (
          <div className="chart-card">
            <h3>😊 Phân Bố Cảm Xúc</h3>
            <Doughnut
              data={sentimentChartData}
              options={{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                  legend: { position: 'bottom' }
                }
              }}
            />
          </div>
        )}
      </div>
      
      {/* Insights */}
      {insights?.insights && insights.insights.length > 0 && (
        <div className="insights-section">
          <h2>💡 Insights</h2>
          <div className="insights-grid">
            {insights.insights.map((insight, idx) => (
              <div key={idx} className={`insight-card insight-${insight.type}`}>
                <div className="insight-icon">
                  {insight.type === 'positive' && '✅'}
                  {insight.type === 'warning' && '⚠️'}
                  {insight.type === 'info' && 'ℹ️'}
                  {insight.type === 'success' && '🎉'}
                </div>
                <div className="insight-content">
                  <h4>{insight.title}</h4>
                  <p>{insight.message}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
      
      {/* Notifications */}
      {notifications.length > 0 && (
        <div className="notifications-section">
          <h2>🔔 Thông Báo ({unreadCount} mới)</h2>
          <div className="notifications-list">
            {notifications.slice(0, 5).map(notif => (
              <div
                key={notif.id}
                className={`notification-item ${notif.read ? 'read' : 'unread'}`}
              >
                <div className="notification-type">{notif.type}</div>
                <div className="notification-content">
                  <strong>{notif.title}</strong>
                  <p>{notif.message}</p>
                  <small>{new Date(notif.timestamp).toLocaleString('vi-VN')}</small>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

