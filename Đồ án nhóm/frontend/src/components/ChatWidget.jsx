import React, { useState } from 'react'
import Chatbot from '../pages/Chatbot'

export default function ChatWidget(){
  const [open, setOpen] = useState(false)

  return (
    <>
      <button
        aria-label="Mở chatbot"
        className="chat-fab"
        onClick={() => setOpen(!open)}
        title="Chat với trợ lý AI"
      >
        {open ? '✖' : '💬'}
      </button>
      {open && (
        <div className="chat-panel">
          <div className="chat-panel-header">
            <strong>Trợ lý AI</strong>
            <button className="secondary" onClick={() => setOpen(false)}>Đóng</button>
          </div>
          <div className="chat-panel-body">
            <Chatbot embedded />
          </div>
        </div>
      )}
    </>
  )
}

