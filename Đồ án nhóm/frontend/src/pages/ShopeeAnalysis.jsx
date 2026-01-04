import React, { useState, useMemo, useEffect } from 'react'
import axios from 'axios'
import { Bar, Doughnut, Line } from 'react-chartjs-2'
import { useToast } from '../components/Toast'
import { validateShopeeURL } from '../utils/validation'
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
import { shopeeAnalyze, getShopeeComments, getShopeeImages } from '../api'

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

export default function ShopeeAnalysis() {
  const [productUrl, setProductUrl] = useState('')
  const [loading, setLoading] = useState(false)
  const [data, setData] = useState(null)
  const [error, setError] = useState(null)
  const [limit, setLimit] = useState(500)
  const [showComments, setShowComments] = useState(false)
  const [showImages, setShowImages] = useState(false)
  const [comments, setComments] = useState(null)
  const [images, setImages] = useState(null)
  // Removed loadingComments and loadingImages - no longer needed since we use data.items directly
  const [selectedReview, setSelectedReview] = useState(null)
  const [showReviewModal, setShowReviewModal] = useState(false)
  
  // Filter & Search states
  const [filterRating, setFilterRating] = useState('all')
  const [filterSentiment, setFilterSentiment] = useState('all')
  const [filterHasMedia, setFilterHasMedia] = useState('all')
  const [searchText, setSearchText] = useState('')
  const [sortBy, setSortBy] = useState('date') // 'date', 'rating', 'sentiment', 'score'
  const [sortOrder, setSortOrder] = useState('desc') // 'asc', 'desc'
  const [viewMode, setViewMode] = useState('cards') // 'cards', 'table', 'compact'
  
  // Pagination
  const [currentPage, setCurrentPage] = useState(1)
  const reviewsPerPage = 20
  
  const { showToast } = useToast()

  const handleAnalyze = async () => {
    if (!productUrl.trim()) {
      setError('Vui lòng nhập URL sản phẩm Shopee')
      showToast('Vui lòng nhập URL sản phẩm Shopee', 'warning')
      return
    }

    // Validate Shopee URL
    if (!validateShopeeURL(productUrl)) {
      const errorMsg = 'URL không hợp lệ. Vui lòng nhập URL sản phẩm Shopee'
      setError(errorMsg)
      showToast(errorMsg, 'error')
      return
    }

    setLoading(true)
    setError(null)
    setData(null)

    try {
      const result = await shopeeAnalyze(productUrl, limit, 'phobert')
      setData(result)
    } catch (e) {
      console.error('Analysis error:', e)
      const errorMsg = e.response?.data?.detail || e.message || 'Lỗi khi phân tích sản phẩm'
      setError(errorMsg)
      showToast(errorMsg, 'error', 5000)
    } finally {
      setLoading(false)
    }
  }

  // Export functions
  const downloadReportJSON = () => {
    if (!data) {
      showToast('Không có dữ liệu để tải xuống', 'warning')
      return
    }

    try {
      const report = {
        product_url: data.product_url,
        shop_id: data.shop_id,
        item_id: data.item_id,
        analysis_date: new Date().toISOString(),
        summary: {
          total_reviews: data.total_reviews,
          reviews_with_comments: data.reviews_with_comments,
          reviews_with_media: data.reviews_with_media,
          avg_rating: data.avg_rating,
          sentiment_counts: data.sentiment_counts,
          sentiment_percentages: data.sentiment_percentages
        },
        rating_distribution: data.rating_distribution,
        sentiment_by_rating: data.sentiment_by_rating,
        top_reviews: data.items?.slice(0, 50)
      }

      const blob = new Blob([JSON.stringify(report, null, 2)], { type: 'application/json' })
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `shopee_analysis_${data.item_id}_${Date.now()}.json`
      a.click()
      URL.revokeObjectURL(url)
      showToast('Đã tải xuống báo cáo JSON thành công!', 'success')
    } catch (e) {
      showToast('Lỗi khi tải xuống: ' + e.message, 'error')
    }
  }

  const downloadReportCSV = () => {
    if (!data || !data.items) {
      showToast('Không có dữ liệu để tải xuống', 'warning')
      return
    }

    try {
      const headers = ['STT', 'Username', 'Rating', 'Comment', 'Sentiment', 'Score', 'Has Images', 'Has Videos', 'Date']
      const rows = data.items.map((item, idx) => [
        idx + 1,
        item.username || 'Anonymous',
        item.rating || 0,
        `"${(item.text || '').replace(/"/g, '""')}"`,
        item.sentiment_label || 'N/A',
        (item.sentiment_score || 0).toFixed(3),
        item.has_images ? 'Yes' : 'No',
        item.has_videos ? 'Yes' : 'No',
        item.created_time ? new Date(item.created_time).toLocaleDateString('vi-VN') : 'N/A'
      ])
      
      const csv = [headers.join(','), ...rows.map(r => r.map(c => `"${String(c).replace(/"/g, '""')}"`).join(','))].join('\n')
      const blob = new Blob(['\ufeff' + csv], { type: 'text/csv;charset=utf-8;' })
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `shopee_reviews_${data.item_id}_${Date.now()}.csv`
      a.click()
      URL.revokeObjectURL(url)
      showToast('Đã tải xuống file CSV thành công!', 'success')
    } catch (e) {
      showToast('Lỗi khi tải xuống CSV: ' + e.message, 'error')
    }
  }

  async function downloadExcel(){
    if(!data) {
      showToast('Không có dữ liệu để tải xuống', 'warning')
      return
    }
    
    try {
      const reportData = {
        product_url: data.product_url,
        shop_id: data.shop_id,
        item_id: data.item_id,
        analysis_date: new Date().toISOString(),
        summary: {
          total_reviews: data.total_reviews,
          reviews_with_comments: data.reviews_with_comments,
          reviews_with_media: data.reviews_with_media,
          avg_rating: data.avg_rating,
          sentiment_counts: data.sentiment_counts,
          sentiment_percentages: data.sentiment_percentages
        },
        rating_distribution: data.rating_distribution,
        sentiment_by_rating: data.sentiment_by_rating,
        items: data.items
      }
      
      const response = await axios.post(`${BASE}/export`, {
        data: reportData,
        format: 'excel',
        filename: `shopee_analysis_${data.item_id}_${Date.now()}.xlsx`
      }, {
        responseType: 'blob'
      })
      
      const url = window.URL.createObjectURL(new Blob([response.data]))
      const link = document.createElement('a')
      link.href = url
      link.setAttribute('download', `shopee_analysis_${data.item_id}_${Date.now()}.xlsx`)
      document.body.appendChild(link)
      link.click()
      link.remove()
      showToast('Đã tải xuống file Excel thành công!', 'success')
    } catch (e) {
      console.error('Export error:', e)
      showToast('Lỗi khi tải xuống Excel. Thử CSV hoặc JSON.', 'error')
    }
  }

  // Copy product URL to clipboard
  const copyProductUrl = () => {
    if (!data?.product_url) return
    navigator.clipboard.writeText(data.product_url)
      .then(() => showToast('Đã sao chép URL vào clipboard!', 'success'))
      .catch(() => showToast('Không thể sao chép URL', 'error'))
  }

  // Share product analysis
  const shareAnalysis = async () => {
    if (!data) return
    
    const shareData = {
      title: 'Phân Tích Sản Phẩm Shopee',
      text: `Xem phân tích chi tiết sản phẩm: ${data.product_url}`,
      url: window.location.href
    }
    
    try {
      if (navigator.share) {
        await navigator.share(shareData)
        showToast('Đã chia sẻ thành công!', 'success')
      } else {
        copyProductUrl()
      }
    } catch (e) {
      if (e.name !== 'AbortError') {
        copyProductUrl()
      }
    }
  }

  // Get top keywords from reviews
  const getTopKeywords = () => {
    if (!data?.items) return []
    
    const wordCount = {}
    data.items.forEach(item => {
      const text = (item.text || '').toLowerCase()
      const words = text.match(/[\wÀ-ỹ]+/g) || []
      words.forEach(word => {
        if (word.length > 3) { // Ignore short words
          wordCount[word] = (wordCount[word] || 0) + 1
        }
      })
    })
    
    return Object.entries(wordCount)
      .sort((a, b) => b[1] - a[1])
      .slice(0, 20)
      .map(([word, count]) => ({ word, count }))
  }

  // Generate actionable insights
  const insights = useMemo(() => {
    if (!data || !data.sentiment_percentages) return []
    
    const insightsList = []
    const negPct = data.sentiment_percentages.negative || 0
    const posPct = data.sentiment_percentages.positive || 0
    const avgRating = data.avg_rating || 0
    
    // Negative sentiment insight
    if (negPct > 30) {
      insightsList.push({
        type: 'warning',
        icon: '⚠️',
        title: 'Tỷ lệ đánh giá tiêu cực cao',
        message: `${negPct.toFixed(1)}% đánh giá tiêu cực. Cần xem xét và cải thiện chất lượng sản phẩm.`,
        action: 'Xem các đánh giá tiêu cực',
        actionFn: () => {
          setFilterSentiment('negative')
          if (!showComments) {
            setShowComments(true)
          }
        }
      })
    }
    
    // Positive sentiment insight
    if (posPct > 70 && avgRating >= 4.5) {
      insightsList.push({
        type: 'success',
        icon: '✅',
        title: 'Sản phẩm được đánh giá tốt',
        message: `${posPct.toFixed(1)}% đánh giá tích cực với ${avgRating.toFixed(1)}/5 sao. Khách hàng hài lòng.`,
        action: 'Xem các đánh giá tích cực',
        actionFn: () => {
          setFilterSentiment('positive')
          if (!showComments) {
            setShowComments(true)
          }
        }
      })
    }
    
    // Low rating insight
    if (avgRating < 3.5) {
      insightsList.push({
        type: 'danger',
        icon: '🚨',
        title: 'Đánh giá trung bình thấp',
        message: `Đánh giá trung bình chỉ ${avgRating.toFixed(1)}/5 sao. Cần cải thiện chất lượng sản phẩm ngay.`,
        action: 'Xem các đánh giá 1-2 sao',
        actionFn: () => {
          setFilterRating('1')
          if (!showComments) {
            setShowComments(true)
          }
        }
      })
    }
    
    // High rating insight
    if (avgRating >= 4.7 && data.rating_distribution[5] > data.total_reviews * 0.6) {
      insightsList.push({
        type: 'success',
        icon: '⭐',
        title: 'Sản phẩm xuất sắc',
        message: `Đánh giá trung bình ${avgRating.toFixed(1)}/5 sao với hơn 60% đánh giá 5 sao. Sản phẩm rất được yêu thích.`,
        action: 'Xem các đánh giá 5 sao',
        actionFn: () => {
          setFilterRating('5')
          if (!showComments) {
            setShowComments(true)
          }
        }
      })
    }
    
    // Media engagement insight
    if (data.reviews_with_media > 0) {
      const mediaPct = (data.reviews_with_media / data.total_reviews) * 100
      if (mediaPct > 50) {
        insightsList.push({
          type: 'info',
          icon: '📷',
          title: 'Tỷ lệ đánh giá có ảnh/video cao',
          message: `${mediaPct.toFixed(1)}% đánh giá có ảnh/video. Khách hàng tích cực chia sẻ trải nghiệm.`,
          action: 'Xem tất cả ảnh',
          actionFn: () => {
            if (!showImages) {
              setShowImages(true)
            }
          }
        })
      }
    }
    
    return insightsList
  }, [data, showComments, showImages])

  // Filter and sort reviews
  const filteredAndSortedReviews = useMemo(() => {
    if (!comments?.comments) return []
    
    let filtered = comments.comments.filter(comment => {
      // Rating filter
      if (filterRating !== 'all' && comment.rating !== parseInt(filterRating)) {
        return false
      }
      
      // Sentiment filter
      if (filterSentiment !== 'all') {
        const sentiment = comment.sentiment_label?.toLowerCase()
        if (sentiment !== filterSentiment) return false
      }
      
      // Media filter
      if (filterHasMedia === 'yes' && !comment.has_media && !comment.has_images && !comment.has_videos) {
        return false
      }
      if (filterHasMedia === 'no' && (comment.has_media || comment.has_images || comment.has_videos)) {
        return false
      }
      
      // Text search
      if (searchText.trim()) {
        const searchLower = searchText.toLowerCase()
        const text = (comment.text || '').toLowerCase()
        const username = (comment.username || '').toLowerCase()
        if (!text.includes(searchLower) && !username.includes(searchLower)) {
          return false
        }
      }
      
      return true
    })
    
    // Sorting
    filtered.sort((a, b) => {
      let aVal, bVal
      
      switch(sortBy) {
        case 'rating':
          aVal = a.rating || 0
          bVal = b.rating || 0
          break
        case 'sentiment':
          aVal = a.sentiment_score || 0
          bVal = b.sentiment_score || 0
          break
        case 'score':
          aVal = a.sentiment_score || 0
          bVal = b.sentiment_score || 0
          break
        default: // date
          aVal = a.created_time ? new Date(a.created_time).getTime() : 0
          bVal = b.created_time ? new Date(b.created_time).getTime() : 0
      }
      
      if(sortOrder === 'asc') {
        return aVal > bVal ? 1 : aVal < bVal ? -1 : 0
      } else {
        return aVal < bVal ? 1 : aVal > bVal ? -1 : 0
      }
    })
    
    return filtered
  }, [comments, filterRating, filterSentiment, filterHasMedia, searchText, sortBy, sortOrder])

  // Pagination
  const totalPages = Math.ceil(filteredAndSortedReviews.length / reviewsPerPage)
  const startIndex = (currentPage - 1) * reviewsPerPage
  const paginatedReviews = filteredAndSortedReviews.slice(startIndex, startIndex + reviewsPerPage)

  // Reset pagination when filters change
  useEffect(() => {
    setCurrentPage(1)
  }, [filterRating, filterSentiment, filterHasMedia, searchText, sortBy, sortOrder])

  // Timeline data for chart
  const getTimelineData = () => {
    if (!data?.items) return null
    
    const timelineMap = {}
    data.items.forEach(item => {
      if (item.created_time) {
        const date = new Date(item.created_time).toISOString().split('T')[0]
        if (!timelineMap[date]) {
          timelineMap[date] = { date, positive: 0, negative: 0, neutral: 0, total: 0 }
        }
        timelineMap[date].total++
        const sentiment = item.sentiment_label?.toLowerCase() || 'neutral'
        if (sentiment === 'positive') timelineMap[date].positive++
        else if (sentiment === 'negative') timelineMap[date].negative++
        else timelineMap[date].neutral++
      }
    })
    
    const timeline = Object.values(timelineMap).sort((a, b) => a.date.localeCompare(b.date))
    return {
      labels: timeline.map(t => new Date(t.date).toLocaleDateString('vi-VN', { month: 'short', day: 'numeric' })),
      datasets: [
        {
          label: 'Tích cực',
          data: timeline.map(t => t.positive),
          borderColor: '#2F9E44',
          backgroundColor: 'rgba(47, 158, 68, 0.1)',
          tension: 0.4
        },
        {
          label: 'Tiêu cực',
          data: timeline.map(t => t.negative),
          borderColor: '#E03131',
          backgroundColor: 'rgba(224, 49, 49, 0.1)',
          tension: 0.4
        },
        {
          label: 'Tổng số',
          data: timeline.map(t => t.total),
          borderColor: '#339AF0',
          backgroundColor: 'rgba(51, 154, 240, 0.1)',
          tension: 0.4
        }
      ]
    }
  }

  // Chart data
  const ratingDistributionData = data ? {
    labels: ['1 sao', '2 sao', '3 sao', '4 sao', '5 sao'],
    datasets: [{
      label: 'Số lượng đánh giá',
      data: [
        data.rating_distribution[1] || 0,
        data.rating_distribution[2] || 0,
        data.rating_distribution[3] || 0,
        data.rating_distribution[4] || 0,
        data.rating_distribution[5] || 0
      ],
      backgroundColor: [
        '#E03131',
        '#FF6B6B',
        '#FFD43B',
        '#51CF66',
        '#2F9E44'
      ]
    }]
  } : null

  const sentimentData = data ? {
    labels: ['Tích cực', 'Tiêu cực', 'Trung tính'],
    datasets: [{
      data: [
        data.sentiment_counts.positive,
        data.sentiment_counts.negative,
        data.sentiment_counts.neutral
      ],
      backgroundColor: ['#2F9E44', '#E03131', '#868E96']
    }]
  } : null

  const sentimentByRatingData = data ? {
    labels: ['1 sao', '2 sao', '3 sao', '4 sao', '5 sao'],
    datasets: [
      {
        label: 'Tích cực',
        data: [
          data.sentiment_by_rating.positive[1] || 0,
          data.sentiment_by_rating.positive[2] || 0,
          data.sentiment_by_rating.positive[3] || 0,
          data.sentiment_by_rating.positive[4] || 0,
          data.sentiment_by_rating.positive[5] || 0
        ],
        backgroundColor: '#2F9E44'
      },
      {
        label: 'Tiêu cực',
        data: [
          data.sentiment_by_rating.negative[1] || 0,
          data.sentiment_by_rating.negative[2] || 0,
          data.sentiment_by_rating.negative[3] || 0,
          data.sentiment_by_rating.negative[4] || 0,
          data.sentiment_by_rating.negative[5] || 0
        ],
        backgroundColor: '#E03131'
      },
      {
        label: 'Trung tính',
        data: [
          data.sentiment_by_rating.neutral[1] || 0,
          data.sentiment_by_rating.neutral[2] || 0,
          data.sentiment_by_rating.neutral[3] || 0,
          data.sentiment_by_rating.neutral[4] || 0,
          data.sentiment_by_rating.neutral[5] || 0
        ],
        backgroundColor: '#868E96'
      }
    ]
  } : null

  return (
    <div className="shopee-analysis-page-modern">
      {/* Header Section */}
      <div className="shopee-header-modern">
        <div className="shopee-header-content">
          <h1 className="shopee-title-modern">
            <span className="shopee-icon">🛒</span>
            Phân Tích Sản Phẩm Shopee
          </h1>
          <p className="shopee-subtitle-modern">
            Phân tích cảm xúc khách hàng từ đánh giá sản phẩm bằng AI PhoBERT
          </p>
        </div>
      </div>

      {/* Input Section */}
      <div className="section-card">
        <div className="section-card-header">
          <h2>🔗 Nhập URL Sản Phẩm</h2>
          <p>Dán link sản phẩm Shopee để bắt đầu phân tích</p>
        </div>

        <div className="form-group">
          <label className="form-label">
            <span className="label-icon">🔗</span>
            URL Sản Phẩm Shopee
          </label>
          <input
            type="text"
            value={productUrl}
            onChange={(e) => setProductUrl(e.target.value)}
            placeholder="https://shopee.vn/product-name-i.123456.7890123"
            className="form-input"
            disabled={loading}
          />
        </div>

        <div className="form-grid">
          <div className="form-group">
            <label className="form-label">
              <span className="label-icon">📊</span>
              Số lượng reviews tối đa
            </label>
            <input
              type="number"
              value={limit}
              onChange={(e) => setLimit(parseInt(e.target.value) || 500)}
              min="50"
              max="1000"
              className="form-input"
              disabled={loading}
            />
          </div>
          <div className="form-group">
            <label className="form-label">&nbsp;</label>
            <button
              onClick={handleAnalyze}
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
                  Phân Tích Ngay
                </>
              )}
            </button>
          </div>
        </div>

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

      {/* Loading State */}
      {loading && (
        <div className="section-card">
          <div className="loading-center">
            <div className="spinner-large-modern"></div>
            <h3>Đang phân tích sản phẩm...</h3>
            <p>Đang thu thập và phân tích đánh giá bằng AI PhoBERT</p>
          </div>
        </div>
      )}

      {/* Results Section */}
      {data && !loading && (
        <div className="results-section-modern">
          {/* Actionable Insights */}
          {insights.length > 0 && (
            <div className="section-card insights-card-modern">
              <div className="section-card-header">
                <h2>💡 Insights & Khuyến Nghị</h2>
                <p>Phát hiện và đề xuất dựa trên kết quả phân tích sản phẩm</p>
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

          {/* Summary Cards */}
          <div className="stats-grid">
            <div className="stat-card-modern">
              <div className="stat-icon" style={{ background: 'linear-gradient(135deg, #339AF0 0%, #1C7ED6 100%)' }}>
                <span>📊</span>
              </div>
              <div className="stat-content">
                <div className="stat-value">{data.total_reviews.toLocaleString()}</div>
                <div className="stat-label">Tổng Đánh Giá</div>
                <div className="stat-sublabel">
                  {data.reviews_with_comments} có bình luận
                </div>
              </div>
            </div>

            <div className="stat-card-modern success">
              <div className="stat-icon" style={{ background: 'linear-gradient(135deg, #2F9E44 0%, #1E7E34 100%)' }}>
                <span>⭐</span>
              </div>
              <div className="stat-content">
                <div className="stat-value">{data.avg_rating?.toFixed(2) || 'N/A'}</div>
                <div className="stat-label">Đánh Giá Trung Bình</div>
                <div className="stat-sublabel">trên 5 sao</div>
              </div>
            </div>

            <div 
              className="stat-card-modern info clickable-stat" 
              onClick={() => {
                if (!showComments) {
                  // Use data.items from analysis result instead of calling API
                  if (data.items && data.items.length > 0) {
                    const commentsWithText = data.items.filter(item => item.text && item.text.trim())
                    setComments({
                      comments: commentsWithText,
                      total_comments: commentsWithText.length
                    })
                    setShowComments(true)
                  } else {
                    showToast('Không có bình luận trong dữ liệu đã phân tích', 'warning')
                  }
                } else {
                  setShowComments(false)
                }
              }}
            >
              <div className="stat-icon" style={{ background: 'linear-gradient(135deg, #868E96 0%, #495057 100%)' }}>
                <span>💬</span>
              </div>
              <div className="stat-content">
                <div className="stat-value">{data.reviews_with_comments}</div>
                <div className="stat-label">Có Bình Luận</div>
                <div className="stat-sublabel">
                  {((data.reviews_with_comments / data.total_reviews) * 100).toFixed(1)}% tổng số
                  {showComments ? ' (Nhấn để đóng)' : ' (Nhấn để xem)'}
                </div>
              </div>
            </div>

            <div 
              className="stat-card-modern warning clickable-stat" 
              onClick={() => {
                if (!showImages) {
                  // Use data.items from analysis result instead of calling API
                  if (data.items && data.items.length > 0) {
                    const itemsWithImages = data.items.filter(item => 
                      (item.has_images && item.image_urls && item.image_urls.length > 0) ||
                      (item.has_videos && item.video_urls && item.video_urls.length > 0)
                    )
                    
                    // Extract all images from items
                    const allImages = []
                    itemsWithImages.forEach(item => {
                      if (item.image_urls && item.image_urls.length > 0) {
                        item.image_urls.forEach(url => {
                          allImages.push({
                            url: url,
                            username: item.username,
                            rating: item.rating,
                            comment: item.text,
                            created_time: item.created_time,
                            review_id: item.id,
                            sentiment_label: item.sentiment_label,
                            sentiment_score: item.sentiment_score
                          })
                        })
                      }
                    })
                    
                    setImages({
                      images: allImages,
                      total_images: allImages.length,
                      total_reviews_with_images: itemsWithImages.length
                    })
                    setShowImages(true)
                  } else {
                    showToast('Không có ảnh trong dữ liệu đã phân tích', 'warning')
                  }
                } else {
                  setShowImages(false)
                }
              }}
            >
              <div className="stat-icon" style={{ background: 'linear-gradient(135deg, #FFD43B 0%, #FCC419 100%)' }}>
                <span>📷</span>
              </div>
              <div className="stat-content">
                <div className="stat-value">{data.reviews_with_media}</div>
                <div className="stat-label">Có Ảnh</div>
                <div className="stat-sublabel">
                  {((data.reviews_with_media / data.total_reviews) * 100).toFixed(1)}% tổng số
                  {showImages ? ' (Nhấn để đóng)' : ' (Nhấn để xem)'}
                </div>
              </div>
            </div>
          </div>

          {/* Sentiment Overview */}
          <div className="section-card">
            <div className="section-card-header">
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', width: '100%' }}>
                <div>
                  <h2>📈 Tổng Quan Cảm Xúc Khách Hàng</h2>
                </div>
                <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
                  <button onClick={downloadReportJSON} className="btn-secondary btn-small" title="Tải JSON">
                    <span>📥</span>
                    JSON
                  </button>
                  <button onClick={downloadReportCSV} className="btn-secondary btn-small" title="Tải CSV">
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
            <div className="sentiment-distribution">
              <div className="sentiment-card positive">
                <div className="sentiment-icon">✅</div>
                <div className="sentiment-content">
                  <div className="sentiment-value">{data.sentiment_counts.positive}</div>
                  <div className="sentiment-label">Tích Cực</div>
                  <div className="sentiment-percentage">
                    {data.sentiment_percentages.positive}%
                  </div>
                </div>
              </div>
              <div className="sentiment-card negative">
                <div className="sentiment-icon">❌</div>
                <div className="sentiment-content">
                  <div className="sentiment-value">{data.sentiment_counts.negative}</div>
                  <div className="sentiment-label">Tiêu Cực</div>
                  <div className="sentiment-percentage">
                    {data.sentiment_percentages.negative}%
                  </div>
                </div>
              </div>
              <div className="sentiment-card neutral">
                <div className="sentiment-icon">➖</div>
                <div className="sentiment-content">
                  <div className="sentiment-value">{data.sentiment_counts.neutral}</div>
                  <div className="sentiment-label">Trung Tính</div>
                  <div className="sentiment-percentage">
                    {data.sentiment_percentages.neutral}%
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* Charts Grid */}
          <div className="charts-section-modern">
            <div className="chart-card-modern">
              <h3>📊 Phân Bố Đánh Giá Sao</h3>
              <div style={{ height: '300px', position: 'relative' }}>
                {ratingDistributionData && (
                  <Bar
                    data={ratingDistributionData}
                    options={{
                      responsive: true,
                      maintainAspectRatio: false,
                      plugins: {
                        legend: { display: false },
                        tooltip: {
                          callbacks: {
                            label: function(context) {
                              const label = context.label || ''
                              const value = context.parsed.y || 0
                              const total = context.dataset.data.reduce((a, b) => a + b, 0)
                              const percentage = total > 0 ? ((value / total) * 100).toFixed(1) : 0
                              return `${label}: ${value} đánh giá (${percentage}%)`
                            }
                          }
                        }
                      }
                    }}
                  />
                )}
              </div>
            </div>

            <div className="chart-card-modern">
              <h3>🎯 Phân Bố Cảm Xúc</h3>
              <div style={{ height: '300px', position: 'relative' }}>
                {sentimentData && (
                  <Doughnut
                    data={sentimentData}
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
                )}
              </div>
            </div>
          </div>

          {/* Sentiment by Rating */}
          <div className="section-card">
            <div className="section-card-header">
              <h2>🔍 Cảm Xúc Theo Từng Mức Đánh Giá</h2>
            </div>
            <div style={{ height: '300px', position: 'relative' }}>
            {sentimentByRatingData && (
              <Bar
                data={sentimentByRatingData}
                options={{
                  responsive: true,
                  maintainAspectRatio: true,
                  scales: {
                    x: { stacked: true },
                    y: { stacked: true }
                  },
                  plugins: {
                    legend: { position: 'top' },
                    tooltip: { enabled: true }
                  }
                }}
              />
            )}
            </div>
          </div>

          {/* Comments Section */}
          {showComments && (
            <div className="section-card">
              <div className="section-card-header">
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', width: '100%', flexWrap: 'wrap', gap: '16px' }}>
                  <div>
                    <h2>💬 Bình Luận Từ Đánh Giá Đã Phân Tích</h2>
                    <p>
                      {filteredAndSortedReviews.length} bình luận sau lọc
                      {comments?.total_comments !== undefined && (
                        <span style={{ marginLeft: '8px', fontSize: '14px', color: 'var(--gray)' }}>
                          (Tổng: {comments.total_comments} bình luận từ {data?.total_reviews || 0} đánh giá đã phân tích)
                        </span>
                      )}
                    </p>
                  </div>
                  <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
                    <button onClick={downloadReportCSV} className="btn-secondary btn-small" title="Tải CSV">
                      📥 CSV
                    </button>
                    <button onClick={() => setShowComments(false)} className="btn-secondary btn-small">
                      <span>✕</span>
                      Đóng
                    </button>
                  </div>
                </div>
              </div>

              {/* Filter & Search Bar */}
              <div className="reviews-filter-section" style={{ marginBottom: '24px', padding: '16px', background: '#f8fafc', borderRadius: '12px' }}>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))', gap: '12px', marginBottom: '12px' }}>
                  <div className="form-group" style={{ margin: 0 }}>
                    <label style={{ fontSize: '12px', marginBottom: '4px', display: 'block' }}>🔍 Tìm kiếm</label>
                    <input
                      type="text"
                      value={searchText}
                      onChange={(e) => setSearchText(e.target.value)}
                      placeholder="Tìm trong comment, username..."
                      className="form-input"
                      style={{ fontSize: '14px', padding: '8px 12px' }}
                    />
                  </div>
                  <div className="form-group" style={{ margin: 0 }}>
                    <label style={{ fontSize: '12px', marginBottom: '4px', display: 'block' }}>⭐ Rating</label>
                    <select
                      value={filterRating}
                      onChange={(e) => setFilterRating(e.target.value)}
                      className="form-input"
                      style={{ fontSize: '14px', padding: '8px 12px' }}
                    >
                      <option value="all">Tất cả</option>
                      <option value="5">5 sao</option>
                      <option value="4">4 sao</option>
                      <option value="3">3 sao</option>
                      <option value="2">2 sao</option>
                      <option value="1">1 sao</option>
                    </select>
                  </div>
                  <div className="form-group" style={{ margin: 0 }}>
                    <label style={{ fontSize: '12px', marginBottom: '4px', display: 'block' }}>😊 Sentiment</label>
                    <select
                      value={filterSentiment}
                      onChange={(e) => setFilterSentiment(e.target.value)}
                      className="form-input"
                      style={{ fontSize: '14px', padding: '8px 12px' }}
                    >
                      <option value="all">Tất cả</option>
                      <option value="positive">✅ Tích cực</option>
                      <option value="negative">❌ Tiêu cực</option>
                      <option value="neutral">⚪ Trung tính</option>
                    </select>
                  </div>
                  <div className="form-group" style={{ margin: 0 }}>
                    <label style={{ fontSize: '12px', marginBottom: '4px', display: 'block' }}>📷 Có Media</label>
                    <select
                      value={filterHasMedia}
                      onChange={(e) => setFilterHasMedia(e.target.value)}
                      className="form-input"
                      style={{ fontSize: '14px', padding: '8px 12px' }}
                    >
                      <option value="all">Tất cả</option>
                      <option value="yes">Có ảnh/video</option>
                      <option value="no">Chỉ text</option>
                    </select>
                  </div>
                  <div className="form-group" style={{ margin: 0 }}>
                    <label style={{ fontSize: '12px', marginBottom: '4px', display: 'block' }}>📊 Sắp xếp</label>
                    <select
                      value={sortBy}
                      onChange={(e) => setSortBy(e.target.value)}
                      className="form-input"
                      style={{ fontSize: '14px', padding: '8px 12px' }}
                    >
                      <option value="date">Ngày</option>
                      <option value="rating">Rating</option>
                      <option value="sentiment">Sentiment</option>
                      <option value="score">Score</option>
                    </select>
                  </div>
                  <div className="form-group" style={{ margin: 0 }}>
                    <label style={{ fontSize: '12px', marginBottom: '4px', display: 'block' }}>🔀 Thứ tự</label>
                    <select
                      value={sortOrder}
                      onChange={(e) => setSortOrder(e.target.value)}
                      className="form-input"
                      style={{ fontSize: '14px', padding: '8px 12px' }}
                    >
                      <option value="desc">Giảm dần</option>
                      <option value="asc">Tăng dần</option>
                    </select>
                  </div>
                </div>
                <div className="filter-results-modern">
                  <div>
                    Hiển thị <strong>{filteredAndSortedReviews.length}</strong> / <strong>{comments?.total_comments || 0}</strong> bình luận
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
              {filteredAndSortedReviews.length > 0 ? (
                <>
                {viewMode === 'table' ? (
                  <div className="table-container">
                    <table className="modern-table">
                      <thead>
                        <tr>
                          <th>Username</th>
                          <th>Rating</th>
                          <th>Comment</th>
                          <th>Sentiment</th>
                          <th>Score</th>
                          <th>Date</th>
                        </tr>
                      </thead>
                      <tbody>
                        {paginatedReviews.map((comment, idx) => (
                          <tr key={comment.id || idx}>
                            <td><strong>{comment.username}</strong></td>
                            <td>{'⭐'.repeat(comment.rating || 0)}</td>
                            <td className="text-cell" title={comment.text}>
                              {(comment.text || '').substring(0, 100)}
                              {(comment.text || '').length > 100 && '...'}
                            </td>
                            <td>
                              <span className={`badge-modern ${
                                comment.sentiment_label === 'POSITIVE' ? 'badge-success' :
                                comment.sentiment_label === 'NEGATIVE' ? 'badge-danger' : 'badge-info'
                              }`}>
                                {comment.sentiment_label === 'POSITIVE' ? '✅ Tích cực' : 
                                 comment.sentiment_label === 'NEGATIVE' ? '❌ Tiêu cực' : 
                                 '⚪ Trung tính'}
                              </span>
                            </td>
                            <td>{((comment.sentiment_score || 0) * 100).toFixed(1)}%</td>
                            <td>
                              {comment.created_time ? new Date(comment.created_time).toLocaleDateString('vi-VN') : 'N/A'}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                ) : (
                  <div className={`comments-list ${viewMode === 'compact' ? 'compact' : ''}`}>
                    {paginatedReviews.map((comment, idx) => (
                    <div 
                      key={comment.id || idx} 
                      className={`comment-item ${comment.is_complaint ? 'complaint' : ''} ${(comment.has_comment || comment.has_media) ? 'clickable-review' : ''}`}
                      onClick={() => {
                        if (comment.has_comment || comment.has_media) {
                          setSelectedReview(comment)
                          setShowReviewModal(true)
                        }
                      }}
                      style={{ cursor: (comment.has_comment || comment.has_media) ? 'pointer' : 'default' }}
                    >
                      <div className="comment-header">
                        <div className="comment-user">
                          <strong>{comment.username}</strong>
                          <span className="comment-rating">
                            {'⭐'.repeat(comment.rating || 0)}
                          </span>
                          {(comment.has_media || comment.has_images || comment.has_videos) && (
                            <span className="media-badge" style={{ marginLeft: '8px', fontSize: '12px' }}>
                              📷 {(comment.has_images ? comment.image_urls?.length || 0 : 0)} ảnh
                              {comment.has_videos && ` 🎥 ${comment.video_urls?.length || 0} video`}
                            </span>
                          )}
                        </div>
                        <div className="comment-meta">
                          {comment.created_time && (
                            <span className="comment-date">
                              {new Date(comment.created_time).toLocaleDateString('vi-VN')}
                            </span>
                          )}
                        </div>
                      </div>
                      <div className="comment-text">{comment.text}</div>
                      <div className="comment-analysis">
                        <span className={`sentiment-badge ${comment.sentiment_label?.toLowerCase()}`}>
                          {comment.sentiment_label === 'POSITIVE' ? '✅ Tích cực' : 
                           comment.sentiment_label === 'NEGATIVE' ? '❌ Tiêu cực' : 
                           '⚪ Trung tính'}
                        </span>
                        {comment.is_complaint && (
                          <span className="complaint-badge">
                            ⚠️ Khiếu nại
                          </span>
                        )}
                        <span className="sentiment-score">
                          Độ tin cậy: {(comment.sentiment_score * 100).toFixed(1)}%
                        </span>
                        {(comment.has_comment || comment.has_media) && (
                          <span className="view-more-hint" style={{ marginLeft: '8px', fontSize: '12px', color: '#339AF0' }}>
                            👆 Nhấn để xem chi tiết
                          </span>
                        )}
                      </div>
                    </div>
                  ))}
                  </div>
                )}

                {/* Pagination */}
                {totalPages > 1 && (
                  <div className="pagination-container" style={{ marginTop: '24px', display: 'flex', justifyContent: 'center', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
                    <button
                      onClick={() => setCurrentPage(p => Math.max(1, p - 1))}
                      disabled={currentPage === 1}
                      className="btn-secondary"
                      style={{ padding: '8px 16px', fontSize: '14px' }}
                    >
                      ← Trước
                    </button>
                    
                    <div style={{ display: 'flex', gap: '4px' }}>
                      {Array.from({ length: Math.min(5, totalPages) }, (_, i) => {
                        let pageNum
                        if (totalPages <= 5) {
                          pageNum = i + 1
                        } else if (currentPage <= 3) {
                          pageNum = i + 1
                        } else if (currentPage >= totalPages - 2) {
                          pageNum = totalPages - 4 + i
                        } else {
                          pageNum = currentPage - 2 + i
                        }
                        
                        return (
                          <button
                            key={pageNum}
                            onClick={() => setCurrentPage(pageNum)}
                            className={currentPage === pageNum ? "btn-primary" : "btn-secondary"}
                            style={{ padding: '8px 12px', fontSize: '14px', minWidth: '40px' }}
                          >
                            {pageNum}
                          </button>
                        )
                      })}
                    </div>
                    
                    <button
                      onClick={() => setCurrentPage(p => Math.min(totalPages, p + 1))}
                      disabled={currentPage === totalPages}
                      className="btn-secondary"
                      style={{ padding: '8px 16px', fontSize: '14px' }}
                    >
                      Sau →
                    </button>
                    
                    <span style={{ fontSize: '14px', color: 'var(--gray)', marginLeft: '8px' }}>
                      Trang {currentPage} / {totalPages}
                    </span>
                  </div>
                )}
                </>
              ) : (
                <div className="empty-content">
                  <p>Không tìm thấy bình luận nào với bộ lọc hiện tại</p>
                  <button 
                    onClick={() => {
                      setFilterRating('all')
                      setFilterSentiment('all')
                      setFilterHasMedia('all')
                      setSearchText('')
                    }}
                    className="btn-secondary"
                    style={{ marginTop: '12px' }}
                  >
                    Xóa bộ lọc
                  </button>
                </div>
              )}
            </div>
          )}

          {/* Images Section */}
          {showImages && (
            <div className="section-card">
              <div className="section-card-header">
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', width: '100%', flexWrap: 'wrap', gap: '16px' }}>
                  <div>
                    <h2>📷 Ảnh Từ Đánh Giá Đã Phân Tích</h2>
                    <p>
                      {images?.total_images || 0} ảnh từ {images?.total_reviews_with_images || 0} đánh giá
                      {data && data.reviews_with_media && (
                        <span style={{ marginLeft: '8px', fontSize: '14px', color: 'var(--gray)' }}>
                          (Tổng: {data.reviews_with_media} đánh giá có ảnh trong {data.total_reviews} đánh giá đã phân tích)
                        </span>
                      )}
                    </p>
                  </div>
                  <button onClick={() => setShowImages(false)} className="btn-secondary btn-small">
                    <span>✕</span>
                    Đóng
                  </button>
                </div>
              </div>
              {images && images.images && images.images.length > 0 ? (
                <>
                  <div className="media-grid" style={{ 
                    display: 'grid', 
                    gridTemplateColumns: 'repeat(auto-fill, minmax(250px, 1fr))', 
                    gap: '16px',
                    marginTop: '20px'
                  }}>
                    {images.images.map((image, idx) => (
                      <div 
                        key={`${image.url}-${idx}`} 
                        className="image-item clickable-review"
                        onClick={() => {
                          // Find the full review from data.items
                          const fullReview = data?.items?.find(item => 
                            item.id === image.review_id || 
                            (item.username === image.username && 
                             item.rating === image.rating &&
                             item.image_urls && 
                             item.image_urls.includes(image.url))
                          ) || {
                            ...image,
                            image_urls: [image.url],
                            has_images: true,
                            has_media: true,
                            text: image.comment
                          }
                          setSelectedReview(fullReview)
                          setShowReviewModal(true)
                        }}
                        style={{ 
                          cursor: 'pointer',
                          background: 'white',
                          borderRadius: '12px',
                          overflow: 'hidden',
                          border: '1px solid var(--border)',
                          transition: 'all 0.3s ease'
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
                        <div style={{ position: 'relative', width: '100%', paddingTop: '100%', background: '#f8fafc' }}>
                          <img 
                            src={image.url} 
                            alt={`Review from ${image.username}`}
                            style={{
                              position: 'absolute',
                              top: 0,
                              left: 0,
                              width: '100%',
                              height: '100%',
                              objectFit: 'cover'
                            }}
                            loading="lazy"
                            onError={(e) => {
                              e.target.src = 'data:image/svg+xml,%3Csvg xmlns="http://www.w3.org/2000/svg" width="200" height="200"%3E%3Crect fill="%23ddd" width="200" height="200"/%3E%3Ctext fill="%23999" font-family="sans-serif" font-size="14" dy="10.5" font-weight="bold" x="50%25" y="50%25" text-anchor="middle"%3ELỗi tải ảnh%3C/text%3E%3C/svg%3E'
                            }}
                          />
                          {image.sentiment_label && (
                            <div style={{
                              position: 'absolute',
                              top: '8px',
                              right: '8px',
                              padding: '4px 8px',
                              borderRadius: '6px',
                              fontSize: '11px',
                              fontWeight: '600',
                              background: image.sentiment_label === 'POSITIVE' ? 'rgba(47, 158, 68, 0.9)' :
                                         image.sentiment_label === 'NEGATIVE' ? 'rgba(224, 49, 49, 0.9)' :
                                         'rgba(134, 142, 150, 0.9)',
                              color: 'white'
                            }}>
                              {image.sentiment_label === 'POSITIVE' ? '✅' :
                               image.sentiment_label === 'NEGATIVE' ? '❌' : '⚪'}
                            </div>
                          )}
                        </div>
                        <div className="image-info" style={{ padding: '12px' }}>
                          <div className="image-user" style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
                            <strong style={{ fontSize: '14px' }}>{image.username || 'Anonymous'}</strong>
                            <span className="image-rating" style={{ fontSize: '12px' }}>
                              {'⭐'.repeat(image.rating || 0)}
                            </span>
                          </div>
                          {image.comment && (
                            <div className="image-comment" style={{ 
                              fontSize: '12px', 
                              color: 'var(--gray)',
                              overflow: 'hidden',
                              textOverflow: 'ellipsis',
                              display: '-webkit-box',
                              WebkitLineClamp: 2,
                              WebkitBoxOrient: 'vertical',
                              marginBottom: '8px'
                            }}>
                              {image.comment}
                            </div>
                          )}
                          {image.created_time && (
                            <div className="image-date" style={{ fontSize: '11px', color: 'var(--gray)' }}>
                              {new Date(image.created_time).toLocaleDateString('vi-VN')}
                            </div>
                          )}
                          <div style={{ marginTop: '8px', fontSize: '11px', color: '#339AF0', fontWeight: '500' }}>
                            👆 Nhấn để xem chi tiết
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                  {images.images.length > 50 && (
                    <div style={{ marginTop: '20px', padding: '16px', background: 'var(--light)', borderRadius: '8px', textAlign: 'center' }}>
                      <p style={{ margin: 0, fontSize: '14px', color: 'var(--gray)' }}>
                        Hiển thị tất cả {images.images.length} ảnh từ {images.total_reviews_with_images} đánh giá đã phân tích
                      </p>
                    </div>
                  )}
                </>
              ) : (
                <div className="empty-content">
                  <p>Không có ảnh nào trong dữ liệu đã phân tích</p>
                  <p style={{ fontSize: '14px', color: 'var(--gray)', marginTop: '8px' }}>
                    Chỉ hiển thị ảnh từ {data?.total_reviews || 0} đánh giá đã được phân tích
                  </p>
                </div>
              )}
            </div>
          )}

          {/* Timeline Chart */}
          {getTimelineData() && (
            <div className="section-card">
              <div className="section-card-header">
                <h2>📈 Phân Tích Theo Thời Gian</h2>
                <p>Xu hướng đánh giá và cảm xúc theo thời gian</p>
              </div>
              <div style={{ height: '350px', position: 'relative' }}>
                <Line
                  data={getTimelineData()}
                  options={{
                    responsive: true,
                    maintainAspectRatio: false,
                    interaction: {
                      mode: 'index',
                      intersect: false
                    },
                    plugins: {
                      legend: { position: 'top' },
                      tooltip: { enabled: true }
                    },
                    scales: {
                      y: {
                        beginAtZero: true,
                        stacked: false
                      }
                    }
                  }}
                />
              </div>
            </div>
          )}

          {/* Top Keywords */}
          {data?.items && data.items.length > 0 && (
            <div className="section-card">
              <div className="section-card-header">
                <h2>🔤 Từ Khóa Nổi Bật</h2>
                <p>Các từ xuất hiện nhiều nhất trong đánh giá</p>
              </div>
              <div className="keywords-container" style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', marginTop: '16px' }}>
                {getTopKeywords().slice(0, 30).map((kw, idx) => (
                  <span
                    key={idx}
                    className="keyword-badge"
                    style={{
                      padding: '6px 12px',
                      background: idx < 10 ? 'linear-gradient(135deg, #339AF0 0%, #1C7ED6 100%)' : '#f8fafc',
                      color: idx < 10 ? 'white' : 'var(--dark)',
                      borderRadius: '20px',
                      fontSize: '13px',
                      fontWeight: idx < 10 ? '600' : '500',
                      border: idx >= 10 ? '1px solid var(--border)' : 'none',
                      display: 'inline-flex',
                      alignItems: 'center',
                      gap: '6px'
                    }}
                  >
                    {kw.word}
                    <span style={{ fontSize: '11px', opacity: 0.8 }}>({kw.count})</span>
                  </span>
                ))}
              </div>
            </div>
          )}

          {/* Quick Actions & Export */}
          <div className="section-card">
            <div className="section-card-header">
              <h2>⚡ Hành Động Nhanh</h2>
            </div>
            <div style={{ display: 'flex', gap: '12px', flexWrap: 'wrap' }}>
              <button onClick={shareAnalysis} className="btn-primary" style={{ fontSize: '14px' }}>
                🔗 Chia sẻ
              </button>
              <button onClick={copyProductUrl} className="btn-secondary" style={{ fontSize: '14px' }}>
                📋 Sao chép URL
              </button>
              <button onClick={downloadReportJSON} className="btn-secondary" style={{ fontSize: '14px' }}>
                📥 Tải JSON
              </button>
              <button onClick={downloadReportCSV} className="btn-secondary" style={{ fontSize: '14px' }}>
                📊 Tải CSV
              </button>
              <button onClick={downloadExcel} className="btn-secondary" style={{ fontSize: '14px' }}>
                📈 Tải Excel
              </button>
            </div>
          </div>

          {/* Product Info */}
          <div className="section-card">
            <div className="section-card-header">
              <h2>ℹ️ Thông Tin Sản Phẩm</h2>
            </div>
            <div className="info-grid-modern">
              <div className="info-item-modern">
                <span className="info-label">Shop ID:</span>
                <span className="info-value">{data.shop_id}</span>
              </div>
              <div className="info-item-modern">
                <span className="info-label">Item ID:</span>
                <span className="info-value">{data.item_id}</span>
              </div>
              <div className="info-item-modern">
                <span className="info-label">Mô hình AI:</span>
                <span className="info-value">{data.engine.toUpperCase()}</span>
              </div>
              <div className="info-item-modern">
                <span className="info-label">Ngày phân tích:</span>
                <span className="info-value">{new Date(data.analysis_date || Date.now()).toLocaleString('vi-VN')}</span>
              </div>
              <div className="info-item-modern" style={{ gridColumn: '1 / -1' }}>
                <span className="info-label">URL:</span>
                <a href={data.product_url} target="_blank" rel="noopener noreferrer" className="info-link-modern">
                  {data.product_url}
                </a>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Empty State */}
      {!data && !loading && (
        <div className="section-card">
          <div className="empty-state">
            <span className="empty-icon">🛒</span>
            <h3>Bắt Đầu Phân Tích Sản Phẩm</h3>
            <p>Nhập URL sản phẩm Shopee ở trên để bắt đầu phân tích cảm xúc khách hàng</p>
          </div>
        </div>
      )}
    </div>
  )
}

