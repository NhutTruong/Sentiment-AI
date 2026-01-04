import React, {useState, useRef, useEffect, useMemo} from 'react'
import axios from 'axios'
import { useToast } from '../components/Toast'
import ReactMarkdown from 'react-markdown'
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter'
import { vscDarkPlus } from 'react-syntax-highlighter/dist/esm/styles/prism'

const BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'

// Suggested questions based on context
const SUGGESTED_QUESTIONS = [
  {
    category: 'Phân Tích Cảm Xúc',
    questions: [
      'Cách phân tích cảm xúc của văn bản?',
      'Phân tích cảm xúc với PhoBERT như thế nào?',
      'So sánh các mô hình phân tích cảm xúc'
    ]
  },
  {
    category: 'Shopee Analysis',
    questions: [
      'Cách phân tích đánh giá sản phẩm Shopee?',
      'Làm thế nào để crawl reviews từ Shopee?',
      'Xử lý hàng loạt sản phẩm Shopee'
    ]
  },
  {
    category: 'Hệ Thống',
    questions: [
      'Các tính năng chính của Sentiview?',
      'Cách sử dụng Dashboard?',
      'API endpoints có sẵn?'
    ]
  },
  {
    category: 'Hỗ Trợ',
    questions: [
      'Cách tạo báo cáo?',
      'Lưu lịch sử phân tích như thế nào?',
      'Export dữ liệu ra Excel/CSV'
    ]
  }
]

