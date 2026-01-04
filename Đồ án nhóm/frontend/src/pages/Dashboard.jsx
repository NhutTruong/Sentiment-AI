import React, {useState, useEffect, useMemo} from 'react'
import axios from 'axios'
import { Line, Bar, Doughnut } from 'react-chartjs-2'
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
  Legend,
  Filler
} from 'chart.js'
import StatCard from '../components/StatCard'
import SentimentChart from '../components/SentimentChart'
import RatingChart from '../components/RatingChart'
import ActionableInsights from '../components/ActionableInsights'
import { getDashboardStats } from '../api'
import { useToast } from '../components/Toast'
import Skeleton from '../components/Skeleton'

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend,
  Filler
)

const BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export default function Dashboard(){
  const [stats, setStats] = useState(null)
  const [timeRange, setTimeRange] = useState('30d')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [refreshing, setRefreshing] = useState(false)
  const { showToast } = useToast()

  useEffect(() => {
    loadStats()
  }, [timeRange])

  async function loadStats(refresh = false){
    if(refresh) {
      setRefreshing(true)
    } else {
      setLoading(true)
    }
    setError(null)
    try{
      // Try to get dashboard stats from history (for logged-in users)
      const token = localStorage.getItem('AUTH_TOKEN')
      if(token) {
        try {
          const days = timeRange === '7d' ? 7 : timeRange === '30d' ? 30 : 90
          const dashboardData = await getDashboardStats(days)
          
          if(dashboardData && dashboardData.overview) {
            // Transform dashboard data to match existing format
            setStats({
              total: dashboardData.overview.total_analyses,
              sentimentCounts: {
                positive: dashboardData.sentiment.positive,
                negative: dashboardData.sentiment.negative,
                neutral: dashboardData.sentiment.neutral
              },
              sentimentPercentages: {
                positive: dashboardData.sentiment.positive_percentage,
                negative: dashboardData.sentiment.negative_percentage,
                neutral: dashboardData.sentiment.neutral_percentage
              },
              by_analysis_type: dashboardData.by_analysis_type,
              by_engine: dashboardData.by_engine,
              dailyData: dashboardData.daily_trend.reduce((acc, item) => {
                acc[item.date] = item.total
                return acc
              }, {}),
              dailyTrend: dashboardData.daily_trend,
              scores: dashboardData.scores,
              overview: dashboardData.overview,
              source: 'history'
            })
            if(refresh) {
              showToast('Đã làm mới dữ liệu', 'success')
            }
            return
          }
        } catch(e) {
          console.warn('Failed to load dashboard stats from history, falling back to complaints:', e)
        }
      }
      
      // Fallback to complaints (legacy)
      const res = await axios.get(`${BASE}/complaints?skip=0&limit=1000`)
      const complaints = res.data || []
      
      const sentimentCounts = {positive: 0, negative: 0, neutral: 0}
      const platformCounts = {facebook: 0, shopee: 0, tiktok: 0, other: 0}
      const urgencyCounts = {normal: 0, support: 0, escalate: 0}
      const dailyData = {}
      
      complaints.forEach(c => {
        if(c.analysis){
          const sentiment = c.analysis.sentiment_label?.toLowerCase() || 'neutral'
          if(sentiment.includes('pos') || sentiment.includes('tích cực')){
            sentimentCounts.positive++
          } else if(sentiment.includes('neg') || sentiment.includes('tiêu cực')){
            sentimentCounts.negative++
          } else {
            sentimentCounts.neutral++
          }
          
          const routing = c.analysis.urgency_routing || 'normal'
          urgencyCounts[routing] = (urgencyCounts[routing] || 0) + 1
        }
        
        const date = new Date(c.created_at).toISOString().split('T')[0]
        dailyData[date] = (dailyData[date] || 0) + 1
      })

      const total = complaints.length
      const sentimentTotal = sentimentCounts.positive + sentimentCounts.negative + sentimentCounts.neutral
      const sentimentPercentages = sentimentTotal > 0 ? {
        positive: (sentimentCounts.positive / sentimentTotal) * 100,
        negative: (sentimentCounts.negative / sentimentTotal) * 100,
        neutral: (sentimentCounts.neutral / sentimentTotal) * 100
      } : { positive: 0, negative: 0, neutral: 0 }
      
      setStats({
        total,
        sentimentCounts,
        sentimentPercentages,
        platformCounts,
        urgencyCounts,
        dailyData,
        source: 'complaints'
      })
      if(refresh) {
        showToast('Đã làm mới dữ liệu', 'success')
      }
    }catch(e){
      console.error('Failed to load stats:', e)
      setError(e.response?.data?.detail || e.message || 'Lỗi khi tải dữ liệu')
      showToast('Lỗi khi tải dữ liệu dashboard', 'error')
    }finally{
      setLoading(false)
      setRefreshing(false)
    }
  }

  // Generate insights
  const insights = useMemo(() => {
    if (!stats || stats.source !== 'history') return []
    
    const insightsList = []
    const overview = stats.overview || {}
    const sentiment = stats.sentimentPercentages || {}
    
    // High activity insight
    if (overview.average_per_day > 10) {
      insightsList.push({
        type: 'success',
        icon: '📈',
        title: 'Hoạt động phân tích cao',
        message: `Trung bình ${overview.average_per_day.toFixed(1)} phân tích mỗi ngày. Bạn đang sử dụng hệ thống rất tích cực!`,
        action: 'Xem lịch sử',
        actionFn: () => window.location.href = '/history'
      })
    }
    
    // Positive sentiment insight
    if (sentiment.positive > 70) {
      insightsList.push({
        type: 'success',
        icon: '✅',
        title: 'Tỷ lệ tích cực cao',
        message: `${sentiment.positive.toFixed(1)}% phân tích có kết quả tích cực. Xu hướng rất tốt!`,
        action: 'Xem phân tích tích cực',
        actionFn: () => window.location.href = '/history?is_positive=true'
      })
    }
    
    // Negative sentiment insight
    if (sentiment.negative > 30) {
      insightsList.push({
        type: 'warning',
        icon: '⚠️',
        title: 'Tỷ lệ tiêu cực cần chú ý',
        message: `${sentiment.negative.toFixed(1)}% phân tích có kết quả tiêu cực. Cần xem xét và cải thiện.`,
        action: 'Xem phân tích tiêu cực',
        actionFn: () => window.location.href = '/history?is_positive=false'
      })
    }
    
    // Analysis type diversity
    if (stats.by_analysis_type) {
      const types = Object.keys(stats.by_analysis_type).filter(k => stats.by_analysis_type[k] > 0)
      if (types.length >= 3) {
        insightsList.push({
          type: 'info',
          icon: '🔬',
          title: 'Sử dụng đa dạng các loại phân tích',
          message: `Bạn đã sử dụng ${types.length} loại phân tích khác nhau: ${types.join(', ')}. Rất tốt!`,
          action: 'Xem chi tiết',
          actionFn: () => window.location.href = '/history'
        })
      }
    }
    
    return insightsList
  }, [stats])

  // Calculate trends for stat cards
  const calculateTrend = (current, previous) => {
    if (!previous || previous === 0) return null
    const change = ((current - previous) / previous) * 100
    return {
      value: Math.abs(change).toFixed(1),
      direction: change > 0 ? 'up' : change < 0 ? 'down' : 'neutral'
    }
  }

  if(loading && !stats){
    return (
      <div className="dashboard-page-modern">
        <div className="dashboard-loading-container">
          <div className="spinner-modern-large"></div>
          <h2>Đang tải Dashboard...</h2>
          <p>Đang tải thống kê từ lịch sử phân tích</p>
          <Skeleton />
        </div>
      </div>
    )
  }

  if(error && !stats){
    return (
      <div className="dashboard-page-modern">
        <div className="section-card error-card">
          <div className="alert-modern alert-error">
            <span className="alert-icon">❌</span>
            <div className="alert-content">
              <strong>Lỗi khi tải dữ liệu</strong>
              <p>{error}</p>
              <button onClick={() => loadStats()} className="btn-primary" style={{ marginTop: '16px' }}>
                🔄 Thử lại
              </button>
            </div>
          </div>
        </div>
      </div>
    )
  }

  if(!stats){
    return (
      <div className="dashboard-page-modern">
        <div className="dashboard-empty-state">
          <div className="empty-state-icon">📊</div>
          <h2>Chào mừng đến với Dashboard!</h2>
          <p>Bắt đầu phân tích để xem thống kê chi tiết. Đăng nhập để lưu lịch sử phân tích.</p>
          <div className="empty-state-actions">
            <a href="/predict" className="btn-primary btn-large">
              <span>📝</span>
              Phân tích đơn lẻ
            </a>
            <a href="/analysis" className="btn-secondary btn-large">
              <span>🔬</span>
              Phân tích nâng cao
            </a>
            <a href="/shopee" className="btn-secondary btn-large">
              <span>🛒</span>
              Phân tích Shopee
            </a>
          </div>
        </div>
      </div>
    )
  }

  const dailyLabels = stats.dailyTrend 
    ? stats.dailyTrend.map(d => d.date).slice(-30)
    : Object.keys(stats.dailyData || {}).sort().slice(-30)
  
  const trendData = stats.dailyTrend ? {
    labels: dailyLabels.map(d => {
      const date = new Date(d)
      return date.toLocaleDateString('vi-VN', { day: '2-digit', month: '2-digit' })
    }),
    datasets: [
      {
        label: 'Tổng số',
        data: stats.dailyTrend.map(d => d.total).slice(-30),
        borderColor: 'rgb(51, 154, 240)',
        backgroundColor: 'rgba(51, 154, 240, 0.1)',
        borderWidth: 3,
        fill: true,
        tension: 0.4,
        pointRadius: 4,
        pointHoverRadius: 6,
        pointBackgroundColor: 'rgb(51, 154, 240)',
        pointBorderColor: '#fff',
        pointBorderWidth: 2
      },
      {
        label: 'Tích cực',
        data: stats.dailyTrend.map(d => d.positive || 0).slice(-30),
        borderColor: 'rgb(47, 158, 68)',
        backgroundColor: 'rgba(47, 158, 68, 0.1)',
        borderWidth: 2,
        fill: false,
        tension: 0.4,
        pointRadius: 3,
        pointHoverRadius: 5
      },
      {
        label: 'Tiêu cực',
        data: stats.dailyTrend.map(d => d.negative || 0).slice(-30),
        borderColor: 'rgb(224, 49, 49)',
        backgroundColor: 'rgba(224, 49, 49, 0.1)',
        borderWidth: 2,
        fill: false,
        tension: 0.4,
        pointRadius: 3,
        pointHoverRadius: 5
      }
    ]
  } : {
    labels: dailyLabels.map(d => {
      const date = new Date(d)
      return date.toLocaleDateString('vi-VN', { day: '2-digit', month: '2-digit' })
    }),
    datasets: [{
      label: 'Số lượng phân tích',
      data: dailyLabels.map(d => stats.dailyData[d] || 0),
      borderColor: 'rgb(51, 154, 240)',
      backgroundColor: 'rgba(51, 154, 240, 0.1)',
      borderWidth: 3,
      fill: true,
      tension: 0.4,
      pointRadius: 4,
      pointHoverRadius: 6,
      pointBackgroundColor: 'rgb(51, 154, 240)',
      pointBorderColor: '#fff',
      pointBorderWidth: 2
    }]
  }

  const trendOptions = {
    responsive: true,
    maintainAspectRatio: false,
    interaction: {
      mode: 'index',
      intersect: false
    },
    plugins: {
      legend: {
        position: 'top',
        labels: {
          padding: 15,
          font: {
            size: 13,
            weight: '600'
          },
          usePointStyle: true,
          pointStyle: 'circle'
        }
      },
      tooltip: {
        backgroundColor: 'rgba(0, 0, 0, 0.85)',
        padding: 12,
        titleFont: {
          size: 14,
          weight: 'bold'
        },
        bodyFont: {
          size: 13
        },
        callbacks: {
          label: function(context) {
            return `${context.dataset.label}: ${context.parsed.y}`
          }
        },
        displayColors: true,
        boxPadding: 6
      }
    },
    scales: {
      y: {
        beginAtZero: true,
        ticks: {
          stepSize: 1,
          font: {
            size: 12
          }
        },
        grid: {
          color: 'rgba(0, 0, 0, 0.06)',
          drawBorder: false
        }
      },
      x: {
        grid: {
          display: false
        },
        ticks: {
          font: {
            size: 12
          },
          maxRotation: 45,
          minRotation: 45
        }
      }
    }
  }

  // Analysis type chart
  const analysisTypeData = stats.by_analysis_type ? {
    labels: Object.keys(stats.by_analysis_type).map(k => {
      const labels = {
        'single': 'Phân tích đơn lẻ',
        'advanced': 'Phân tích nâng cao',
        'shopee': 'Phân tích Shopee',
        'batch': 'Xử lý hàng loạt'
      }
      return labels[k] || k
    }),
    datasets: [{
      data: Object.values(stats.by_analysis_type),
      backgroundColor: [
        'rgba(51, 154, 240, 0.9)',
        'rgba(47, 158, 68, 0.9)',
        'rgba(238, 77, 45, 0.9)',
        'rgba(255, 212, 59, 0.9)'
      ],
      borderWidth: 3,
      borderColor: '#fff',
      hoverOffset: 12
    }]
  } : null

  // Engine distribution chart
  const engineData = stats.by_engine ? {
    labels: Object.keys(stats.by_engine).map(k => {
      const labels = {
        'phobert': 'PhoBERT',
        'bilstm': 'BiLSTM',
        'sklearn_clf': 'Sklearn'
      }
      return labels[k] || k
    }),
    datasets: [{
      label: 'Số lượng phân tích',
      data: Object.values(stats.by_engine),
      backgroundColor: [
        'rgba(51, 154, 240, 0.8)',
        'rgba(47, 158, 68, 0.8)',
        'rgba(224, 49, 49, 0.8)'
      ],
      borderRadius: 8,
      borderSkipped: false
    }]
  } : null

  return (
    <div className="dashboard-page-modern">
      {/* Enhanced Header */}
      <div className="dashboard-header-enhanced">
        <div className="dashboard-header-main">
          <div className="dashboard-title-section">
            <div className="dashboard-title-icon">📊</div>
            <div>
              <h1 className="dashboard-title-enhanced">Dashboard Phân Tích</h1>
              <p className="dashboard-subtitle-enhanced">
                Tổng quan thống kê và xu hướng từ tất cả các loại phân tích
              </p>
            </div>
          </div>
        </div>
        <div className="dashboard-controls-enhanced">
          <div className="time-range-selector">
            <label className="control-label-enhanced">
              <span className="label-icon">📅</span>
              Khoảng thời gian
            </label>
            <select 
              value={timeRange} 
              onChange={e => setTimeRange(e.target.value)}
              className="form-select-enhanced"
              disabled={loading}
            >
              <option value="7d">7 ngày qua</option>
              <option value="30d">30 ngày qua</option>
              <option value="90d">90 ngày qua</option>
            </select>
          </div>
          <button 
            onClick={() => loadStats(true)}
            className="btn-refresh"
            disabled={refreshing || loading}
            title="Làm mới dữ liệu"
          >
            {refreshing ? (
              <>
                <span className="spinner-small"></span>
                Đang tải...
              </>
            ) : (
              <>
                <span>🔄</span>
                Làm mới
              </>
            )}
          </button>
        </div>
      </div>

      {/* Actionable Insights - Enhanced */}
      {insights.length > 0 && (
        <ActionableInsights
          stats={stats}
          maxInsights={5}
          showPriority={true}
          collapsible={false}
        />
      )}

      {/* Enhanced Stats Cards Grid */}
      <div className="stats-grid-enhanced">
        <StatCard
          title="Tổng Số Phân Tích"
          value={stats.total || 0}
          subtitle={stats.overview ? `${stats.overview.average_per_day.toFixed(1)} phân tích/ngày` : 'tổng số phân tích'}
          icon="📊"
          variant="info"
          trend={stats.overview?.recent_analyses > 0 ? 'up' : null}
          trendValue={stats.overview?.recent_analyses > 0 ? `+${stats.overview.recent_analyses} tuần này` : null}
        />
        <StatCard
          title="Tích Cực"
          value={stats.sentimentCounts?.positive || 0}
          subtitle={`${(stats.sentimentPercentages?.positive || 0).toFixed(1)}% tổng số`}
          icon="✅"
          variant="success"
        />
        <StatCard
          title="Tiêu Cực"
          value={stats.sentimentCounts?.negative || 0}
          subtitle={`${(stats.sentimentPercentages?.negative || 0).toFixed(1)}% tổng số`}
          icon="❌"
          variant="danger"
        />
        <StatCard
          title="Trung Tính"
          value={stats.sentimentCounts?.neutral || 0}
          subtitle={`${(stats.sentimentPercentages?.neutral || 0).toFixed(1)}% tổng số`}
          icon="⚪"
          variant="info"
        />
        {stats.overview && (
          <>
            <StatCard
              title="Phân Tích Gần Đây"
              value={stats.overview.recent_analyses || 0}
              subtitle="7 ngày qua"
              icon="📅"
              variant="warning"
            />
            {stats.scores && (
              <StatCard
                title="Độ Tin Cậy TB"
                value={`${(stats.scores.average * 100).toFixed(1)}%`}
                subtitle="độ chính xác trung bình"
                icon="🎯"
                variant="primary"
              />
            )}
          </>
        )}
      </div>

      {/* Enhanced Charts Section */}
      <div className="charts-grid-enhanced">
        {/* Sentiment Distribution */}
        <div className="chart-card-enhanced">
          <div className="chart-header-enhanced">
            <div>
              <h3 className="chart-title-enhanced">
                <span className="chart-icon">📊</span>
                Phân Bố Cảm Xúc
              </h3>
              <p className="chart-subtitle">Tỷ lệ tích cực, tiêu cực và trung tính</p>
            </div>
          </div>
          <div className="chart-body-enhanced">
            <div style={{ height: '320px', position: 'relative' }}>
              <SentimentChart
                sentimentData={stats.sentimentCounts}
                sentimentPercentages={stats.sentimentPercentages}
                title=""
                type="doughnut"
                showDetails={true}
              />
            </div>
          </div>
        </div>

        {/* Analysis Type Distribution */}
        {analysisTypeData && (
          <div className="chart-card-enhanced">
            <div className="chart-header-enhanced">
              <div>
                <h3 className="chart-title-enhanced">
                  <span className="chart-icon">🔬</span>
                  Phân Bố Theo Loại
                </h3>
                <p className="chart-subtitle">Số lượng theo từng loại phân tích</p>
              </div>
            </div>
            <div className="chart-body-enhanced">
              <div style={{ height: '320px', position: 'relative' }}>
                <Doughnut
                  data={analysisTypeData}
                  options={{
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                      legend: { 
                        position: 'bottom',
                        labels: {
                          padding: 15,
                          font: { size: 13, weight: '500' },
                          usePointStyle: true
                        }
                      },
                      tooltip: {
                        backgroundColor: 'rgba(0, 0, 0, 0.85)',
                        padding: 12,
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
          </div>
        )}

        {/* Engine Distribution */}
        {engineData && (
          <div className="chart-card-enhanced">
            <div className="chart-header-enhanced">
              <div>
                <h3 className="chart-title-enhanced">
                  <span className="chart-icon">🤖</span>
                  Phân Bố Theo Engine
                </h3>
                <p className="chart-subtitle">Số lượng phân tích theo mô hình AI</p>
              </div>
            </div>
            <div className="chart-body-enhanced">
              <div style={{ height: '320px', position: 'relative' }}>
                <Bar
                  data={engineData}
                  options={{
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                      legend: { display: false },
                      tooltip: {
                        backgroundColor: 'rgba(0, 0, 0, 0.85)',
                        padding: 12,
                        callbacks: {
                          label: function(context) {
                            return `${context.parsed.y} phân tích`
                          }
                        }
                      }
                    },
                    scales: {
                      y: {
                        beginAtZero: true,
                        ticks: {
                          stepSize: 1,
                          font: { size: 12 }
                        },
                        grid: {
                          color: 'rgba(0, 0, 0, 0.06)',
                          drawBorder: false
                        }
                      },
                      x: {
                        grid: {
                          display: false
                        },
                        ticks: {
                          font: { size: 12 }
                        }
                      }
                    }
                  }}
                />
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Enhanced Trend Chart */}
      {dailyLabels.length > 0 && (
        <div className="chart-card-enhanced trend-chart-card">
          <div className="chart-header-enhanced">
            <div>
              <h3 className="chart-title-enhanced">
                <span className="chart-icon">📈</span>
                Xu Hướng Theo Thời Gian
              </h3>
              <p className="chart-subtitle">Biểu đồ thể hiện số lượng phân tích theo từng ngày trong {timeRange === '7d' ? '7' : timeRange === '30d' ? '30' : '90'} ngày qua</p>
            </div>
          </div>
          <div className="chart-body-enhanced">
            <div style={{ height: '400px', position: 'relative' }}>
              <Line data={trendData} options={trendOptions} />
            </div>
          </div>
        </div>
      )}

      {/* Analysis Type Breakdown - Enhanced */}
      {stats.by_analysis_type && (
        <div className="section-card-enhanced">
          <div className="section-card-header-enhanced">
            <div>
              <h2 className="section-title-enhanced">
                <span className="section-icon">🔬</span>
                Phân Tích Theo Loại
              </h2>
              <p className="section-subtitle">Thống kê chi tiết theo từng loại phân tích</p>
            </div>
          </div>
          <div className="analysis-type-grid">
            {Object.entries(stats.by_analysis_type).map(([type, count]) => {
              const labels = {
                'single': { name: 'Phân tích đơn lẻ', icon: '📝', color: '#339AF0', gradient: 'linear-gradient(135deg, #339AF0 0%, #1C7ED6 100%)' },
                'advanced': { name: 'Phân tích nâng cao', icon: '🔬', color: '#2F9E44', gradient: 'linear-gradient(135deg, #2F9E44 0%, #51CF66 100%)' },
                'shopee': { name: 'Phân tích Shopee', icon: '🛒', color: '#EE4D2D', gradient: 'linear-gradient(135deg, #EE4D2D 0%, #C41E3A 100%)' },
                'batch': { name: 'Xử lý hàng loạt', icon: '📦', color: '#FFD43B', gradient: 'linear-gradient(135deg, #FFD43B 0%, #FCC419 100%)' }
              }
              const info = labels[type] || { name: type, icon: '📊', color: '#868E96', gradient: 'linear-gradient(135deg, #868E96 0%, #495057 100%)' }
              const percentage = stats.total > 0 ? ((count / stats.total) * 100).toFixed(1) : 0
              
              return (
                <div 
                  key={type} 
                  className="analysis-type-card"
                  onClick={() => window.location.href = '/history'}
                >
                  <div className="analysis-type-icon" style={{ background: info.gradient }}>
                    <span>{info.icon}</span>
                  </div>
                  <div className="analysis-type-content">
                    <div className="analysis-type-value">{count}</div>
                    <div className="analysis-type-label">{info.name}</div>
                    <div className="analysis-type-percentage">{percentage}% tổng số</div>
                  </div>
                  <div className="analysis-type-arrow">→</div>
                </div>
              )
            })}
          </div>
        </div>
      )}

      {/* Quick Actions - Enhanced */}
      <div className="section-card-enhanced quick-actions-card">
        <div className="section-card-header-enhanced">
          <div>
            <h2 className="section-title-enhanced">
              <span className="section-icon">⚡</span>
              Hành Động Nhanh
            </h2>
            <p className="section-subtitle">Truy cập nhanh các tính năng phân tích</p>
          </div>
        </div>
        <div className="quick-actions-grid">
          <a href="/predict" className="quick-action-btn primary">
            <div className="quick-action-icon">📝</div>
            <div className="quick-action-content">
              <div className="quick-action-title">Phân tích đơn lẻ</div>
              <div className="quick-action-desc">Phân tích văn bản nhanh</div>
            </div>
            <div className="quick-action-arrow">→</div>
          </a>
          <a href="/analysis" className="quick-action-btn secondary">
            <div className="quick-action-icon">🔬</div>
            <div className="quick-action-content">
              <div className="quick-action-title">Phân tích nâng cao</div>
              <div className="quick-action-desc">Nhiều tính năng AI</div>
            </div>
            <div className="quick-action-arrow">→</div>
          </a>
          <a href="/shopee" className="quick-action-btn secondary">
            <div className="quick-action-icon">🛒</div>
            <div className="quick-action-content">
              <div className="quick-action-title">Phân tích Shopee</div>
              <div className="quick-action-desc">Reviews sản phẩm</div>
            </div>
            <div className="quick-action-arrow">→</div>
          </a>
          <a href="/batch" className="quick-action-btn secondary">
            <div className="quick-action-icon">📦</div>
            <div className="quick-action-content">
              <div className="quick-action-title">Xử lý hàng loạt</div>
              <div className="quick-action-desc">Nhiều sản phẩm cùng lúc</div>
            </div>
            <div className="quick-action-arrow">→</div>
          </a>
          <a href="/history" className="quick-action-btn secondary">
            <div className="quick-action-icon">📋</div>
            <div className="quick-action-content">
              <div className="quick-action-title">Xem lịch sử</div>
              <div className="quick-action-desc">Tất cả phân tích đã thực hiện</div>
            </div>
            <div className="quick-action-arrow">→</div>
          </a>
        </div>
      </div>
    </div>
  )
}
