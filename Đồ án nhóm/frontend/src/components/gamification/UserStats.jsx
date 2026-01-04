import React from 'react'
import StatCard from '../StatCard'

/**
 * UserStats - Display user gamification statistics
 * @param {Object} stats - User stats from API
 * @param {boolean} loading - Loading state
 * @param {string} error - Error message
 */
export default function UserStats({ stats, loading, error }) {
  if (loading) {
    return (
      <div className="user-stats-loading">
        <p>Đang tải thống kê...</p>
      </div>
    )
  }
  
  if (error) {
    return (
      <div className="user-stats-error">
        <p>Lỗi: {error}</p>
      </div>
    )
  }
  
  if (!stats) {
    return (
      <div className="user-stats-empty">
        <p>Chưa có dữ liệu thống kê.</p>
      </div>
    )
  }
  
  return (
    <div className="user-stats-container">
      <div className="stats-grid-modern">
        <StatCard
          title="Tổng điểm"
          value={stats.total_points || 0}
          subtitle="Điểm hiện tại"
          icon="⭐"
          variant="warning"
        />
        
        <StatCard
          title="Hạng"
          value={stats.rank ? `#${stats.rank}` : 'N/A'}
          subtitle="Xếp hạng toàn bộ"
          icon="🏆"
          variant="info"
        />
        
        <StatCard
          title="Phân tích"
          value={stats.total_analyses || 0}
          subtitle={`${stats.total_reviews_analyzed || 0} reviews`}
          icon="📊"
          variant="primary"
        />
        
        <StatCard
          title="Chuỗi đăng nhập"
          value={stats.current_login_streak || 0}
          subtitle={`Dài nhất: ${stats.longest_login_streak || 0} ngày`}
          icon="🔥"
          variant="danger"
        />
      </div>
      
      <div className="stats-secondary">
        <div className="stat-item">
          <span className="stat-label">So sánh:</span>
          <span className="stat-value">{stats.total_comparisons || 0}</span>
        </div>
        <div className="stat-item">
          <span className="stat-label">Xuất báo cáo:</span>
          <span className="stat-value">{stats.total_exports || 0}</span>
        </div>
        <div className="stat-item">
          <span className="stat-label">Chia sẻ:</span>
          <span className="stat-value">{stats.total_shares || 0}</span>
        </div>
        <div className="stat-item">
          <span className="stat-label">Thành tựu:</span>
          <span className="stat-value">
            {stats.achievements_unlocked || 0} / {stats.achievements_total || 0}
          </span>
        </div>
      </div>
      
      {stats.achievements_total > 0 && (
        <div className="achievements-progress">
          <div className="progress-bar-modern">
            <div
              className="progress-fill-modern"
              style={{
                width: `${stats.achievements_progress || 0}%`,
                background: 'linear-gradient(90deg, #2F9E44 0%, #51CF66 100%)'
              }}
            />
          </div>
          <div className="progress-text">
            {stats.achievements_progress || 0}% thành tựu đã mở khóa
          </div>
        </div>
      )}
    </div>
  )
}

