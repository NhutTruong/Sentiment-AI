import React, { useState, useEffect, useRef } from 'react'
import { useNavigate } from 'react-router-dom'
import { useToast } from './Toast'

const commands = [
  { id: 'home', label: 'Trang chủ', icon: '🏠', path: '/' },
  { id: 'predict', label: 'Phân tích đơn lẻ', icon: '🔍', path: '/predict' },
  { id: 'batch', label: 'Xử lý hàng loạt', icon: '📦', path: '/batch' },
  { id: 'analysis', label: 'Phân tích nâng cao', icon: '🔬', path: '/analysis' },
  { id: 'dashboard', label: 'Dashboard', icon: '📊', path: '/dashboard' },
  { id: 'history', label: 'Lịch sử', icon: '📜', path: '/history' },
  { id: 'shopee', label: 'Phân tích Shopee', icon: '🛒', path: '/shopee' },
  { id: 'chatbot', label: 'Chatbot AI', icon: '🤖', path: '/chatbot' },
  { id: 'settings', label: 'Cài đặt', icon: '⚙️', path: '/settings' },
  { id: 'login', label: 'Đăng nhập', icon: '🔐', path: '/login' },
]

export default function CommandPalette({ isOpen, onClose }) {
  const [search, setSearch] = useState('')
  const [selectedIndex, setSelectedIndex] = useState(0)
  const navigate = useNavigate()
  const inputRef = useRef(null)
  const { showToast } = useToast()

  const filteredCommands = commands.filter(cmd =>
    cmd.label.toLowerCase().includes(search.toLowerCase())
  )

  useEffect(() => {
    if (isOpen) {
      inputRef.current?.focus()
      setSearch('')
      setSelectedIndex(0)
    }
  }, [isOpen])

  useEffect(() => {
    const handleKeyDown = (e) => {
      if (!isOpen) return

      if (e.key === 'Escape') {
        onClose()
      } else if (e.key === 'ArrowDown') {
        e.preventDefault()
        setSelectedIndex(prev => 
          prev < filteredCommands.length - 1 ? prev + 1 : 0
        )
      } else if (e.key === 'ArrowUp') {
        e.preventDefault()
        setSelectedIndex(prev => 
          prev > 0 ? prev - 1 : filteredCommands.length - 1
        )
      } else if (e.key === 'Enter' && filteredCommands[selectedIndex]) {
        handleSelect(filteredCommands[selectedIndex])
      }
    }

    window.addEventListener('keydown', handleKeyDown)
    return () => window.removeEventListener('keydown', handleKeyDown)
  }, [isOpen, selectedIndex, filteredCommands])

  function handleSelect(cmd) {
    navigate(cmd.path)
    onClose()
    showToast(`Đã chuyển đến ${cmd.label}`, 'info')
  }

  if (!isOpen) return null

  return (
    <div className="command-palette-overlay" onClick={onClose}>
      <div className="command-palette" onClick={(e) => e.stopPropagation()}>
        <div className="command-palette-header">
          <div className="command-palette-icon">⌘</div>
          <input
            ref={inputRef}
            type="text"
            className="command-palette-input"
            placeholder="Tìm kiếm hoặc điều hướng..."
            value={search}
            onChange={(e) => {
              setSearch(e.target.value)
              setSelectedIndex(0)
            }}
          />
          <div className="command-palette-hint">ESC để đóng</div>
        </div>
        
        <div className="command-palette-list">
          {filteredCommands.length === 0 ? (
            <div className="command-palette-empty">
              Không tìm thấy kết quả
            </div>
          ) : (
            filteredCommands.map((cmd, index) => (
              <div
                key={cmd.id}
                className={`command-palette-item ${index === selectedIndex ? 'selected' : ''}`}
                onClick={() => handleSelect(cmd)}
                onMouseEnter={() => setSelectedIndex(index)}
              >
                <span className="command-palette-item-icon">{cmd.icon}</span>
                <span className="command-palette-item-label">{cmd.label}</span>
                {index === selectedIndex && (
                  <span className="command-palette-item-hint">Enter</span>
                )}
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  )
}

