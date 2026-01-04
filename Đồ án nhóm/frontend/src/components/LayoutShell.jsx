import React, { useEffect, useState } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import { getMe, logout, setAuthToken } from '../api'
import { useToast } from './Toast'
import { NotificationCenter } from './NotificationCenter'
import { useTheme } from '../contexts/ThemeContext'
import SearchBar from './SearchBar'

const menuItems = [
  { path: '/', label: 'Trang chủ', icon: '🏠' },
  { path: '/dashboard', label: 'Dashboard', icon: '📊' },
  { path: '/shopee', label: 'Phân Tích Shopee', icon: '🛒' },
  { path: '/predict', label: 'Phân tích đơn lẻ', icon: '🔍' },
  { path: '/batch', label: 'Xử lý hàng loạt', icon: '📦' },
  { path: '/analysis', label: 'Phân tích nâng cao', icon: '🔬' },
  { path: '/history', label: 'Lịch sử', icon: '📜' },
  { path: '/platforms', label: 'Quản lý nền tảng', icon: '🌐' },
  { path: '/report', label: 'Báo cáo', icon: '📈' },
  { path: '/chatbot', label: 'Chatbot AI', icon: '🤖' },
  { path: '/shopping', label: 'Hỗ trợ mua sắm', icon: '🛍️', external: true },
  { path: '/compare', label: 'So sánh sản phẩm', icon: '⚖️' },
  { path: '/gamification', label: 'Gamification', icon: '🎮' },
  { path: '/leaderboard', label: 'Bảng Xếp Hạng', icon: '🏆' },
  { path: '/settings', label: 'Cài đặt', icon: '⚙️' },
  { path: '/profile', label: 'Hồ Sơ', icon: '👤' }
]

