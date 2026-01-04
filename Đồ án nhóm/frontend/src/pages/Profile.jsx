import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { getMe, updateProfile, changePassword, updateAvatar } from '../api'
import { useToast } from '../components/Toast'
import PasswordStrength from '../components/PasswordStrength'

export default function Profile() {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [activeTab, setActiveTab] = useState('profile')
  const navigate = useNavigate()
  const { showToast } = useToast()

  // Profile form
  const [fullName, setFullName] = useState('')
  const [phone, setPhone] = useState('')
  const [avatarUrl, setAvatarUrl] = useState('')
  const [avatarPreview, setAvatarPreview] = useState('')

  // Password form
  const [currentPassword, setCurrentPassword] = useState('')
  const [newPassword, setNewPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')

  useEffect(() => {
    loadUser()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  async function loadUser() {
    setLoading(true)
    try {
      const u = await getMe()
      if (!u) {
        navigate('/login')
        return
      }
      setUser(u)
      setFullName(u.full_name || '')
      setPhone(u.phone || '')
      setAvatarUrl(u.avatar_url || '')
      setAvatarPreview(u.avatar_url || '')
    } catch (e) {
      showToast('Không thể tải thông tin người dùng', 'error')
      navigate('/login')
    } finally {
      setLoading(false)
    }
  }

  async function handleUpdateProfile(e) {
    e.preventDefault()
    setSaving(true)
    try {
      const updated = await updateProfile({
        full_name: fullName,
        phone: phone
      })
      setUser(updated)
      showToast('Đã cập nhật thông tin thành công!', 'success')
    } catch (e) {
      showToast(e.response?.data?.detail || 'Cập nhật thất bại', 'error')
    } finally {
      setSaving(false)
    }
  }

  async function handleChangePassword(e) {
    e.preventDefault()
    
    if (newPassword !== confirmPassword) {
      showToast('Mật khẩu mới không khớp', 'error')
      return
    }

    if (newPassword.length < 6) {
      showToast('Mật khẩu phải có ít nhất 6 ký tự', 'error')
      return
    }

    setSaving(true)
    try {
      await changePassword(currentPassword, newPassword)
      showToast('Đã đổi mật khẩu thành công!', 'success')
      setCurrentPassword('')
      setNewPassword('')
      setConfirmPassword('')
    } catch (e) {
      showToast(e.response?.data?.detail || 'Đổi mật khẩu thất bại', 'error')
    } finally {
      setSaving(false)
    }
  }

  function handleAvatarChange(e) {
    const file = e.target.files?.[0]
    if (!file) return

    // Validate file type
    if (!file.type.startsWith('image/')) {
      showToast('Vui lòng chọn file ảnh', 'error')
      return
    }

    // Validate file size (max 5MB)
    if (file.size > 5 * 1024 * 1024) {
      showToast('Kích thước ảnh không được vượt quá 5MB', 'error')
      return
    }

    // Create preview
    const reader = new FileReader()
    reader.onloadend = () => {
      const result = reader.result
      setAvatarPreview(result)
      // In production, upload to server and get URL
      // For now, we'll use data URL
      setAvatarUrl(result)
    }
    reader.readAsDataURL(file)
  }

  async function handleSaveAvatar() {
    if (!avatarUrl) return
    
    setSaving(true)
    try {
      await updateAvatar(avatarUrl)
      showToast('Đã cập nhật avatar thành công!', 'success')
      await loadUser()
    } catch (e) {
      showToast('Cập nhật avatar thất bại', 'error')
    } finally {
      setSaving(false)
    }
  }

  if (loading) {
    return (
      <div className="profile-page-modern">
        <div className="loading-center">
          <div className="spinner-modern"></div>
          <p>Đang tải...</p>
        </div>
      </div>
    )
  }

  if (!user) {
    return null
  }

  return (
    <div className="profile-page-modern">
      {/* Header */}
      <div className="profile-header-modern">
        <div className="profile-header-content">
          <h1 className="profile-title-modern">
            <span className="profile-icon">👤</span>
            Hồ Sơ Cá Nhân
          </h1>
          <p className="profile-subtitle-modern">
            Quản lý thông tin tài khoản và cài đặt
          </p>
        </div>
      </div>

      {/* Tabs */}
      <div className="profile-tabs-modern">
        <button
          className={`profile-tab ${activeTab === 'profile' ? 'active' : ''}`}
          onClick={() => setActiveTab('profile')}
        >
          <span>📝</span>
          Thông Tin Cá Nhân
        </button>
        <button
          className={`profile-tab ${activeTab === 'password' ? 'active' : ''}`}
          onClick={() => setActiveTab('password')}
        >
          <span>🔒</span>
          Đổi Mật Khẩu
        </button>
        <button
          className={`profile-tab ${activeTab === 'avatar' ? 'active' : ''}`}
          onClick={() => setActiveTab('avatar')}
        >
          <span>🖼️</span>
          Avatar
        </button>
      </div>

      {/* Profile Tab */}
      {activeTab === 'profile' && (
        <div className="section-card">
          <div className="section-card-header">
            <h2>Thông Tin Cá Nhân</h2>
            <p>Cập nhật thông tin tài khoản của bạn</p>
          </div>

          <form onSubmit={handleUpdateProfile} className="profile-form-modern">
            <div className="form-group">
              <label className="form-label">
                <span className="label-icon">📧</span>
                Email
              </label>
              <input
                type="email"
                value={user.email}
                disabled
                className="form-input"
                style={{ opacity: 0.6, cursor: 'not-allowed' }}
              />
              <small className="help-text-modern">Email không thể thay đổi</small>
            </div>

            <div className="form-group">
              <label className="form-label">
                <span className="label-icon">👤</span>
                Họ và Tên
              </label>
              <input
                type="text"
                value={fullName}
                onChange={e => setFullName(e.target.value)}
                placeholder="Nhập họ và tên"
                className="form-input"
                spellCheck={false}
              />
            </div>

            <div className="form-group">
              <label className="form-label">
                <span className="label-icon">📱</span>
                Số Điện Thoại
              </label>
              <input
                type="tel"
                value={phone}
                onChange={e => setPhone(e.target.value)}
                placeholder="Nhập số điện thoại"
                className="form-input"
                spellCheck={false}
              />
            </div>

            <div className="form-group">
              <label className="form-label">
                <span className="label-icon">📅</span>
                Ngày Tạo Tài Khoản
              </label>
              <input
                type="text"
                value={user.created_at ? new Date(user.created_at).toLocaleDateString('vi-VN') : 'N/A'}
                disabled
                className="form-input"
                style={{ opacity: 0.6, cursor: 'not-allowed' }}
              />
            </div>

            {user.last_login && (
              <div className="form-group">
                <label className="form-label">
                  <span className="label-icon">🕐</span>
                  Đăng Nhập Lần Cuối
                </label>
                <input
                  type="text"
                  value={new Date(user.last_login).toLocaleString('vi-VN')}
                  disabled
                  className="form-input"
                  style={{ opacity: 0.6, cursor: 'not-allowed' }}
                />
              </div>
            )}

            <div className="form-actions">
              <button
                type="submit"
                disabled={saving}
                className="btn-primary btn-large"
              >
                {saving ? (
                  <>
                    <span className="spinner-small"></span>
                    Đang lưu...
                  </>
                ) : (
                  <>
                    <span>💾</span>
                    Lưu Thay Đổi
                  </>
                )}
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Password Tab */}
      {activeTab === 'password' && (
        <div className="section-card">
          <div className="section-card-header">
            <h2>Đổi Mật Khẩu</h2>
            <p>Thay đổi mật khẩu tài khoản của bạn</p>
          </div>

          <form onSubmit={handleChangePassword} className="profile-form-modern">
            <div className="form-group">
              <label className="form-label">
                <span className="label-icon">🔒</span>
                Mật Khẩu Hiện Tại
              </label>
              <input
                type="password"
                value={currentPassword}
                onChange={e => setCurrentPassword(e.target.value)}
                placeholder="Nhập mật khẩu hiện tại"
                className="form-input"
                required
              />
            </div>

            <div className="form-group">
              <label className="form-label">
                <span className="label-icon">🔑</span>
                Mật Khẩu Mới
              </label>
              <input
                type="password"
                value={newPassword}
                onChange={e => setNewPassword(e.target.value)}
                placeholder="Nhập mật khẩu mới (tối thiểu 6 ký tự)"
                className="form-input"
                required
                minLength={6}
              />
              <PasswordStrength password={newPassword} />
            </div>

            <div className="form-group">
              <label className="form-label">
                <span className="label-icon">✅</span>
                Xác Nhận Mật Khẩu Mới
              </label>
              <input
                type="password"
                value={confirmPassword}
                onChange={e => setConfirmPassword(e.target.value)}
                placeholder="Nhập lại mật khẩu mới"
                className="form-input"
                required
                minLength={6}
              />
            </div>

            <div className="form-actions">
              <button
                type="submit"
                disabled={saving || !currentPassword || !newPassword || !confirmPassword}
                className="btn-primary btn-large"
              >
                {saving ? (
                  <>
                    <span className="spinner-small"></span>
                    Đang đổi...
                  </>
                ) : (
                  <>
                    <span>🔐</span>
                    Đổi Mật Khẩu
                  </>
                )}
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Avatar Tab */}
      {activeTab === 'avatar' && (
        <div className="section-card">
          <div className="section-card-header">
            <h2>Avatar</h2>
            <p>Cập nhật ảnh đại diện của bạn</p>
          </div>

          <div className="avatar-section-modern">
            <div className="avatar-preview-modern">
              <div className="avatar-image-container">
                {avatarPreview ? (
                  <img src={avatarPreview} alt="Avatar preview" className="avatar-image" />
                ) : (
                  <div className="avatar-placeholder">
                    <span className="avatar-placeholder-icon">👤</span>
                    <span className="avatar-placeholder-text">Chưa có avatar</span>
                  </div>
                )}
              </div>
            </div>

            <div className="avatar-upload-modern">
              <label className="form-label">
                <span className="label-icon">📷</span>
                Chọn Ảnh
              </label>
              <input
                type="file"
                accept="image/*"
                onChange={handleAvatarChange}
                className="file-input-modern"
              />
              <small className="help-text-modern">
                Định dạng: JPG, PNG, GIF. Kích thước tối đa: 5MB
              </small>
            </div>

            <div className="form-actions">
              <button
                onClick={handleSaveAvatar}
                disabled={saving || !avatarUrl || avatarUrl === user.avatar_url}
                className="btn-primary btn-large"
              >
                {saving ? (
                  <>
                    <span className="spinner-small"></span>
                    Đang lưu...
                  </>
                ) : (
                  <>
                    <span>💾</span>
                    Lưu Avatar
                  </>
                )}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

