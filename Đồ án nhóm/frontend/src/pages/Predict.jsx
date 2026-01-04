import React, {useState, useEffect} from 'react'
import { 
  sentiment, getSentimentHistory, getMe
} from '../api'
import { useToast } from '../components/Toast'
import { validateText } from '../utils/validation'

export default function Predict(){
  const [text, setText] = useState('')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [model, setModel] = useState('phobert')
  const [progress, setProgress] = useState(0)
  const [showResult, setShowResult] = useState(false)
  const [me, setMe] = useState(null)
  const [recentHistory, setRecentHistory] = useState([])
  const [showHistory, setShowHistory] = useState(false)
  const { showToast } = useToast()

  useEffect(() => {
    checkAuth()
  }, [])

  useEffect(() => {
    if(me){
      loadRecentHistory()
    }
  }, [me])

  async function checkAuth(){
    try{
      const user = await getMe()
      setMe(user)
    }catch(e){
      setMe(null)
    }
  }

  async function loadRecentHistory(){
    if(!me) return
    try{
      const history = await getSentimentHistory({ limit: 5, offset: 0 })
      setRecentHistory(history)
    }catch(e){
      // Silent fail - history is optional
    }
  }

  function selectFromHistory(historyItem){
    setText(historyItem.text)
    setShowHistory(false)
    showToast('Đã tải văn bản từ lịch sử', 'info')
  }

  async function onAnalyze(){
    if(!text.trim()) {
      showToast('Vui lòng nhập văn bản cần phân tích', 'warning')
      return
    }

    if(!validateText(text, 1, 10000)) {
      showToast('Văn bản phải có từ 1 đến 10000 ký tự', 'error')
      return
    }

    setLoading(true)
    setResult(null)
    setShowResult(false)
    setProgress(0)
    
    const progressInterval = setInterval(() => {
      setProgress(prev => {
        if(prev >= 90) {
          clearInterval(progressInterval)
          return 90
        }
        return prev + 10
      })
    }, 200)
    
    try{
      // Chỉ phân tích sentiment (comments) để cải thiện tốc độ
      // Sử dụng PhoBERT (hoặc model đã chọn) cho sentiment analysis
      const s = await sentiment(text, false, model).catch(e => ({error: e.message}))

      setProgress(100)
      clearInterval(progressInterval)
      
      // Chỉ trả về kết quả sentiment analysis
      setResult({
        s        // Sentiment (PhoBERT/BiLSTM/Sklearn)
      })
      
      setTimeout(() => {
        setShowResult(true)
      }, 300)
      showToast('Phân tích thành công!', 'success')
    }catch(e){
      console.error('Analysis error:', e)
      const errorMsg = e.response?.data?.detail || e.message || 'Có lỗi xảy ra khi phân tích'
      setResult({error: errorMsg})
      setShowResult(true)
      showToast(errorMsg, 'error', 5000)
    }finally{
      setLoading(false)
      setProgress(0)
    }
  }

  function getSentimentDisplay(sentimentData) {
    if (!sentimentData || sentimentData.error) return null
    
    // Logic rõ ràng: POSITIVE = đánh giá tốt (tích cực), NEGATIVE = đánh giá chưa tốt (tiêu cực)
    // Ưu tiên sử dụng is_positive từ backend (đã được tính toán đúng)
    // Nếu không có, kiểm tra label trực tiếp
    const label = String(sentimentData.label || '').toUpperCase().trim()
    
    // Xác định is_positive - logic đơn giản và rõ ràng
    let isPositive = false
    if (sentimentData.is_positive !== undefined) {
      // Ưu tiên dùng is_positive từ backend (đã được tính toán đúng)
      isPositive = sentimentData.is_positive
    } else if (label === 'POSITIVE') {
      isPositive = true
    } else if (label === 'NEGATIVE') {
      isPositive = false
    } else {
      // Fallback: dùng verdict nếu có
      isPositive = sentimentData.verdict && sentimentData.verdict.includes('tốt')
    }
    
    const score = sentimentData.score || 0
    const verdict = sentimentData.verdict || (isPositive ? 'Đánh giá tốt' : 'Đánh giá chưa tốt')
    const confidenceLevel = sentimentData.confidence_level || 'Trung bình'
    const sentimentCategory = sentimentData.sentiment_category || (isPositive ? 'Tích cực' : 'Tiêu cực')
    
    return (
      <div className={`sentiment-result-hero ${isPositive ? 'positive' : 'negative'}`}>
        <div className="sentiment-hero-content">
          <div className="sentiment-hero-icon">
            {isPositive ? '😊' : '😠'}
          </div>
          <div className="sentiment-hero-text">
            <h2 className="sentiment-verdict-large">{verdict}</h2>
            <p className="sentiment-category-large">{sentimentCategory}</p>
          </div>
        </div>
        
        <div className="sentiment-hero-stats">
          <div className="hero-stat-item">
            <div className="hero-stat-label">Độ tin cậy</div>
            <div className="hero-stat-value">{((score || 0) * 100).toFixed(1)}%</div>
            <div className="hero-progress-bar">
              <div 
                className="hero-progress-fill" 
                style={{width: `${(score || 0) * 100}%`}}
              ></div>
            </div>
          </div>
          
          <div className="hero-stat-item">
            <div className="hero-stat-label">Mức độ</div>
            <div className={`hero-stat-badge ${confidenceLevel.toLowerCase().replace(' ', '-')}`}>
              {confidenceLevel}
            </div>
          </div>
          
          <div className="hero-stat-item">
            <div className="hero-stat-label">Mô hình</div>
            <div className="hero-stat-badge model">
              {(sentimentData.engine || model).toUpperCase()}
            </div>
          </div>
        </div>
      </div>
    )
  }

  const wordCount = text.split(/\s+/).filter(Boolean).length
  const charCount = text.length

  return (
    <div className="predict-page-modern">
      {/* Header Section */}
      <div className="predict-header">
        <div className="predict-header-content">
          <h1 className="predict-title">
            <span className="predict-icon">💬</span>
            Phân Tích Comments
          </h1>
          <p className="predict-subtitle">
            Phân tích cảm xúc comments tiếng Việt nhanh chóng và chính xác với mô hình AI đã được train
          </p>
        </div>
      </div>

      {/* Main Input Section */}
      <div className="section-card">
        <div className="section-card-header">
          <h2>💬 Nhập Comment</h2>
          <p>Nhập hoặc dán comment cần phân tích cảm xúc vào ô bên dưới</p>
        </div>

        <div className="model-selector-modern">
          <label className="form-label">
            <span className="label-icon">🤖</span>
            Chọn mô hình AI cho Sentiment Analysis
          </label>
          <select 
            value={model} 
            onChange={e => setModel(e.target.value)} 
            className="form-input"
            disabled={loading}
          >
            <option value="phobert">PhoBERT (đã train) - Khuyến nghị ⭐</option>
            <option value="bilstm">BiLSTM (đã train)</option>
            <option value="sklearn_clf">Sklearn Classifier (TF-IDF + Logistic Regression)</option>
          </select>
          <p className="help-text-modern">
            💡 PhoBERT mặc định cho phân tích comments. Kết quả sẽ hiển thị <strong>"Đánh giá tốt"</strong> (tích cực) hoặc <strong>"Đánh giá chưa tốt"</strong> (tiêu cực) cùng độ tin cậy
          </p>
        </div>

        <div className="text-input-modern">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem' }}>
            <label className="form-label">
              <span className="label-icon">📄</span>
              Văn bản cần phân tích
            </label>
            {me && recentHistory.length > 0 && (
              <button
                onClick={() => setShowHistory(!showHistory)}
                className="btn-secondary btn-small"
                style={{ padding: '0.25rem 0.75rem' }}
              >
                {showHistory ? '🔼' : '📜'} Lịch sử gần đây
              </button>
            )}
          </div>
          
          {me && showHistory && recentHistory.length > 0 && (
            <div style={{ 
              marginBottom: '1rem', 
              padding: '1rem', 
              backgroundColor: '#f8f9fa', 
              borderRadius: '8px',
              border: '1px solid #e0e0e0'
            }}>
              <div style={{ fontSize: '0.875rem', fontWeight: 'bold', marginBottom: '0.5rem' }}>
                📜 Lịch sử gần đây ({recentHistory.length})
              </div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                {recentHistory.map((item) => (
                  <div 
                    key={item.id}
                    onClick={() => selectFromHistory(item)}
                    style={{
                      padding: '0.75rem',
                      backgroundColor: 'white',
                      borderRadius: '6px',
                      border: '1px solid #ddd',
                      cursor: 'pointer',
                      transition: 'all 0.2s',
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'center'
                    }}
                    onMouseEnter={(e) => e.currentTarget.style.backgroundColor = '#f0f0f0'}
                    onMouseLeave={(e) => e.currentTarget.style.backgroundColor = 'white'}
                  >
                    <div style={{ flex: 1 }}>
                      <div style={{ fontSize: '0.875rem', marginBottom: '0.25rem', wordBreak: 'break-word' }}>
                        {(() => {
                          const text = item.text_preview || item.text || 'N/A'
                          // Ensure proper UTF-8 display
                          const displayText = typeof text === 'string' ? text.substring(0, 80) : String(text).substring(0, 80)
                          return (
                            <>
                              {displayText}
                              {text && text.length > 80 && '...'}
                            </>
                          )
                        })()}
                      </div>
                      <div style={{ fontSize: '0.75rem', color: '#666', display: 'flex', gap: '0.75rem', flexWrap: 'wrap' }}>
                        <span style={{ color: item.is_positive ? '#2F9E44' : '#E03131' }}>
                          {item.verdict || item.sentiment_category || 'N/A'}
                        </span>
                        <span>•</span>
                        <span>{item.created_at ? new Date(item.created_at).toLocaleString('vi-VN') : 'N/A'}</span>
                      </div>
                    </div>
                    <div style={{ marginLeft: '1rem', fontSize: '1.25rem' }}>→</div>
                  </div>
                ))}
              </div>
            </div>
          )}
          
          <textarea 
            value={text} 
            onChange={e => setText(e.target.value)} 
            rows={10}
            placeholder="Nhập comment tiếng Việt của bạn ở đây...&#10;Ví dụ: 'Sản phẩm này rất tốt, tôi rất hài lòng' hoặc 'Chất lượng kém, không đáng giá tiền'"
            className="form-textarea"
            disabled={loading}
            spellCheck={false}
          />
          <div className="text-stats-modern">
            <div className="text-stat-item">
              <span className="stat-icon">📊</span>
              <span className="stat-value">{charCount}</span>
              <span className="stat-label">ký tự</span>
            </div>
            <div className="text-stat-divider"></div>
            <div className="text-stat-item">
              <span className="stat-icon">📝</span>
              <span className="stat-value">{wordCount}</span>
              <span className="stat-label">từ</span>
            </div>
          </div>
        </div>


        <button 
          onClick={onAnalyze} 
          disabled={loading || !text.trim()}
          className="btn-analyze-modern"
        >
          {loading ? (
            <>
              <span className="spinner-modern"></span>
              <span>Đang phân tích...</span>
            </>
          ) : (
            <>
              <span>🚀</span>
              <span>Phân Tích Ngay</span>
            </>
          )}
        </button>
        
        {loading && (
          <div className="progress-modern">
            <div className="progress-bar-modern">
              <div 
                className="progress-fill-modern" 
                style={{width: `${progress}%`}}
              ></div>
            </div>
            <div className="progress-info">
              <span className="progress-text">{progress}%</span>
              <span className="progress-label">Đang xử lý...</span>
            </div>
          </div>
        )}
      </div>

      {/* Results Section */}
      {result && showResult && (
        <div className={`results-modern ${showResult ? 'show' : ''}`}>
          {/* Main Sentiment Result */}
          {result.s && !result.s.error && (
            <div className="result-card-hero">
              <div className="result-card-header">
                <h3>
                  <span className="header-icon">💬</span>
                  Kết Quả Phân Tích Comment
                </h3>
              </div>
              {getSentimentDisplay(result.s)}
            </div>
          )}



          {/* Errors */}
          {result.error && (
            <div className="alert-modern alert-error">
              <span className="alert-icon">❌</span>
              <div className="alert-content">
                <strong>Lỗi</strong>
                <p>{result.error}</p>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