export default function Chatbot({ embedded = false }){
  const [messages, setMessages] = useState([
    {
      role: 'assistant', 
      content: 'Xin chào! 👋 Tôi là trợ lý AI của **Sentiview** - hệ thống phân tích cảm xúc tiếng Việt.\n\nTôi có thể giúp bạn:\n- 📊 Phân tích cảm xúc văn bản\n- 🛍️ Phân tích đánh giá Shopee\n- 📈 Tạo báo cáo và thống kê\n- 🔍 Tìm kiếm thông tin\n- 💡 Hướng dẫn sử dụng hệ thống\n\nBạn cần hỗ trợ gì?',
      timestamp: new Date().toISOString()
    }
  ])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [showSuggestions, setShowSuggestions] = useState(true)
  const [selectedCategory, setSelectedCategory] = useState(null)
  const messagesEndRef = useRef(null)
  const inputRef = useRef(null)
  const { showToast } = useToast()

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages, loading])

  // Auto-focus input
  useEffect(() => {
    if (!loading && inputRef.current) {
      inputRef.current.focus()
    }
  }, [loading])

  async function handleSend(message = null){
    const messageToSend = message || input.trim()
    if(!messageToSend || loading) return

    const userMessage = {
      role: 'user', 
      content: messageToSend,
      timestamp: new Date().toISOString()
    }
    const newMessages = [...messages, userMessage]
    setMessages(newMessages)
    setInput('')
    setShowSuggestions(false)
    setLoading(true)

    try{
      // Build conversation history properly (exclude current message and system messages)
      const history = messages
        .filter(msg => msg.role !== 'system' && !msg.error)
        .map(msg => ({
          role: msg.role,
          content: msg.content
        }))
      
      const res = await axios.post(`${BASE}/rag/chat`, {
        query: messageToSend,
        top_k: 3,
        max_len: 2000,  // Increased for longer responses
        conversation_history: history
      }, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('AUTH_TOKEN') || ''}`
        },
        timeout: 30000
      })

      const assistantMessage = {
        role: 'assistant',
        content: res.data.answer || 'Xin lỗi, tôi không thể trả lời câu hỏi này.',
        timestamp: new Date().toISOString(),
        sources: res.data.sources || []
      }
      setMessages(prev => [...prev, assistantMessage])
    }catch(e){
      console.error('Chat error:', e)
      const errorMsg = e.response?.data?.detail || e.message || 'Xin lỗi, đã có lỗi xảy ra. Vui lòng thử lại sau.'
      const errorMessage = {
        role: 'assistant',
        content: `⚠️ **Lỗi**: ${errorMsg}\n\nVui lòng thử lại hoặc kiểm tra kết nối mạng.`,
        timestamp: new Date().toISOString(),
        error: true
      }
      setMessages(prev => [...prev, errorMessage])
      showToast('Lỗi khi gửi tin nhắn: ' + errorMsg, 'error', 5000)
    }finally{
      setLoading(false)
    }
  }

  function handleKeyPress(e){
    if(e.key === 'Enter' && !e.shiftKey){
      e.preventDefault()
      handleSend()
    }
  }

  function clearChat(){
    if (confirm('Bạn có chắc muốn xóa toàn bộ lịch sử chat?')) {
      setMessages([
        {
          role: 'assistant', 
          content: 'Xin chào! 👋 Tôi là trợ lý AI của **Sentiview** - hệ thống phân tích cảm xúc tiếng Việt.\n\nTôi có thể giúp bạn:\n- 📊 Phân tích cảm xúc văn bản\n- 🛍️ Phân tích đánh giá Shopee\n- 📈 Tạo báo cáo và thống kê\n- 🔍 Tìm kiếm thông tin\n- 💡 Hướng dẫn sử dụng hệ thống\n\nBạn cần hỗ trợ gì?',
          timestamp: new Date().toISOString()
        }
      ])
      setShowSuggestions(true)
      showToast('Đã xóa lịch sử chat', 'success')
    }
  }

  function copyMessage(content){
    navigator.clipboard.writeText(content).then(() => {
      showToast('Đã sao chép tin nhắn!', 'success')
    }).catch(() => {
      showToast('Không thể sao chép', 'error')
    })
  }

  function exportChat(){
    try {
      const chatData = {
        exported_at: new Date().toISOString(),
        total_messages: messages.length,
        messages: messages.map(msg => ({
          role: msg.role,
          content: msg.content,
          timestamp: msg.timestamp
        }))
      }
      
      const blob = new Blob([JSON.stringify(chatData, null, 2)], { type: 'application/json' })
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `chat_history_${Date.now()}.json`
      a.click()
      URL.revokeObjectURL(url)
      showToast('Đã xuất lịch sử chat!', 'success')
    } catch (e) {
      showToast('Lỗi khi xuất chat: ' + e.message, 'error')
    }
  }

  function formatTime(timestamp){
    if (!timestamp) return ''
    const date = new Date(timestamp)
    return date.toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' })
  }

  // Filter suggested questions by category
  const filteredQuestions = useMemo(() => {
    if (!selectedCategory) {
      return SUGGESTED_QUESTIONS.flatMap(cat => cat.questions)
    }
    return SUGGESTED_QUESTIONS.find(cat => cat.category === selectedCategory)?.questions || []
  }, [selectedCategory])

  return (
    <div className={`chatbot-page-modern ${embedded ? 'embedded' : ''}`}>
      {!embedded && (
        <div className="chatbot-header-modern">
          <div className="chatbot-header-content">
            <h1 className="chatbot-title-modern">
              <span className="chatbot-icon-modern">🤖</span>
              Chatbot AI - Trợ Lý Thông Minh
            </h1>
            <p className="chatbot-subtitle-modern">
              Hỏi đáp về phân tích cảm xúc, Shopee analysis, báo cáo và các tính năng của hệ thống
            </p>
          </div>
        </div>
      )}
      
      <div className="chatbot-container-modern">
        {/* Messages Area */}
        <div className="chatbot-messages-modern" id="chatbot-messages">
          {messages.length === 1 && showSuggestions && !embedded && (
            <div className="chatbot-suggestions-panel">
              <div className="suggestions-header">
                <h3>💡 Câu Hỏi Gợi Ý</h3>
                <p>Chọn một câu hỏi để bắt đầu hoặc tự nhập câu hỏi của bạn</p>
              </div>
              
              <div className="suggestions-categories">
                <button
                  className={`category-btn ${!selectedCategory ? 'active' : ''}`}
                  onClick={() => setSelectedCategory(null)}
                >
                  Tất Cả
                </button>
                {SUGGESTED_QUESTIONS.map((cat, idx) => (
                  <button
                    key={idx}
                    className={`category-btn ${selectedCategory === cat.category ? 'active' : ''}`}
                    onClick={() => setSelectedCategory(cat.category)}
                  >
                    {cat.category}
                  </button>
                ))}
              </div>

              <div className="suggestions-grid">
                {filteredQuestions.map((question, idx) => (
                  <button
                    key={idx}
                    className="suggestion-card"
                    onClick={() => handleSend(question)}
                  >
                    <span className="suggestion-icon">💬</span>
                    <span className="suggestion-text">{question}</span>
                  </button>
                ))}
              </div>
            </div>
          )}

          {messages.map((msg, idx) => (
            <div
              key={idx}
              className={`chat-message-modern ${msg.role === 'user' ? 'user-message-modern' : 'assistant-message-modern'} ${msg.error ? 'error-message' : ''}`}
            >
              <div className="message-avatar-modern">
                {msg.role === 'user' ? '👤' : '🤖'}
              </div>
              <div className="message-content-modern">
                <div className="message-text-modern">
                  {msg.role === 'assistant' ? (
                    <ReactMarkdown
                      components={{
                        code({node, inline, className, children, ...props}) {
                          const match = /language-(\w+)/.exec(className || '')
                          return !inline && match ? (
                            <SyntaxHighlighter
                              style={vscDarkPlus}
                              language={match[1]}
                              PreTag="div"
                              {...props}
                            >
                              {String(children).replace(/\n$/, '')}
                            </SyntaxHighlighter>
                          ) : (
                            <code className={className} {...props}>
                              {children}
                            </code>
                          )
                        },
                        p: ({children}) => <p style={{ margin: '0 0 8px 0' }}>{children}</p>,
                        ul: ({children}) => <ul style={{ margin: '8px 0', paddingLeft: '20px' }}>{children}</ul>,
                        ol: ({children}) => <ol style={{ margin: '8px 0', paddingLeft: '20px' }}>{children}</ol>,
                        li: ({children}) => <li style={{ marginBottom: '4px' }}>{children}</li>,
                        strong: ({children}) => <strong style={{ fontWeight: '700' }}>{children}</strong>,
                        em: ({children}) => <em style={{ fontStyle: 'italic' }}>{children}</em>,
                        blockquote: ({children}) => (
                          <blockquote style={{
                            borderLeft: '4px solid var(--primary)',
                            paddingLeft: '12px',
                            margin: '8px 0',
                            fontStyle: 'italic',
                            color: 'var(--gray)'
                          }}>
                            {children}
                          </blockquote>
                        )
                      }}
                    >
                      {msg.content}
                    </ReactMarkdown>
                  ) : (
                    <div style={{ whiteSpace: 'pre-wrap', wordBreak: 'break-word' }}>
                      {msg.content}
                    </div>
                  )}
                </div>
                
                {msg.sources && msg.sources.length > 0 && (
                  <div className="message-sources">
                    <div className="sources-label">📚 Nguồn tham khảo:</div>
                    {msg.sources.map((source, sIdx) => (
                      <div key={sIdx} className="source-item">
                        {source.title || source.content?.substring(0, 100) || 'Nguồn tham khảo'}
                      </div>
                    ))}
                  </div>
                )}

                <div className="message-footer-modern">
                  <span className="message-time-modern">
                    {formatTime(msg.timestamp)}
                  </span>
                  <div className="message-actions">
                    <button
                      onClick={() => copyMessage(msg.content)}
                      className="message-action-btn"
                      title="Sao chép"
                    >
                      📋
                    </button>
                    {msg.role === 'user' && (
                      <button
                        onClick={() => {
                          setInput(msg.content)
                          inputRef.current?.focus()
                        }}
                        className="message-action-btn"
                        title="Chỉnh sửa"
                      >
                        ✏️
                      </button>
                    )}
                  </div>
                </div>
              </div>
            </div>
          ))}
          
          {loading && (
            <div className="chat-message-modern assistant-message-modern">
              <div className="message-avatar-modern">🤖</div>
              <div className="message-content-modern">
                <div className="message-text-modern typing-indicator-modern">
                  <span></span>
                  <span></span>
                  <span></span>
                </div>
              </div>
            </div>
          )}
          
          <div ref={messagesEndRef} />
        </div>

        {/* Input Area */}
        <div className="chatbot-input-container-modern">
          <div className="chatbot-input-wrapper-modern">
            <div className="chatbot-input-box-modern">
              <textarea
                ref={inputRef}
                value={input}
                onChange={e => {
                  setInput(e.target.value)
                  // Auto-resize
                  e.target.style.height = 'auto'
                  e.target.style.height = Math.min(e.target.scrollHeight, 200) + 'px'
                }}
                onKeyPress={handleKeyPress}
                placeholder="Nhập tin nhắn..."
                className="chatbot-input-modern"
                disabled={loading}
                rows={1}
                spellCheck={false}
              />
              <div className="chatbot-input-footer-modern">
                <span className="input-hint-modern">
                  {input.length > 0 && `${input.length} ký tự`}
                </span>
                <span className="input-shortcut-modern">
                  {loading ? 'Đang xử lý...' : 'Enter để gửi'}
                </span>
              </div>
            </div>
            <div className="chatbot-actions-modern">
              <button
                onClick={exportChat}
                className="btn-chat-action-modern"
                title="Xuất lịch sử chat"
                disabled={messages.length <= 1}
              >
                <span className="btn-icon-modern">💾</span>
              </button>
              <button
                onClick={clearChat}
                className="btn-chat-action-modern"
                title="Xóa lịch sử chat"
                disabled={messages.length <= 1}
              >
                <span className="btn-icon-modern">🗑️</span>
              </button>
              <button
                onClick={() => handleSend()}
                disabled={loading || !input.trim()}
                className="btn-chat-send-modern"
                title="Gửi tin nhắn (Enter)"
              >
                {loading ? (
                  <span className="spinner-small-modern"></span>
                ) : (
                  <span className="btn-icon-modern">📤</span>
                )}
              </button>
            </div>
          </div>
          
          {!embedded && messages.length > 1 && (
            <div className="chatbot-quick-actions">
              <span className="quick-actions-label">⚡ Hành động nhanh:</span>
              <button 
                className="quick-action-btn"
                onClick={() => setShowSuggestions(!showSuggestions)}
              >
                {showSuggestions ? 'Ẩn' : 'Hiện'} gợi ý
              </button>
              <button 
                className="quick-action-btn"
                onClick={() => handleSend('Tóm tắt cuộc trò chuyện')}
              >
                📝 Tóm tắt
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
