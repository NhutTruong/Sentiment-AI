import React, {useEffect, useState} from 'react'
import { Link } from 'react-router-dom'
import { getStatus, getHealth } from '../api'
import Chatbot from './Chatbot'

export default function Home(){
  const [status, setStatus] = useState(null)
  const [health, setHealth] = useState(null)
  const [loading, setLoading] = useState(true)
  const [stats, setStats] = useState({
    totalAnalyzed: 0,
    accuracy: 92.5,
    platforms: 3,
    models: 2
  })

  useEffect(() => {
    async function load(){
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
    load()
  }, [])

  const features = [
    {
      icon: '🎯',
      title: 'Phân Tích Cảm Xúc',
      description: 'Phân tích cảm xúc văn bản tiếng Việt với độ chính xác cao sử dụng PhoBERT và BiLSTM.',
      link: '/predict',
      color: 'var(--primary)',
      gradient: 'linear-gradient(135deg, #339AF0 0%, #1C7ED6 100%)'
    },
    {
      icon: '📦',
      title: 'Xử Lý Hàng Loạt',
      description: 'Upload file CSV và phân tích hàng loạt văn bản cùng lúc, tiết kiệm thời gian và tăng hiệu quả.',
      link: '/batch',
      color: 'var(--success)',
      gradient: 'linear-gradient(135deg, #51CF66 0%, #2F9E44 100%)'
    },
    {
      icon: '🌐',
      title: 'Đa Nền Tảng',
      description: 'Crawl và phân tích dữ liệu từ Facebook, Shopee, TikTok và các nền tảng khác một cách tự động.',
      link: '/platforms',
      color: 'var(--info)',
      gradient: 'linear-gradient(135deg, #339AF0 0%, #1C7ED6 100%)'
    },
    {
      icon: '📊',
      title: 'Dashboard & Báo Cáo',
      description: 'Xem thống kê, biểu đồ xu hướng và báo cáo chi tiết về cảm xúc khách hàng theo thời gian thực.',
      link: '/dashboard',
      color: 'var(--warning)',
      gradient: 'linear-gradient(135deg, #FFD43B 0%, #FCC419 100%)'
    },
    {
      icon: '🤖',
      title: 'Chatbot AI',
      description: 'Tương tác nhanh với AI để tìm kiếm và phân tích dữ liệu ngay trên trang chủ, hỗ trợ 24/7.',
      link: '/chatbot',
      color: 'var(--secondary)',
      gradient: 'linear-gradient(135deg, #51CF66 0%, #2F9E44 100%)'
    },
    {
      icon: '🔬',
      title: 'Phân Tích Nâng Cao',
      description: 'Topic modeling, keyword extraction, summarization và các tính năng AI tiên tiến khác.',
      link: '/analysis',
      color: 'var(--danger)',
      gradient: 'linear-gradient(135deg, #E03131 0%, #C92A2A 100%)'
    }
  ]

  return (
    <div className="home-page">
      {/* Hero Section */}
      <section className="hero-section">
        <div className="hero-background">
          <div className="hero-gradient"></div>
          <div className="hero-pattern"></div>
        </div>
        <div className="hero-content">
          <div className="hero-badge">
            <span className="badge-pulse"></span>
            <span>AI-Powered Sentiment Analysis</span>
          </div>
          <h1 className="hero-title">
            <span className="gradient-text">Sentiview AI</span>
            <br />
            Phân Tích Cảm Xúc Thông Minh
          </h1>
          <p className="hero-description">
            Hệ thống phân tích cảm xúc tiếng Việt đa nền tảng với độ chính xác cao, 
            sử dụng công nghệ AI tiên tiến PhoBERT và BiLSTM
          </p>
          
          <div className="hero-stats">
            <div className="stat-item">
              <div className="stat-value">{stats.accuracy}%</div>
              <div className="stat-label">Độ Chính Xác</div>
            </div>
            <div className="stat-divider"></div>
            <div className="stat-item">
              <div className="stat-value">{stats.platforms}+</div>
              <div className="stat-label">Nền Tảng</div>
            </div>
            <div className="stat-divider"></div>
            <div className="stat-item">
              <div className="stat-value">{stats.models}</div>
              <div className="stat-label">AI Models</div>
            </div>
          </div>

          <div className="hero-actions">
            <Link to="/predict" className="btn-hero btn-primary">
              <span>🔍 Phân Tích Ngay</span>
              <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
                <path d="M7.5 15L12.5 10L7.5 5" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
              </svg>
            </Link>
            <Link to="/dashboard" className="btn-hero btn-secondary">
              <span>📊 Xem Dashboard</span>
            </Link>
            <Link to="/chatbot" className="btn-hero btn-ghost">
              <span>🤖 Thử Chatbot</span>
            </Link>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="features-section">
        <div className="section-header">
          <h2 className="section-title">Tính Năng Nổi Bật</h2>
          <p className="section-description">
            Khám phá các tính năng mạnh mẽ giúp bạn phân tích và hiểu rõ cảm xúc khách hàng
          </p>
        </div>

        <div className="features-grid">
          {features.map((feature, index) => (
            <div 
              key={index} 
              className="feature-card"
              style={{ '--delay': `${index * 0.1}s` }}
            >
              <div className="feature-icon" style={{ background: feature.gradient }}>
                <span>{feature.icon}</span>
              </div>
              <h3 className="feature-title">{feature.title}</h3>
              <p className="feature-description">{feature.description}</p>
              <Link to={feature.link} className="feature-link">
                Khám phá ngay
                <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
                  <path d="M6 12L10 8L6 4" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                </svg>
              </Link>
            </div>
          ))}
        </div>
      </section>

      {/* How It Works Section */}
      <section className="how-it-works-section">
        <div className="section-header">
          <h2 className="section-title">Cách Thức Hoạt Động</h2>
          <p className="section-description">
            Quy trình đơn giản, hiệu quả chỉ trong 3 bước
          </p>
        </div>

        <div className="steps-container">
          <div className="step-item">
            <div className="step-number">1</div>
            <div className="step-content">
              <h3>Nhập Dữ Liệu</h3>
              <p>Nhập văn bản, upload file CSV hoặc crawl từ các nền tảng mạng xã hội</p>
            </div>
          </div>
          <div className="step-arrow">→</div>
          <div className="step-item">
            <div className="step-number">2</div>
            <div className="step-content">
              <h3>Phân Tích AI</h3>
              <p>Hệ thống sử dụng PhoBERT và BiLSTM để phân tích cảm xúc với độ chính xác cao</p>
            </div>
          </div>
          <div className="step-arrow">→</div>
          <div className="step-item">
            <div className="step-number">3</div>
            <div className="step-content">
              <h3>Xem Kết Quả</h3>
              <p>Nhận báo cáo chi tiết, biểu đồ trực quan và insights hữu ích</p>
            </div>
          </div>
        </div>
      </section>

      {/* System Status Section */}
      <section className="status-section">
        <div className="status-card">
          <div className="status-header">
            <h3>🔧 Trạng Thái Hệ Thống</h3>
            <div className={`status-indicator ${health ? 'online' : 'offline'}`}>
              <span className="status-dot"></span>
              {health ? 'Online' : 'Offline'}
            </div>
          </div>
          
          {loading ? (
            <div className="loading-container">
              <div className="spinner"></div>
              <p>Đang kiểm tra hệ thống...</p>
            </div>
          ) : (
            <div className="status-content">
              {health ? (
                <div className="alert alert-success">
                  <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
                    <path d="M10 18C14.4183 18 18 14.4183 18 10C18 5.58172 14.4183 2 10 2C5.58172 2 2 5.58172 2 10C2 14.4183 5.58172 18 10 18Z" stroke="currentColor" strokeWidth="2"/>
                    <path d="M7 10L9 12L13 8" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                  </svg>
                  <span>Backend đang hoạt động bình thường</span>
                </div>
              ) : (
                <div className="alert alert-error">
                  <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
                    <path d="M10 18C14.4183 18 18 14.4183 18 10C18 5.58172 14.4183 2 10 2C5.58172 2 2 5.58172 2 10C2 14.4183 5.58172 18 10 18Z" stroke="currentColor" strokeWidth="2"/>
                    <path d="M12 8L8 12M8 8L12 12" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/>
                  </svg>
                  <span>Không thể kết nối đến backend. Vui lòng kiểm tra cấu hình.</span>
                </div>
              )}

              {status && (
                <div className="models-status">
                  <div className="models-grid">
                    <div className="models-column">
                      <h4>✅ Models có sẵn</h4>
                      <ul className="models-list">
                        {Object.entries(status.found || {}).map(([name, available]) => (
                          <li key={name} className={available ? 'available' : 'unavailable'}>
                            <span className="model-icon">{available ? '✅' : '❌'}</span>
                            <span className="model-name">{name}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                    <div className="models-column">
                      <h4>⏳ Models đã load</h4>
                      <ul className="models-list">
                        {Object.entries(status.loaded || {}).map(([name, loaded]) => (
                          <li key={name} className={loaded ? 'loaded' : 'loading'}>
                            <span className="model-icon">{loaded ? '✅' : '⏳'}</span>
                            <span className="model-name">{name}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  </div>

                  {status.missing && Object.keys(status.missing).length > 0 && (
                    <div className="alert alert-warning">
                      <strong>⚠️ Models chưa có:</strong>
                      <ul>
                        {Object.entries(status.missing).map(([name, path]) => (
                          <li key={name}>{name}: {path}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              )}

              {!status && !health && (
                <div className="alert alert-info">
                  <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
                    <path d="M10 18C14.4183 18 18 14.4183 18 10C18 5.58172 14.4183 2 10 2C5.58172 2 2 5.58172 2 10C2 14.4183 5.58172 18 10 18Z" stroke="currentColor" strokeWidth="2"/>
                    <path d="M10 6V10M10 14H10.01" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/>
                  </svg>
                  <span>Để sử dụng đầy đủ tính năng, vui lòng đảm bảo backend đang chạy tại <code>/api</code></span>
                </div>
              )}
            </div>
          )}
        </div>
      </section>

      {/* CTA Section */}
      <section className="cta-section">
        <div className="cta-content">
          <h2>Sẵn sàng bắt đầu?</h2>
          <p>Bắt đầu phân tích cảm xúc khách hàng ngay hôm nay với Sentiview AI</p>
          <div className="cta-actions">
            <Link to="/predict" className="btn-cta btn-cta-primary">
              Bắt Đầu Miễn Phí
            </Link>
            <Link to="/dashboard" className="btn-cta btn-cta-secondary">
              Xem Demo
            </Link>
          </div>
        </div>
      </section>
    </div>
  )
}
