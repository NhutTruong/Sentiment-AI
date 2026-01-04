import React, { useState, useEffect } from 'react'
import { getGamificationStats, getUserAchievements, getMe } from '../api'
import { useToast } from '../components/Toast'
import ErrorBoundary from '../components/ErrorBoundary'
import UserStats from '../components/gamification/UserStats'
import AchievementCard from '../components/gamification/AchievementCard'
import { useNavigate } from 'react-router-dom'
import Skeleton from '../components/Skeleton'

export default function Gamification() {
  const [stats, setStats] = useState(null)
  const [achievements, setAchievements] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [me, setMe] = useState(null)
  const [selectedCategory, setSelectedCategory] = useState('all')
  const { showToast } = useToast()
  const navigate = useNavigate()

  useEffect(() => {
    checkAuth()
  }, [])

  useEffect(() => {
    if (me) {
      loadData()
    }
  }, [me])

  async function checkAuth() {
    try {
      const user = await getMe()
      setMe(user)
    } catch (e) {
      setMe(null)
    }
  }

  async function loadData() {
    setLoading(true)
    setError(null)
    try {
      const [statsData, achievementsData] = await Promise.all([
        getGamificationStats(),
        getUserAchievements()
      ])
      setStats(statsData)
      setAchievements(achievementsData.achievements || [])
    } catch (e) {
      console.error('Error loading gamification data:', e)
      setError(e.response?.data?.detail || e.message || 'Không thể tải dữ liệu')
      showToast('Không thể tải dữ liệu gamification', 'error')
    } finally {
      setLoading(false)
    }
  }

  const categories = ['all', 'common', 'rare', 'epic', 'legendary']
  const filteredAchievements = selectedCategory === 'all'
    ? achievements
    : achievements.filter(a => (a.rarity || 'common') === selectedCategory)

  const unlockedCount = achievements.filter(a => a.is_unlocked).length
  const totalCount = achievements.length

  if (!me) {
    return (
      <div className="section-card">
        <div className="alert-modern alert-warning">
          <span className="alert-icon">⚠️</span>
          <div className="alert-content">
            <strong>Yêu cầu đăng nhập</strong>
            <p>Vui lòng đăng nhập để xem gamification và thành tựu của bạn.</p>
            <button 
              onClick={() => navigate('/login')}
              className="btn-primary"
              style={{ marginTop: '12px' }}
            >
              Đăng nhập
            </button>
          </div>
        </div>
      </div>
    )
  }

  return (
    <ErrorBoundary>
      <div className="gamification-page">
        <div className="gamification-header">
          <h1 className="gamification-title">🎮 Gamification</h1>
          <p className="gamification-description">
            Kiếm điểm, mở khóa thành tựu và leo lên bảng xếp hạng!
          </p>
        </div>

        <section className="gamification-section">
          <h2 className="gamification-section-title">Thống kê của bạn</h2>
          <p className="gamification-section-description">
            Tổng quan về tiến độ và điểm số của bạn.
          </p>
          <UserStats stats={stats} loading={loading} error={error} />
        </section>

        <section className="gamification-section mt-5">
          <div className="gamification-section-header">
            <div>
              <h2 className="gamification-section-title">Thành tựu</h2>
              <p className="gamification-section-description">
                Khám phá các thành tựu bạn đã mở khóa và đang hướng tới.
                {totalCount > 0 && (
                  <span className="achievement-count">
                    {' '}({unlockedCount}/{totalCount} đã mở khóa)
                  </span>
                )}
              </p>
            </div>
            
            {achievements.length > 0 && (
              <div className="category-filters">
                {categories.map(cat => (
                  <button
                    key={cat}
                    className={`category-filter-btn ${selectedCategory === cat ? 'active' : ''}`}
                    onClick={() => setSelectedCategory(cat)}
                  >
                    {cat === 'all' ? 'Tất cả' : cat.charAt(0).toUpperCase() + cat.slice(1)}
                  </button>
                ))}
              </div>
            )}
          </div>

          {loading ? (
            <Skeleton count={3} height={120} className="mt-3" />
          ) : error ? (
            <div className="alert-modern alert-error mt-3">{error}</div>
          ) : filteredAchievements.length === 0 ? (
            <div className="alert-modern alert-info mt-3">
              {selectedCategory === 'all' 
                ? 'Chưa có thành tựu nào được định nghĩa.'
                : `Chưa có thành tựu ${selectedCategory} nào.`}
            </div>
          ) : (
            <div className="achievements-grid mt-3">
              {filteredAchievements.map(achievement => (
                <AchievementCard key={achievement.id} achievement={achievement} />
              ))}
            </div>
          )}
        </section>
      </div>
    </ErrorBoundary>
  )
}