export default function LayoutShell({ children, onOpenCommandPalette }){
  const [me, setMe] = useState(null)
  const [sidebarOpen, setSidebarOpen] = useState(true)
  const location = useLocation()
  const navigate = useNavigate()
  const { showToast } = useToast()
  const { theme, toggleTheme } = useTheme()

  useEffect(() => {
    (async () => {
      try{
        const u = await getMe()
        setMe(u)
      }catch(e){
        setMe(null)
      }
    })()
  }, [])

  async function handleLogout(){
    try{
      await logout()
      setMe(null)
      showToast('Đã đăng xuất thành công', 'success')
      navigate('/')
    }catch(e){
      // Even if logout fails, clear local state
      setAuthToken(null)
      setMe(null)
      showToast('Đã đăng xuất', 'info')
      navigate('/')
    }
  }

  const crumbs = location.pathname.split('/').filter(Boolean)

  function RoleBadge(){
    if(!me) return null
    const role = me.role || (me.is_admin ? 'admin' : 'user')
    const cls = role === 'admin' ? 'danger' : role === 'shop_owner' ? 'warning' : 'info'
    return <span className={`badge-modern badge-${cls}`}>{role}</span>
  }

  const isActive = (path) => {
    if (path === '/') {
      return location.pathname === '/'
    }
    return location.pathname.startsWith(path)
  }

  return (
    <div className="shell-modern">
      <aside className={`sidebar-modern ${sidebarOpen ? 'open' : 'closed'}`}>
        <div className="sidebar-header-modern">
          <div className="sidebar-brand-modern">
            <div className="brand-icon-modern">📦</div>
            <div className="brand-content-modern">
              <div className="brand-title-modern">Sentiview AI</div>
              <div className="brand-subtitle-modern">AI-Powered</div>
            </div>
          </div>
          <button 
            className="sidebar-toggle-modern" 
            onClick={() => setSidebarOpen(o => !o)}
            title={sidebarOpen ? 'Thu gọn' : 'Mở rộng'}
          >
            <span className="toggle-icon">{sidebarOpen ? '◀' : '▶'}</span>
          </button>
        </div>
        
        <nav className="sidebar-nav-modern">
          {menuItems.map((item) => (
            item.external ? (
              <a
                key={item.path}
                href={item.path}
                target="_blank"
                rel="noopener noreferrer"
                className={`nav-item-modern ${isActive(item.path) ? 'active' : ''}`}
              >
                <span className="nav-icon-modern">{item.icon}</span>
                <span className="nav-label-modern">{item.label}</span>
                {isActive(item.path) && <span className="nav-indicator-modern"></span>}
              </a>
            ) : (
              <Link 
                key={item.path}
                to={item.path} 
                className={`nav-item-modern ${isActive(item.path) ? 'active' : ''}`}
              >
                <span className="nav-icon-modern">{item.icon}</span>
                <span className="nav-label-modern">{item.label}</span>
                {isActive(item.path) && <span className="nav-indicator-modern"></span>}
              </Link>
            )
          ))}
          
          {(me?.is_admin || (me?.role === 'shop_owner')) && (
            <>
              <div className="nav-divider-modern"></div>
              <div className="nav-section-modern">
                <span className="section-icon">👑</span>
                <span className="section-label">Quản trị</span>
              </div>
              <Link 
                to="/dashboard" 
                className={`nav-item-modern ${isActive('/dashboard') ? 'active' : ''}`}
              >
                <span className="nav-icon-modern">📊</span>
                <span className="nav-label-modern">Tổng quan</span>
                {isActive('/dashboard') && <span className="nav-indicator-modern"></span>}
              </Link>
              <Link 
                to="/shopee" 
                className={`nav-item-modern ${isActive('/shopee') ? 'active' : ''}`}
              >
                <span className="nav-icon-modern">🛒</span>
                <span className="nav-label-modern">Phân tích Shopee</span>
                {isActive('/shopee') && <span className="nav-indicator-modern"></span>}
              </Link>
              <Link 
                to="/platforms" 
                className={`nav-item-modern ${isActive('/platforms') ? 'active' : ''}`}
              >
                <span className="nav-icon-modern">🌐</span>
                <span className="nav-label-modern">Dữ liệu nền tảng</span>
                {isActive('/platforms') && <span className="nav-indicator-modern"></span>}
              </Link>
            </>
          )}
        </nav>

        <div className="sidebar-footer-modern">
          {me ? (
            <div className="user-info-modern">
              <div className="user-avatar-modern">
                <span>{me.email?.charAt(0).toUpperCase() || 'U'}</span>
              </div>
              <div className="user-details-modern">
                <div className="user-email-modern">{me.email}</div>
                <RoleBadge />
              </div>
            </div>
          ) : (
            <Link to="/login" className="login-prompt-modern">
              <span className="login-icon">🔐</span>
              <span className="login-text">Đăng nhập</span>
            </Link>
          )}
        </div>
      </aside>
      
      <div className="main-modern">
        <header className="topbar-modern">
          <div className="breadcrumbs-modern">
            <Link to="/" className="breadcrumb-home">🏠 Home</Link>
            {crumbs.map((c, i) => (
              <React.Fragment key={i}>
                <span className="breadcrumb-separator">/</span>
                <span className="breadcrumb-item">{c}</span>
              </React.Fragment>
            ))}
          </div>
          <div className="topbar-search-modern">
            <SearchBar />
          </div>
          <div className="topbar-actions-modern">
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              {/* Command Palette Trigger */}
              <button
                onClick={() => onOpenCommandPalette?.()}
                className="btn-icon btn-small"
                title="Command Palette (⌘K)"
              >
                <span>⌘</span>
              </button>
              
              {/* Theme Toggle */}
              <button
                onClick={(e) => {
                  e.preventDefault()
                  e.stopPropagation()
                  console.log('Toggle button clicked, current theme:', theme)
                  if (toggleTheme) {
                    toggleTheme()
                  } else {
                    console.error('toggleTheme is not available')
                  }
                }}
                className="btn-icon btn-small"
                title={`Chuyển sang ${theme === 'light' ? 'dark' : 'light'} mode`}
                style={{ cursor: 'pointer', fontSize: '18px', border: 'none', background: 'transparent' }}
              >
                {theme === 'light' ? '🌙' : '☀️'}
              </button>
              
              {/* Notification Center */}
              <NotificationCenter />
            </div>
            
            {me ? (
              <div className="user-menu-modern" style={{ display: 'flex', alignItems: 'center', gap: '12px', marginLeft: '12px' }}>
                <div className="user-menu-avatar-modern">
                  <span>{me.email?.charAt(0).toUpperCase() || 'U'}</span>
                </div>
                <div className="user-menu-info-modern">
                  <div className="user-menu-email-modern">{me.email}</div>
                  <RoleBadge />
                </div>
                <button 
                  onClick={handleLogout}
                  className="btn-secondary btn-small"
                  style={{ marginLeft: '8px' }}
                  title="Đăng xuất"
                >
                  <span>🚪</span>
                  Đăng xuất
                </button>
              </div>
            ) : (
              <Link to="/login" className="btn-primary btn-small" style={{ marginLeft: '12px' }}>
                <span>🔐</span>
                Đăng nhập
              </Link>
            )}
          </div>
        </header>
        <div className="content-modern">
          {children}
        </div>
      </div>
    </div>
  )
}
