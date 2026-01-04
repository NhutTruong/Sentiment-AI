import React, {useState, useEffect} from 'react'
import { setApiKey, getStatus, getHealth, getSessions, revokeSession, revokeAllSessions, getApiKeys, createApiKey, revokeApiKey, getSecurityEvents } from '../api'
import { useToast } from '../components/Toast'

export default function Settings(){
  const [key, setKey] = useState('')
  const [saved, setSaved] = useState(false)
  const [status, setStatus] = useState(null)
  const [health, setHealth] = useState(null)
  const [loading, setLoading] = useState(false)
  const [activeTab, setActiveTab] = useState('general')
  
  // Security tab states
  const [sessions, setSessions] = useState([])
  const [apiKeys, setApiKeys] = useState([])
  const [securityEvents, setSecurityEvents] = useState([])
  const [newApiKeyName, setNewApiKeyName] = useState('')
  const [newApiKeyExpires, setNewApiKeyExpires] = useState('')
  const [createdApiKey, setCreatedApiKey] = useState(null)
  const [loadingSecurity, setLoadingSecurity] = useState(false)
  
  const { showToast } = useToast()

  useEffect(() => {
    try{
      const k = localStorage.getItem('API_KEY') || ''
      setKey(k)
    }catch(e){
      setKey('')
    }
    loadStatus()
    if(activeTab === 'security'){
      loadSecurityData()
    }
  }, [activeTab])

  async function loadStatus(){
    setLoading(true)
    try{
      const [statusRes, healthRes] = await Promise.all([
        getStatus().catch(() => null),
        getHealth().catch(() => null)
      ])
      setStatus(statusRes)
      setHealth(healthRes)
    }catch(e){
      console.error('Failed to load status:', e)
    }finally{
      setLoading(false)
    }
  }

  function onSave(){
    setApiKey(key || null)
    setSaved(true)
    setTimeout(() => setSaved(false), 2000)
  }

  function onClear(){
    setKey('')
    setApiKey(null)
    setSaved(true)
    setTimeout(() => setSaved(false), 2000)
  }

  async function loadSecurityData(){
    setLoadingSecurity(true)
    try{
      const [sessionsRes, keysRes, eventsRes] = await Promise.all([
        getSessions().catch(() => []),
        getApiKeys().catch(() => []),
        getSecurityEvents(0, 20).catch(() => [])
      ])
      setSessions(sessionsRes || [])
      setApiKeys(keysRes || [])
      setSecurityEvents(eventsRes || [])
    }catch(e){
      console.error('Failed to load security data:', e)
      showToast('Không thể tải dữ liệu bảo mật', 'error')
    }finally{
      setLoadingSecurity(false)
    }
  }

  async function handleRevokeSession(sessionId){
    try{
      await revokeSession(sessionId)
      showToast('Đã hủy phiên đăng nhập', 'success')
      loadSecurityData()
    }catch(e){
      showToast('Không thể hủy phiên đăng nhập', 'error')
    }
  }

  async function handleRevokeAllSessions(){
    if(!window.confirm('Bạn có chắc muốn hủy tất cả các phiên đăng nhập? Bạn sẽ phải đăng nhập lại.')){
      return
    }
    try{
      await revokeAllSessions()
      showToast('Đã hủy tất cả phiên đăng nhập', 'success')
      loadSecurityData()
    }catch(e){
      showToast('Không thể hủy phiên đăng nhập', 'error')
    }
  }

  async function handleCreateApiKey(e){
    e.preventDefault()
    if(!newApiKeyName.trim()){
      showToast('Vui lòng nhập tên cho API key', 'error')
      return
    }
    
    setLoadingSecurity(true)
    try{
      const expiresDays = newApiKeyExpires ? parseInt(newApiKeyExpires) : null
      const result = await createApiKey(newApiKeyName, expiresDays)
      setCreatedApiKey(result)
      setNewApiKeyName('')
      setNewApiKeyExpires('')
      showToast('Đã tạo API key thành công! Vui lòng lưu lại ngay.', 'success')
      loadSecurityData()
    }catch(e){
      showToast('Không thể tạo API key', 'error')
    }finally{
      setLoadingSecurity(false)
    }
  }

  async function handleRevokeApiKey(keyId){
    if(!window.confirm('Bạn có chắc muốn hủy API key này?')){
      return
    }
    try{
      await revokeApiKey(keyId)
      showToast('Đã hủy API key', 'success')
      loadSecurityData()
    }catch(e){
      showToast('Không thể hủy API key', 'error')
    }
  }

  return (
    <div className="settings-page-modern">
      {/* Header */}
      <div className="settings-header-modern">
        <div className="settings-header-content">
          <h1 className="settings-title-modern">
            <span className="settings-icon">⚙️</span>
            Cài Đặt
          </h1>
          <p className="settings-subtitle-modern">
            Quản lý cấu hình và thông tin hệ thống
          </p>
        </div>
      </div>

      {/* Tabs */}
      <div className="profile-tabs-modern" style={{ marginBottom: '24px' }}>
        <button
          className={`profile-tab ${activeTab === 'general' ? 'active' : ''}`}
          onClick={() => setActiveTab('general')}
        >
          <span>⚙️</span>
          Chung
        </button>
        <button
          className={`profile-tab ${activeTab === 'security' ? 'active' : ''}`}
          onClick={() => setActiveTab('security')}
        >
          <span>🔒</span>
          Bảo Mật
        </button>
      </div>

      {/* General Tab */}
      {activeTab === 'general' && (
        <>

      {/* API Key Section */}
      <div className="section-card">
        <div className="section-card-header">
          <h2>🔑 API Key</h2>
          <p>Cấu hình API key cho backend requests</p>
        </div>

        <div className="form-group">
          <label className="form-label">
            <span className="label-icon">🔐</span>
            API Key
          </label>
          <p className="help-text-modern">
            Nếu backend yêu cầu API key, nhập vào đây. API key sẽ được lưu trong localStorage.
          </p>
          <div className="input-group-modern">
            <input 
              type="password"
              value={key} 
              onChange={e => setKey(e.target.value)}
              placeholder="Nhập API key..."
              className="form-input"
            />
            <button onClick={onSave} className="btn-primary">
              <span>💾</span>
              Lưu
            </button>
            <button onClick={onClear} className="btn-secondary">
              <span>🗑️</span>
              Xóa
            </button>
          </div>
          {saved && (
            <div className="alert-modern alert-success" style={{ marginTop: '16px' }}>
              <span className="alert-icon">✅</span>
              <div className="alert-content">
                <p>Đã lưu thành công!</p>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* System Status */}
      <div className="section-card">
        <div className="section-card-header">
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', width: '100%' }}>
            <div>
              <h2>📊 Thông Tin Hệ Thống</h2>
              <p>Trạng thái backend và models</p>
            </div>
            <button onClick={loadStatus} className="btn-secondary" disabled={loading}>
              {loading ? (
                <>
                  <span className="spinner-small"></span>
                  Đang tải...
                </>
              ) : (
                <>
                  <span>🔄</span>
                  Làm mới
                </>
              )}
            </button>
          </div>
        </div>

        {loading ? (
          <div className="loading-center">
            <div className="spinner-modern"></div>
            <p>Đang tải thông tin...</p>
          </div>
        ) : (
          <>
            {health && (
              <div className="alert-modern alert-success" style={{ marginBottom: '24px' }}>
                <span className="alert-icon">✅</span>
                <div className="alert-content">
                  <strong>Backend đang hoạt động bình thường</strong>
                </div>
              </div>
            )}

            {status && (
              <div className="status-grid-modern">
                <div className="status-card-modern">
                  <h3>📦 Models Có Sẵn</h3>
                  <div className="status-list-modern">
                    {Object.entries(status.found || {}).map(([name, available]) => (
                      <div key={name} className="status-item-modern">
                        <span className={`status-icon ${available ? 'success' : 'error'}`}>
                          {available ? '✅' : '❌'}
                        </span>
                        <span className="status-name">{name}</span>
                      </div>
                    ))}
                  </div>
                </div>
                
                <div className="status-card-modern">
                  <h3>⚡ Models Đã Load</h3>
                  <div className="status-list-modern">
                    {Object.entries(status.loaded || {}).map(([name, loaded]) => (
                      <div key={name} className="status-item-modern">
                        <span className={`status-icon ${loaded ? 'success' : 'warning'}`}>
                          {loaded ? '✅' : '⏳'}
                        </span>
                        <span className="status-name">{name}</span>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            )}
          </>
        )}
      </div>

      {/* App Info */}
      <div className="section-card">
        <div className="section-card-header">
          <h2>ℹ️ Thông Tin Ứng Dụng</h2>
        </div>
        <div className="info-grid-modern">
          <div className="info-item-modern">
            <span className="info-label">Tên:</span>
            <span className="info-value">Sentiview AI</span>
          </div>
          <div className="info-item-modern">
            <span className="info-label">Phiên bản:</span>
            <span className="info-value">1.0.0</span>
          </div>
          <div className="info-item-modern">
            <span className="info-label">Mô tả:</span>
            <span className="info-value">Hệ thống phân tích cảm xúc tiếng Việt đa nền tảng</span>
          </div>
        </div>
      </div>

      {/* Documentation */}
      <div className="section-card">
        <div className="section-card-header">
          <h2>📚 Tài Liệu</h2>
        </div>
        <div className="docs-list-modern">
          <a href="/api/docs" target="_blank" rel="noopener noreferrer" className="doc-link-modern">
            <span className="doc-icon">📖</span>
            <div className="doc-content">
              <strong>API Documentation</strong>
              <small>Xem tài liệu API tại đây</small>
            </div>
            <span className="doc-arrow">→</span>
          </a>
          <div className="doc-link-modern">
            <span className="doc-icon">📘</span>
            <div className="doc-content">
              <strong>User Guide</strong>
              <small>Xem file USER_GUIDE.md</small>
            </div>
          </div>
          <div className="doc-link-modern">
            <span className="doc-icon">🚀</span>
            <div className="doc-content">
              <strong>Deployment Guide</strong>
              <small>Xem file DEPLOYMENT_GUIDE.md</small>
            </div>
          </div>
        </div>
      </div>
      </>)}

      {/* Security Tab */}
      {activeTab === 'security' && (
        <>
          {/* Active Sessions */}
          <div className="section-card">
            <div className="section-card-header">
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', width: '100%' }}>
                <div>
                  <h2>🔐 Phiên Đăng Nhập</h2>
                  <p>Quản lý các phiên đăng nhập đang hoạt động</p>
                </div>
                {sessions.length > 0 && (
                  <button onClick={handleRevokeAllSessions} className="btn-secondary btn-small">
                    Hủy tất cả
                  </button>
                )}
              </div>
            </div>

            {loadingSecurity ? (
              <div className="loading-center">
                <div className="spinner-modern"></div>
                <p>Đang tải...</p>
              </div>
            ) : sessions.length === 0 ? (
              <div className="alert-modern alert-info">
                <span className="alert-icon">ℹ️</span>
                <div className="alert-content">
                  <p>Không có phiên đăng nhập nào</p>
                </div>
              </div>
            ) : (
              <div className="sessions-list">
                {sessions.map(session => (
                  <div key={session.id} className="session-item">
                    <div className="session-info">
                      <div className="session-detail">
                        <strong>IP:</strong> {session.ip_address || 'N/A'}
                      </div>
                      <div className="session-detail">
                        <strong>User Agent:</strong> {session.user_agent ? session.user_agent.substring(0, 50) + '...' : 'N/A'}
                      </div>
                      <div className="session-detail">
                        <strong>Hoạt động lần cuối:</strong> {session.last_activity ? new Date(session.last_activity).toLocaleString('vi-VN') : 'N/A'}
                      </div>
                      <div className="session-detail">
                        <strong>Tạo lúc:</strong> {new Date(session.created_at).toLocaleString('vi-VN')}
                      </div>
                    </div>
                    <button
                      onClick={() => handleRevokeSession(session.id)}
                      className="btn-secondary btn-small"
                    >
                      Hủy
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* API Keys */}
          <div className="section-card">
            <div className="section-card-header">
              <h2>🔑 API Keys</h2>
              <p>Quản lý API keys cho truy cập lập trình</p>
            </div>

            {/* Create New API Key */}
            <form onSubmit={handleCreateApiKey} className="form-group" style={{ marginBottom: '24px' }}>
              <label className="form-label">
                <span className="label-icon">➕</span>
                Tạo API Key Mới
              </label>
              <div className="input-group-modern">
                <input
                  type="text"
                  value={newApiKeyName}
                  onChange={e => setNewApiKeyName(e.target.value)}
                  placeholder="Tên API key (ví dụ: Production API)"
                  className="form-input"
                  required
                />
                <input
                  type="number"
                  value={newApiKeyExpires}
                  onChange={e => setNewApiKeyExpires(e.target.value)}
                  placeholder="Hết hạn sau (ngày, để trống = không hết hạn)"
                  className="form-input"
                  style={{ width: '200px' }}
                  min="1"
                />
                <button type="submit" className="btn-primary" disabled={loadingSecurity}>
                  Tạo
                </button>
              </div>
            </form>

            {/* Show created API key (only once) */}
            {createdApiKey && (
              <div className="alert-modern alert-warning" style={{ marginBottom: '24px' }}>
                <span className="alert-icon">⚠️</span>
                <div className="alert-content">
                  <strong>API Key đã được tạo!</strong>
                  <p style={{ marginTop: '8px', fontFamily: 'monospace', background: '#f5f5f5', padding: '8px', borderRadius: '4px' }}>
                    {createdApiKey.key}
                  </p>
                  <p style={{ marginTop: '8px', fontSize: '0.9em' }}>
                    {createdApiKey.message}
                  </p>
                  <button
                    onClick={() => {
                      navigator.clipboard.writeText(createdApiKey.key)
                      showToast('Đã sao chép vào clipboard', 'success')
                    }}
                    className="btn-secondary btn-small"
                    style={{ marginTop: '8px' }}
                  >
                    📋 Sao chép
                  </button>
                  <button
                    onClick={() => setCreatedApiKey(null)}
                    className="btn-secondary btn-small"
                    style={{ marginTop: '8px', marginLeft: '8px' }}
                  >
                    Đóng
                  </button>
                </div>
              </div>
            )}

            {/* List API Keys */}
            {loadingSecurity ? (
              <div className="loading-center">
                <div className="spinner-modern"></div>
                <p>Đang tải...</p>
              </div>
            ) : apiKeys.length === 0 ? (
              <div className="alert-modern alert-info">
                <span className="alert-icon">ℹ️</span>
                <div className="alert-content">
                  <p>Chưa có API key nào</p>
                </div>
              </div>
            ) : (
              <div className="api-keys-list">
                {apiKeys.map(apiKey => (
                  <div key={apiKey.id} className="api-key-item">
                    <div className="api-key-info">
                      <div className="api-key-name">
                        <strong>{apiKey.name}</strong>
                        {!apiKey.is_active && <span className="badge-inactive">Đã hủy</span>}
                      </div>
                      <div className="api-key-detail">
                        <strong>Prefix:</strong> {apiKey.key_prefix}
                      </div>
                      <div className="api-key-detail">
                        <strong>Sử dụng lần cuối:</strong> {apiKey.last_used ? new Date(apiKey.last_used).toLocaleString('vi-VN') : 'Chưa sử dụng'}
                      </div>
                      <div className="api-key-detail">
                        <strong>Hết hạn:</strong> {apiKey.expires_at ? new Date(apiKey.expires_at).toLocaleDateString('vi-VN') : 'Không hết hạn'}
                      </div>
                      <div className="api-key-detail">
                        <strong>Tạo lúc:</strong> {new Date(apiKey.created_at).toLocaleString('vi-VN')}
                      </div>
                    </div>
                    {apiKey.is_active && (
                      <button
                        onClick={() => handleRevokeApiKey(apiKey.id)}
                        className="btn-secondary btn-small"
                      >
                        Hủy
                      </button>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Security Events */}
          <div className="section-card">
            <div className="section-card-header">
              <h2>📋 Lịch Sử Bảo Mật</h2>
              <p>Nhật ký các sự kiện bảo mật</p>
            </div>

            {loadingSecurity ? (
              <div className="loading-center">
                <div className="spinner-modern"></div>
                <p>Đang tải...</p>
              </div>
            ) : securityEvents.length === 0 ? (
              <div className="alert-modern alert-info">
                <span className="alert-icon">ℹ️</span>
                <div className="alert-content">
                  <p>Chưa có sự kiện bảo mật nào</p>
                </div>
              </div>
            ) : (
              <div className="security-events-list">
                {securityEvents.map(event => (
                  <div key={event.id} className="security-event-item">
                    <div className="security-event-type">{event.event_type}</div>
                    <div className="security-event-details">
                      <div><strong>IP:</strong> {event.ip_address || 'N/A'}</div>
                      <div><strong>Thời gian:</strong> {new Date(event.created_at).toLocaleString('vi-VN')}</div>
                      {event.details && (
                        <div><strong>Chi tiết:</strong> {event.details}</div>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </>
      )}
    </div>
  )
}
