import React, {useState, useEffect, useMemo} from 'react'
import { advancedAnalysis } from '../api'
import { Bar, Pie, Doughnut, Line } from 'react-chartjs-2'
import { useToast } from '../components/Toast'
import { validateText } from '../utils/validation'
import WordCloud from '../components/WordCloud'
import ActionableInsights from '../components/ActionableInsights'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  ArcElement,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
} from 'chart.js'

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  ArcElement,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
)

export default function Analysis(){
  const [texts, setTexts] = useState('')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [progress, setProgress] = useState(0)
  const [showResult, setShowResult] = useState(false)
  
  const [options, setOptions] = useState({
    include_sentiment: true,  // Keep ON - core feature
    include_topics: false,  // Default OFF for performance
    include_keywords: false,  // Default OFF for performance
    include_urgency: false,  // Default OFF for performance
    include_hatespeech: false,  // Default OFF for performance
    include_sarcasm: false,  // Default OFF for performance
    include_summary: false,  // Default OFF for performance
    n_topics: 5,  // Reduced from 8
    top_n_keywords: 5,  // Reduced from 10
    use_advanced_models: false  // Default OFF for performance
  })
  
  const [filterSentiment, setFilterSentiment] = useState('all')
  const [filterTopic, setFilterTopic] = useState('all')
  const [filterUrgency, setFilterUrgency] = useState('all')
  const [filterHateSpeech, setFilterHateSpeech] = useState('all')
  const [searchText, setSearchText] = useState('')
  const [sortBy, setSortBy] = useState('index') // 'index', 'sentiment', 'urgency', 'topic'
  const [sortOrder, setSortOrder] = useState('asc') // 'asc', 'desc'
  const [viewMode, setViewMode] = useState('cards') // 'cards', 'table', 'compact'
  const { showToast } = useToast()

  // Generate actionable insights
  const insights = useMemo(() => {
    if (!result || !result.statistics) return []
    
    const stats = result.statistics
    const insightsList = []
    
    // Sentiment insights
    if (stats.sentiment_distribution) {
      const posPct = stats.sentiment_distribution.positive_percentage || 0
      const negPct = stats.sentiment_distribution.negative_percentage || 0
      
      if (negPct > 40) {
        insightsList.push({
          type: 'warning',
          icon: '⚠️',
          title: 'Tỷ lệ phản hồi tiêu cực cao',
          message: `${negPct.toFixed(1)}% phản hồi tiêu cực. Cần xem xét và cải thiện chất lượng sản phẩm/dịch vụ.`,
          action: 'Xem các phản hồi tiêu cực',
          actionFn: () => {
            setFilterSentiment('negative')
            setShowResult(true)
          }
        })
      }
      
      if (posPct > 70) {
        insightsList.push({
          type: 'success',
          icon: '✅',
          title: 'Phản hồi tích cực tốt',
          message: `${posPct.toFixed(1)}% phản hồi tích cực. Khách hàng hài lòng với sản phẩm/dịch vụ.`,
          action: 'Xem các phản hồi tích cực',
          actionFn: () => {
            setFilterSentiment('positive')
            setShowResult(true)
          }
        })
      }
    }
    
    // Urgency insights
    if (stats.urgency_distribution?.escalate > 0) {
      insightsList.push({
        type: 'danger',
        icon: '🚨',
        title: 'Có phản hồi khẩn cấp',
        message: `${stats.urgency_distribution.escalate} phản hồi cần xử lý ngay. Ưu tiên giải quyết để tránh ảnh hưởng xấu.`,
        action: 'Xem các phản hồi khẩn cấp',
        actionFn: () => {
          setFilterUrgency('escalate')
          setShowResult(true)
        }
      })
    }
    
    // Hate speech insights
    if (stats.hatespeech_count > 0) {
      insightsList.push({
        type: 'danger',
        icon: '🚫',
        title: 'Phát hiện ngôn từ gây thù hận',
        message: `${stats.hatespeech_count} phản hồi chứa ngôn từ không phù hợp. Cần xem xét và xử lý.`,
        action: 'Xem các phản hồi có vấn đề',
        actionFn: () => {
          setFilterHateSpeech('yes')
          setShowResult(true)
        }
      })
    }
    
    // Topic insights
    if (result.topics?.topics && result.topics.topics.length > 0) {
      const largestTopic = result.topics.topics.reduce((max, t) => t.size > max.size ? t : max, result.topics.topics[0])
      if (largestTopic.size > result.total_texts * 0.3) {
        insightsList.push({
          type: 'info',
          icon: '📊',
          title: 'Topic chủ đạo được phát hiện',
          message: `Topic ${largestTopic.topic_id} chiếm ${((largestTopic.size / result.total_texts) * 100).toFixed(1)}% phản hồi. Từ khóa: ${largestTopic.top_terms.slice(0, 3).join(', ')}`,
          action: 'Xem Topic này',
          actionFn: () => {
            setFilterTopic(largestTopic.topic_id.toString())
            setShowResult(true)
          }
        })
      }
    }
    
    return insightsList
  }, [result])

  async function onAnalyze(){
    if(!texts.trim()) {
      showToast('Vui lòng nhập ít nhất một văn bản', 'warning')
      return
    }

    const textArray = texts.split('\n').map(s => s.trim()).filter(Boolean)
    
    if(textArray.length < 1) {
      showToast('Cần ít nhất 1 văn bản để phân tích', 'warning')
      return
    }

    setLoading(true)
    setResult(null)
    setShowResult(false)
    setProgress(0)
    
    // Calculate estimated time based on options and text count (more generous)
    const hasHeavyFeatures = options.include_topics || options.include_keywords || options.use_advanced_models
    const estimatedTime = hasHeavyFeatures 
      ? Math.min(300000, 30000 + textArray.length * 3000)  // 5 minutes max, 30s base + 3s per text for heavy features
      : Math.min(180000, 10000 + textArray.length * 1000)  // 3 minutes max, 10s base + 1s per text for basic
    
    let progressInterval
    let timeoutId
    
    // Improved progress tracking
    const startTime = Date.now()
    progressInterval = setInterval(() => {
      const elapsed = Date.now() - startTime
      const estimatedProgress = Math.min(95, (elapsed / estimatedTime) * 100)
      setProgress(prev => Math.max(prev, estimatedProgress))
    }, 200)  // Update more frequently
    
    // Set timeout warning
    timeoutId = setTimeout(() => {
      if (loading) {
        showToast('Phân tích đang mất nhiều thời gian. Vui lòng đợi thêm...', 'info', 3000)
      }
    }, estimatedTime * 0.8)
    
    try{
      const analysisResult = await advancedAnalysis(textArray, options)
      setProgress(100)
      clearInterval(progressInterval)
      clearTimeout(timeoutId)
      setResult(analysisResult)
      
      const actualTime = ((Date.now() - startTime) / 1000).toFixed(1)
      setTimeout(() => {
        setShowResult(true)
      }, 300)
      showToast(`Phân tích thành công ${textArray.length} văn bản trong ${actualTime}s!`, 'success')
    }catch(e){
      console.error('Analysis error:', e)
      clearInterval(progressInterval)
      clearTimeout(timeoutId)
      
      let errorMsg = 'Lỗi khi phân tích'
      let partialResult = null
      
      if (e.code === 'ECONNABORTED' || e.message?.includes('timeout')) {
        // Timeout - but check if we got partial results
        if (e.response?.data) {
          partialResult = e.response.data
          errorMsg = `Phân tích đang mất nhiều thời gian. Một số kết quả có thể chưa hoàn tất.`
        } else {
          errorMsg = `Phân tích mất quá nhiều thời gian. Vui lòng thử lại với ít văn bản hơn hoặc tắt các tính năng nâng cao.`
        }
      } else if (e.response?.data?.detail) {
        errorMsg = e.response.data.detail
        // Check if we have partial results
        if (e.response.data.texts_analysis || e.response.data.statistics) {
          partialResult = e.response.data
        }
      } else if (e.message) {
        errorMsg = e.message
      }
      
      // Show partial results if available
      if (partialResult) {
        setResult(partialResult)
        showToast(`Phân tích hoàn tất một phần. ${errorMsg}`, 'warning', 5000)
      } else {
        setResult({error: errorMsg})
        showToast(errorMsg, 'error', 8000)
      }
      setShowResult(true)
    }finally{
      setLoading(false)
      setProgress(0)
      if (progressInterval) clearInterval(progressInterval)
      if (timeoutId) clearTimeout(timeoutId)
    }
  }

  async function downloadExcel(){
    if(!result) {
      showToast('Không có dữ liệu để tải xuống', 'warning')
      return
    }
    
    try {
      const BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'
      const axios = (await import('axios')).default
      
      const reportData = {
        analysis_date: new Date().toISOString(),
        total_texts: result.total_texts,
        statistics: result.statistics,
        topics: result.topics,
        keywords: result.keywords,
        texts_analysis: result.texts_analysis
      }
      
      const response = await axios.post(`${BASE}/export`, {
        data: reportData,
        format: 'excel',
        filename: `advanced_analysis_${Date.now()}.xlsx`
      }, {
        responseType: 'blob'
      })
      
      const url = window.URL.createObjectURL(new Blob([response.data]))
      const link = document.createElement('a')
      link.href = url
      link.setAttribute('download', `advanced_analysis_${Date.now()}.xlsx`)
      document.body.appendChild(link)
      link.click()
      link.remove()
      showToast('Đã tải xuống file Excel thành công!', 'success')
    } catch (e) {
      console.error('Export error:', e)
      showToast('Lỗi khi tải xuống Excel. Thử CSV hoặc JSON.', 'error')
    }
  }

  function downloadReport(){
    if(!result) {
      showToast('Không có dữ liệu để tải xuống', 'warning')
      return
    }
    
    try {
      const report = {
        analysis_date: new Date().toISOString(),
        total_texts: result.total_texts,
        statistics: result.statistics,
        topics: result.topics,
        keywords: result.keywords,
        texts_analysis: result.texts_analysis
      }
      
      const blob = new Blob([JSON.stringify(report, null, 2)], { type: 'application/json' })
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `advanced_analysis_${Date.now()}.json`
      a.click()
      URL.revokeObjectURL(url)
      showToast('Đã tải xuống báo cáo JSON thành công!', 'success')
    } catch (e) {
      showToast('Lỗi khi tải xuống: ' + e.message, 'error')
    }
  }

  function downloadCSV(){
    if(!result || !result.texts_analysis) {
      showToast('Không có dữ liệu để tải xuống', 'warning')
      return
    }
    
    try {
      const headers = ['STT', 'Văn bản', 'Sentiment', 'Score', 'Topic', 'Urgency', 'Hate Speech', 'Sarcasm', 'Summary']
      const rows = result.texts_analysis.map((item, idx) => [
        idx + 1,
        item.full_text || item.text,
        item.sentiment?.label || 'N/A',
        item.sentiment?.score?.toFixed(3) || 'N/A',
        result.topics?.labels?.[idx] !== undefined ? `Topic ${result.topics.labels[idx]}` : 'N/A',
        item.urgency?.routing || 'N/A',
        item.hatespeech?.is_hatespeech ? 'Yes' : 'No',
        item.sarcasm?.is_sarcastic ? 'Yes' : 'No',
        item.summary || 'N/A'
      ])
      
      const csv = [headers.join(','), ...rows.map(r => r.map(c => `"${String(c).replace(/"/g, '""')}"`).join(','))].join('\n')
      const blob = new Blob(['\ufeff' + csv], { type: 'text/csv;charset=utf-8;' })
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `advanced_analysis_${Date.now()}.csv`
      a.click()
      URL.revokeObjectURL(url)
      showToast('Đã tải xuống file CSV thành công!', 'success')
    } catch (e) {
      showToast('Lỗi khi tải xuống: ' + e.message, 'error')
    }
  }

  const filteredAndSortedTexts = useMemo(() => {
    if (!result?.texts_analysis) return []
    
    let filtered = result.texts_analysis.filter(item => {
      // Sentiment filter
      if(filterSentiment !== 'all') {
        const sentiment = item.sentiment?.label?.toLowerCase() || ''
        if(filterSentiment === 'positive' && !sentiment.includes('pos') && !sentiment.includes('tích')) return false
        if(filterSentiment === 'negative' && !sentiment.includes('neg') && !sentiment.includes('tiêu')) return false
        if(filterSentiment === 'neutral' && !sentiment.includes('neutral') && !sentiment.includes('trung')) return false
      }
      
      // Topic filter
      if(filterTopic !== 'all' && result.topics?.labels) {
        const topicId = result.topics.labels[item.index]
        if(topicId !== parseInt(filterTopic)) return false
      }
      
      // Urgency filter
      if(filterUrgency !== 'all') {
        const routing = item.urgency?.routing || 'normal'
        if(filterUrgency === 'escalate' && routing !== 'escalate') return false
        if(filterUrgency === 'support' && routing !== 'support') return false
        if(filterUrgency === 'normal' && routing !== 'normal') return false
      }
      
      // Hate speech filter
      if(filterHateSpeech !== 'all') {
        const hasHateSpeech = item.hatespeech?.is_hatespeech || false
        if(filterHateSpeech === 'yes' && !hasHateSpeech) return false
        if(filterHateSpeech === 'no' && hasHateSpeech) return false
      }
      
      // Search filter
      if(searchText) {
        const searchLower = searchText.toLowerCase()
        const textLower = (item.full_text || item.text || '').toLowerCase()
        if(!textLower.includes(searchLower)) return false
      }
      
      return true
    })
    
    // Sorting
    filtered.sort((a, b) => {
      let aVal, bVal
      
      switch(sortBy) {
        case 'sentiment':
          aVal = a.sentiment?.score || 0
          bVal = b.sentiment?.score || 0
          break
        case 'urgency':
          const urgencyOrder = { 'escalate': 3, 'support': 2, 'normal': 1 }
          aVal = urgencyOrder[a.urgency?.routing || 'normal'] || 0
          bVal = urgencyOrder[b.urgency?.routing || 'normal'] || 0
          break
        case 'topic':
          aVal = result.topics?.labels?.[a.index] || 0
          bVal = result.topics?.labels?.[b.index] || 0
          break
        default:
          aVal = a.index
          bVal = b.index
      }
      
      if(sortOrder === 'asc') {
        return aVal > bVal ? 1 : aVal < bVal ? -1 : 0
      } else {
        return aVal < bVal ? 1 : aVal > bVal ? -1 : 0
      }
    })
    
    return filtered
  }, [result, filterSentiment, filterTopic, filterUrgency, filterHateSpeech, searchText, sortBy, sortOrder])

  const sentimentChartData = result?.statistics?.sentiment_distribution ? {
    labels: ['Tích cực', 'Tiêu cực', 'Trung tính'],
    datasets: [{
      data: [
        result.statistics.sentiment_distribution.positive,
        result.statistics.sentiment_distribution.negative,
        result.statistics.sentiment_distribution.neutral
      ],
      backgroundColor: ['#2F9E44', '#E03131', '#868E96'],
      borderWidth: 2,
      borderColor: '#fff'
    }]
  } : null

  const topicChartData = result?.topics?.topics ? {
    labels: result.topics.topics.map(t => `Topic ${t.topic_id}`),
    datasets: [{
      label: 'Số lượng văn bản',
      data: result.topics.topics.map(t => t.size),
      backgroundColor: [
        '#339AF0', '#2F9E44', '#E03131', '#FFD43B', 
        '#FF6B6B', '#51CF66', '#868E96', '#764BA2',
        '#FF8C00', '#20B2AA', '#9370DB', '#FF1493'
      ],
      borderRadius: 8
    }]
  } : null

  const urgencyChartData = result?.statistics?.urgency_distribution ? {
    labels: ['Bình thường', 'Cần hỗ trợ', 'Khẩn cấp'],
    datasets: [{
      data: [
        result.statistics.urgency_distribution.normal || 0,
        result.statistics.urgency_distribution.support || 0,
        result.statistics.urgency_distribution.escalate || 0
      ],
      backgroundColor: ['#51CF66', '#FFD43B', '#E03131'],
      borderWidth: 2,
      borderColor: '#fff'
    }]
  } : null

  return (
    <div className="analysis-page-modern">
      {/* Header */}
      <div className="analysis-header-modern">
        <div className="analysis-header-content">
          <h1 className="analysis-title-modern">
            <span className="analysis-icon">🔬</span>
            Phân Tích Nâng Cao
          </h1>
          <p className="analysis-subtitle-modern">
            Phân tích toàn diện với AI: Topic Modeling, Sentiment Analysis, Urgency Scoring, Hate Speech & Sarcasm Detection
          </p>
        </div>
      </div>

      {/* Input Section */}
      <div className="section-card">
        <div className="section-card-header">
          <h2>📝 Nhập Dữ Liệu</h2>
          <p>Nhập danh sách văn bản, mỗi văn bản trên một dòng</p>
        </div>

        <div className="text-input-modern">
          <label className="form-label">
            <span className="label-icon">📄</span>
            Danh sách văn bản
          </label>
          <textarea 
            value={texts} 
            onChange={e => setTexts(e.target.value)} 
            rows={12}
            placeholder="Nhập các văn bản, mỗi văn bản trên một dòng...&#10;&#10;Ví dụ:&#10;Sản phẩm này rất tốt, tôi rất hài lòng&#10;Chất lượng kém, không đáng giá tiền&#10;Ổn, không có gì đặc biệt"
            className="form-textarea"
            disabled={loading}
            spellCheck={false}
          />
          <div className="text-stats-modern">
            <div className="text-stat-item">
              <span className="stat-icon">📝</span>
              <span className="stat-value">{texts.split('\n').filter(l => l.trim()).length}</span>
              <span className="stat-label">văn bản</span>
            </div>
            <div className="text-stat-divider"></div>
            <div className="text-stat-item">
              <span className="stat-icon">📊</span>
              <span className="stat-value">{texts.length}</span>
              <span className="stat-label">ký tự</span>
            </div>
          </div>
        </div>

        {/* Options */}
        <div className="analysis-options-modern">
          <h3>⚙️ Tùy Chọn Phân Tích</h3>
          
          {/* Performance Warning */}
          {(options.include_topics || options.include_keywords || options.use_advanced_models || 
            options.include_hatespeech || options.include_sarcasm) && (
            <div className="alert-modern alert-warning" style={{ marginBottom: '16px', padding: '12px 16px' }}>
              <span className="alert-icon">⚠️</span>
              <div className="alert-content">
                <strong>Lưu ý về hiệu suất</strong>
                <p style={{ margin: '4px 0 0 0', fontSize: '13px' }}>
                  Các tính năng nâng cao (Topics, Keywords, Advanced Models) sẽ làm chậm quá trình phân tích đáng kể. 
                  Khuyến nghị: Chỉ bật khi cần thiết và với số lượng văn bản nhỏ (&lt;50).
                </p>
              </div>
            </div>
          )}
          
          <div className="options-grid-modern">
            <label className="option-checkbox-modern">
              <input 
                type="checkbox" 
                checked={options.include_sentiment}
                onChange={e => setOptions({...options, include_sentiment: e.target.checked})}
                disabled={loading}
              />
              <span className="checkbox-custom"></span>
              <span className="option-text">
                <strong>Phân tích cảm xúc</strong>
                <small>PhoBERT - Nhanh ⚡</small>
              </span>
            </label>
            
            <label className="option-checkbox-modern">
              <input 
                type="checkbox" 
                checked={options.include_topics}
                onChange={e => setOptions({...options, include_topics: e.target.checked})}
                disabled={loading}
              />
              <span className="checkbox-custom"></span>
              <span className="option-text">
                <strong>Topic Modeling</strong>
                <small>BERTopic - Chậm ⏱️ (Tối đa 200 văn bản)</small>
              </span>
            </label>
            
            <label className="option-checkbox-modern">
              <input 
                type="checkbox" 
                checked={options.include_keywords}
                onChange={e => setOptions({...options, include_keywords: e.target.checked})}
                disabled={loading}
              />
              <span className="checkbox-custom"></span>
              <span className="option-text">
                <strong>Từ khóa</strong>
                <small>KeyBERT - Chậm ⏱️ (Tối đa 200 văn bản)</small>
              </span>
            </label>
            
            <label className="option-checkbox-modern">
              <input 
                type="checkbox" 
                checked={options.include_urgency}
                onChange={e => setOptions({...options, include_urgency: e.target.checked})}
                disabled={loading}
              />
              <span className="checkbox-custom"></span>
              <span className="option-text">
                <strong>Mức độ khẩn cấp</strong>
                <small>Urgency Scoring - Trung bình (Tối đa 100 văn bản)</small>
              </span>
            </label>
            
            <label className="option-checkbox-modern">
              <input 
                type="checkbox" 
                checked={options.include_hatespeech}
                onChange={e => setOptions({...options, include_hatespeech: e.target.checked})}
                disabled={loading}
              />
              <span className="checkbox-custom"></span>
              <span className="option-text">
                <strong>Phát hiện ngôn từ gây thù hận</strong>
                <small>Hate Speech - Chậm ⏱️ (Tối đa 50 văn bản)</small>
              </span>
            </label>
            
            <label className="option-checkbox-modern">
              <input 
                type="checkbox" 
                checked={options.include_sarcasm}
                onChange={e => setOptions({...options, include_sarcasm: e.target.checked})}
                disabled={loading}
              />
              <span className="checkbox-custom"></span>
              <span className="option-text">
                <strong>Phát hiện mỉa mai</strong>
                <small>Sarcasm Detection - Chậm ⏱️ (Tối đa 50 văn bản)</small>
              </span>
            </label>
            
            <label className="option-checkbox-modern">
              <input 
                type="checkbox" 
                checked={options.include_summary}
                onChange={e => setOptions({...options, include_summary: e.target.checked})}
                disabled={loading}
              />
              <span className="checkbox-custom"></span>
              <span className="option-text">
                <strong>Tóm tắt văn bản</strong>
                <small>Text Summarization - Chậm ⏱️ (Chỉ 5 văn bản đầu)</small>
              </span>
            </label>
            
            <label className="option-checkbox-modern">
              <input 
                type="checkbox" 
                checked={options.use_advanced_models}
                onChange={e => setOptions({...options, use_advanced_models: e.target.checked})}
                disabled={loading}
              />
              <span className="checkbox-custom"></span>
              <span className="option-text">
                <strong>Sử dụng models nâng cao</strong>
                <small>Advanced Models - Rất chậm 🐌 (Tối đa 50 văn bản)</small>
              </span>
            </label>
          </div>

          <div className="options-params-modern">
            <div className="param-group-modern">
              <label className="form-label">
                <span className="label-icon">📊</span>
                Số lượng topics
              </label>
              <input 
                type="number" 
                value={options.n_topics} 
                onChange={e => setOptions({...options, n_topics: parseInt(e.target.value) || 5})}
                min="2"
                max="10"
                className="form-input"
                disabled={loading || !options.include_topics}
              />
              <small style={{ color: 'var(--gray)', fontSize: '12px', marginTop: '4px', display: 'block' }}>
                Khuyến nghị: 3-5 topics để tối ưu hiệu suất
              </small>
            </div>
            <div className="param-group-modern">
              <label className="form-label">
                <span className="label-icon">🔑</span>
                Số từ khóa mỗi topic
              </label>
              <input 
                type="number" 
                value={options.top_n_keywords} 
                onChange={e => setOptions({...options, top_n_keywords: parseInt(e.target.value) || 5})}
                min="3"
                max="10"
                className="form-input"
                disabled={loading || (!options.include_topics && !options.include_keywords)}
              />
              <small style={{ color: 'var(--gray)', fontSize: '12px', marginTop: '4px', display: 'block' }}>
                Khuyến nghị: 3-5 từ khóa để tối ưu hiệu suất
              </small>
            </div>
          </div>
        </div>

        <button 
          onClick={onAnalyze} 
          disabled={loading || !texts.trim()}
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
              <span>Phân Tích Nâng Cao</span>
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

      {/* Results */}
      {result && showResult && (
        <div className={`results-modern ${showResult ? 'show' : ''}`}>
          {result.error ? (
            <div className="alert-modern alert-error">
              <span className="alert-icon">❌</span>
              <div className="alert-content">
                <strong>Lỗi</strong>
                <p>{result.error}</p>
              </div>
            </div>
          ) : (
            <>
              {/* Actionable Insights */}
              {insights.length > 0 && (
                <div className="section-card insights-card-modern">
                  <div className="section-card-header">
                    <h2>💡 Insights & Khuyến Nghị</h2>
                    <p>Phát hiện và đề xuất dựa trên kết quả phân tích</p>
                  </div>
                  <div className="insights-grid-modern">
                    {insights.map((insight, idx) => (
                      <div key={idx} className={`insight-card-modern insight-${insight.type}`}>
                        <div className="insight-icon-modern">{insight.icon}</div>
                        <div className="insight-content-modern">
                          <h4>{insight.title}</h4>
                          <p>{insight.message}</p>
                          {insight.action && (
                            <button 
                              className="insight-action-btn"
                              onClick={insight.actionFn}
                            >
                              {insight.action} →
                            </button>
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Statistics Overview */}
              <div className="section-card stats-overview-modern">
                <div className="section-card-header">
                  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', width: '100%' }}>
                    <div>
                      <h2>📊 Tổng Quan Thống Kê</h2>
                      <p>Kết quả phân tích tổng hợp</p>
                    </div>
                    <div className="header-actions-modern" style={{ display: 'flex', gap: '0.5rem' }}>
                      <button onClick={downloadReport} className="btn-secondary btn-small" title="Tải JSON">
                        <span>📥</span>
                        JSON
                      </button>
                      <button onClick={downloadCSV} className="btn-secondary btn-small" title="Tải CSV">
                        <span>📊</span>
                        CSV
                      </button>
                      <button onClick={downloadExcel} className="btn-secondary btn-small" title="Tải Excel">
                        <span>📈</span>
                        Excel
                      </button>
                    </div>
                  </div>
                </div>
                
                <div className="stats-grid">
                  <div className="stat-card-modern">
                    <div className="stat-icon" style={{ background: 'linear-gradient(135deg, #339AF0 0%, #1C7ED6 100%)' }}>
                      <span>📝</span>
                    </div>
                    <div className="stat-content">
                      <div className="stat-value">{result.total_texts}</div>
                      <div className="stat-label">Tổng số văn bản</div>
                    </div>
                  </div>
                  
                  <div className="stat-card-modern success">
                    <div className="stat-icon" style={{ background: 'linear-gradient(135deg, #2F9E44 0%, #1E7E34 100%)' }}>
                      <span>😊</span>
                    </div>
                    <div className="stat-content">
                      <div className="stat-value">{result.statistics?.sentiment_distribution?.positive || 0}</div>
                      <div className="stat-label">Tích cực</div>
                      <div className="stat-sublabel">
                        {result.statistics?.sentiment_distribution?.positive_percentage || 0}%
                      </div>
                    </div>
                  </div>
                  
                  <div className="stat-card-modern danger">
                    <div className="stat-icon" style={{ background: 'linear-gradient(135deg, #E03131 0%, #C41E3A 100%)' }}>
                      <span>😞</span>
                    </div>
                    <div className="stat-content">
                      <div className="stat-value">{result.statistics?.sentiment_distribution?.negative || 0}</div>
                      <div className="stat-label">Tiêu cực</div>
                      <div className="stat-sublabel">
                        {result.statistics?.sentiment_distribution?.negative_percentage || 0}%
                      </div>
                    </div>
                  </div>
                  
                  <div className="stat-card-modern warning">
                    <div className="stat-icon" style={{ background: 'linear-gradient(135deg, #FFD43B 0%, #FCC419 100%)' }}>
                      <span>⚡</span>
                    </div>
                    <div className="stat-content">
                      <div className="stat-value">{result.statistics?.urgency_distribution?.escalate || 0}</div>
                      <div className="stat-label">Khẩn cấp</div>
                      <div className="stat-sublabel">Cần xử lý ngay</div>
                    </div>
                  </div>
                  
                  <div className="stat-card-modern info">
                    <div className="stat-icon" style={{ background: 'linear-gradient(135deg, #868E96 0%, #495057 100%)' }}>
                      <span>🚫</span>
                    </div>
                    <div className="stat-content">
                      <div className="stat-value">{result.statistics?.hatespeech_count || 0}</div>
                      <div className="stat-label">Ngôn từ gây thù hận</div>
                      <div className="stat-sublabel">
                        {result.statistics?.hatespeech_percentage || 0}%
                      </div>
                    </div>
                  </div>
                  
                  <div className="stat-card-modern warning">
                    <div className="stat-icon" style={{ background: 'linear-gradient(135deg, #FF8C00 0%, #FF6B00 100%)' }}>
                      <span>😏</span>
                    </div>
                    <div className="stat-content">
                      <div className="stat-value">{result.statistics?.sarcasm_count || 0}</div>
                      <div className="stat-label">Mỉa mai</div>
                      <div className="stat-sublabel">
                        {result.statistics?.sarcasm_percentage || 0}%
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              {/* Charts */}
              <div className="charts-section-modern">
                {sentimentChartData && (
                  <div className="chart-card-modern">
                    <h3>📊 Phân Bố Cảm Xúc</h3>
                    <div style={{ height: '300px', position: 'relative' }}>
                      <Doughnut 
                        data={sentimentChartData}
                        options={{
                          responsive: true,
                          maintainAspectRatio: false,
                          plugins: {
                            legend: { position: 'bottom' },
                            tooltip: {
                              callbacks: {
                                label: function(context) {
                                  const label = context.label || ''
                                  const value = context.parsed || 0
                                  const total = context.dataset.data.reduce((a, b) => a + b, 0)
                                  const percentage = ((value / total) * 100).toFixed(1)
                                  return `${label}: ${value} (${percentage}%)`
                                }
                              }
                            }
                          }
                        }}
                      />
                    </div>
                  </div>
                )}
                
                {urgencyChartData && (
                  <div className="chart-card-modern">
                    <h3>⚡ Phân Bố Mức Độ Khẩn Cấp</h3>
                    <div style={{ height: '300px', position: 'relative' }}>
                      <Pie 
                        data={urgencyChartData}
                        options={{
                          responsive: true,
                          maintainAspectRatio: false,
                          plugins: {
                            legend: { position: 'bottom' },
                            tooltip: {
                              callbacks: {
                                label: function(context) {
                                  const label = context.label || ''
                                  const value = context.parsed || 0
                                  const total = context.dataset.data.reduce((a, b) => a + b, 0)
                                  const percentage = total > 0 ? ((value / total) * 100).toFixed(1) : 0
                                  return `${label}: ${value} (${percentage}%)`
                                }
                              }
                            }
                          }
                        }}
                      />
                    </div>
                  </div>
                )}
              </div>

              {/* Topics */}
              {result.topics && result.topics.topics && result.topics.topics.length > 0 && (
                <div className="section-card">
                  <div className="section-card-header">
                    <h2>🏷️ Topics Phát Hiện ({result.topics.topics.length} topics)</h2>
                    <p>Các chủ đề chính được phát hiện trong dữ liệu</p>
                  </div>
                  
                  {topicChartData && (
                    <div className="chart-container-modern" style={{ marginBottom: '2rem' }}>
                      <div style={{ height: '350px', position: 'relative' }}>
                        <Bar 
                          data={topicChartData}
                          options={{
                            responsive: true,
                            maintainAspectRatio: false,
                            plugins: {
                              legend: { display: false },
                              tooltip: {
                                callbacks: {
                                  label: function(context) {
                                    return `${context.parsed.y} văn bản`
                                  }
                                }
                              }
                            },
                            scales: {
                              y: {
                                beginAtZero: true,
                                ticks: {
                                  stepSize: 1
                                }
                              }
                            }
                          }}
                        />
                      </div>
                    </div>
                  )}
                  
                  <div className="topics-grid-modern">
                    {result.topics.topics.map(topic => (
                      <div key={topic.topic_id} className="topic-card-modern">
                        <div className="topic-header-modern">
                          <h4>Topic {topic.topic_id}</h4>
                          <span className="topic-size-modern">{topic.size} văn bản</span>
                        </div>
                        <div className="topic-keywords-modern">
                          {topic.top_terms.map((term, idx) => (
                            <span key={idx} className="keyword-tag-modern advanced">{term}</span>
                          ))}
                        </div>
                        <button 
                          className="topic-view-btn"
                          onClick={() => {
                            setFilterTopic(topic.topic_id.toString())
                            setShowResult(true)
                          }}
                        >
                          Xem {topic.size} văn bản →
                        </button>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Keywords - Word Cloud */}
              {result.keywords && result.keywords.keywords && (
                <div className="section-card">
                  <WordCloud
                    keywords={result.keywords.keywords.map((kw, idx) => ({
                      word: kw,
                      frequency: result.keywords.keywords.length - idx // Approximate frequency
                    }))}
                    onWordClick={(word) => {
                      // Filter results by keyword
                      console.log('Word clicked:', word)
                    }}
                    maxWords={50}
                  />
                </div>
              )}
              
              {/* Actionable Insights */}
              {result && (
                <ActionableInsights
                  stats={{
                    sentimentCounts: result.sentiment_counts,
                    sentimentPercentages: result.sentiment_percentages,
                    overview: {
                      total_analyses: result.texts?.length || 0
                    }
                  }}
                  maxInsights={3}
                  showPriority={true}
                  collapsible={false}
                />
              )}

              {/* Filters & Sorting */}
              <div className="section-card filters-card">
                <div className="section-card-header">
                  <h2>🔍 Lọc & Sắp Xếp</h2>
                  <p>Tìm kiếm và lọc kết quả theo nhiều tiêu chí</p>
                </div>
                <div className="form-grid" style={{ gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '1rem' }}>
                  <div className="form-group">
                    <label className="form-label">Lọc theo cảm xúc</label>
                    <select 
                      value={filterSentiment} 
                      onChange={e => setFilterSentiment(e.target.value)}
                      className="form-input"
                    >
                      <option value="all">Tất cả</option>
                      <option value="positive">Tích cực</option>
                      <option value="negative">Tiêu cực</option>
                      <option value="neutral">Trung tính</option>
                    </select>
                  </div>
                  
                  {result.topics && result.topics.topics && (
                    <div className="form-group">
                      <label className="form-label">Lọc theo Topic</label>
                      <select 
                        value={filterTopic} 
                        onChange={e => setFilterTopic(e.target.value)}
                        className="form-input"
                      >
                        <option value="all">Tất cả</option>
                        {result.topics.topics.map(topic => (
                          <option key={topic.topic_id} value={topic.topic_id}>
                            Topic {topic.topic_id} ({topic.size} văn bản)
                          </option>
                        ))}
                      </select>
                    </div>
                  )}
                  
                  <div className="form-group">
                    <label className="form-label">Lọc theo mức độ khẩn cấp</label>
                    <select 
                      value={filterUrgency} 
                      onChange={e => setFilterUrgency(e.target.value)}
                      className="form-input"
                    >
                      <option value="all">Tất cả</option>
                      <option value="escalate">Khẩn cấp</option>
                      <option value="support">Cần hỗ trợ</option>
                      <option value="normal">Bình thường</option>
                    </select>
                  </div>
                  
                  <div className="form-group">
                    <label className="form-label">Lọc theo Hate Speech</label>
                    <select 
                      value={filterHateSpeech} 
                      onChange={e => setFilterHateSpeech(e.target.value)}
                      className="form-input"
                    >
                      <option value="all">Tất cả</option>
                      <option value="yes">Có</option>
                      <option value="no">Không</option>
                    </select>
                  </div>
                  
                  <div className="form-group">
                    <label className="form-label">Sắp xếp theo</label>
                    <select 
                      value={sortBy} 
                      onChange={e => setSortBy(e.target.value)}
                      className="form-input"
                    >
                      <option value="index">Thứ tự</option>
                      <option value="sentiment">Cảm xúc</option>
                      <option value="urgency">Mức độ khẩn cấp</option>
                      {result.topics && <option value="topic">Topic</option>}
                    </select>
                  </div>
                  
                  <div className="form-group">
                    <label className="form-label">Thứ tự</label>
                    <select 
                      value={sortOrder} 
                      onChange={e => setSortOrder(e.target.value)}
                      className="form-input"
                    >
                      <option value="asc">Tăng dần</option>
                      <option value="desc">Giảm dần</option>
                    </select>
                  </div>
                  
                  <div className="form-group" style={{ gridColumn: '1 / -1' }}>
                    <label className="form-label">Tìm kiếm</label>
                    <input
                      type="text"
                      value={searchText}
                      onChange={e => setSearchText(e.target.value)}
                      placeholder="Tìm kiếm trong văn bản..."
                      className="form-input"
                    />
                  </div>
                </div>
                <div className="filter-results-modern">
                  <div>
                    Hiển thị <strong>{filteredAndSortedTexts.length}</strong> / <strong>{result.texts_analysis?.length || 0}</strong> văn bản
                  </div>
                  <div style={{ display: 'flex', gap: '0.5rem' }}>
                    <button 
                      className={`view-mode-btn ${viewMode === 'cards' ? 'active' : ''}`}
                      onClick={() => setViewMode('cards')}
                      title="Chế độ thẻ"
                    >
                      📋
                    </button>
                    <button 
                      className={`view-mode-btn ${viewMode === 'table' ? 'active' : ''}`}
                      onClick={() => setViewMode('table')}
                      title="Chế độ bảng"
                    >
                      📊
                    </button>
                    <button 
                      className={`view-mode-btn ${viewMode === 'compact' ? 'active' : ''}`}
                      onClick={() => setViewMode('compact')}
                      title="Chế độ compact"
                    >
                      📝
                    </button>
                  </div>
                </div>
              </div>

              {/* Detailed Text Analysis */}
              <div className="section-card">
                <div className="section-card-header">
                  <h2>📋 Chi Tiết Phân Tích Từng Văn Bản</h2>
                  <p>Xem chi tiết từng văn bản với đầy đủ thông tin phân tích</p>
                </div>
                
                {viewMode === 'table' ? (
                  <div className="table-container">
                    <table className="modern-table">
                      <thead>
                        <tr>
                          <th>STT</th>
                          <th>Văn bản</th>
                          <th>Sentiment</th>
                          <th>Score</th>
                          <th>Topic</th>
                          <th>Urgency</th>
                          <th>Flags</th>
                        </tr>
                      </thead>
                      <tbody>
                        {filteredAndSortedTexts.map((item, idx) => (
                          <tr key={idx}>
                            <td>{item.index + 1}</td>
                            <td className="text-cell" title={item.full_text || item.text}>
                              {(item.full_text || item.text).substring(0, 100)}
                              {(item.full_text || item.text).length > 100 && '...'}
                            </td>
                            <td>
                              <span className={`badge-modern ${
                                item.sentiment?.is_positive ? 'badge-success' :
                                item.sentiment?.is_negative ? 'badge-danger' : 'badge-info'
                              }`}>
                                {item.sentiment?.label || 'N/A'}
                              </span>
                            </td>
                            <td>{(item.sentiment?.score || 0).toFixed(3)}</td>
                            <td>
                              {result.topics?.labels?.[item.index] !== undefined ? (
                                <span className="badge-modern badge-info">
                                  Topic {result.topics.labels[item.index]}
                                </span>
                              ) : 'N/A'}
                            </td>
                            <td>
                              <span className={`badge-modern ${
                                item.urgency?.routing === 'escalate' ? 'badge-danger' :
                                item.urgency?.routing === 'support' ? 'badge-warning' : 'badge-success'
                              }`}>
                                {item.urgency?.routing || 'N/A'}
                              </span>
                            </td>
                            <td>
                              <div style={{ display: 'flex', gap: '0.25rem', flexWrap: 'wrap' }}>
                                {item.hatespeech?.is_hatespeech && (
                                  <span className="badge-modern badge-danger" title="Hate Speech">⚠️</span>
                                )}
                                {item.sarcasm?.is_sarcastic && (
                                  <span className="badge-modern badge-warning" title="Sarcasm">😏</span>
                                )}
                              </div>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                ) : (
                  <div className={`texts-analysis-list-modern ${viewMode === 'compact' ? 'compact' : ''}`}>
                    {filteredAndSortedTexts.map((item, idx) => (
                      <div key={idx} className="text-analysis-item-modern">
                        <div className="text-item-header-modern">
                          <div className="text-item-number-modern">#{item.index + 1}</div>
                          <div className="text-item-badges-modern">
                            {item.sentiment && (
                              <span className={`badge-modern ${
                                item.sentiment.is_positive ? 'badge-success' :
                                item.sentiment.is_negative ? 'badge-danger' : 'badge-info'
                              }`}>
                                {item.sentiment.label} ({(item.sentiment.score * 100).toFixed(1)}%)
                              </span>
                            )}
                            {result.topics?.labels && result.topics.labels[item.index] !== undefined && (
                              <span className="badge-modern badge-info">
                                Topic {result.topics.labels[item.index]}
                              </span>
                            )}
                            {item.urgency && (
                              <span className={`badge-modern ${
                                item.urgency.routing === 'escalate' ? 'badge-danger' :
                                item.urgency.routing === 'support' ? 'badge-warning' : 'badge-success'
                              }`}>
                                {item.urgency.routing}
                              </span>
                            )}
                            {item.hatespeech?.is_hatespeech && (
                              <span className="badge-modern badge-danger">⚠️ Hate Speech</span>
                            )}
                            {item.sarcasm?.is_sarcastic && (
                              <span className="badge-modern badge-warning">😏 Sarcasm</span>
                            )}
                          </div>
                        </div>
                        
                        <div className="text-item-content-modern">
                          <p className="text-item-text-modern">{item.full_text || item.text}</p>
                          
                          {item.summary && (
                            <div className="text-item-summary-modern">
                              <strong>📝 Tóm tắt:</strong> {item.summary}
                            </div>
                          )}
                          
                          {viewMode !== 'compact' && (
                            <div className="text-item-details-modern">
                              {item.sentiment && (
                                <div className="detail-item">
                                  <span className="detail-label">Độ tin cậy:</span>
                                  <span className="detail-value">{(item.sentiment.score * 100).toFixed(1)}%</span>
                                </div>
                              )}
                              {item.urgency && (
                                <div className="detail-item">
                                  <span className="detail-label">Urgency Score:</span>
                                  <span className="detail-value">{(item.urgency.score || 0).toFixed(2)}</span>
                                </div>
                              )}
                            </div>
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </>
          )}
        </div>
      )}
    </div>
  )
}
