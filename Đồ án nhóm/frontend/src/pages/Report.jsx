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
import { getSentimentHistory, getDashboardStats, generateReport as apiGenerateReport, scheduleReport, getScheduledReports, deleteScheduledReport } from '../api'
import { useToast } from '../components/Toast'
import StatCard from '../components/StatCard'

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

export default function Report(){
  const [loading, setLoading] = useState(false)
  const [reportData, setReportData] = useState(null)
  const [timeRange, setTimeRange] = useState('30d')
  const [reportType, setReportType] = useState('comprehensive') // 'comprehensive', 'sentiment', 'trends', 'comparison'
  const [template, setTemplate] = useState('executive') // 'executive', 'detailed', 'summary'
  
  // Filters
  const [filterAnalysisType, setFilterAnalysisType] = useState('all')
  const [filterEngine, setFilterEngine] = useState('all')
  const [filterSentiment, setFilterSentiment] = useState('all')
  
  // Export
  const [exporting, setExporting] = useState(false)
  
  // Scheduled reports
  const [showScheduleModal, setShowScheduleModal] = useState(false)
  const [scheduleEmail, setScheduleEmail] = useState('')
  const [scheduleFrequency, setScheduleFrequency] = useState('daily')
  const [scheduledReports, setScheduledReports] = useState([])
  const [loadingSchedules, setLoadingSchedules] = useState(false)
  
  const { showToast } = useToast()

  // Load scheduled reports
  useEffect(() => {
    loadScheduledReports()
  }, [])

  async function loadScheduledReports() {
    setLoadingSchedules(true)
    try {
      const data = await getScheduledReports()
      setScheduledReports(data.schedules || [])
    } catch (e) {
      console.error('Error loading scheduled reports:', e)
    } finally {
      setLoadingSchedules(false)
    }
  }

  // Generate report from history
  async function generateReport() {
    setLoading(true)
    try {
      // Use API endpoint for report generation
      const filters = {
        analysis_type: filterAnalysisType !== 'all' ? filterAnalysisType : null,
        engine: filterEngine !== 'all' ? filterEngine : null,
        sentiment: filterSentiment !== 'all' ? filterSentiment : null
      }
      
      const apiData = await apiGenerateReport(reportType, timeRange, template, filters)
      
      // If API returns dashboard_data, use it; otherwise fetch separately
      let dashboardData = apiData.dashboard_data
      if (!dashboardData) {
        const days = parseInt(timeRange.replace('d', ''))
        dashboardData = await getDashboardStats(days)
      }
      
      // Get detailed history for processing
      const days = parseInt(timeRange.replace('d', ''))
      const startDate = new Date()
      startDate.setDate(startDate.getDate() - days)
      const startDateStr = startDate.toISOString().split('.')[0]
      
      const historyResponse = await axios.get(`${BASE}/history/sentiment`, {
        params: {
          limit: 1000,
          start_date: startDateStr
        },
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('AUTH_TOKEN') || ''}`
        }
      })

      const history = Array.isArray(historyResponse.data) ? historyResponse.data : (historyResponse.data.items || [])

      // Process data based on report type
      let processedData = null

      if (reportType === 'comprehensive') {
        processedData = generateComprehensiveReport(dashboardData, history)
      } else if (reportType === 'sentiment') {
        processedData = generateSentimentReport(dashboardData, history)
      } else if (reportType === 'trends') {
        processedData = generateTrendsReport(dashboardData, history)
      } else if (reportType === 'comparison') {
        processedData = generateComparisonReport(dashboardData, history)
      }

      setReportData(processedData)
      showToast('Đã tạo báo cáo thành công!', 'success')
    } catch (e) {
      console.error('Generate report error:', e)
      const errorMsg = e.response?.data?.detail || e.message || 'Lỗi khi tạo báo cáo'
      showToast(errorMsg, 'error', 5000)
    } finally {
      setLoading(false)
    }
  }

  // Schedule report
  async function handleScheduleReport() {
    if (!scheduleEmail.trim() && !scheduleFrequency) {
      showToast('Vui lòng nhập email và chọn tần suất', 'warning')
      return
    }

    setLoading(true)
    try {
      const filters = {
        analysis_type: filterAnalysisType !== 'all' ? filterAnalysisType : null,
        engine: filterEngine !== 'all' ? filterEngine : null,
        sentiment: filterSentiment !== 'all' ? filterSentiment : null
      }
      
      const result = await scheduleReport(
        reportType,
        timeRange,
        template,
        scheduleFrequency,
        scheduleEmail || null,
        filters
      )
      
      showToast('Đã lên lịch báo cáo thành công!', 'success')
      setShowScheduleModal(false)
      loadScheduledReports()
    } catch (e) {
      console.error('Schedule report error:', e)
      const errorMsg = e.response?.data?.detail || e.message || 'Lỗi khi lên lịch báo cáo'
      showToast(errorMsg, 'error', 5000)
    } finally {
      setLoading(false)
    }
  }

  // Delete scheduled report
  async function handleDeleteSchedule(scheduleId) {
    if (!confirm('Bạn có chắc muốn xóa lịch báo cáo này?')) {
      return
    }

    try {
      await deleteScheduledReport(scheduleId)
      showToast('Đã xóa lịch báo cáo!', 'success')
      loadScheduledReports()
    } catch (e) {
      showToast('Lỗi khi xóa lịch báo cáo', 'error')
    }
  }

  // Generate comprehensive report
  function generateComprehensiveReport(dashboardData, history) {
    const insights = []
    
    // Sentiment insights
    const totalAnalyses = dashboardData.overview?.total_analyses || dashboardData.total_analyses || 0
    const posCount = dashboardData.sentiment?.positive || dashboardData.sentiment_distribution?.positive || 0
    const negCount = dashboardData.sentiment?.negative || dashboardData.sentiment_distribution?.negative || 0
    const posPct = totalAnalyses > 0 ? (posCount / totalAnalyses * 100) : 0
    const negPct = totalAnalyses > 0 ? (negCount / totalAnalyses * 100) : 0
    
    if (negPct > 30) {
      insights.push({
        type: 'warning',
        icon: '⚠️',
        title: 'Tỷ lệ tiêu cực cao',
        message: `${negPct.toFixed(1)}% đánh giá tiêu cực. Cần xem xét và cải thiện.`,
        priority: 'high'
      })
    }

    if (posPct > 70) {
      insights.push({
        type: 'success',
        icon: '✅',
        title: 'Tỷ lệ tích cực tốt',
        message: `${posPct.toFixed(1)}% đánh giá tích cực. Khách hàng hài lòng.`,
        priority: 'medium'
      })
    }

    // Analysis type distribution
    const analysisTypes = {}
    history.forEach(item => {
      try {
        const resultData = JSON.parse(item.result_data || '{}')
        const type = resultData.analysis_type || 'single'
        analysisTypes[type] = (analysisTypes[type] || 0) + 1
      } catch (e) {
        analysisTypes['single'] = (analysisTypes['single'] || 0) + 1
      }
    })

    // Engine distribution
    const engines = {}
    history.forEach(item => {
      const engine = item.engine || 'unknown'
      engines[engine] = (engines[engine] || 0) + 1
    })

    // Daily trends
    const dailyTrends = dashboardData.daily_trend || []

    return {
      type: 'comprehensive',
      period: timeRange,
      generated_at: new Date().toISOString(),
      summary: {
        total_analyses: totalAnalyses,
        period_days: parseInt(timeRange.replace('d', '')),
        sentiment_distribution: {
          positive: posCount,
          negative: negCount,
          neutral: dashboardData.sentiment?.neutral || dashboardData.sentiment_distribution?.neutral || 0
        },
        average_scores: {
          overall: dashboardData.scores?.average || 0,
          positive: dashboardData.scores?.average_positive || 0,
          negative: dashboardData.scores?.average_negative || 0
        },
        analysis_type_distribution: analysisTypes,
        engine_distribution: engines
      },
      insights,
      trends: {
        daily: dailyTrends,
        sentiment_trend: calculateSentimentTrend(dailyTrends)
      },
      recommendations: generateRecommendations(dashboardData, history),
      charts: {
        sentiment_distribution: {
          labels: ['Tích cực', 'Tiêu cực', 'Trung tính'],
          data: [
            posCount,
            negCount,
            dashboardData.sentiment?.neutral || dashboardData.sentiment_distribution?.neutral || 0
          ]
        },
        analysis_types: {
          labels: Object.keys(analysisTypes),
          data: Object.values(analysisTypes)
        },
        engines: {
          labels: Object.keys(engines),
          data: Object.values(engines)
        },
        daily_trend: {
          labels: dailyTrends.map(d => new Date(d.date).toLocaleDateString('vi-VN', { day: '2-digit', month: '2-digit' })),
          data: dailyTrends.map(d => d.total || d.count || 0)
        }
      }
    }
  }

  // Generate sentiment report
  function generateSentimentReport(dashboardData, history) {
    return {
      type: 'sentiment',
      period: timeRange,
      generated_at: new Date().toISOString(),
      sentiment_analysis: {
        distribution: {
          positive: posCount,
          negative: negCount,
          neutral: dashboardData.sentiment?.neutral || dashboardData.sentiment_distribution?.neutral || 0
        },
        percentages: {
          positive: posPct,
          negative: negPct,
          neutral: totalAnalyses > 0 ? ((dashboardData.sentiment?.neutral || dashboardData.sentiment_distribution?.neutral || 0) / totalAnalyses * 100) : 0
        },
        average_scores: dashboardData.average_scores || {},
        top_positive: getTopItems(history, 'positive', 10),
        top_negative: getTopItems(history, 'negative', 10)
      }
    }
  }

  // Generate trends report
  function generateTrendsReport(dashboardData, history) {
    const dailyTrends = dashboardData.daily_trend || []
    
    return {
      type: 'trends',
      period: timeRange,
      generated_at: new Date().toISOString(),
      trends: {
        daily: dailyTrends,
        weekly: calculateWeeklyTrend(dailyTrends),
        monthly: calculateMonthlyTrend(dailyTrends),
        sentiment_trend: calculateSentimentTrend(dailyTrends),
        predictions: generatePredictions(dailyTrends.map(d => ({ count: d.total || d.count || 0 })))
      }
    }
  }

  // Generate comparison report
  function generateComparisonReport(dashboardData, history) {
    const analysisTypes = {}
    history.forEach(item => {
      try {
        const resultData = JSON.parse(item.result_data || '{}')
        const type = resultData.analysis_type || 'single'
        if (!analysisTypes[type]) {
          analysisTypes[type] = {
            total: 0,
            positive: 0,
            negative: 0,
            neutral: 0,
            avg_score: 0
          }
        }
        analysisTypes[type].total++
        if (item.is_positive === true) analysisTypes[type].positive++
        else if (item.is_positive === false) analysisTypes[type].negative++
        else analysisTypes[type].neutral++
        analysisTypes[type].avg_score += item.score || 0
      } catch (e) {
        // Skip
      }
    })

    // Calculate averages
    Object.keys(analysisTypes).forEach(type => {
      const data = analysisTypes[type]
      data.avg_score = data.total > 0 ? (data.avg_score / data.total).toFixed(2) : 0
      data.positive_pct = data.total > 0 ? ((data.positive / data.total) * 100).toFixed(1) : 0
      data.negative_pct = data.total > 0 ? ((data.negative / data.total) * 100).toFixed(1) : 0
    })

    return {
      type: 'comparison',
      period: timeRange,
      generated_at: new Date().toISOString(),
      comparison: {
        by_analysis_type: analysisTypes,
        insights: generateComparisonInsights(analysisTypes)
      }
    }
  }

  // Helper functions
  function calculateSentimentTrend(dailyTrends) {
    if (!dailyTrends || dailyTrends.length < 2) return null
    
    const recent = dailyTrends.slice(-7).filter(d => d)
    const older = dailyTrends.slice(-14, -7).filter(d => d)
    
    if (recent.length === 0 || older.length === 0) return null
    
    const recentPos = recent.reduce((sum, d) => sum + (d.positive || 0), 0)
    const olderPos = older.reduce((sum, d) => sum + (d.positive || 0), 0)
    
    const change = olderPos > 0 ? ((recentPos - olderPos) / olderPos * 100).toFixed(1) : 0
    
    return {
      change: parseFloat(change),
      direction: change > 0 ? 'improving' : change < 0 ? 'declining' : 'stable'
    }
  }

  function calculateWeeklyTrend(dailyTrends) {
    if (!dailyTrends || dailyTrends.length === 0) return {}
    // Group by week
    const weeks = {}
    dailyTrends.forEach(d => {
      if (!d || !d.date) return
      const date = new Date(d.date)
      if (isNaN(date.getTime())) return
      const week = `${date.getFullYear()}-W${Math.ceil(date.getDate() / 7)}`
      if (!weeks[week]) {
        weeks[week] = { count: 0, positive: 0, negative: 0 }
      }
      weeks[week].count += d.total || d.count || 0
      weeks[week].positive += d.positive || 0
      weeks[week].negative += d.negative || 0
    })
    return weeks
  }

  function calculateMonthlyTrend(dailyTrends) {
    if (!dailyTrends || dailyTrends.length === 0) return {}
    const months = {}
    dailyTrends.forEach(d => {
      if (!d || !d.date) return
      const date = new Date(d.date)
      if (isNaN(date.getTime())) return
      const month = `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}`
      if (!months[month]) {
        months[month] = { count: 0, positive: 0, negative: 0 }
      }
      months[month].count += d.total || d.count || 0
      months[month].positive += d.positive || 0
      months[month].negative += d.negative || 0
    })
    return months
  }

  function generatePredictions(dailyTrends) {
    if (!dailyTrends || dailyTrends.length < 7) return null
    
    const recent = dailyTrends.slice(-7).map(d => d.total || d.count || 0).filter(c => c > 0)
    if (recent.length === 0) return null
    
    const avg = recent.reduce((a, b) => a + b, 0) / recent.length
    const trend = recent.length > 1 ? (recent[recent.length - 1] - recent[0]) / recent.length : 0
    
    return {
      next_7_days: Math.round(avg * 7),
      trend: trend > 0 ? 'increasing' : trend < 0 ? 'decreasing' : 'stable',
      confidence: 'medium'
    }
  }

  function getTopItems(history, sentiment, limit) {
    return history
      .filter(item => {
        if (sentiment === 'positive') return item.is_positive === true
        if (sentiment === 'negative') return item.is_positive === false
        return true
      })
      .sort((a, b) => (b.score || 0) - (a.score || 0))
      .slice(0, limit)
      .map(item => ({
        text: item.text_preview || item.text || '',
        score: item.score || 0,
        date: item.created_at
      }))
  }

  function generateRecommendations(dashboardData, history) {
    const recommendations = []
    
    const negPct = (dashboardData.sentiment_distribution?.negative / dashboardData.total_analyses * 100) || 0
    if (negPct > 30) {
      recommendations.push({
        priority: 'high',
        title: 'Cải thiện chất lượng sản phẩm/dịch vụ',
        description: `Tỷ lệ đánh giá tiêu cực ${negPct.toFixed(1)}% cần được xử lý ngay.`,
        actions: [
          'Xem xét các đánh giá tiêu cực để tìm nguyên nhân',
          'Cải thiện chất lượng sản phẩm/dịch vụ',
          'Tăng cường hỗ trợ khách hàng'
        ]
      })
    }

    const avgScore = dashboardData.average_scores?.overall || 0
    if (avgScore < 0.6) {
      recommendations.push({
        priority: 'high',
        title: 'Nâng cao độ tin cậy phân tích',
        description: `Điểm trung bình ${avgScore.toFixed(2)} thấp. Cần cải thiện chất lượng dữ liệu đầu vào.`,
        actions: [
          'Sử dụng mô hình AI tốt hơn (PhoBERT)',
          'Làm sạch dữ liệu đầu vào',
          'Tăng số lượng mẫu phân tích'
        ]
      })
    }

    return recommendations
  }

  function generateComparisonInsights(analysisTypes) {
    const insights = []
    
    const types = Object.keys(analysisTypes)
    if (types.length > 1) {
      const bestType = types.reduce((best, type) => {
        const current = analysisTypes[type]
        const bestData = analysisTypes[best]
        return (current.positive_pct || 0) > (bestData.positive_pct || 0) ? type : best
      }, types[0])
      
      insights.push({
        type: 'info',
        message: `Loại phân tích "${bestType}" có tỷ lệ tích cực cao nhất: ${analysisTypes[bestType].positive_pct}%`
      })
    }

    return insights
  }

  function applyFilters(data, history) {
    // This would filter the data based on selected filters
    // For now, return data as-is
    return data
  }

  // Export report - Multi-format support
  async function exportReport(format) {
    if (!reportData) {
      showToast('Không có dữ liệu để export', 'warning')
      return
    }

    setExporting(true)
    try {
      if (format === 'json') {
        const blob = new Blob([JSON.stringify(reportData, null, 2)], { type: 'application/json' })
        const url = URL.createObjectURL(blob)
        const a = document.createElement('a')
        a.href = url
        a.download = `report_${reportType}_${Date.now()}.json`
        a.click()
        URL.revokeObjectURL(url)
        showToast('Đã tải xuống JSON!', 'success')
      } else if (format === 'csv') {
        // Convert report to CSV format
        const rows = []
        if (reportData.summary) {
          rows.push(['Chỉ số', 'Giá trị'])
          rows.push(['Tổng phân tích', reportData.summary.total_analyses])
          rows.push(['Tích cực', reportData.summary.sentiment_distribution?.positive || 0])
          rows.push(['Tiêu cực', reportData.summary.sentiment_distribution?.negative || 0])
          rows.push(['Trung tính', reportData.summary.sentiment_distribution?.neutral || 0])
          if (reportData.summary.average_scores?.overall) {
            rows.push(['Điểm trung bình', reportData.summary.average_scores.overall])
          }
        }

        const csv = rows.map(r => r.map(v => `"${String(v).replace(/"/g, '""')}"`).join(',')).join('\n')
        const blob = new Blob(['\ufeff' + csv], { type: 'text/csv;charset=utf-8;' })
        const url = URL.createObjectURL(blob)
        const a = document.createElement('a')
        a.href = url
        a.download = `report_${reportType}_${Date.now()}.csv`
        a.click()
        URL.revokeObjectURL(url)
        showToast('Đã tải xuống CSV!', 'success')
      } else if (format === 'excel') {
        // Try to use XLSX library if available
        try {
          if (!window.XLSX) {
            await new Promise((resolve, reject) => {
              const script = document.createElement('script')
              script.src = 'https://cdn.jsdelivr.net/npm/xlsx@0.18.5/dist/xlsx.full.min.js'
              script.onload = resolve
              script.onerror = reject
              document.body.appendChild(script)
            })
          }
          
          const ws = window.XLSX.utils.json_to_sheet([
            { 'Chỉ số': 'Tổng phân tích', 'Giá trị': reportData.summary?.total_analyses || 0 },
            { 'Chỉ số': 'Tích cực', 'Giá trị': reportData.summary?.sentiment_distribution?.positive || 0 },
            { 'Chỉ số': 'Tiêu cực', 'Giá trị': reportData.summary?.sentiment_distribution?.negative || 0 },
            { 'Chỉ số': 'Trung tính', 'Giá trị': reportData.summary?.sentiment_distribution?.neutral || 0 }
          ])
          const wb = window.XLSX.utils.book_new()
          window.XLSX.utils.book_append_sheet(wb, ws, 'Summary')
          window.XLSX.writeFile(wb, `report_${reportType}_${Date.now()}.xlsx`)
          showToast('Đã tải xuống Excel!', 'success')
        } catch (e) {
          showToast('Lỗi khi tải Excel. Vui lòng thử CSV hoặc JSON.', 'warning')
        }
      } else if (format === 'pdf') {
        // PDF export would require a library like jsPDF
        showToast('PDF export đang được phát triển. Vui lòng sử dụng JSON hoặc CSV.', 'info')
      }
    } catch (e) {
      showToast('Lỗi khi export: ' + e.message, 'error')
    } finally {
      setExporting(false)
    }
  }

  // Chart data
  const sentimentChartData = reportData?.charts?.sentiment_distribution ? {
    labels: reportData.charts.sentiment_distribution.labels,
    datasets: [{
      data: reportData.charts.sentiment_distribution.data,
      backgroundColor: ['#2F9E44', '#E03131', '#868E96']
    }]
  } : null

  const dailyTrendChartData = reportData?.charts?.daily_trend ? {
    labels: reportData.charts.daily_trend.labels,
    datasets: [{
      label: 'Số lượng phân tích',
      data: reportData.charts.daily_trend.data,
      borderColor: '#339AF0',
      backgroundColor: 'rgba(51, 154, 240, 0.1)',
      tension: 0.4,
      fill: true
    }]
  } : null

  return (
    <div className="report-page-modern">
      {/* Header */}
      <div className="report-header-modern">
        <div className="report-header-content">
          <h1 className="report-title-modern">
            <span className="report-icon">📊</span>
            Báo Cáo & Thống Kê
          </h1>
          <p className="report-subtitle-modern">
            Tạo báo cáo chuyên nghiệp từ lịch sử phân tích với insights và recommendations
          </p>
        </div>
      </div>

      {/* Report Configuration */}
      <div className="section-card">
        <div className="section-card-header">
          <h2>⚙️ Cấu Hình Báo Cáo</h2>
          <p>Chọn loại báo cáo và khoảng thời gian</p>
        </div>

        <div className="form-grid">
          <div className="form-group">
            <label className="form-label">
              <span className="label-icon">📅</span>
              Khoảng thời gian
            </label>
            <select
              value={timeRange}
              onChange={e => setTimeRange(e.target.value)}
              className="form-input"
              disabled={loading}
            >
              <option value="7d">7 ngày qua</option>
              <option value="30d">30 ngày qua</option>
              <option value="90d">90 ngày qua</option>
              <option value="365d">1 năm qua</option>
            </select>
          </div>

          <div className="form-group">
            <label className="form-label">
              <span className="label-icon">📋</span>
              Loại báo cáo
            </label>
            <select
              value={reportType}
              onChange={e => setReportType(e.target.value)}
              className="form-input"
              disabled={loading}
            >
              <option value="comprehensive">Tổng hợp</option>
              <option value="sentiment">Cảm xúc</option>
              <option value="trends">Xu hướng</option>
              <option value="comparison">So sánh</option>
            </select>
          </div>

          <div className="form-group">
            <label className="form-label">
              <span className="label-icon">📄</span>
              Template
            </label>
            <select
              value={template}
              onChange={e => setTemplate(e.target.value)}
              className="form-input"
              disabled={loading}
            >
              <option value="executive">Executive Summary</option>
              <option value="detailed">Chi tiết</option>
              <option value="summary">Tóm tắt</option>
            </select>
          </div>

          <div className="form-group" style={{ gridColumn: '1 / -1' }}>
            <button
              onClick={generateReport}
              disabled={loading}
              className="btn-primary btn-large"
              style={{ width: '100%' }}
            >
              {loading ? (
                <>
                  <span className="spinner-modern"></span>
                  Đang tạo báo cáo...
                </>
              ) : (
                <>
                  <span>📊</span>
                  Tạo Báo Cáo
                </>
              )}
            </button>
          </div>
        </div>
      </div>

      {/* Report Results */}
      {reportData && (
        <div className="results-section-modern">
          {/* Executive Summary */}
          {template === 'executive' && reportData.summary && (
            <div className="section-card">
              <div className="section-card-header">
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', width: '100%', flexWrap: 'wrap', gap: '16px' }}>
                  <div>
                    <h2>📋 Executive Summary</h2>
                    <p>Báo cáo {timeRange} - {new Date(reportData.generated_at).toLocaleDateString('vi-VN')}</p>
                  </div>
                  <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
                    <button onClick={() => exportReport('json')} className="btn-secondary btn-small" disabled={exporting} title="Tải JSON">
                      📥 JSON
                    </button>
                    <button onClick={() => exportReport('csv')} className="btn-secondary btn-small" disabled={exporting} title="Tải CSV">
                      📊 CSV
                    </button>
                    <button onClick={() => exportReport('excel')} className="btn-secondary btn-small" disabled={exporting} title="Tải Excel">
                      📈 Excel
                    </button>
                    <button 
                      onClick={() => setShowScheduleModal(true)} 
                      className="btn-primary btn-small"
                      title="Lên lịch báo cáo"
                    >
                      ⏰ Lên Lịch
                    </button>
                  </div>
                </div>
              </div>

              <div className="stats-grid">
                <StatCard
                  title="Tổng Phân Tích"
                  value={reportData.summary.total_analyses}
                  subtitle={`trong ${reportData.summary.period_days} ngày`}
                  icon="📊"
                  variant="info"
                />
                <StatCard
                  title="Tích Cực"
                  value={reportData.summary.sentiment_distribution?.positive || 0}
                  subtitle={`${((reportData.summary.sentiment_distribution?.positive / reportData.summary.total_analyses) * 100 || 0).toFixed(1)}%`}
                  icon="✅"
                  variant="success"
                />
                <StatCard
                  title="Tiêu Cực"
                  value={reportData.summary.sentiment_distribution?.negative || 0}
                  subtitle={`${((reportData.summary.sentiment_distribution?.negative / reportData.summary.total_analyses) * 100 || 0).toFixed(1)}%`}
                  icon="❌"
                  variant="danger"
                />
                {reportData.summary.average_scores?.overall && (
                  <StatCard
                    title="Điểm TB"
                    value={reportData.summary.average_scores.overall.toFixed(2)}
                    subtitle="độ tin cậy"
                    icon="⭐"
                    variant="warning"
                  />
                )}
              </div>

              {/* Insights */}
              {reportData.insights && reportData.insights.length > 0 && (
                <div className="insights-grid-modern" style={{ marginTop: '24px' }}>
                  {reportData.insights.map((insight, idx) => (
                    <div key={idx} className={`insight-card-modern insight-${insight.type}`}>
                      <div className="insight-icon-modern">{insight.icon}</div>
                      <div className="insight-content-modern">
                        <h4>{insight.title}</h4>
                        <p>{insight.message}</p>
                      </div>
                    </div>
                  ))}
                </div>
              )}

              {/* Recommendations */}
              {reportData.recommendations && reportData.recommendations.length > 0 && (
                <div className="section-card" style={{ marginTop: '24px' }}>
                  <div className="section-card-header">
                    <h2>💡 Khuyến Nghị</h2>
                  </div>
                  {reportData.recommendations.map((rec, idx) => (
                    <div key={idx} className="recommendation-card-modern" style={{
                      marginBottom: '16px',
                      padding: '16px',
                      background: rec.priority === 'high' ? '#fee2e2' : '#fef3c7',
                      borderRadius: '8px',
                      borderLeft: `4px solid ${rec.priority === 'high' ? 'var(--danger)' : 'var(--warning)'}`
                    }}>
                      <h4 style={{ margin: '0 0 8px 0', fontSize: '16px', fontWeight: '700' }}>
                        {rec.priority === 'high' ? '🔴' : '🟡'} {rec.title}
                      </h4>
                      <p style={{ margin: '0 0 12px 0', color: 'var(--gray)' }}>{rec.description}</p>
                      {rec.actions && rec.actions.length > 0 && (
                        <ul style={{ margin: 0, paddingLeft: '20px' }}>
                          {rec.actions.map((action, aIdx) => (
                            <li key={aIdx} style={{ marginBottom: '4px' }}>{action}</li>
                          ))}
                        </ul>
                      )}
                    </div>
                  ))}
                </div>
              )}

              {/* Charts */}
              {sentimentChartData && (
                <div className="charts-section-modern" style={{ marginTop: '24px' }}>
                  <div className="chart-card-modern">
                    <h3>📊 Phân Bố Cảm Xúc</h3>
                    <div style={{ height: '300px', position: 'relative' }}>
                      <Doughnut
                        data={sentimentChartData}
                        options={{
                          responsive: true,
                          maintainAspectRatio: false,
                          plugins: {
                            legend: { position: 'bottom' }
                          }
                        }}
                      />
                    </div>
                  </div>

                  {dailyTrendChartData && (
                    <div className="chart-card-modern">
                      <h3>📈 Xu Hướng Theo Thời Gian</h3>
                      <div style={{ height: '300px', position: 'relative' }}>
                        <Line
                          data={dailyTrendChartData}
                          options={{
                            responsive: true,
                            maintainAspectRatio: false,
                            plugins: {
                              legend: { display: false }
                            }
                          }}
                        />
                      </div>
                    </div>
                  )}
                </div>
              )}
            </div>
          )}

          {/* Detailed View */}
          {template === 'detailed' && (
            <div className="section-card">
              <div className="section-card-header">
                <h2>📋 Chi Tiết Báo Cáo</h2>
              </div>
              <pre style={{ 
                background: '#f8fafc', 
                padding: '20px', 
                borderRadius: '8px', 
                overflow: 'auto',
                fontSize: '12px',
                lineHeight: '1.6'
              }}>
                {JSON.stringify(reportData, null, 2)}
              </pre>
            </div>
          )}
        </div>
      )}

      {/* Scheduled Reports Section */}
      <div className="section-card">
        <div className="section-card-header">
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', width: '100%', flexWrap: 'wrap', gap: '16px' }}>
            <div>
              <h2>⏰ Báo Cáo Đã Lên Lịch</h2>
              <p>{scheduledReports.length} lịch báo cáo</p>
            </div>
            <button
              onClick={loadScheduledReports}
              className="btn-secondary btn-small"
              disabled={loadingSchedules}
            >
              🔄 Làm mới
            </button>
          </div>
        </div>

        {loadingSchedules ? (
          <div className="loading-center">
            <div className="spinner-modern"></div>
            <p>Đang tải...</p>
          </div>
        ) : scheduledReports.length > 0 ? (
          <div className="scheduled-reports-grid" style={{ 
            display: 'grid', 
            gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))', 
            gap: '16px',
            marginTop: '20px'
          }}>
            {scheduledReports.map((schedule, idx) => (
              <div
                key={schedule.schedule_id || idx}
                className="scheduled-report-card-modern"
                style={{
                  background: 'white',
                  borderRadius: '12px',
                  padding: '20px',
                  border: '1px solid var(--border)',
                  transition: 'all 0.3s ease'
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '12px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <span style={{ fontSize: '24px' }}>⏰</span>
                    <strong>Lịch {schedule.schedule_id?.split('_')[1] || idx + 1}</strong>
                  </div>
                  <button
                    onClick={() => handleDeleteSchedule(schedule.schedule_id)}
                    className="btn-small"
                    style={{ padding: '4px 8px', fontSize: '12px' }}
                  >
                    ✕
                  </button>
                </div>
                <div style={{ fontSize: '14px', color: 'var(--gray)', marginBottom: '12px' }}>
                  <div><strong>Loại:</strong> {schedule.report_type || 'N/A'}</div>
                  <div><strong>Tần suất:</strong> {schedule.schedule === 'daily' ? 'Hàng ngày' : schedule.schedule === 'weekly' ? 'Hàng tuần' : 'Hàng tháng'}</div>
                  {schedule.next_run && (
                    <div><strong>Chạy tiếp theo:</strong> {new Date(schedule.next_run).toLocaleString('vi-VN')}</div>
                  )}
                  {schedule.email && (
                    <div><strong>Email:</strong> {schedule.email}</div>
                  )}
                </div>
                <span className={`badge-modern ${
                  schedule.status === 'scheduled' ? 'badge-success' : 'badge-warning'
                }`}>
                  {schedule.status === 'scheduled' ? '✅ Đã lên lịch' : '⏳ Đang chờ'}
                </span>
              </div>
            ))}
          </div>
        ) : (
          <div className="empty-content" style={{ padding: '40px', textAlign: 'center' }}>
            <p style={{ color: 'var(--gray)' }}>Chưa có lịch báo cáo nào</p>
            <button
              onClick={() => setShowScheduleModal(true)}
              className="btn-primary"
              style={{ marginTop: '16px' }}
            >
              ⏰ Tạo Lịch Báo Cáo
            </button>
          </div>
        )}
      </div>

      {/* Schedule Modal */}
      {showScheduleModal && (
        <div className="modal-overlay-modern" onClick={() => setShowScheduleModal(false)}>
          <div className="modal-content-modern" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header-modern">
              <h2>⏰ Lên Lịch Báo Cáo</h2>
              <button onClick={() => setShowScheduleModal(false)} className="btn-small">✕</button>
            </div>
            <div className="modal-body-modern">
              <div className="form-group">
                <label className="form-label">
                  <span className="label-icon">📧</span>
                  Email nhận báo cáo (tùy chọn)
                </label>
                <input
                  type="email"
                  value={scheduleEmail}
                  onChange={e => setScheduleEmail(e.target.value)}
                  placeholder="your@email.com"
                  className="form-input"
                />
              </div>
              <div className="form-group">
                <label className="form-label">
                  <span className="label-icon">🔄</span>
                  Tần suất
                </label>
                <select
                  value={scheduleFrequency}
                  onChange={e => setScheduleFrequency(e.target.value)}
                  className="form-input"
                >
                  <option value="daily">Hàng ngày</option>
                  <option value="weekly">Hàng tuần</option>
                  <option value="monthly">Hàng tháng</option>
                </select>
              </div>
              <div className="alert-modern alert-info" style={{ marginTop: '16px' }}>
                <span className="alert-icon">ℹ️</span>
                <div className="alert-content">
                  <p>Báo cáo sẽ được tạo tự động theo lịch đã chọn và gửi qua email (nếu có).</p>
                </div>
              </div>
            </div>
            <div className="modal-footer-modern">
              <button onClick={() => setShowScheduleModal(false)} className="btn-secondary">
                Hủy
              </button>
              <button onClick={handleScheduleReport} className="btn-primary" disabled={loading}>
                {loading ? 'Đang lên lịch...' : 'Xác nhận'}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Empty State */}
      {!reportData && !loading && (
        <div className="section-card">
          <div className="empty-state">
            <span className="empty-icon">📊</span>
            <h3>Tạo Báo Cáo Mới</h3>
            <p>Chọn cấu hình báo cáo ở trên và click "Tạo Báo Cáo" để bắt đầu</p>
            <p style={{ fontSize: '14px', color: 'var(--gray)', marginTop: '8px' }}>
              Báo cáo được tạo từ lịch sử phân tích của bạn, không cần upload file CSV
            </p>
          </div>
        </div>
      )}
    </div>
  )
}
