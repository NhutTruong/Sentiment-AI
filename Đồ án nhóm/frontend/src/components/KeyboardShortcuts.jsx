import React, { useEffect } from 'react'

export default function KeyboardShortcuts({ isOpen, onClose }) {
  useEffect(() => {
    if (isOpen) {
      const handleEscape = (e) => {
        if (e.key === 'Escape') {
          onClose()
        }
      }
      document.addEventListener('keydown', handleEscape)
      return () => document.removeEventListener('keydown', handleEscape)
    }
  }, [isOpen, onClose])

  useEffect(() => {
    if (isOpen) {
      document.body.style.overflow = 'hidden'
    } else {
      document.body.style.overflow = ''
    }
    return () => {
      document.body.style.overflow = ''
    }
  }, [isOpen])

  if (!isOpen) return null

  const isMac = navigator.platform.toUpperCase().indexOf('MAC') >= 0
  const modKey = isMac ? '⌘' : 'Ctrl'

  const shortcuts = [
    {
      category: 'Navigation',
      items: [
        { keys: [`${modKey}`, 'K'], description: 'Mở Command Palette' },
        { keys: ['?'], description: 'Mở Keyboard Shortcuts' },
        { keys: ['Esc'], description: 'Đóng modal/dialog' },
      ]
    },
    {
      category: 'Pages',
      items: [
        { keys: ['G', 'H'], description: 'Đi tới Trang chủ' },
        { keys: ['G', 'D'], description: 'Đi tới Dashboard' },
        { keys: ['G', 'P'], description: 'Đi tới Phân tích đơn lẻ' },
        { keys: ['G', 'A'], description: 'Đi tới Phân tích nâng cao' },
        { keys: ['G', 'B'], description: 'Đi tới Xử lý hàng loạt' },
        { keys: ['G', 'S'], description: 'Đi tới Phân tích Shopee' },
        { keys: ['G', 'C'], description: 'Đi tới Chatbot' },
        { keys: ['G', 'R'], description: 'Đi tới Báo cáo' },
        { keys: ['G', 'L'], description: 'Đi tới Lịch sử' },
        { keys: ['G', 'O'], description: 'Đi tới Cài đặt' },
        { keys: ['G', 'U'], description: 'Đi tới Hồ Sơ' },
      ]
    },
    {
      category: 'Actions',
      items: [
        { keys: ['Enter'], description: 'Gửi form / Xác nhận' },
        { keys: ['Shift', 'Enter'], description: 'Xuống dòng mới (trong textarea)' },
        { keys: ['/', 'F'], description: 'Focus vào ô tìm kiếm' },
      ]
    },
    {
      category: 'Theme',
      items: [
        { keys: [`${modKey}`, 'Shift', 'D'], description: 'Chuyển đổi Dark/Light mode' },
      ]
    }
  ]

  return (
    <div className="keyboard-shortcuts-overlay" onClick={onClose}>
      <div className="keyboard-shortcuts-modal" onClick={(e) => e.stopPropagation()}>
        <div className="keyboard-shortcuts-header">
          <h2>
            <span className="shortcuts-icon">⌨️</span>
            Keyboard Shortcuts
          </h2>
          <button
            className="keyboard-shortcuts-close"
            onClick={onClose}
            aria-label="Close"
          >
            ✕
          </button>
        </div>

        <div className="keyboard-shortcuts-content">
          {shortcuts.map((category, idx) => (
            <div key={idx} className="shortcuts-category">
              <h3 className="shortcuts-category-title">{category.category}</h3>
              <div className="shortcuts-list">
                {category.items.map((item, itemIdx) => (
                  <div key={itemIdx} className="shortcut-item">
                    <div className="shortcut-description">{item.description}</div>
                    <div className="shortcut-keys">
                      {item.keys.map((key, keyIdx) => (
                        <React.Fragment key={keyIdx}>
                          <kbd className="shortcut-key">{key}</kbd>
                          {keyIdx < item.keys.length - 1 && (
                            <span className="shortcut-separator">+</span>
                          )}
                        </React.Fragment>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>

        <div className="keyboard-shortcuts-footer">
          <p className="shortcuts-hint">
            💡 Tip: Nhấn <kbd>?</kbd> bất cứ lúc nào để mở lại bảng này
          </p>
          <button className="btn-secondary" onClick={onClose}>
            Đóng
          </button>
        </div>
      </div>
    </div>
  )
}

