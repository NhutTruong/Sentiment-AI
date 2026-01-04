import React, { useState, useEffect } from 'react'
import { login, register, getMe, setAuthToken } from '../api'
import { useNavigate } from 'react-router-dom'
import { useToast } from '../components/Toast'
import { validateEmail } from '../utils/validation'
import PasswordStrength from '../components/PasswordStrength'

export default function Login(){
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [me, setMe] = useState(null)
  const [isLogin, setIsLogin] = useState(true)
  const navigate = useNavigate()
  const { showToast } = useToast()

  useEffect(() => {
    (async () => {
      try{
        const m = await getMe()
        setMe(m)
      }catch(e){
        setMe(null)
      }
    })()
  }, [])

  async function onLogin(e){
    e.preventDefault()
    
    if(!email.trim() || !password.trim()) {
      showToast('Vui lòng nhập đầy đủ email và mật khẩu', 'warning')
      return
    }

    if(!validateEmail(email)) {
      showToast('Email không hợp lệ', 'error')
      return
    }

    setBusy(true)
    setError('')
    try{
      await login(email, password)
      const m = await getMe()
      setMe(m)
      showToast('Đăng nhập thành công!', 'success')
      navigate('/')
    }catch(e){
      const errorMsg = e.response?.data?.detail || 'Đăng nhập thất bại. Vui lòng kiểm tra email/mật khẩu.'
      setError(errorMsg)
      showToast(errorMsg, 'error', 5000)
    }finally{
      setBusy(false)
    }
  }

  async function onRegister(e){
    e.preventDefault()
    
    if(!email.trim() || !password.trim()) {
      showToast('Vui lòng nhập đầy đủ email và mật khẩu', 'warning')
      return
    }

    if(!validateEmail(email)) {
      showToast('Email không hợp lệ', 'error')
      return
    }

    if(password.length < 6){
      const errorMsg = 'Mật khẩu phải có ít nhất 6 ký tự'
      setError(errorMsg)
      showToast(errorMsg, 'error')
      return
    }

    setBusy(true)
    setError('')
    try{
      await register(email, password)
      showToast('Đăng ký thành công! Đang đăng nhập...', 'success')
      await onLogin(e)
    }catch(e){
      const errorMsg = e.response?.data?.detail || 'Đăng ký thất bại. Email có thể đã được sử dụng.'
      setError(errorMsg)
      showToast(errorMsg, 'error', 5000)
      setBusy(false)
    }
  }

  function onLogout(){
    setAuthToken(null)
    setMe(null)
  }

  return (
    <div className="login-page-modern">
      <div className="login-container-modern">
        {me ? (
          <div className="login-card-modern">
            <div className="login-header-modern">
              <div className="login-icon-large">✅</div>
              <h1>Đã Đăng Nhập</h1>
              <p>Bạn đang đăng nhập với tài khoản:</p>
            </div>
            <div className="user-info-modern">
              <div className="user-email-modern">
                <span className="user-icon">👤</span>
                <strong>{me.email}</strong>
              </div>
            </div>
            <div className="login-actions-modern">
              <button onClick={() => navigate('/')} className="btn-primary btn-large">
                <span>🏠</span>
                Về Trang Chủ
              </button>
              <button onClick={onLogout} className="btn-secondary btn-large">
                <span>🚪</span>
                Đăng Xuất
              </button>
            </div>
          </div>
        ) : (
          <div className="login-card-modern">
            <div className="login-header-modern">
              <div className="login-icon-large">🔐</div>
              <h1>{isLogin ? 'Đăng Nhập' : 'Đăng Ký'}</h1>
              <p>{isLogin ? 'Chào mừng bạn trở lại!' : 'Tạo tài khoản mới để bắt đầu'}</p>
            </div>

            <div className="login-tabs-modern">
              <button
                className={`tab-btn ${isLogin ? 'active' : ''}`}
                onClick={() => { setIsLogin(true); setError('') }}
              >
                Đăng Nhập
              </button>
              <button
                className={`tab-btn ${!isLogin ? 'active' : ''}`}
                onClick={() => { setIsLogin(false); setError('') }}
              >
                Đăng Ký
              </button>
            </div>

            {/* OAuth2 Buttons */}
            <div className="oauth2-section" style={{ marginBottom: '24px' }}>
              <div style={{ textAlign: 'center', marginBottom: '16px' }}>
                <p style={{ color: 'var(--gray)', fontSize: '14px' }}>Hoặc đăng nhập với</p>
              </div>
              <div className="oauth2-buttons" style={{ display: 'flex', gap: '12px', justifyContent: 'center', flexWrap: 'wrap' }}>
                <button
                  type="button"
                  onClick={async () => {
                    try {
                      const { oauth2Login } = await import('../services/oauth2');
                      await oauth2Login('google');
                    } catch (e) {
                      console.error('OAuth2 error:', e);
                      showToast('Lỗi khi đăng nhập với Google', 'error');
                    }
                  }}
                  className="btn-oauth google"
                  style={{
                    padding: '12px 24px',
                    border: '2px solid #e2e8f0',
                    borderRadius: '8px',
                    background: 'white',
                    cursor: 'pointer',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '8px',
                    fontSize: '14px',
                    fontWeight: '500'
                  }}
                >
                  <span>🔵</span>
                  Google
                </button>
                <button
                  type="button"
                  onClick={async () => {
                    try {
                      const { oauth2Login } = await import('../services/oauth2');
                      await oauth2Login('github');
                    } catch (e) {
                      console.error('OAuth2 error:', e);
                      showToast('Lỗi khi đăng nhập với GitHub', 'error');
                    }
                  }}
                  className="btn-oauth github"
                  style={{
                    padding: '12px 24px',
                    border: '2px solid #e2e8f0',
                    borderRadius: '8px',
                    background: 'white',
                    cursor: 'pointer',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '8px',
                    fontSize: '14px',
                    fontWeight: '500'
                  }}
                >
                  <span>⚫</span>
                  GitHub
                </button>
              </div>
            </div>

            <div style={{ textAlign: 'center', margin: '16px 0', color: 'var(--gray)', fontSize: '14px' }}>
              <span>━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━</span>
            </div>

            <form onSubmit={isLogin ? onLogin : onRegister} className="login-form-modern">
              <div className="form-group-modern">
                <label className="form-label-modern">
                  <span className="label-icon">📧</span>
                  Email
                </label>
                <input
                  type="email"
                  value={email}
                  onChange={e => setEmail(e.target.value)}
                  placeholder="you@example.com"
                  className="form-input-modern"
                  required
                  disabled={busy}
                  spellCheck={false}
                />
              </div>

              <div className="form-group-modern">
                <label className="form-label-modern">
                  <span className="label-icon">🔒</span>
                  Mật khẩu
                </label>
                <input
                  type="password"
                  value={password}
                  onChange={e => setPassword(e.target.value)}
                  placeholder="••••••••"
                  className="form-input-modern"
                  required
                  disabled={busy}
                  spellCheck={false}
                />
                {!isLogin && <PasswordStrength password={password} />}
              </div>

              {error && (
                <div className="alert-modern alert-error">
                  <span className="alert-icon">❌</span>
                  <div className="alert-content">
                    <p>{error}</p>
                  </div>
                </div>
              )}

              <button
                type="submit"
                disabled={busy}
                className="btn-primary btn-large btn-submit-modern"
              >
                {busy ? (
                  <>
                    <span className="spinner-modern"></span>
                    Đang xử lý...
                  </>
                ) : (
                  <>
                    <span>{isLogin ? '🚀' : '✨'}</span>
                    {isLogin ? 'Đăng Nhập' : 'Đăng Ký'}
                  </>
                )}
              </button>
            </form>

            <div className="login-footer-modern">
              <p>Bằng cách {isLogin ? 'đăng nhập' : 'đăng ký'}, bạn đồng ý với các điều khoản sử dụng của chúng tôi.</p>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
