import React, { useState, useEffect } from 'react'
import { getSentimentHistory, getSentimentHistoryStats, getMyActivities, getMyActivityStats, deleteSentimentHistory, clearSentimentHistory } from '../api'
import { useToast } from '../components/Toast'
import { getMe } from '../api'

export default function History(){
  const [me, setMe] = useState(null)
  const [sentimentHistory, setSentimentHistory] = useState([])
  const [activities, setActivities] = useState([])
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(false)
  const [activeTab, setActiveTab] = useState('sentiment') // 'sentiment' or 'activities'
  const [filters, setFilters] = useState({
    limit: 50,
    offset: 0,
    engine: '',
    is_positive: null
  })
  const { showToast } = useToast()

  useEffect(() => {
    checkAuth()
  }, [])

  useEffect(() => {
    if(me){
      loadData()
    } else {
      // Reset data when user logs out
      setSentimentHistory([])
      setActivities([])
      setStats(null)
    }
  }, [me, activeTab, filters])

  async function checkAuth(){
    try{
      const user = await getMe()
      setMe(user)
    }catch(e){
      setMe(null)
    }
  }

  async function loadData(){
    if(!me) return
    
    setLoading(true)
    try{
      if(activeTab === 'sentiment'){
        // Ensure offset and limit are numbers, not objects
        const offset = typeof filters.offset === 'number' ? filters.offset : (parseInt(filters.offset) || 0)
        const limit = typeof filters.limit === 'number' ? filters.limit : (parseInt(filters.limit) || 50)
        const history = await getSentimentHistory(
          offset, 
          limit, 
          { 
            engine: filters.engine || undefined, 
            is_positive: filters.is_positive !== null && filters.is_positive !== '' ? filters.is_positive : undefined 
          }
        )
        setSentimentHistory(Array.isArray(history) ? history : [])
        
        const statsData = await getSentimentHistoryStats(30)
        setStats(statsData || {})
      }else{
        const activitiesData = await getMyActivities({ limit: filters.limit, offset: filters.offset })
        setActivities(Array.isArray(activitiesData) ? activitiesData : [])
        
        const activityStats = await getMyActivityStats(30)
        setStats(activityStats || {})
      }
    }catch(e){
      console.error('Load history error:', e)
      const errorMsg = e.response?.data?.detail || e.message || 'Không thể tải lịch sử'
      showToast(errorMsg, 'error')
      // Set empty arrays on error
      if(activeTab === 'sentiment'){
        setSentimentHistory([])
        setStats({})
      }else{
        setActivities([])
        setStats({})
      }
    }finally{
      setLoading(false)
    }
  }

  async function handleDeleteHistory(id){
    if(!confirm('Bạn có chắc muốn xóa mục này?')) return
    
    try{
      await deleteSentimentHistory(id)
      showToast('Đã xóa thành công', 'success')
      loadData()
    }catch(e){
      showToast('Không thể xóa', 'error')
    }
  }

  async function handleClearHistory(){
    if(!confirm('Bạn có chắc muốn xóa toàn bộ lịch sử? Hành động này không thể hoàn tác.')) return
    
    try{
      await clearSentimentHistory()
      showToast('Đã xóa toàn bộ lịch sử', 'success')
      loadData()
    }catch(e){
      showToast('Không thể xóa', 'error')
    }
  }

  function formatDate(dateString){
    if(!dateString) return 'N/A'
    const date = new Date(dateString)
    return date.toLocaleString('vi-VN')
  }

  if(!me){
    return (
      <div className="page-modern">
        <div className="page-header-modern">
          <h1>📜 Lịch sử hoạt động</h1>
        </div>
        <div className="card-modern" style={{ textAlign: 'center', padding: '3rem' }}>
          <div style={{ fontSize: '4rem', marginBottom: '1rem' }}>🔐</div>
          <h2>Vui lòng đăng nhập</h2>
          <p>Bạn cần đăng nhập để xem lịch sử hoạt động của mình</p>
        </div>
      </div>
    )
  }

  return (
    <div className="page-modern">
      <div className="page-header-modern">
        <h1>📜 Lịch sử hoạt động</h1>
        <p>Xem lại các phân tích và hoạt động của bạn</p>
      </div>

      <div className="card-modern">
        <div className="tabs-modern" style={{ marginBottom: '2rem' }}>
          <button 
            className={`tab-modern ${activeTab === 'sentiment' ? 'active' : ''}`}
            onClick={() => setActiveTab('sentiment')}
          >
            📊 Lịch sử phân tích
          </button>
          <button 
            className={`tab-modern ${activeTab === 'activities' ? 'active' : ''}`}
            onClick={() => setActiveTab('activities')}
          >
            📝 Hoạt động
          </button>
        </div>

        {stats && (
          <div className="stats-grid-modern" style={{ marginBottom: '2rem', display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '1rem' }}>
            {activeTab === 'sentiment' ? (
              <>
                <div className="stat-card-modern">
                  <div className="stat-value-modern">{stats.total_analyses || 0}</div>
                  <div className="stat-label-modern">Tổng phân tích</div>
                </div>
                <div className="stat-card-modern">
                  <div className="stat-value-modern" style={{ color: '#2F9E44' }}>{stats.positive_count || 0}</div>
                  <div className="stat-label-modern">Tích cực</div>
                </div>
                <div className="stat-card-modern">
                  <div className="stat-value-modern" style={{ color: '#E03131' }}>{stats.negative_count || 0}</div>
                  <div className="stat-label-modern">Tiêu cực</div>
                </div>
                <div className="stat-card-modern">
                  <div className="stat-value-modern">{stats.positive_percentage?.toFixed(1) || 0}%</div>
                  <div className="stat-label-modern">% Tích cực</div>
                </div>
              </>
            ) : (
              <>
                <div className="stat-card-modern">
                  <div className="stat-value-modern">{stats.total_activities || 0}</div>
                  <div className="stat-label-modern">Tổng hoạt động</div>
                </div>
                {Object.entries(stats.activities_by_type || {}).slice(0, 3).map(([type, count]) => (
                  <div key={type} className="stat-card-modern">
                    <div className="stat-value-modern">{count}</div>
                    <div className="stat-label-modern">{type}</div>
                  </div>
                ))}
              </>
            )}
          </div>
        )}

        <div className="filters-modern" style={{ marginBottom: '1rem', display: 'flex', gap: '1rem', flexWrap: 'wrap' }}>
          {activeTab === 'sentiment' && (
            <>
              <select 
                value={filters.engine} 
                onChange={(e) => setFilters({...filters, engine: e.target.value})}
                style={{ padding: '0.5rem', borderRadius: '8px', border: '1px solid #ddd' }}
              >
                <option value="">Tất cả engine</option>
                <option value="phobert">PhoBERT</option>
                <option value="bilstm">BiLSTM</option>
                <option value="sklearn_clf">Sklearn</option>
              </select>
              <select 
                value={filters.is_positive === null ? '' : filters.is_positive} 
                onChange={(e) => setFilters({...filters, is_positive: e.target.value === '' ? null : e.target.value === 'true'})}
                style={{ padding: '0.5rem', borderRadius: '8px', border: '1px solid #ddd' }}
              >
                <option value="">Tất cả sentiment</option>
                <option value="true">Tích cực</option>
                <option value="false">Tiêu cực</option>
              </select>
              <button 
                onClick={handleClearHistory}
                className="btn-secondary btn-small"
                style={{ marginLeft: 'auto' }}
              >
                🗑️ Xóa toàn bộ
              </button>
            </>
          )}
        </div>

        {loading ? (
          <div style={{ textAlign: 'center', padding: '2rem' }}>
            <div className="spinner-modern">⏳</div>
            <p>Đang tải...</p>
          </div>
        ) : activeTab === 'sentiment' ? (
          <div className="history-list-modern">
            {sentimentHistory.length === 0 ? (
              <div style={{ textAlign: 'center', padding: '3rem', color: '#666' }}>
                <div style={{ fontSize: '3rem', marginBottom: '1rem' }}>📭</div>
                <p>Chưa có lịch sử phân tích</p>
              </div>
            ) : (
              sentimentHistory.map((item) => (
                <div key={item.id} className="history-item-modern" style={{ 
                  padding: '1rem', 
                  border: '1px solid #e0e0e0', 
                  borderRadius: '8px', 
                  marginBottom: '1rem',
                  backgroundColor: item.is_positive ? '#f0f9f4' : '#fef2f2'
                }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'start', marginBottom: '0.5rem' }}>
                    <div>
                      <div style={{ fontWeight: 'bold', marginBottom: '0.25rem' }}>
                        {item.text_preview || item.text?.substring(0, 100) || 'N/A'}
                        {item.text && item.text.length > 100 && '...'}
                      </div>
                      <div style={{ fontSize: '0.875rem', color: '#666', display: 'flex', gap: '1rem', flexWrap: 'wrap' }}>
                        <span>📅 {formatDate(item.created_at)}</span>
                        <span>🔧 {item.engine || 'N/A'}</span>
                        <span style={{ color: item.is_positive ? '#2F9E44' : '#E03131', fontWeight: 'bold' }}>
                          {item.verdict || item.sentiment_category || 'N/A'}
                        </span>
                        <span>📊 Score: {(item.score || 0).toFixed(3)}</span>
                      </div>
                    </div>
                    <button 
                      onClick={() => handleDeleteHistory(item.id)}
                      className="btn-danger btn-small"
                      style={{ padding: '0.25rem 0.5rem' }}
                      title="Xóa"
                    >
                      🗑️
                    </button>
                  </div>
                </div>
              ))
            )}
          </div>
        ) : (
          <div className="activities-list-modern">
            {activities.length === 0 ? (
              <div style={{ textAlign: 'center', padding: '3rem', color: '#666' }}>
                <div style={{ fontSize: '3rem', marginBottom: '1rem' }}>📭</div>
                <p>Chưa có hoạt động</p>
              </div>
            ) : (
              activities.map((item) => (
                <div key={item.id} className="activity-item-modern" style={{ 
                  padding: '1rem', 
                  border: '1px solid #e0e0e0', 
                  borderRadius: '8px', 
                  marginBottom: '1rem'
                }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'start' }}>
                    <div>
                      <div style={{ fontWeight: 'bold', marginBottom: '0.25rem' }}>
                        {item.activity_type} - {item.method} {item.endpoint}
                      </div>
                      <div style={{ fontSize: '0.875rem', color: '#666', display: 'flex', gap: '1rem', flexWrap: 'wrap' }}>
                        <span>📅 {formatDate(item.created_at)}</span>
                        <span style={{ color: item.response_status === 200 ? '#2F9E44' : '#E03131' }}>
                          Status: {item.response_status || 'N/A'}
                        </span>
                        {item.duration_ms && <span>⏱️ {item.duration_ms.toFixed(2)}ms</span>}
                      </div>
                    </div>
                  </div>
                </div>
              ))
            )}
          </div>
        )}
      </div>
    </div>
  )
}

