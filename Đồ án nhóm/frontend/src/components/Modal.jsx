import React, { useEffect } from 'react'

export default function Modal({ open, onClose, children, title, size = 'medium' }){
  useEffect(() => {
    function onKey(e){
      if(e.key === 'Escape') onClose?.()
    }
    if(open){
      window.addEventListener('keydown', onKey)
      document.body.style.overflow = 'hidden'
    }
    return () => {
      window.removeEventListener('keydown', onKey)
      document.body.style.overflow = ''
    }
  }, [open, onClose])

  if(!open) return null
  
  return (
    <div className="modal-overlay-modern" onClick={onClose}>
      <div 
        className={`modal-modern modal-${size}`} 
        onClick={e => e.stopPropagation()}
      >
        <div className="modal-header-modern">
          <h3 className="modal-title-modern">{title || ''}</h3>
          <button 
            className="modal-close-modern" 
            onClick={onClose}
            aria-label="Đóng"
          >
            <span>×</span>
          </button>
        </div>
        <div className="modal-body-modern">
          {children}
        </div>
      </div>
    </div>
  )
}
