import React, { useState, useEffect } from 'react'
import { getLeaderboard, getGamificationStats, getMe } from '../api'
import { useToast } from '../components/Toast'
import ErrorBoundary from '../components/ErrorBoundary'
import Skeleton from '../components/Skeleton'

export default function Leaderboard() {
  const [leaderboard, setLeaderboard] = useState([])
  const [myStats, setMyStats] = useState(null)
  const [timeRange, setTimeRange] = useState('all_time')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [me, setMe] = useState(null)
  const { showToast } = useToast()

  useEffect(() => {
    checkAuth()
  }, [])

  useEffect(() => {
    if (me) {
      loadLeaderboard()
      loadMyStats()
    }
  }, [me, timeRange])

  async function checkAuth() {
    try {
      const user = await getMe()
      setMe(user)
    } catch (e) {
      setMe(null)
    }
  }

  async function loadLeaderboard() {
    setLoading(true)
    setError(null)
    try {
      const data = await getLeaderboard(timeRange, 100)
      setLeaderboard(data.leaderboard || [])
    } catch (e) {
      console.error('Error loading leaderboard:', e)
      setError(e.response?.data?.detail || e.message || 'Không thể tải bảng xếp hạng')
      showToast('Lỗi khi tải bảng xếp hạng', 'error')
    } finally {
      setLoading(false)
    }
  }

  async function loadMyStats() {
    try {
      const stats = await getGamificationStats()
      setMyStats(stats)
    } catch (e) {
      console.error('Error loading my stats:', e)
    }
  }

  const myRank = myStats?.rank || null
  const myEntry = leaderboard.find(entry => entry.user_id === me?.id)

  return (
    <ErrorBoundary>
      <div className="leaderboard-page">
        <div className="leaderboard-header">
          <h1 className="leaderboard-title">🏆 Bảng Xếp Hạng</h1>
          <p className="leaderboard-description">
            Xem ai là người dùng tích cực nhất!
          </p>
        </div>

        <div className="leaderboard-tabs">
          <button 
            className={`tab-btn ${timeRange === 'all_time' ? 'active' : ''}`}
            onClick={() => setTimeRange('all_time')}
          >
            Tất cả thời gian
          </button>
          <button 
            className={`tab-btn ${timeRange === 'weekly' ? 'active' : ''}`}
            onClick={() => setTimeRange('weekly')}
          >
            Tuần này
          </button>
          <button 
            className={`tab-btn ${timeRange === 'monthly' ? 'active' : ''}`}
            onClick={() => setTimeRange('monthly')}
          >
            Tháng này
          </button>
        </div>

        {myStats && myRank && (
          <div className="my-rank-card-modern">
            <div className="my-rank-header">
              <div className="my-rank-label">Hạng của bạn</div>
              <div className="my-rank-value">#{myRank}</div>
            </div>
            <div className="my-rank-stats">
              <div className="my-rank-stat-item">
                <span className="stat-label">Điểm</span>
                <span className="stat-value">{myStats.total_points?.toLocaleString('vi-VN') || 0}</span>
              </div>
              <div className="my-rank-stat-item">
                <span className="stat-label">Phân tích</span>
                <span className="stat-value">{myStats.total_analyses || 0}</span>
              </div>
            </div>
          </div>
        )}

        {loading ? (
          <Skeleton count={5} height={60} className="mt-3" />
        ) : error ? (
          <div className="alert-modern alert-error mt-3">{error}</div>
        ) : leaderboard.length === 0 ? (
          <div className="alert-modern alert-info mt-3">
            Chưa có ai trên bảng xếp hạng cho khoảng thời gian này.
          </div>
        ) : (
          <div className="leaderboard-table-container card-modern mt-3">
            <table className="leaderboard-table">
              <thead>
                <tr>
                  <th>Hạng</th>
                  <th>Người dùng</th>
                  <th>Điểm</th>
                  {timeRange === 'all_time' && <th>Tổng phân tích</th>}
                  {timeRange === 'all_time' && <th>Chuỗi đăng nhập</th>}
                </tr>
              </thead>
              <tbody>
                {leaderboard.map((entry, index) => {
                  const isMyEntry = me && entry.user_id === me.id
                  return (
                    <tr key={entry.user_id} className={isMyEntry ? 'my-rank-row' : ''}>
                      <td className="leaderboard-rank">#{entry.rank || (index + 1)}</td>
                      <td>
                        <div className="leaderboard-user-info">
                          <div className="leaderboard-user-avatar">
                            <span>{entry.user_id ? String(entry.user_id).charAt(0) : 'U'}</span>
                          </div>
                          <span className="leaderboard-user-name">
                            {isMyEntry ? 'Bạn' : `User ${entry.user_id}`}
                          </span>
                        </div>
                      </td>
                      <td className="leaderboard-points">
                        {entry.total_points?.toLocaleString('vi-VN') || entry.points?.toLocaleString('vi-VN')}
                      </td>
                      {timeRange === 'all_time' && (
                        <td>{entry.total_analyses?.toLocaleString('vi-VN') || 0}</td>
                      )}
                      {timeRange === 'all_time' && (
                        <td>{entry.current_login_streak?.toLocaleString('vi-VN') || 0}</td>
                      )}
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </ErrorBoundary>
  )
}

