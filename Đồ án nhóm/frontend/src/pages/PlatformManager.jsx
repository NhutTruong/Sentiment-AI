import React, {useState, useEffect, useMemo} from 'react'
import axios from 'axios'
import { Bar, Doughnut, Line } from 'react-chartjs-2'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend
} from 'chart.js'
import { shopeeAnalyze, platformAnalyze } from '../api'
import { useToast } from '../components/Toast'
import { validateShopeeURL } from '../utils/validation'
import StatCard from '../components/StatCard'
import SentimentChart from '../components/SentimentChart'

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend
)

const BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const platforms = [
  { value: 'shopee', label: 'Shopee', icon: '🛒', color: '#EE4D2D', gradient: 'linear-gradient(135deg, #EE4D2D 0%, #C41E3A 100%)' },
  { value: 'tiktok', label: 'TikTok', icon: '🎵', color: '#000000', gradient: 'linear-gradient(135deg, #000000 0%, #333333 100%)' },
  { value: 'facebook', label: 'Facebook', icon: '📘', color: '#1877F2', gradient: 'linear-gradient(135deg, #1877F2 0%, #0D47A1 100%)' }
]

export default function PlatformManager(){
  const [platform, setPlatform] = useState('shopee')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  
  // Shopee specific
  const [productUrl, setProductUrl] = useState('')
  const [limit, setLimit] = useState(500)
  const [shopeeData, setShopeeData] = useState(null)
  
  // Other platforms
  const [query, setQuery] = useState('')
  const [platformData, setPlatformData] = useState(null)
  
  // Common
  const [engine, setEngine] = useState('phobert')
  const [viewMode, setViewMode] = useState('overview') // 'overview', 'details', 'compare'
  const [savedProducts, setSavedProducts] = useState([])
  const [selectedProducts, setSelectedProducts] = useState([])
  const [compareData, setCompareData] = useState(null)
  
  // Filter & Search
  const [filterRating, setFilterRating] = useState('all')
  const [filterSentiment, setFilterSentiment] = useState('all')
  const [searchText, setSearchText] = useState('')
  const [currentPage, setCurrentPage] = useState(1)
  const itemsPerPage = 20
  
  const { showToast } = useToast()

  // Load saved products from localStorage
  useEffect(() => {
    try {
      const saved = localStorage.getItem('saved_products')
      if (saved) {
        setSavedProducts(JSON.parse(saved))
      }
    } catch (e) {
      console.error('Error loading saved products:', e)
    }
  }, [])

  const currentPlatform = platforms.find(p => p.value === platform) || platforms[0]

  // Analyze Shopee product
  async function handleShopeeAnalyze(){
    if(!productUrl.trim()) {
      showToast('Vui lòng nhập URL sản phẩm Shopee', 'warning')
      return
    }

    if (!validateShopeeURL(productUrl)) {
      showToast('URL không hợp lệ. Vui lòng nhập URL sản phẩm Shopee', 'error')
      return
    }

    setLoading(true)
    setError(null)
    setShopeeData(null)

    try{
      const result = await shopeeAnalyze(productUrl, limit, engine)
      setShopeeData(result)
      showToast('Phân tích thành công!', 'success')
    }catch(e){
      console.error('Shopee analyze error:', e)
      const errorMsg = e.response?.data?.detail || e.message || 'Lỗi khi phân tích sản phẩm Shopee'
      setError(errorMsg)
      showToast(errorMsg, 'error', 5000)
    }finally{
      setLoading(false)
    }
  }

  // Analyze other platforms
  async function handlePlatformAnalyze(){
    if(!query.trim()) {
      showToast('Vui lòng nhập từ khóa hoặc identifier', 'warning')
      return
    }

    setLoading(true)
    setError(null)
    setPlatformData(null)

    try{
      const result = await platformAnalyze(platform, {
        query: query.trim(),
        limit: limit,
        engine: engine
      })
      setPlatformData(result)
      showToast('Phân tích thành công!', 'success')
    }catch(e){
      console.error('Platform analyze error:', e)
      const errorMsg = e.response?.data?.detail || e.message || 'Lỗi khi phân tích'
      setError(errorMsg)
      showToast(errorMsg, 'error', 5000)
    }finally{
      setLoading(false)
    }
  }

  // Save product for later
  function saveProduct(productData) {
    try {
      const product = {
        id: Date.now(),
        platform: platform,
        url: platform === 'shopee' ? productUrl : query,
        data: productData,
        savedAt: new Date().toISOString(),
        name: platform === 'shopee' ? `Shopee Product ${productData.item_id}` : `${platform} - ${query}`
      }
      const updated = [...savedProducts, product]
      setSavedProducts(updated)
      localStorage.setItem('saved_products', JSON.stringify(updated))
      showToast('Đã lưu sản phẩm!', 'success')
    } catch (e) {
      showToast('Lỗi khi lưu sản phẩm', 'error')
    }
  }

  // Remove saved product
  function removeProduct(productId) {
    const updated = savedProducts.filter(p => p.id !== productId)
    setSavedProducts(updated)
    localStorage.setItem('saved_products', JSON.stringify(updated))
    showToast('Đã xóa sản phẩm!', 'success')
  }

  // Compare products
  async function handleCompare() {
    if (selectedProducts.length < 2) {
      showToast('Vui lòng chọn ít nhất 2 sản phẩm để so sánh', 'warning')
      return
    }

    setLoading(true)
    try {
      const productData = selectedProducts.map(id => {
        const product = savedProducts.find(p => p.id === id)
        return product?.data
      }).filter(Boolean)

      if (productData.length < 2) {
        showToast('Không đủ dữ liệu để so sánh', 'error')
        return
      }

      // Compare logic
      const comparison = {
        products: productData.map(p => ({
          platform: p.platform || 'shopee',
          item_id: p.item_id,
          total_reviews: p.total_reviews || 0,
          avg_rating: p.avg_rating || 0,
          sentiment_counts: p.sentiment_counts || { positive: 0, negative: 0, neutral: 0 },
          sentiment_percentages: p.sentiment_percentages || { positive: 0, negative: 0, neutral: 0 }
        })),
        insights: []
      }

      // Generate insights
      const ratings = comparison.products.map(p => p.avg_rating)
      const bestRating = Math.max(...ratings)
      const worstRating = Math.min(...ratings)
      if (bestRating - worstRating > 0.5) {
        comparison.insights.push({
          type: 'warning',
          message: `Chênh lệch đánh giá lớn: ${bestRating.toFixed(2)} vs ${worstRating.toFixed(2)} sao`
        })
      }

      const positivePcts = comparison.products.map(p => p.sentiment_percentages.positive)
      const bestPositive = Math.max(...positivePcts)
      if (bestPositive > 70) {
        comparison.insights.push({
          type: 'success',
          message: `Sản phẩm tốt nhất có ${bestPositive.toFixed(1)}% đánh giá tích cực`
        })
      }

      setCompareData(comparison)
      setViewMode('compare')
      showToast('So sánh thành công!', 'success')
    } catch (e) {
      showToast('Lỗi khi so sánh', 'error')
    } finally {
      setLoading(false)
    }
  }

  // Get current data
  const currentData = platform === 'shopee' ? shopeeData : platformData

  // Generate insights
  const insights = useMemo(() => {
    if (!currentData) return []
    
    const insightsList = []
    
    if (platform === 'shopee' && currentData.avg_rating) {
      if (currentData.avg_rating >= 4.5) {
        insightsList.push({
          type: 'success',
          icon: '⭐',
          title: 'Sản phẩm được đánh giá tốt',
          message: `Đánh giá trung bình ${currentData.avg_rating.toFixed(2)}/5 sao. Khách hàng hài lòng.`
        })
      } else if (currentData.avg_rating < 3.5) {
        insightsList.push({
          type: 'warning',
          icon: '⚠️',
          title: 'Đánh giá trung bình thấp',
          message: `Chỉ ${currentData.avg_rating.toFixed(2)}/5 sao. Cần cải thiện chất lượng.`
        })
      }
    }

    if (currentData.sentiment_percentages) {
      const negPct = currentData.sentiment_percentages.negative || 0
      if (negPct > 30) {
        insightsList.push({
          type: 'warning',
          icon: '⚠️',
          title: 'Tỷ lệ tiêu cực cao',
          message: `${negPct.toFixed(1)}% đánh giá tiêu cực. Cần xem xét và cải thiện.`
        })
      }
    }

    return insightsList
  }, [currentData, platform])

  // Filter items
  const filteredItems = useMemo(() => {
    if (!currentData?.items) return []
    
    return currentData.items.filter(item => {
      // Rating filter
      if (filterRating !== 'all' && item.rating !== parseInt(filterRating)) {
        return false
      }
      
      // Sentiment filter
      if (filterSentiment !== 'all') {
        const sentiment = item.sentiment_label?.toLowerCase() || ''
        if (filterSentiment === 'positive' && !sentiment.includes('pos') && !sentiment.includes('tích')) return false
        if (filterSentiment === 'negative' && !sentiment.includes('neg') && !sentiment.includes('tiêu')) return false
        if (filterSentiment === 'neutral' && (sentiment.includes('pos') || sentiment.includes('neg'))) return false
      }
      
      // Text search
      if (searchText.trim()) {
        const searchLower = searchText.toLowerCase()
        const text = (item.text || '').toLowerCase()
        const username = (item.username || '').toLowerCase()
        if (!text.includes(searchLower) && !username.includes(searchLower)) {
          return false
        }
      }
      
      return true
    })
  }, [currentData, filterRating, filterSentiment, searchText])

  // Pagination
  const totalPages = Math.ceil(filteredItems.length / itemsPerPage)
  const paginatedItems = filteredItems.slice(
    (currentPage - 1) * itemsPerPage,
    currentPage * itemsPerPage
  )

  // Chart data
  const sentimentChartData = currentData?.sentiment_counts ? {
    labels: ['Tích cực', 'Tiêu cực', 'Trung tính'],
    datasets: [{
      data: [
        currentData.sentiment_counts.positive || 0,
        currentData.sentiment_counts.negative || 0,
        currentData.sentiment_counts.neutral || 0
      ],
      backgroundColor: ['#2F9E44', '#E03131', '#868E96']
    }]
  } : null

  const ratingChartData = currentData?.rating_distribution ? {
    labels: ['1 sao', '2 sao', '3 sao', '4 sao', '5 sao'],
    datasets: [{
      label: 'Số lượng',
      data: [
        currentData.rating_distribution[1] || 0,
        currentData.rating_distribution[2] || 0,
        currentData.rating_distribution[3] || 0,
        currentData.rating_distribution[4] || 0,
        currentData.rating_distribution[5] || 0
      ],
      backgroundColor: ['#E03131', '#FF6B6B', '#FFD43B', '#51CF66', '#2F9E44']
    }]
  } : null

  return (
    <div className="platform-manager-page-modern">
      {/* Header */}
      <div className="platform-header-modern" style={{ background: currentPlatform.gradient }}>
        <div className="platform-header-content">
          <h1 className="platform-title-modern">
            <span className="platform-icon">{currentPlatform.icon}</span>
            Quản Lý Đa Nền Tảng
          </h1>
          <p className="platform-subtitle-modern">
            Phân tích và quản lý dữ liệu từ Shopee, TikTok, Facebook với AI PhoBERT
          </p>
        </div>
      </div>

      {/* Platform Selector */}
      <div className="section-card">
        <div className="section-card-header">
          <h2>🌐 Chọn Nền Tảng</h2>
        </div>
        <div className="platform-cards-modern">
          {platforms.map((p) => (
            <div
              key={p.value}
              className={`platform-card-modern ${platform === p.value ? 'active' : ''}`}
              onClick={() => {
                setPlatform(p.value)
                setShopeeData(null)
                setPlatformData(null)
                setError(null)
              }}
              style={{ '--platform-color': p.color }}
            >
              <div className="platform-card-icon-modern" style={{ background: p.gradient }}>
                <span>{p.icon}</span>
              </div>
              <div className="platform-card-content-modern">
                <h3>{p.label}</h3>
                <div className="platform-card-indicator-modern"></div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Analysis Form */}
      <div className="section-card">
        <div className="section-card-header">
          <h2>🔍 Phân Tích {currentPlatform.label}</h2>
          <p>
            {platform === 'shopee' 
              ? 'Nhập URL sản phẩm Shopee để phân tích đánh giá và cảm xúc khách hàng'
              : `Phân tích dữ liệu từ ${currentPlatform.label}`
            }
          </p>
        </div>

        {platform === 'shopee' ? (
          <div className="form-grid">
            <div className="form-group" style={{ gridColumn: '1 / -1' }}>
              <label className="form-label">
                <span className="label-icon">🔗</span>
                URL Sản Phẩm Shopee
              </label>
              <input
                type="text"
                value={productUrl}
                onChange={e => setProductUrl(e.target.value)}
                placeholder="https://shopee.vn/product-name-i.123456.7890123"
                className="form-input"
                disabled={loading}
              />
            </div>
            <div className="form-group">
              <label className="form-label">
                <span className="label-icon">📊</span>
                Số lượng reviews
              </label>
              <input
                type="number"
                value={limit}
                onChange={e => setLimit(parseInt(e.target.value) || 500)}
                min="50"
                max="1000"
                className="form-input"
                disabled={loading}
              />
            </div>
            <div className="form-group">
              <label className="form-label">
                <span className="label-icon">🤖</span>
                Mô hình AI
              </label>
              <select
                value={engine}
                onChange={e => setEngine(e.target.value)}
                className="form-input"
                disabled={loading}
              >
                <option value="phobert">PhoBERT (Khuyến nghị)</option>
                <option value="bilstm">BiLSTM</option>
                <option value="sklearn_clf">Sklearn</option>
              </select>
            </div>
            <div className="form-group" style={{ gridColumn: '1 / -1' }}>
              <button
                onClick={handleShopeeAnalyze}
                disabled={loading || !productUrl.trim()}
                className="btn-primary btn-large"
                style={{ width: '100%' }}
              >
                {loading ? (
                  <>
                    <span className="spinner-modern"></span>
                    Đang phân tích...
                  </>
                ) : (
                  <>
                    <span>🔍</span>
                    Phân Tích Sản Phẩm
                  </>
                )}
              </button>
            </div>
          </div>
        ) : (
          <div className="form-grid">
            <div className="form-group" style={{ gridColumn: '1 / -1' }}>
              <label className="form-label">
                <span className="label-icon">🔑</span>
                {platform === 'tiktok' ? 'Video ID hoặc từ khóa' : 'Từ khóa tìm kiếm'}
              </label>
              <input
                type="text"
                value={query}
                onChange={e => setQuery(e.target.value)}
                placeholder={platform === 'tiktok' ? 'Nhập video_id hoặc từ khóa...' : 'Nhập từ khóa...'}
                className="form-input"
                disabled={loading}
              />
            </div>
            <div className="form-group">
              <label className="form-label">
                <span className="label-icon">📊</span>
                Số lượng
              </label>
              <input
                type="number"
                value={limit}
                onChange={e => setLimit(parseInt(e.target.value) || 100)}
                min="10"
                max="500"
                className="form-input"
                disabled={loading}
              />
            </div>
            <div className="form-group">
              <label className="form-label">
                <span className="label-icon">🤖</span>
                Mô hình AI
              </label>
              <select
                value={engine}
                onChange={e => setEngine(e.target.value)}
                className="form-input"
                disabled={loading}
              >
                <option value="phobert">PhoBERT</option>
                <option value="bilstm">BiLSTM</option>
              </select>
            </div>
            <div className="form-group" style={{ gridColumn: '1 / -1' }}>
              <button
                onClick={handlePlatformAnalyze}
                disabled={loading || !query.trim()}
                className="btn-primary btn-large"
                style={{ width: '100%' }}
              >
                {loading ? (
                  <>
                    <span className="spinner-modern"></span>
                    Đang phân tích...
                  </>
                ) : (
                  <>
                    <span>🔍</span>
                    Phân Tích
                  </>
                )}
              </button>
            </div>
          </div>
        )}

        {error && (
          <div className="alert-modern alert-error" style={{ marginTop: '20px' }}>
            <span className="alert-icon">⚠️</span>
            <div className="alert-content">
              <strong>Lỗi</strong>
              <p>{error}</p>
            </div>
          </div>
        )}
      </div>

      {/* Results */}
      {currentData && !loading && (
        <div className="results-section-modern">
          {/* Insights */}
          {insights.length > 0 && (
            <div className="section-card insights-card-modern">
              <div className="section-card-header">
                <h2>💡 Insights & Khuyến Nghị</h2>
              </div>
              <div className="insights-grid-modern">
                {insights.map((insight, idx) => (
                  <div key={idx} className={`insight-card-modern insight-${insight.type}`}>
                    <div className="insight-icon-modern">{insight.icon}</div>
                    <div className="insight-content-modern">
                      <h4>{insight.title}</h4>
                      <p>{insight.message}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Stats Cards */}
          <div className="stats-grid">
            <StatCard
              title="Tổng Đánh Giá"
              value={currentData.total_reviews || currentData.total || 0}
              subtitle={platform === 'shopee' ? `${currentData.reviews_with_comments || 0} có bình luận` : 'tổng số'}
              icon="📊"
              variant="info"
            />
            {currentData.avg_rating && (
              <StatCard
                title="Đánh Giá TB"
                value={currentData.avg_rating.toFixed(2)}
                subtitle="trên 5 sao"
                icon="⭐"
                variant="success"
              />
            )}
            <StatCard
              title="Tích Cực"
              value={currentData.sentiment_counts?.positive || currentData.counts?.positive || 0}
              subtitle={`${((currentData.sentiment_percentages?.positive || currentData.counts?.positive / (currentData.total_reviews || currentData.total || 1) * 100) || 0).toFixed(1)}%`}
              icon="✅"
              variant="success"
            />
            <StatCard
              title="Tiêu Cực"
              value={currentData.sentiment_counts?.negative || currentData.counts?.negative || 0}
              subtitle={`${((currentData.sentiment_percentages?.negative || currentData.counts?.negative / (currentData.total_reviews || currentData.total || 1) * 100) || 0).toFixed(1)}%`}
              icon="❌"
              variant="danger"
            />
            {currentData.reviews_with_media && (
              <StatCard
                title="Có Ảnh"
                value={currentData.reviews_with_media}
                subtitle={`${((currentData.reviews_with_media / currentData.total_reviews) * 100).toFixed(1)}%`}
                icon="📷"
                variant="warning"
              />
            )}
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

            {ratingChartData && (
              <div className="chart-card-modern">
                <h3>⭐ Phân Bố Đánh Giá Sao</h3>
                <div style={{ height: '300px', position: 'relative' }}>
                  <Bar
                    data={ratingChartData}
                    options={{
                      responsive: true,
                      maintainAspectRatio: false,
                      plugins: {
                        legend: { display: false },
                        tooltip: {
                          callbacks: {
                            label: function(context) {
                              return `${context.label}: ${context.parsed.y} đánh giá`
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

          {/* Actions */}
          <div className="section-card">
            <div className="section-card-header">
              <h2>⚡ Hành Động</h2>
            </div>
            <div style={{ display: 'flex', gap: '12px', flexWrap: 'wrap' }}>
              <button
                onClick={() => saveProduct(currentData)}
                className="btn-primary"
              >
                💾 Lưu Sản Phẩm
              </button>
              <button
                onClick={() => {
                  const blob = new Blob([JSON.stringify(currentData, null, 2)], { type: 'application/json' })
                  const url = URL.createObjectURL(blob)
                  const a = document.createElement('a')
                  a.href = url
                  a.download = `${platform}_analysis_${Date.now()}.json`
                  a.click()
                  URL.revokeObjectURL(url)
                  showToast('Đã tải xuống JSON!', 'success')
                }}
                className="btn-secondary"
              >
                📥 Tải JSON
              </button>
              <button
                onClick={() => {
                  if (!currentData.items || currentData.items.length === 0) {
                    showToast('Không có dữ liệu để export', 'warning')
                    return
                  }
                  const headers = ['STT', 'Username', 'Rating', 'Text', 'Sentiment', 'Score', 'Date']
                  const rows = currentData.items.map((item, idx) => [
                    idx + 1,
                    item.username || 'Anonymous',
                    item.rating || '',
                    `"${(item.text || '').replace(/"/g, '""')}"`,
                    item.sentiment_label || '',
                    (item.sentiment_score || 0).toFixed(3),
                    item.created_time ? new Date(item.created_time).toLocaleDateString('vi-VN') : ''
                  ])
                  const csv = [headers.join(','), ...rows.map(r => r.map(c => `"${String(c).replace(/"/g, '""')}"`).join(','))].join('\n')
                  const blob = new Blob(['\ufeff' + csv], { type: 'text/csv;charset=utf-8;' })
                  const url = URL.createObjectURL(blob)
                  const a = document.createElement('a')
                  a.href = url
                  a.download = `${platform}_analysis_${Date.now()}.csv`
                  a.click()
                  URL.revokeObjectURL(url)
                  showToast('Đã tải xuống CSV!', 'success')
                }}
                className="btn-secondary"
              >
                📊 Tải CSV
              </button>
            </div>
          </div>

          {/* Items List */}
          {currentData.items && currentData.items.length > 0 && (
            <div className="section-card">
              <div className="section-card-header">
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', width: '100%', flexWrap: 'wrap', gap: '16px' }}>
                  <div>
                    <h2>📋 Chi Tiết Đánh Giá</h2>
                    <p>{filteredItems.length} kết quả sau lọc</p>
                  </div>
                  <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
                    <input
                      type="text"
                      value={searchText}
                      onChange={e => { setSearchText(e.target.value); setCurrentPage(1) }}
                      placeholder="🔍 Tìm kiếm..."
                      className="form-input"
                      style={{ minWidth: '200px' }}
                    />
                    <select
                      value={filterRating}
                      onChange={e => { setFilterRating(e.target.value); setCurrentPage(1) }}
                      className="form-input"
                    >
                      <option value="all">Tất cả rating</option>
                      <option value="5">5 sao</option>
                      <option value="4">4 sao</option>
                      <option value="3">3 sao</option>
                      <option value="2">2 sao</option>
                      <option value="1">1 sao</option>
                    </select>
                    <select
                      value={filterSentiment}
                      onChange={e => { setFilterSentiment(e.target.value); setCurrentPage(1) }}
                      className="form-input"
                    >
                      <option value="all">Tất cả sentiment</option>
                      <option value="positive">✅ Tích cực</option>
                      <option value="negative">❌ Tiêu cực</option>
                      <option value="neutral">⚪ Trung tính</option>
                    </select>
                  </div>
                </div>
              </div>

              {paginatedItems.length > 0 ? (
                <>
                  <div className="table-container">
                    <table className="modern-table">
                      <thead>
                        <tr>
                          <th>Username</th>
                          <th>Rating</th>
                          <th>Text</th>
                          <th>Sentiment</th>
                          <th>Score</th>
                          <th>Date</th>
                        </tr>
                      </thead>
                      <tbody>
                        {paginatedItems.map((item, idx) => (
                          <tr key={idx}>
                            <td><strong>{item.username || 'Anonymous'}</strong></td>
                            <td>
                              {item.rating ? (
                                <span className="badge-modern badge-success">
                                  {'⭐'.repeat(item.rating)}
                                </span>
                              ) : '-'}
                            </td>
                            <td className="text-cell" title={item.text}>
                              {(item.text || '').substring(0, 100)}
                              {(item.text || '').length > 100 && '...'}
                            </td>
                            <td>
                              <span className={`badge-modern ${
                                (item.sentiment_label || '').toLowerCase().includes('pos') || (item.sentiment_label || '').toLowerCase().includes('tích')
                                  ? 'badge-success'
                                  : (item.sentiment_label || '').toLowerCase().includes('neg') || (item.sentiment_label || '').toLowerCase().includes('tiêu')
                                  ? 'badge-danger'
                                  : 'badge-info'
                              }`}>
                                {item.sentiment_label === 'POSITIVE' ? '✅ Tích cực' :
                                 item.sentiment_label === 'NEGATIVE' ? '❌ Tiêu cực' :
                                 '⚪ Trung tính'}
                              </span>
                            </td>
                            <td>
                              {typeof item.sentiment_score === 'number' ? (
                                <span className="badge-modern badge-primary">
                                  {(item.sentiment_score * 100).toFixed(1)}%
                                </span>
                              ) : '-'}
                            </td>
                            <td>
                              {item.created_time ? new Date(item.created_time).toLocaleDateString('vi-VN') : '-'}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>

                  {totalPages > 1 && (
                    <div className="pagination-container" style={{ marginTop: '20px', display: 'flex', justifyContent: 'center', alignItems: 'center', gap: '8px' }}>
                      <button
                        onClick={() => setCurrentPage(p => Math.max(1, p - 1))}
                        disabled={currentPage === 1}
                        className="btn-secondary"
                      >
                        ← Trước
                      </button>
                      <span style={{ padding: '0 16px' }}>
                        Trang {currentPage} / {totalPages}
                      </span>
                      <button
                        onClick={() => setCurrentPage(p => Math.min(totalPages, p + 1))}
                        disabled={currentPage === totalPages}
                        className="btn-secondary"
                      >
                        Sau →
                      </button>
                    </div>
                  )}
                </>
              ) : (
                <div className="empty-content">
                  <p>Không tìm thấy kết quả với bộ lọc hiện tại</p>
                </div>
              )}
            </div>
          )}
        </div>
      )}

      {/* Saved Products Management */}
      {savedProducts.length > 0 && (
        <div className="section-card">
          <div className="section-card-header">
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', width: '100%', flexWrap: 'wrap', gap: '16px' }}>
              <div>
                <h2>💾 Sản Phẩm Đã Lưu</h2>
                <p>{savedProducts.length} sản phẩm đã lưu</p>
              </div>
              <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
                {selectedProducts.length >= 2 && (
                  <button
                    onClick={handleCompare}
                    className="btn-primary"
                    disabled={loading}
                  >
                    🔄 So Sánh ({selectedProducts.length})
                  </button>
                )}
                <button
                  onClick={() => {
                    setSavedProducts([])
                    localStorage.removeItem('saved_products')
                    showToast('Đã xóa tất cả!', 'success')
                  }}
                  className="btn-secondary"
                >
                  🗑️ Xóa Tất Cả
                </button>
              </div>
            </div>
          </div>

          <div className="saved-products-grid" style={{ 
            display: 'grid', 
            gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))', 
            gap: '16px',
            marginTop: '20px'
          }}>
            {savedProducts.map(product => (
              <div
                key={product.id}
                className="saved-product-card-modern"
                style={{
                  background: 'white',
                  borderRadius: '12px',
                  padding: '20px',
                  border: '2px solid',
                  borderColor: selectedProducts.includes(product.id) ? 'var(--primary)' : 'var(--border)',
                  cursor: 'pointer',
                  transition: 'all 0.3s ease'
                }}
                onClick={() => {
                  if (selectedProducts.includes(product.id)) {
                    setSelectedProducts(selectedProducts.filter(id => id !== product.id))
                  } else {
                    setSelectedProducts([...selectedProducts, product.id])
                  }
                }}
                onMouseEnter={(e) => {
                  e.currentTarget.style.transform = 'translateY(-4px)'
                  e.currentTarget.style.boxShadow = '0 8px 20px rgba(0, 0, 0, 0.1)'
                }}
                onMouseLeave={(e) => {
                  e.currentTarget.style.transform = 'translateY(0)'
                  e.currentTarget.style.boxShadow = 'none'
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '12px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <span style={{ fontSize: '24px' }}>
                      {platforms.find(p => p.value === product.platform)?.icon || '🌐'}
                    </span>
                    <strong>{product.name}</strong>
                  </div>
                  <button
                    onClick={(e) => {
                      e.stopPropagation()
                      removeProduct(product.id)
                    }}
                    className="btn-small"
                    style={{ padding: '4px 8px', fontSize: '12px' }}
                  >
                    ✕
                  </button>
                </div>
                <div style={{ fontSize: '14px', color: 'var(--gray)', marginBottom: '12px' }}>
                  {product.platform === 'shopee' && product.data.item_id && (
                    <div>Item ID: {product.data.item_id}</div>
                  )}
                  <div>Lưu lúc: {new Date(product.savedAt).toLocaleString('vi-VN')}</div>
                </div>
                {product.data.total_reviews && (
                  <div style={{ display: 'flex', gap: '16px', marginTop: '12px' }}>
                    <div>
                      <div style={{ fontSize: '20px', fontWeight: '700', color: 'var(--primary)' }}>
                        {product.data.total_reviews}
                      </div>
                      <div style={{ fontSize: '12px', color: 'var(--gray)' }}>Đánh giá</div>
                    </div>
                    {product.data.avg_rating && (
                      <div>
                        <div style={{ fontSize: '20px', fontWeight: '700', color: 'var(--success)' }}>
                          {product.data.avg_rating.toFixed(2)}
                        </div>
                        <div style={{ fontSize: '12px', color: 'var(--gray)' }}>Sao TB</div>
                      </div>
                    )}
                    {product.data.sentiment_counts && (
                      <div>
                        <div style={{ fontSize: '20px', fontWeight: '700', color: 'var(--success)' }}>
                          {product.data.sentiment_counts.positive || 0}
                        </div>
                        <div style={{ fontSize: '12px', color: 'var(--gray)' }}>Tích cực</div>
                      </div>
                    )}
                  </div>
                )}
                {selectedProducts.includes(product.id) && (
                  <div style={{ 
                    marginTop: '12px', 
                    padding: '8px', 
                    background: 'var(--primary)', 
                    color: 'white', 
                    borderRadius: '6px',
                    textAlign: 'center',
                    fontSize: '12px',
                    fontWeight: '600'
                  }}>
                    ✓ Đã chọn để so sánh
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Compare View */}
      {compareData && viewMode === 'compare' && (
        <div className="section-card">
          <div className="section-card-header">
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', width: '100%' }}>
              <div>
                <h2>🔄 So Sánh Sản Phẩm</h2>
                <p>So sánh {compareData.products.length} sản phẩm</p>
              </div>
              <button
                onClick={() => {
                  setViewMode('overview')
                  setCompareData(null)
                  setSelectedProducts([])
                }}
                className="btn-secondary"
              >
                ✕ Đóng
              </button>
            </div>
          </div>

          {compareData.insights.length > 0 && (
            <div className="insights-grid-modern" style={{ marginBottom: '24px' }}>
              {compareData.insights.map((insight, idx) => (
                <div key={idx} className={`insight-card-modern insight-${insight.type}`}>
                  <div className="insight-content-modern">
                    <p>{insight.message}</p>
                  </div>
                </div>
              ))}
            </div>
          )}

          <div className="table-container">
            <table className="modern-table">
              <thead>
                <tr>
                  <th>Chỉ số</th>
                  {compareData.products.map((p, idx) => (
                    <th key={idx}>
                      {p.platform === 'shopee' ? `🛒 Sản phẩm ${idx + 1}` : `${p.platform} ${idx + 1}`}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td><strong>Tổng đánh giá</strong></td>
                  {compareData.products.map((p, idx) => (
                    <td key={idx}>{p.total_reviews}</td>
                  ))}
                </tr>
                <tr>
                  <td><strong>Đánh giá TB</strong></td>
                  {compareData.products.map((p, idx) => (
                    <td key={idx}>
                      <span className="badge-modern badge-success">
                        {p.avg_rating.toFixed(2)} ⭐
                      </span>
                    </td>
                  ))}
                </tr>
                <tr>
                  <td><strong>Tích cực</strong></td>
                  {compareData.products.map((p, idx) => (
                    <td key={idx}>
                      {p.sentiment_counts.positive} ({p.sentiment_percentages.positive.toFixed(1)}%)
                    </td>
                  ))}
                </tr>
                <tr>
                  <td><strong>Tiêu cực</strong></td>
                  {compareData.products.map((p, idx) => (
                    <td key={idx}>
                      {p.sentiment_counts.negative} ({p.sentiment_percentages.negative.toFixed(1)}%)
                    </td>
                  ))}
                </tr>
                <tr>
                  <td><strong>Trung tính</strong></td>
                  {compareData.products.map((p, idx) => (
                    <td key={idx}>
                      {p.sentiment_counts.neutral} ({p.sentiment_percentages.neutral.toFixed(1)}%)
                    </td>
                  ))}
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Empty State */}
      {!currentData && !loading && (
        <div className="section-card">
          <div className="empty-state">
            <span className="empty-icon">{currentPlatform.icon}</span>
            <h3>Bắt Đầu Phân Tích</h3>
            <p>
              {platform === 'shopee' 
                ? 'Nhập URL sản phẩm Shopee ở trên để bắt đầu phân tích'
                : `Nhập từ khóa hoặc identifier để phân tích dữ liệu từ ${currentPlatform.label}`
              }
            </p>
          </div>
        </div>
      )}
    </div>
  )
}
