import React, { useState, useEffect, useMemo, useCallback } from 'react'
import { compareProducts } from '../api'
import { validateShopeeURL } from '../utils/validation'
import { Bar, Doughnut, Line, Radar } from 'react-chartjs-2'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  ArcElement,
  PointElement,
  LineElement,
  RadialLinearScale,
  Title,
  Tooltip,
  Legend,
  Filler
} from 'chart.js'
import { useToast } from '../components/Toast'
import StatCard from '../components/StatCard'
import Skeleton from '../components/Skeleton'

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  ArcElement,
  PointElement,
  LineElement,
  RadialLinearScale,
  Title,
  Tooltip,
  Legend,
  Filler
)

export default function ProductComparison() {
  const [urls, setUrls] = useState(['', ''])
  const [comparison, setComparison] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [limit, setLimit] = useState(500)
  const [progress, setProgress] = useState({}) // Track progress per product
  const [viewMode, setViewMode] = useState('overview') // 'overview', 'detailed', 'charts'
  const [sortBy, setSortBy] = useState('rating') // 'rating', 'reviews', 'sentiment'
  const [highlightDifferences, setHighlightDifferences] = useState(true)
  const { showToast } = useToast()

  const addUrlField = () => {
    if (urls.length < 5) {
      setUrls([...urls, ''])
    } else {
      showToast('Tối đa 5 sản phẩm có thể so sánh', 'warning')
    }
  }

  const removeUrlField = (index) => {
    if (urls.length > 2) {
      setUrls(urls.filter((_, i) => i !== index))
    } else {
      showToast('Cần ít nhất 2 sản phẩm để so sánh', 'warning')
    }
  }

  const updateUrl = (index, value) => {
    const newUrls = [...urls]
    newUrls[index] = value
    setUrls(newUrls)
  }

  const handleCompare = async () => {
    const validUrls = urls.filter(url => url.trim())
    
    if (validUrls.length < 2) {
      showToast('Vui lòng nhập ít nhất 2 URL sản phẩm', 'error')
      return
    }

    // Validate all URLs
    for (const url of validUrls) {
      if (!validateShopeeURL(url)) {
        showToast(`URL không hợp lệ: ${url}`, 'error')
        return
      }
    }

    setLoading(true)
    setError(null)
    setProgress({})
    setComparison(null)

    try {
      // Simulate progress tracking (in real app, this would come from backend via WebSocket/SSE)
      validUrls.forEach((url, idx) => {
        setTimeout(() => {
          setProgress(prev => ({ ...prev, [idx]: { status: 'crawling', progress: 0 } }))
        }, idx * 500)
      })

      const result = await compareProducts(validUrls, limit)
      
      // Mark all as complete
      validUrls.forEach((_, idx) => {
        setProgress(prev => ({ ...prev, [idx]: { status: 'complete', progress: 100 } }))
      })
      
      setComparison(result)
      showToast('So sánh thành công!', 'success')
    } catch (e) {
      console.error('Comparison error:', e)
      setError(e.response?.data?.detail || e.message || 'Lỗi khi so sánh sản phẩm')
      showToast('Lỗi khi so sánh sản phẩm', 'error')
      // Mark all as failed
      validUrls.forEach((_, idx) => {
        setProgress(prev => ({ ...prev, [idx]: { status: 'error', progress: 0 } }))
      })
    } finally {
      setLoading(false)
    }
  }

  // Export functions
  const exportToJSON = () => {
    if (!comparison) return
    const dataStr = JSON.stringify(comparison, null, 2)
    const dataBlob = new Blob([dataStr], { type: 'application/json' })
    const url = URL.createObjectURL(dataBlob)
    const link = document.createElement('a')
    link.href = url
    link.download = `product-comparison-${Date.now()}.json`
    link.click()
    showToast('Đã xuất file JSON', 'success')
  }

  const exportToCSV = () => {
    if (!comparison) return
    const products = comparison.products || []
    const headers = ['Sản phẩm', 'Rating', 'Tổng reviews', 'Tích cực %', 'Tiêu cực %', 'Trung tính %', 'Score']
    const rows = products.map(p => [
      p.product?.product_url || 'N/A',
      p.product?.avg_rating || 0,
      p.product?.total_reviews || 0,
      p.product?.sentiment_percentages?.positive || 0,
      p.product?.sentiment_percentages?.negative || 0,
      p.product?.sentiment_percentages?.neutral || 0,
      p.recommendation?.overall_score || 0
    ])
    const csv = [headers, ...rows].map(row => row.join(',')).join('\n')
    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' })
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `product-comparison-${Date.now()}.csv`
    link.click()
    showToast('Đã xuất file CSV', 'success')
  }

  const shareComparison = () => {
    if (!comparison) return
    const shareData = {
      title: 'So sánh sản phẩm',
      text: `Đã so sánh ${comparison.comparison?.total_compared || 0} sản phẩm`,
      url: window.location.href
    }
    if (navigator.share) {
      navigator.share(shareData).catch(() => {
        // Fallback to clipboard
        navigator.clipboard.writeText(window.location.href)
        showToast('Đã copy link vào clipboard', 'success')
      })
    } else {
      navigator.clipboard.writeText(window.location.href)
      showToast('Đã copy link vào clipboard', 'success')
    }
  }

  // Prepare sorted products
  const sortedProducts = useMemo(() => {
    if (!comparison?.products) return []
    const products = [...comparison.products]
    return products.sort((a, b) => {
      switch (sortBy) {
        case 'rating':
          return (b.product?.avg_rating || 0) - (a.product?.avg_rating || 0)
        case 'reviews':
          return (b.product?.total_reviews || 0) - (a.product?.total_reviews || 0)
        case 'sentiment':
          return (b.product?.sentiment_percentages?.positive || 0) - (a.product?.sentiment_percentages?.positive || 0)
        default:
          return 0
      }
    })
  }, [comparison, sortBy])

  // Calculate comparison metrics
  const comparisonMetrics = useMemo(() => {
    if (!comparison?.products) return null
    
    const products = comparison.products
    const ratings = products.map(p => p.product?.avg_rating || 0).filter(r => r > 0)
    const reviews = products.map(p => p.product?.total_reviews || 0)
    const positivePercents = products.map(p => p.product?.sentiment_percentages?.positive || 0)
    
    return {
      avgRating: ratings.length ? (ratings.reduce((a, b) => a + b, 0) / ratings.length).toFixed(2) : 0,
      totalReviews: reviews.reduce((a, b) => a + b, 0),
      avgPositivePercent: positivePercents.length ? (positivePercents.reduce((a, b) => a + b, 0) / positivePercents.length).toFixed(2) : 0,
      bestRating: Math.max(...ratings, 0).toFixed(2),
      worstRating: Math.min(...ratings, 0).toFixed(2),
      ratingSpread: (Math.max(...ratings, 0) - Math.min(...ratings, 0)).toFixed(2)
    }
  }, [comparison])

  // Chart data
  const ratingData = comparison ? {
    labels: sortedProducts.map(p => {
      const name = p.product?.product_url || 'Sản phẩm'
      return name.length > 40 ? name.substring(0, 40) + '...' : name
    }),
    datasets: [{
      label: 'Đánh giá trung bình',
      data: sortedProducts.map(p => p.product?.avg_rating || 0),
      backgroundColor: ['#339AF0', '#2F9E44', '#EE4D2D', '#FFD43B', '#9775FA'].slice(0, sortedProducts.length),
      borderRadius: 8
    }]
  } : null

  const sentimentData = comparison ? {
    labels: ['Tích cực', 'Tiêu cực', 'Trung tính'],
    datasets: sortedProducts.map((p, idx) => ({
      label: `Sản phẩm ${idx + 1}`,
      data: [
        p.product?.sentiment_percentages?.positive || 0,
        p.product?.sentiment_percentages?.negative || 0,
        p.product?.sentiment_percentages?.neutral || 0
      ],
      backgroundColor: ['#2F9E44', '#E03131', '#64748b']
    }))
  } : null

  const radarData = comparison ? {
    labels: ['Rating', 'Reviews', 'Tích cực %', 'Trung tính %', 'Media %'],
    datasets: sortedProducts.map((p, idx) => {
      const colors = ['#339AF0', '#2F9E44', '#EE4D2D', '#FFD43B', '#9775FA']
      return {
        label: `Sản phẩm ${idx + 1}`,
        data: [
          ((p.product?.avg_rating || 0) / 5) * 100,
          Math.min(((p.product?.total_reviews || 0) / 1000) * 100, 100),
          p.product?.sentiment_percentages?.positive || 0,
          p.product?.sentiment_percentages?.neutral || 0,
          ((p.product?.reviews_with_media || 0) / (p.product?.total_reviews || 1)) * 100
        ],
        backgroundColor: colors[idx % colors.length] + '40',
        borderColor: colors[idx % colors.length],
        borderWidth: 2,
        pointBackgroundColor: colors[idx % colors.length],
        pointBorderColor: '#fff',
        pointHoverBackgroundColor: '#fff',
        pointHoverBorderColor: colors[idx % colors.length]
      }
    })
  } : null

  const ratingDistributionData = comparison ? {
    labels: ['1 sao', '2 sao', '3 sao', '4 sao', '5 sao'],
    datasets: sortedProducts.map((p, idx) => {
      const dist = p.product?.rating_distribution || {}
      return {
        label: `Sản phẩm ${idx + 1}`,
        data: [dist[1] || 0, dist[2] || 0, dist[3] || 0, dist[4] || 0, dist[5] || 0],
        backgroundColor: ['#E03131', '#FF6B6B', '#FFD43B', '#51CF66', '#2F9E44'][idx % 5] + '80',
        borderColor: ['#E03131', '#FF6B6B', '#FFD43B', '#51CF66', '#2F9E44'][idx % 5],
        borderWidth: 1
      }
    })
  } : null

  // Get best/worst values for highlighting
  const getBestValue = useCallback((key, getter) => {
    if (!comparison?.products) return null
    const values = comparison.products.map(p => getter(p))
    return Math.max(...values)
  }, [comparison])

  const getWorstValue = useCallback((key, getter) => {
    if (!comparison?.products) return null
    const values = comparison.products.map(p => getter(p))
    return Math.min(...values)
  }, [comparison])

  const isBest = useCallback((value, getter) => {
    if (!highlightDifferences) return false
    return value === getBestValue('', getter)
  }, [highlightDifferences, getBestValue])

  const isWorst = useCallback((value, getter) => {
    if (!highlightDifferences) return false
    return value === getWorstValue('', getter)
  }, [highlightDifferences, getWorstValue])

  return (
    <div className="product-comparison-page">
      <div className="comparison-header card-modern">
        <div className="header-content">
          <div>
            <h1>⚖️ So Sánh Sản Phẩm</h1>
            <p>Nhập 2-5 URL sản phẩm Shopee để so sánh side-by-side với phân tích chi tiết</p>
          </div>
          {comparison && (
            <div className="header-actions">
              <button className="btn-icon" onClick={exportToJSON} title="Xuất JSON">
                📥 JSON
              </button>
              <button className="btn-icon" onClick={exportToCSV} title="Xuất CSV">
                📊 CSV
              </button>
              <button className="btn-icon" onClick={shareComparison} title="Chia sẻ">
                🔗 Share
              </button>
            </div>
          )}
        </div>
      </div>

      <div className="comparison-input-section card-modern">
        <h3>Nhập URL Sản Phẩm</h3>
        
        <div className="limit-selector" style={{ marginBottom: '20px' }}>
          <label htmlFor="review-limit" style={{ display: 'block', marginBottom: '8px', fontWeight: 500 }}>
            Số lượng reviews mỗi sản phẩm:
          </label>
          <input
            type="number"
            id="review-limit"
            min="50"
            max="5000"
            step="50"
            value={limit}
            onChange={(e) => {
              const value = Number(e.target.value)
              if (value >= 50 && value <= 5000) {
                setLimit(value)
              }
            }}
            disabled={loading}
            className="form-input"
            style={{ width: '200px' }}
            placeholder="Nhập số lượng reviews"
          />
          <p style={{ fontSize: '12px', color: '#666', marginTop: '4px' }}>
            Nhập số lượng reviews (50-5000). Số lượng càng nhiều, thời gian crawl càng lâu
          </p>
        </div>
        
        {urls.map((url, index) => (
          <div key={index} className="url-input-group">
            <label>Sản phẩm {index + 1}</label>
            <div className="url-input-wrapper">
              <input
                type="text"
                className="form-input"
                placeholder="https://shopee.vn/..."
                value={url}
                onChange={(e) => updateUrl(index, e.target.value)}
                disabled={loading}
              />
              {urls.length > 2 && (
                <button
                  className="btn-remove-url"
                  onClick={() => removeUrlField(index)}
                  disabled={loading}
                >
                  ✕
                </button>
              )}
            </div>
            {progress[index] && (
              <div className="progress-bar">
                <div 
                  className={`progress-fill ${progress[index].status}`}
                  style={{ width: `${progress[index].progress}%` }}
                />
                <span className="progress-text">
                  {progress[index].status === 'crawling' && 'Đang crawl...'}
                  {progress[index].status === 'complete' && '✓ Hoàn thành'}
                  {progress[index].status === 'error' && '✗ Lỗi'}
                </span>
              </div>
            )}
          </div>
        ))}
        
        <div className="comparison-actions">
          {urls.length < 5 && (
            <button
              className="btn-secondary"
              onClick={addUrlField}
              disabled={loading}
            >
              + Thêm sản phẩm
            </button>
          )}
          <button
            className="btn-primary"
            onClick={handleCompare}
            disabled={loading}
          >
            {loading ? 'Đang so sánh...' : '🔍 So Sánh'}
          </button>
        </div>
      </div>

      {loading && (
        <div className="comparison-loading card-modern">
          <Skeleton count={3} height={100} />
        </div>
      )}

      {error && (
        <div className="alert-modern alert-error">
          <span className="alert-icon">❌</span>
          <div className="alert-content">
            <strong>Lỗi</strong>
            <p>{error}</p>
          </div>
        </div>
      )}

      {comparison && !loading && (
        <div className="comparison-results">
          {/* View Mode Tabs */}
          <div className="view-mode-tabs">
            <button 
              className={viewMode === 'overview' ? 'active' : ''}
              onClick={() => setViewMode('overview')}
            >
              📊 Tổng Quan
            </button>
            <button 
              className={viewMode === 'detailed' ? 'active' : ''}
              onClick={() => setViewMode('detailed')}
            >
              📋 Chi Tiết
            </button>
            <button 
              className={viewMode === 'charts' ? 'active' : ''}
              onClick={() => setViewMode('charts')}
            >
              📈 Biểu Đồ
            </button>
          </div>

          {/* Comparison Metrics Summary */}
          {comparisonMetrics && (
            <div className="comparison-metrics card-modern">
              <h3>📈 Thống Kê So Sánh</h3>
              <div className="metrics-grid">
                <div className="metric-item">
                  <span className="metric-label">Rating TB</span>
                  <span className="metric-value">{comparisonMetrics.avgRating}</span>
                </div>
                <div className="metric-item">
                  <span className="metric-label">Tổng Reviews</span>
                  <span className="metric-value">{comparisonMetrics.totalReviews.toLocaleString()}</span>
                </div>
                <div className="metric-item">
                  <span className="metric-label">Tích cực TB</span>
                  <span className="metric-value">{comparisonMetrics.avgPositivePercent}%</span>
                </div>
                <div className="metric-item">
                  <span className="metric-label">Chênh lệch Rating</span>
                  <span className="metric-value">{comparisonMetrics.ratingSpread}</span>
                </div>
              </div>
            </div>
          )}

          {/* Overview Mode */}
          {viewMode === 'overview' && (
            <>
              <div className="comparison-summary card-modern">
                <div className="summary-header">
                  <h3>📊 Tổng Quan So Sánh</h3>
                  <div className="sort-controls">
                    <label>Sắp xếp:</label>
                    <select value={sortBy} onChange={(e) => setSortBy(e.target.value)}>
                      <option value="rating">Theo Rating</option>
                      <option value="reviews">Theo Số Reviews</option>
                      <option value="sentiment">Theo Sentiment</option>
                    </select>
                    <label style={{ marginLeft: '16px' }}>
                      <input 
                        type="checkbox" 
                        checked={highlightDifferences}
                        onChange={(e) => setHighlightDifferences(e.target.checked)}
                      />
                      Highlight khác biệt
                    </label>
                  </div>
                </div>
                <div className="stats-grid-modern">
                  {sortedProducts.map((item, idx) => {
                    const product = item.product || {}
                    const rating = product.avg_rating || 0
                    const reviews = product.total_reviews || 0
                    const positive = product.sentiment_percentages?.positive || 0
                    const score = item.recommendation?.overall_score || 0
                    
                    return (
                      <StatCard
                        key={idx}
                        title={`Sản phẩm ${idx + 1}`}
                        value={rating.toFixed(1)}
                        subtitle={`${reviews.toLocaleString()} đánh giá • ${positive.toFixed(1)}% tích cực`}
                        icon="⭐"
                        variant={idx % 2 === 0 ? 'primary' : 'success'}
                        extra={
                          <div className="stat-extra">
                            <div className="score-badge">Score: {score.toFixed(1)}</div>
                            {comparison.comparison?.best_product?.url === product.product_url && (
                              <div className="best-badge">🏆 Tốt nhất</div>
                            )}
                          </div>
                        }
                      />
                    )
                  })}
                </div>
              </div>

              {ratingData && (
                <div className="comparison-chart card-modern">
                  <h3>📊 So Sánh Đánh Giá</h3>
                  <div style={{ height: '300px', position: 'relative' }}>
                    <Bar
                      data={ratingData}
                      options={{
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                          legend: { display: false },
                          tooltip: {
                            callbacks: {
                              label: (context) => `${context.parsed.y.toFixed(2)} sao`
                            }
                          }
                        },
                        scales: {
                          y: {
                            beginAtZero: true,
                            max: 5,
                            ticks: { stepSize: 0.5 }
                          }
                        }
                      }}
                    />
                  </div>
                </div>
              )}

              {comparison.comparison?.best_product && (
                <div className="best-product-card card-modern">
                  <h3>🏆 Sản Phẩm Tốt Nhất</h3>
                  <div className="best-product-content">
                    <div className="best-product-score">
                      <div className="score-circle">
                        <span className="score-value">
                          {comparison.comparison.best_product.score?.toFixed(1) || 'N/A'}
                        </span>
                        <span className="score-label">Score</span>
                      </div>
                    </div>
                    <div className="best-product-details">
                      <p><strong>URL:</strong> {comparison.comparison.best_product.url}</p>
                      <p><strong>Đánh giá:</strong> {comparison.comparison.best_product.recommendation}</p>
                    </div>
                  </div>
                </div>
              )}
            </>
          )}

          {/* Detailed Mode - Comparison Table */}
          {viewMode === 'detailed' && (
            <div className="comparison-table-container card-modern">
              <h3>📋 Bảng So Sánh Chi Tiết</h3>
              <div className="comparison-table-wrapper">
                <table className="comparison-table">
                  <thead>
                    <tr>
                      <th>Tiêu chí</th>
                      {sortedProducts.map((_, idx) => (
                        <th key={idx}>Sản phẩm {idx + 1}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    <tr>
                      <td><strong>URL</strong></td>
                      {sortedProducts.map((item, idx) => (
                        <td key={idx} className="url-cell">
                          <a href={item.product?.product_url} target="_blank" rel="noopener noreferrer">
                            {item.product?.product_url || 'N/A'}
                          </a>
                        </td>
                      ))}
                    </tr>
                    <tr>
                      <td><strong>Rating TB</strong></td>
                      {sortedProducts.map((item, idx) => {
                        const rating = item.product?.avg_rating || 0
                        const isBestRating = isBest(rating, p => p.product?.avg_rating || 0)
                        const isWorstRating = isWorst(rating, p => p.product?.avg_rating || 0)
                        return (
                          <td 
                            key={idx}
                            className={`${isBestRating ? 'best-value' : ''} ${isWorstRating ? 'worst-value' : ''}`}
                          >
                            {rating.toFixed(2)} ⭐
                          </td>
                        )
                      })}
                    </tr>
                    <tr>
                      <td><strong>Tổng Reviews</strong></td>
                      {sortedProducts.map((item, idx) => {
                        const reviews = item.product?.total_reviews || 0
                        const isBestReviews = isBest(reviews, p => p.product?.total_reviews || 0)
                        return (
                          <td 
                            key={idx}
                            className={isBestReviews ? 'best-value' : ''}
                          >
                            {reviews.toLocaleString()}
                          </td>
                        )
                      })}
                    </tr>
                    <tr>
                      <td><strong>Tích cực %</strong></td>
                      {sortedProducts.map((item, idx) => {
                        const positive = item.product?.sentiment_percentages?.positive || 0
                        const isBestPositive = isBest(positive, p => p.product?.sentiment_percentages?.positive || 0)
                        return (
                          <td 
                            key={idx}
                            className={isBestPositive ? 'best-value' : ''}
                          >
                            {positive.toFixed(2)}%
                          </td>
                        )
                      })}
                    </tr>
                    <tr>
                      <td><strong>Tiêu cực %</strong></td>
                      {sortedProducts.map((item, idx) => {
                        const negative = item.product?.sentiment_percentages?.negative || 0
                        const isWorstNegative = isWorst(negative, p => p.product?.sentiment_percentages?.negative || 0)
                        return (
                          <td 
                            key={idx}
                            className={isWorstNegative ? 'worst-value' : ''}
                          >
                            {negative.toFixed(2)}%
                          </td>
                        )
                      })}
                    </tr>
                    <tr>
                      <td><strong>Trung tính %</strong></td>
                      {sortedProducts.map((item, idx) => (
                        <td key={idx}>{item.product?.sentiment_percentages?.neutral?.toFixed(2) || 0}%</td>
                      ))}
                    </tr>
                    <tr>
                      <td><strong>Reviews có Media</strong></td>
                      {sortedProducts.map((item, idx) => (
                        <td key={idx}>
                          {item.product?.reviews_with_media || 0} 
                          ({((item.product?.reviews_with_media || 0) / (item.product?.total_reviews || 1) * 100).toFixed(1)}%)
                        </td>
                      ))}
                    </tr>
                    <tr>
                      <td><strong>Overall Score</strong></td>
                      {sortedProducts.map((item, idx) => {
                        const score = item.recommendation?.overall_score || 0
                        const isBestScore = isBest(score, p => p.recommendation?.overall_score || 0)
                        return (
                          <td 
                            key={idx}
                            className={isBestScore ? 'best-value' : ''}
                          >
                            {score.toFixed(2)}
                          </td>
                        )
                      })}
                    </tr>
                    <tr>
                      <td><strong>Đánh giá</strong></td>
                      {sortedProducts.map((item, idx) => (
                        <td key={idx} className="recommendation-cell">
                          {item.recommendation?.recommendation?.verdict || 'N/A'}
                        </td>
                      ))}
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {/* Charts Mode */}
          {viewMode === 'charts' && (
            <div className="charts-container">
              {radarData && (
                <div className="comparison-chart card-modern">
                  <h3>📊 Radar Chart - So Sánh Đa Chiều</h3>
                  <div style={{ height: '400px', position: 'relative' }}>
                    <Radar
                      data={radarData}
                      options={{
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                          legend: { position: 'top' },
                          tooltip: { mode: 'index', intersect: false }
                        },
                        scales: {
                          r: {
                            beginAtZero: true,
                            max: 100,
                            ticks: { stepSize: 20 }
                          }
                        }
                      }}
                    />
                  </div>
                </div>
              )}

              {sentimentData && (
                <div className="comparison-chart card-modern">
                  <h3>📊 Phân Bố Sentiment</h3>
                  <div style={{ height: '300px', position: 'relative' }}>
                    <Bar
                      data={sentimentData}
                      options={{
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                          legend: { position: 'top' },
                          tooltip: { mode: 'index', intersect: false }
                        },
                        scales: {
                          x: { stacked: true },
                          y: { 
                            stacked: true,
                            beginAtZero: true,
                            max: 100
                          }
                        }
                      }}
                    />
                  </div>
                </div>
              )}

              {ratingDistributionData && (
                <div className="comparison-chart card-modern">
                  <h3>📊 Phân Bố Rating</h3>
                  <div style={{ height: '300px', position: 'relative' }}>
                    <Bar
                      data={ratingDistributionData}
                      options={{
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                          legend: { position: 'top' },
                          tooltip: { mode: 'index', intersect: false }
                        },
                        scales: {
                          x: { stacked: false },
                          y: { beginAtZero: true }
                        }
                      }}
                    />
                  </div>
                </div>
              )}
            </div>
          )}

          {/* Recommendations */}
          {comparison.products?.map((item, idx) => item.recommendation && (
            <div key={idx} className="comparison-recommendation card-modern">
              <h3>💡 Đánh Giá Sản Phẩm {idx + 1}</h3>
              <div className="recommendation-content">
                <p className="recommendation-text">
                  <strong>Verdict:</strong> {item.recommendation.recommendation?.verdict || 'N/A'}
                </p>
                <p className="recommendation-text">
                  <strong>Confidence:</strong> {item.recommendation.confidence?.toFixed(2) || 'N/A'}%
                </p>
                {item.recommendation.recommendation?.reasoning && (
                  <p className="recommendation-text">
                    <strong>Lý do:</strong> {item.recommendation.recommendation.reasoning}
                  </p>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
