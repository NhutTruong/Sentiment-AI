import React, {useState, useEffect, useMemo} from 'react'
import axios from 'axios'
import { Bar, Doughnut, Line } from 'react-chartjs-2'
import { useDebounce } from '../hooks/useDebounce'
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
import { useToast } from '../components/Toast'
import { validateShopeeURL } from '../utils/validation'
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

export default function Batch(){
  // Mode: 'products' or 'texts'
  const [mode, setMode] = useState('products') // 'products' or 'texts'
  
  // Products mode
  const [productUrls, setProductUrls] = useState([''])
  const [limit, setLimit] = useState(500)
  const [saveTracking, setSaveTracking] = useState(true)
  const [includeRecommendation, setIncludeRecommendation] = useState(false)
  
  // Texts mode
  const [uploadedFile, setUploadedFile] = useState(null)
  const [uploadedTexts, setUploadedTexts] = useState([])
  const [fileLoading, setFileLoading] = useState(false)
  const [saveHistory, setSaveHistory] = useState(true)
  
  // Common
  const [engine, setEngine] = useState('phobert')
  const [loading, setLoading] = useState(false)
  const [progress, setProgress] = useState(0)
  const [currentJob, setCurrentJob] = useState(null)
  const [results, setResults] = useState(null)
  const [error, setError] = useState(null)
  
  // Job history
  const [jobHistory, setJobHistory] = useState([])
  const [selectedJob, setSelectedJob] = useState(null)
  
  // Comparison
  const [selectedJobs, setSelectedJobs] = useState([])
  const [compareData, setCompareData] = useState(null)
  
  // Filter and search for results
  const [searchText, setSearchText] = useState('')
  const [filterSentiment, setFilterSentiment] = useState('all')
  const debouncedSearchText = useDebounce(searchText, 300)
  
  const { showToast } = useToast()

  // Load job history from localStorage
  useEffect(() => {
    try {
      const saved = localStorage.getItem('batch_job_history')
      if (saved) {
        const history = JSON.parse(saved)
        setJobHistory(history)
        // Auto-select latest job
        if (history.length > 0 && !selectedJob) {
          setSelectedJob(history[0].id)
        }
      }
    } catch (e) {
      console.error('Error loading job history:', e)
    }
  }, [])

  // Load selected job data
  useEffect(() => {
    if (selectedJob) {
      const job = jobHistory.find(j => j.id === selectedJob)
      if (job && job.results) {
        setResults(job.results)
        setCurrentJob(job)
      }
    }
  }, [selectedJob, jobHistory])

  // Add product URL input
  function addProductUrl() {
    setProductUrls([...productUrls, ''])
  }

  // Remove product URL input
  function removeProductUrl(index) {
    if (productUrls.length > 1) {
      setProductUrls(productUrls.filter((_, i) => i !== index))
    }
  }

  // Update product URL
  function updateProductUrl(index, value) {
    const updated = [...productUrls]
    updated[index] = value
    setProductUrls(updated)
  }

  // Validate all URLs
  function validateUrls() {
    const validUrls = productUrls.filter(url => url.trim() && validateShopeeURL(url.trim()))
    return validUrls.length > 0
  }

  // Run batch analysis
  async function handleBatchAnalyze(){
    const validUrls = productUrls
      .map(url => url.trim())
      .filter(url => url && validateShopeeURL(url))
    
    if(validUrls.length === 0) {
      showToast('Vui lòng nhập ít nhất một URL sản phẩm Shopee hợp lệ', 'warning')
      return
    }

    if(validUrls.length > 20) {
      showToast('Tối đa 20 sản phẩm mỗi lần xử lý', 'warning')
      return
    }
    
    setLoading(true)
    setError(null)
    setProgress(0)
    setResults(null)

    const jobId = `batch_${Date.now()}`
    const job = {
      id: jobId,
      product_urls: validUrls,
      limit,
      engine,
      status: 'processing',
      startedAt: new Date().toISOString(),
      progress: 0
    }

    setCurrentJob(job)

    try{
      // Simulate progress for better UX
      const progressInterval = setInterval(() => {
        setProgress(prev => {
          if (prev >= 90) return prev
          return prev + Math.random() * 5
        })
      }, 500)

      const response = await axios.post(
        `${BASE}/products/batch-analyze`,
        {
          product_urls: validUrls,
          limit,
          engine,
          save_tracking: saveTracking,
          include_recommendation: includeRecommendation
        },
        {
          headers: {
            'Authorization': `Bearer ${localStorage.getItem('AUTH_TOKEN') || ''}`
          }
        }
      )

      clearInterval(progressInterval)
      setProgress(100)

      const batchResults = response.data
      
      // Process results
      const processedResults = {
        job_id: jobId,
        total_products: validUrls.length,
        successful: batchResults.results?.filter(r => !r.error).length || 0,
        failed: batchResults.results?.filter(r => r.error).length || 0,
        products: batchResults.results || [],
        summary: calculateSummary(batchResults.results || []),
        generated_at: new Date().toISOString()
      }

      // Update job
      job.status = 'completed'
      job.completedAt = new Date().toISOString()
      job.progress = 100
      job.results = processedResults

      // Save to history
      const updatedHistory = [job, ...jobHistory.slice(0, 49)] // Keep last 50 jobs
      setJobHistory(updatedHistory)
      localStorage.setItem('batch_job_history', JSON.stringify(updatedHistory))

      setResults(processedResults)
      setCurrentJob(job)
      setSelectedJob(jobId)

      showToast(`Đã phân tích thành công ${processedResults.successful}/${processedResults.total_products} sản phẩm!`, 'success')
    }catch(e){
      console.error('Batch analyze error:', e)
      const errorMsg = e.response?.data?.detail || e.message || 'Lỗi khi phân tích hàng loạt'
      setError(errorMsg)
      
      if (currentJob) {
        currentJob.status = 'failed'
        currentJob.error = errorMsg
        currentJob.completedAt = new Date().toISOString()
        const updatedHistory = [currentJob, ...jobHistory.filter(j => j.id !== currentJob.id)]
        setJobHistory(updatedHistory)
        localStorage.setItem('batch_job_history', JSON.stringify(updatedHistory))
      }
      
      showToast(errorMsg, 'error', 5000)
    }finally{
        setLoading(false)
      setProgress(0)
    }
  }

  // File upload and parsing
  async function handleFileUpload(event) {
    const file = event.target.files[0]
    if (!file) return

    setFileLoading(true)
    setUploadedFile(file)
    setUploadedTexts([])

    try {
      const fileType = file.name.split('.').pop().toLowerCase()
      let texts = []

      if (fileType === 'txt') {
        // Read TXT file
        const text = await file.text()
        texts = text.split('\n')
          .map(line => line.trim())
          .filter(line => line.length > 0)
      } else if (fileType === 'csv') {
        // Read CSV file
        const text = await file.text()
        const lines = text.split('\n')
        // Assume first column is text, or use all columns
        texts = lines
          .slice(1) // Skip header
          .map(line => {
            const cols = line.split(',').map(c => c.trim().replace(/^"|"$/g, ''))
            return cols[0] || line.trim() // Use first column or whole line
          })
          .filter(line => line.length > 0)
      } else if (fileType === 'xlsx' || fileType === 'xls') {
        // Read Excel file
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

          const arrayBuffer = await file.arrayBuffer()
          const workbook = window.XLSX.read(arrayBuffer, { type: 'array' })
          const firstSheet = workbook.Sheets[workbook.SheetNames[0]]
          const jsonData = window.XLSX.utils.sheet_to_json(firstSheet)
          
          // Assume first column contains text
          texts = jsonData
            .map(row => {
              const firstKey = Object.keys(row)[0]
              return String(row[firstKey] || '').trim()
            })
            .filter(text => text.length > 0)
        } catch (e) {
          showToast('Lỗi khi đọc file Excel: ' + e.message, 'error')
          setFileLoading(false)
          return
        }
      } else {
        showToast('Định dạng file không được hỗ trợ. Vui lòng sử dụng TXT, CSV hoặc Excel.', 'warning')
        setFileLoading(false)
        return
      }

      if (texts.length === 0) {
        showToast('Không tìm thấy dữ liệu trong file', 'warning')
        setFileLoading(false)
        return
      }

      if (texts.length > 10000) {
        showToast('File quá lớn. Tối đa 10,000 comments mỗi lần xử lý.', 'warning')
        texts = texts.slice(0, 10000)
      }

      setUploadedTexts(texts)
      showToast(`Đã tải ${texts.length} comments từ file!`, 'success')
    } catch (e) {
      console.error('File upload error:', e)
      showToast('Lỗi khi đọc file: ' + e.message, 'error')
    } finally {
      setFileLoading(false)
    }
  }

  // Batch text analysis
  async function handleBatchTextAnalyze() {
    if (uploadedTexts.length === 0) {
      showToast('Vui lòng upload file chứa comments', 'warning')
      return
    }
    
    setLoading(true)
    setError(null)
    setProgress(0)
    setResults(null)
    
    const jobId = `text_batch_${Date.now()}`
    const job = {
      id: jobId,
      texts_count: uploadedTexts.length,
      engine,
      status: 'processing',
      startedAt: new Date().toISOString(),
      progress: 0,
      mode: 'texts'
    }

    setCurrentJob(job)

    try {
      // Simulate progress
      const progressInterval = setInterval(() => {
        setProgress(prev => {
          if (prev >= 90) return prev
          return prev + Math.random() * 3
        })
      }, 500)

      const response = await axios.post(
        `${BASE}/texts/batch-analyze`,
        {
          texts: uploadedTexts,
          engine: engine,
          save_history: saveHistory
        },
        {
          headers: {
            'Authorization': `Bearer ${localStorage.getItem('AUTH_TOKEN') || ''}`
          }
        }
      )

      clearInterval(progressInterval)
      setProgress(100)

      const batchResults = response.data

      // Process results for display - map statistics to summary for consistency
      const processedResults = {
        job_id: jobId,
        total: batchResults.total,
        processed: batchResults.analyzed || batchResults.processed,
        successful: batchResults.analyzed || batchResults.successful,
        failed: batchResults.failed,
        results: batchResults.results || [],
        summary: batchResults.statistics ? {
          positive_count: batchResults.statistics.sentiment_counts?.positive || 0,
          negative_count: batchResults.statistics.sentiment_counts?.negative || 0,
          neutral_count: batchResults.statistics.sentiment_counts?.neutral || 0,
          sentiment_counts: batchResults.statistics.sentiment_counts || { positive: 0, negative: 0, neutral: 0 },
          sentiment_percentages: batchResults.statistics.sentiment_percentages || { positive: 0, negative: 0, neutral: 0 },
          average_score: batchResults.statistics.average_score || 0,
          engine: batchResults.statistics.engine || engine
        } : batchResults.summary,
        statistics: batchResults.statistics,
        engine: batchResults.statistics?.engine || batchResults.engine || engine,
        generated_at: new Date().toISOString(),
        mode: 'texts'
      }

      // Update job
      job.status = 'completed'
      job.completedAt = new Date().toISOString()
      job.progress = 100
      job.results = processedResults

      // Save to history
      const updatedHistory = [job, ...jobHistory.slice(0, 49)]
      setJobHistory(updatedHistory)
      localStorage.setItem('batch_job_history', JSON.stringify(updatedHistory))

      setResults(processedResults)
      setCurrentJob(job)
      setSelectedJob(jobId)

      showToast(`Đã phân tích thành công ${processedResults.successful}/${processedResults.total} comments!`, 'success')
    } catch (e) {
      console.error('Batch text analyze error:', e)
      const errorMsg = e.response?.data?.detail || e.message || 'Lỗi khi phân tích hàng loạt'
      setError(errorMsg)

      if (currentJob) {
        currentJob.status = 'failed'
        currentJob.error = errorMsg
        currentJob.completedAt = new Date().toISOString()
        const updatedHistory = [currentJob, ...jobHistory.filter(j => j.id !== currentJob.id)]
        setJobHistory(updatedHistory)
        localStorage.setItem('batch_job_history', JSON.stringify(updatedHistory))
      }

      showToast(errorMsg, 'error', 5000)
    } finally {
      setLoading(false)
      setProgress(0)
    }
  }

  // Calculate summary from results
  function calculateSummary(products) {
    if (!products || products.length === 0) return null

    const successful = products.filter(p => !p.error && p.product)
    if (successful.length === 0) return null

    let totalReviews = 0
    let totalPositive = 0
    let totalNegative = 0
    let totalNeutral = 0
    let totalRating = 0
    let ratingCount = 0

    successful.forEach(p => {
      const product = p.product
      totalReviews += product.total_reviews || 0
      totalPositive += product.sentiment_counts?.positive || 0
      totalNegative += product.sentiment_counts?.negative || 0
      totalNeutral += product.sentiment_counts?.neutral || 0
      
      if (product.avg_rating) {
        totalRating += product.avg_rating
        ratingCount++
      }
    })

    return {
      total_reviews: totalReviews,
      total_products: successful.length,
      sentiment_counts: {
        positive: totalPositive,
        negative: totalNegative,
        neutral: totalNeutral
      },
      sentiment_percentages: {
        positive: totalReviews > 0 ? (totalPositive / totalReviews * 100).toFixed(1) : 0,
        negative: totalReviews > 0 ? (totalNegative / totalReviews * 100).toFixed(1) : 0,
        neutral: totalReviews > 0 ? (totalNeutral / totalReviews * 100).toFixed(1) : 0
      },
      avg_rating: ratingCount > 0 ? (totalRating / ratingCount).toFixed(2) : null
    }
  }

  // Compare selected jobs
  function handleCompare() {
    if (selectedJobs.length < 2) {
      showToast('Vui lòng chọn ít nhất 2 jobs để so sánh', 'warning')
      return
    }

    const jobs = jobHistory.filter(j => selectedJobs.includes(j.id))
    const comparison = {
      jobs: jobs.map(j => ({
        id: j.id,
        date: j.startedAt,
        total_products: j.results?.total_products || 0,
        successful: j.results?.successful || 0,
        summary: j.results?.summary
      })),
      insights: []
    }

    // Generate insights
    const summaries = comparison.jobs.map(j => j.summary).filter(Boolean)
    if (summaries.length > 0) {
      const avgRatings = summaries.map(s => parseFloat(s.avg_rating || 0)).filter(r => r > 0)
      if (avgRatings.length > 0) {
        const bestRating = Math.max(...avgRatings)
        const worstRating = Math.min(...avgRatings)
        if (bestRating - worstRating > 0.5) {
          comparison.insights.push({
            type: 'warning',
            message: `Chênh lệch đánh giá lớn giữa các batch: ${bestRating.toFixed(2)} vs ${worstRating.toFixed(2)} sao`
          })
        }
      }
    }

    setCompareData(comparison)
    showToast('So sánh thành công!', 'success')
  }

  // Export results - Multi-format (supports both products and texts)
  async function exportResults(format = 'json') {
    if (!results) {
      showToast('Không có dữ liệu để export', 'warning')
      return
    }

    try {
      if (format === 'json') {
        const blob = new Blob([JSON.stringify(results, null, 2)], { type: 'application/json' })
        const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
        a.download = `batch_results_${currentJob?.id || Date.now()}.json`
      a.click()
      URL.revokeObjectURL(url)
        showToast('Đã tải xuống JSON!', 'success')
      } else if (format === 'csv') {
        const rows = []
        
        if (results.mode === 'texts' && results.results) {
          // Text mode CSV
          results.results.forEach((r, idx) => {
            if (r.error) {
              rows.push({
                'STT': idx + 1,
                'Comment': r.text || r.text_preview || '',
                'Trạng thái': 'Lỗi',
                'Chi tiết': r.error
              })
            } else {
              rows.push({
                'STT': idx + 1,
                'Comment': r.text || r.text_preview || '',
                'Kết quả': r.sentiment_category || r.verdict || '',
                'Điểm': r.score || 0,
                'Độ tin cậy': r.confidence_level || '',
                'Label': r.label || ''
              })
            }
          })
        } else if (results.products) {
          // Products mode CSV
          results.products.forEach((p, idx) => {
            if (p.error) {
              rows.push({
                'STT': idx + 1,
                'URL': p.product_url,
                'Trạng thái': 'Lỗi',
                'Chi tiết': p.error
              })
            } else if (p.product) {
              rows.push({
                'STT': idx + 1,
                'URL': p.product_url,
                'Item ID': p.product.item_id,
                'Tổng đánh giá': p.product.total_reviews || 0,
                'Đánh giá TB': p.product.avg_rating || '-',
                'Tích cực': p.product.sentiment_counts?.positive || 0,
                'Tiêu cực': p.product.sentiment_counts?.negative || 0,
                'Trung tính': p.product.sentiment_counts?.neutral || 0,
                'Tỷ lệ tích cực': `${p.product.sentiment_percentages?.positive || 0}%`
              })
            }
          })
        }

        if (rows.length === 0) {
          showToast('Không có dữ liệu để export', 'warning')
          return
        }

        const csv = [
          Object.keys(rows[0] || {}).join(','),
          ...rows.map(r => Object.values(r).map(v => `"${String(v).replace(/"/g, '""')}"`).join(','))
        ].join('\n')

        const blob = new Blob(['\ufeff' + csv], { type: 'text/csv;charset=utf-8;' })
        const url = URL.createObjectURL(blob)
        const a = document.createElement('a')
        a.href = url
        a.download = `batch_results_${currentJob?.id || Date.now()}.csv`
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
          
          const rows = []
          
          if (results.mode === 'texts' && results.results) {
            // Text mode Excel
            results.results.forEach((r, idx) => {
              if (r.error) {
                rows.push({
                  'STT': idx + 1,
                  'Comment': r.text || r.text_preview || '',
                  'Trạng thái': 'Lỗi',
                  'Chi tiết': r.error
                })
              } else {
                rows.push({
                  'STT': idx + 1,
                  'Comment': r.text || r.text_preview || '',
                  'Kết quả': r.sentiment_category || r.verdict || '',
                  'Điểm': r.score || 0,
                  'Độ tin cậy': r.confidence_level || '',
                  'Label': r.label || ''
                })
              }
            })
          } else if (results.products) {
            // Products mode Excel
            results.products.forEach((p, idx) => {
              if (p.error) {
                rows.push({
                  'STT': idx + 1,
                  'URL': p.product_url,
                  'Trạng thái': 'Lỗi',
                  'Chi tiết': p.error
                })
              } else if (p.product) {
                rows.push({
                  'STT': idx + 1,
                  'URL': p.product_url,
                  'Item ID': p.product.item_id,
                  'Tổng đánh giá': p.product.total_reviews || 0,
                  'Đánh giá TB': p.product.avg_rating || '-',
                  'Tích cực': p.product.sentiment_counts?.positive || 0,
                  'Tiêu cực': p.product.sentiment_counts?.negative || 0,
                  'Trung tính': p.product.sentiment_counts?.neutral || 0,
                  'Tỷ lệ tích cực': `${p.product.sentiment_percentages?.positive || 0}%`
                })
              }
            })
          }
          
          const ws = window.XLSX.utils.json_to_sheet(rows)
          const wb = window.XLSX.utils.book_new()
          window.XLSX.utils.book_append_sheet(wb, ws, 'Results')
          window.XLSX.writeFile(wb, `batch_results_${currentJob?.id || Date.now()}.xlsx`)
          showToast('Đã tải xuống Excel!', 'success')
    } catch (e) {
          showToast('Lỗi khi tải Excel. Vui lòng thử CSV hoặc JSON.', 'warning')
        }
      }
    } catch (e) {
      showToast('Lỗi khi export: ' + e.message, 'error')
    }
  }

  // Chart data
  const summaryChartData = (results?.summary || results?.statistics) ? {
    labels: ['Tích cực', 'Tiêu cực', 'Trung tính'],
    datasets: [{
      data: results.mode === 'texts' ? [
        results.summary?.positive_count || results.summary?.sentiment_counts?.positive || 0,
        results.summary?.negative_count || results.summary?.sentiment_counts?.negative || 0,
        results.summary?.neutral_count || results.summary?.sentiment_counts?.neutral || 0
      ] : [
        results.summary?.sentiment_counts?.positive || 0,
        results.summary?.sentiment_counts?.negative || 0,
        results.summary?.sentiment_counts?.neutral || 0
      ],
      backgroundColor: ['#2F9E44', '#E03131', '#868E96']
    }]
  } : null

  const productsChartData = results?.products ? {
    labels: results.products
      .filter(p => !p.error && p.product)
      .map((p, idx) => `SP ${idx + 1}`),
    datasets: [{
      label: 'Tổng đánh giá',
      data: results.products
        .filter(p => !p.error && p.product)
        .map(p => p.product.total_reviews || 0),
      backgroundColor: '#339AF0'
    }]
  } : null

  return (
    <div className="batch-page-modern">
      {/* Header */}
      <div className="batch-header-modern">
        <div className="batch-header-content">
          <h1 className="batch-title-modern">
            <span className="batch-icon">📦</span>
            Xử Lý Hàng Loạt Sản Phẩm
          </h1>
          <p className="batch-subtitle-modern">
            Phân tích nhiều sản phẩm Shopee cùng lúc với job queue, progress tracking và lưu lịch sử
          </p>
        </div>
      </div>

      {/* Mode Switcher */}
      <div className="section-card">
        <div className="section-card-header">
          <h2>⚙️ Chọn Chế Độ Xử Lý</h2>
          <p>Chọn loại dữ liệu bạn muốn phân tích hàng loạt</p>
        </div>
        <div style={{ display: 'flex', gap: '16px', marginTop: '16px' }}>
          <button
            onClick={() => setMode('products')}
            className={mode === 'products' ? 'btn-primary' : 'btn-secondary'}
            style={{ flex: 1, padding: '16px' }}
          >
            <div style={{ fontSize: '24px', marginBottom: '8px' }}>📦</div>
            <div style={{ fontWeight: '600' }}>Phân Tích Sản Phẩm</div>
            <div style={{ fontSize: '12px', opacity: 0.8, marginTop: '4px' }}>URL sản phẩm Shopee</div>
          </button>
          <button
            onClick={() => setMode('texts')}
            className={mode === 'texts' ? 'btn-primary' : 'btn-secondary'}
            style={{ flex: 1, padding: '16px' }}
          >
            <div style={{ fontSize: '24px', marginBottom: '8px' }}>📝</div>
            <div style={{ fontWeight: '600' }}>Phân Tích Comments</div>
            <div style={{ fontSize: '12px', opacity: 0.8, marginTop: '4px' }}>Upload file (Excel, TXT, CSV)</div>
          </button>
        </div>
        </div>

      {/* Configuration */}
      <div className="section-card">
        <div className="section-card-header">
          <h2>⚙️ Cấu Hình Batch</h2>
          <p>
            {mode === 'products' 
              ? 'Nhập danh sách URL sản phẩm Shopee cần phân tích'
              : 'Upload file chứa comments để phân tích hàng loạt với PhoBERT'}
          </p>
        </div>

        {mode === 'products' ? (
          <div className="form-grid">
          <div className="form-group" style={{ gridColumn: '1 / -1' }}>
            <label className="form-label">
              <span className="label-icon">🔗</span>
              URLs Sản Phẩm (Tối đa 20)
            </label>
            {productUrls.map((url, index) => (
              <div key={index} style={{ display: 'flex', gap: '8px', marginBottom: '8px' }}>
            <input 
                  type="text"
                  value={url}
                  onChange={e => updateProductUrl(index, e.target.value)}
                  placeholder={`https://shopee.vn/product-name-i.123456.7890123`}
                  className="form-input"
              disabled={loading}
                  style={{ flex: 1 }}
                />
                {productUrls.length > 1 && (
                  <button
                    onClick={() => removeProductUrl(index)}
                    className="btn-secondary"
                    disabled={loading}
                    style={{ padding: '8px 16px' }}
                  >
                    ✕
                  </button>
                )}
              </div>
            ))}
            {productUrls.length < 20 && (
              <button
                onClick={addProductUrl}
                className="btn-secondary"
                disabled={loading}
                style={{ marginTop: '8px' }}
              >
                + Thêm URL
              </button>
            )}
            </div>

          <div className="form-group">
            <label className="form-label">
              <span className="label-icon">📊</span>
              Số lượng reviews/sản phẩm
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
            <label className="form-label">
              <input
                type="checkbox"
                checked={saveTracking}
                onChange={e => setSaveTracking(e.target.checked)}
                disabled={loading}
                style={{ marginRight: '8px' }}
              />
              💾 Lưu tracking (theo dõi thay đổi theo thời gian)
            </label>
            </div>

          <div className="form-group" style={{ gridColumn: '1 / -1' }}>
            <label className="form-label">
              <input
                type="checkbox"
                checked={includeRecommendation}
                onChange={e => setIncludeRecommendation(e.target.checked)}
                disabled={loading}
                style={{ marginRight: '8px' }}
              />
              💡 Bao gồm recommendations
            </label>
          </div>

          <div className="form-group" style={{ gridColumn: '1 / -1' }}>
            <button
              onClick={handleBatchAnalyze}
              disabled={loading || !validateUrls()}
              className="btn-primary btn-large"
              style={{ width: '100%' }}
            >
              {loading ? (
                <>
                  <span className="spinner-modern"></span>
                  Đang xử lý... {Math.round(progress)}%
                </>
              ) : (
                <>
                  <span>🚀</span>
                  Bắt Đầu Phân Tích Hàng Loạt
                </>
              )}
            </button>
          </div>
          </div>
        ) : (
          <div className="form-grid">
            <div className="form-group" style={{ gridColumn: '1 / -1' }}>
              <label className="form-label">
                <span className="label-icon">📁</span>
                Upload File Comments (TXT, CSV, Excel)
              </label>
              <div style={{
                border: '2px dashed var(--border)',
                borderRadius: '12px',
                padding: '32px',
                textAlign: 'center',
                background: 'var(--bg-secondary)',
                transition: 'all 0.3s ease',
                cursor: fileLoading ? 'wait' : 'pointer'
              }}
              onDragOver={(e) => {
                e.preventDefault()
                e.currentTarget.style.borderColor = 'var(--primary)'
                e.currentTarget.style.background = 'rgba(51, 154, 240, 0.05)'
              }}
              onDragLeave={(e) => {
                e.currentTarget.style.borderColor = 'var(--border)'
                e.currentTarget.style.background = 'var(--bg-secondary)'
              }}
              onDrop={(e) => {
                e.preventDefault()
                e.currentTarget.style.borderColor = 'var(--border)'
                e.currentTarget.style.background = 'var(--bg-secondary)'
                const file = e.dataTransfer.files[0]
                if (file) {
                  const event = { target: { files: [file] } }
                  handleFileUpload(event)
                }
              }}
              >
                <input
                  type="file"
                  accept=".txt,.csv,.xlsx,.xls"
                  onChange={handleFileUpload}
                  disabled={fileLoading || loading}
                  style={{ display: 'none' }}
                  id="file-upload-input"
                />
                <label htmlFor="file-upload-input" style={{ cursor: 'pointer' }}>
                  {fileLoading ? (
                    <>
                      <div className="spinner-modern" style={{ margin: '0 auto 16px' }}></div>
                      <div>Đang đọc file...</div>
                    </>
                  ) : uploadedFile ? (
                    <>
                      <div style={{ fontSize: '48px', marginBottom: '16px' }}>✅</div>
                      <div style={{ fontWeight: '600', marginBottom: '8px' }}>{uploadedFile.name}</div>
                      <div style={{ fontSize: '14px', color: 'var(--gray)' }}>
                        {uploadedTexts.length} comments đã tải
                      </div>
                      <button
                        onClick={(e) => {
                          e.stopPropagation()
                          document.getElementById('file-upload-input').click()
                        }}
                        className="btn-secondary"
                        style={{ marginTop: '16px' }}
                      >
                        📁 Chọn File Khác
                      </button>
                    </>
                  ) : (
                    <>
                      <div style={{ fontSize: '48px', marginBottom: '16px' }}>📁</div>
                      <div style={{ fontWeight: '600', marginBottom: '8px' }}>Kéo thả file vào đây</div>
                      <div style={{ fontSize: '14px', color: 'var(--gray)', marginBottom: '16px' }}>
                        hoặc click để chọn file
                      </div>
                      <div style={{ fontSize: '12px', color: 'var(--gray)' }}>
                        Hỗ trợ: TXT, CSV, Excel (XLSX, XLS)
                      </div>
                      <div style={{ fontSize: '12px', color: 'var(--gray)', marginTop: '4px' }}>
                        Tối đa 10,000 comments mỗi file
                      </div>
                    </>
                  )}
                </label>
              </div>
            </div>

            {uploadedTexts.length > 0 && (
              <div className="form-group" style={{ gridColumn: '1 / -1' }}>
                <label className="form-label">
                  <span className="label-icon">📊</span>
                  Preview ({uploadedTexts.length} comments)
                </label>
                <div style={{
                  maxHeight: '200px',
                  overflowY: 'auto',
                  background: 'var(--bg-secondary)',
                  padding: '12px',
                  borderRadius: '8px',
                  fontSize: '14px',
                  border: '1px solid var(--border)'
                }}>
                  {uploadedTexts.slice(0, 5).map((text, idx) => (
                    <div key={idx} style={{ marginBottom: '8px', paddingBottom: '8px', borderBottom: '1px solid var(--border)' }}>
                      <strong>#{idx + 1}:</strong> {text.substring(0, 100)}{text.length > 100 ? '...' : ''}
              </div>
                  ))}
                  {uploadedTexts.length > 5 && (
                    <div style={{ color: 'var(--gray)', fontStyle: 'italic', marginTop: '8px' }}>
                      ... và {uploadedTexts.length - 5} comments khác
            </div>
                  )}
                </div>
              </div>
            )}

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

            <div className="form-group">
              <label className="form-label">
                <input
                  type="checkbox"
                  checked={saveHistory}
                  onChange={e => setSaveHistory(e.target.checked)}
                  disabled={loading}
                  style={{ marginRight: '8px' }}
                />
                💾 Lưu vào lịch sử phân tích
              </label>
            </div>

            <div className="form-group" style={{ gridColumn: '1 / -1' }}>
            <button 
                onClick={handleBatchTextAnalyze}
                disabled={loading || uploadedTexts.length === 0}
              className="btn-primary btn-large"
                style={{ width: '100%' }}
            >
              {loading ? (
                <>
                  <span className="spinner-modern"></span>
                    Đang phân tích với PhoBERT... {Math.round(progress)}%
                </>
              ) : (
                <>
                  <span>🚀</span>
                    Bắt Đầu Phân Tích {uploadedTexts.length} Comments
                </>
              )}
            </button>
              </div>
          </div>
        )}
      </div>

      {loading && (
        <div className="section-card" style={{ marginTop: '20px' }}>
          <div className="progress-modern">
            <div className="progress-info">
              <span className="progress-label">
                {mode === 'products' 
                  ? `Đang xử lý ${productUrls.filter(u => u.trim()).length} sản phẩm...`
                  : `Đang phân tích ${uploadedTexts.length} comments với PhoBERT...`}
              </span>
              <span className="progress-text">{Math.round(progress)}%</span>
            </div>
            <div className="progress-bar-modern">
              <div 
                className="progress-fill-modern" 
                style={{width: `${progress}%`}}
              ></div>
            </div>
          </div>
        </div>
      )}

      {/* Error */}
      {error && (
        <div className="section-card" style={{ marginTop: '20px' }}>
          <div className="alert-modern alert-error">
            <span className="alert-icon">⚠️</span>
            <div className="alert-content">
              <strong>Lỗi</strong>
              <p>{error}</p>
            </div>
          </div>
        </div>
      )}

      {/* Job History */}
      {jobHistory.length > 0 && (
          <div className="section-card">
            <div className="section-card-header">
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', width: '100%', flexWrap: 'wrap', gap: '16px' }}>
                <div>
                <h2>📜 Lịch Sử Jobs</h2>
                <p>{jobHistory.length} jobs đã thực hiện</p>
                </div>
              <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
                {selectedJobs.length >= 2 && (
                  <button
                    onClick={handleCompare}
                    className="btn-primary"
                  >
                    🔄 So Sánh ({selectedJobs.length})
                  </button>
                )}
                <button
                  onClick={() => {
                    setJobHistory([])
                    localStorage.removeItem('batch_job_history')
                    setSelectedJob(null)
                    setResults(null)
                    showToast('Đã xóa tất cả lịch sử!', 'success')
                  }}
                  className="btn-secondary"
                >
                  🗑️ Xóa Tất Cả
                </button>
              </div>
              </div>
            </div>

          <div className="job-history-grid" style={{ 
            display: 'grid', 
            gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))', 
            gap: '16px',
            marginTop: '20px'
          }}>
            {jobHistory.map(job => (
              <div
                key={job.id}
                className="job-card-modern"
                style={{
                  background: 'white',
                  borderRadius: '12px',
                  padding: '20px',
                  border: '2px solid',
                  borderColor: selectedJob === job.id ? 'var(--primary)' : 
                              selectedJobs.includes(job.id) ? 'var(--success)' : 'var(--border)',
                  cursor: 'pointer',
                  transition: 'all 0.3s ease'
                }}
                onClick={() => {
                  if (selectedJobs.includes(job.id)) {
                    setSelectedJobs(selectedJobs.filter(id => id !== job.id))
                  } else {
                    setSelectedJob(job.id)
                  }
                }}
                onContextMenu={(e) => {
                  e.preventDefault()
                  if (selectedJobs.includes(job.id)) {
                    setSelectedJobs(selectedJobs.filter(id => id !== job.id))
                  } else {
                    setSelectedJobs([...selectedJobs, job.id])
                  }
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '12px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <span style={{ fontSize: '24px' }}>📦</span>
                    <strong>Job {job.id.split('_')[1]}</strong>
                </div>
                  <span className={`badge-modern ${
                    job.status === 'completed' ? 'badge-success' :
                    job.status === 'failed' ? 'badge-danger' : 'badge-warning'
                  }`}>
                    {job.status === 'completed' ? '✅' : job.status === 'failed' ? '❌' : '⏳'} {job.status}
                  </span>
                </div>
                <div style={{ fontSize: '14px', color: 'var(--gray)', marginBottom: '12px' }}>
                  <div>Sản phẩm: {job.product_urls?.length || 0}</div>
                  <div>Thời gian: {new Date(job.startedAt).toLocaleString('vi-VN')}</div>
              </div>
                {job.results && (
                  <div style={{ display: 'flex', gap: '16px', marginTop: '12px' }}>
                    <div>
                      <div style={{ fontSize: '20px', fontWeight: '700', color: 'var(--primary)' }}>
                        {job.results.successful}/{job.results.total_products}
                </div>
                      <div style={{ fontSize: '12px', color: 'var(--gray)' }}>Thành công</div>
                  </div>
                    {job.results.summary && (
                      <>
                        <div>
                          <div style={{ fontSize: '20px', fontWeight: '700', color: 'var(--success)' }}>
                            {job.results.summary.total_reviews}
                </div>
                          <div style={{ fontSize: '12px', color: 'var(--gray)' }}>Đánh giá</div>
              </div>
                        {job.results.summary.avg_rating && (
                          <div>
                            <div style={{ fontSize: '20px', fontWeight: '700', color: 'var(--warning)' }}>
                              {job.results.summary.avg_rating}
                            </div>
                            <div style={{ fontSize: '12px', color: 'var(--gray)' }}>Sao TB</div>
                          </div>
                        )}
                      </>
                    )}
                  </div>
                )}
                {selectedJobs.includes(job.id) && (
                  <div style={{ 
                    marginTop: '12px', 
                    padding: '8px', 
                    background: 'var(--success)', 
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

      {/* Results */}
      {results && (
        <div className="results-section-modern">
          {/* Summary Stats */}
          <div className="section-card">
            <div className="section-card-header">
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', width: '100%', flexWrap: 'wrap', gap: '16px' }}>
                <div>
                  <h2>📊 Kết Quả Tổng Hợp</h2>
                  <p>Job ID: {currentJob?.id}</p>
                </div>
                <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
                  <button onClick={() => exportResults('json')} className="btn-secondary btn-small" title="Tải JSON">
                    📥 JSON
                  </button>
                  <button onClick={() => exportResults('csv')} className="btn-secondary btn-small" title="Tải CSV">
                    📊 CSV
                  </button>
                  <button onClick={() => exportResults('excel')} className="btn-secondary btn-small" title="Tải Excel">
                    📈 Excel
                  </button>
                  </div>
                </div>
              </div>

            {(results.summary || results.statistics) && (
              <>
                <div className="stats-grid">
                  {results.mode === 'texts' ? (
                    <>
                      <StatCard
                        title="Tổng Comments"
                        value={results.total}
                        subtitle={`${results.successful} thành công, ${results.failed} lỗi`}
                        icon="📝"
                        variant="info"
                      />
                      <StatCard
                        title="Tích Cực"
                        value={results.summary?.positive_count || results.summary?.sentiment_counts?.positive || 0}
                        subtitle={`${results.summary?.sentiment_percentages?.positive || 0}%`}
                        icon="✅"
                        variant="success"
                      />
                      <StatCard
                        title="Tiêu Cực"
                        value={results.summary?.negative_count || results.summary?.sentiment_counts?.negative || 0}
                        subtitle={`${results.summary?.sentiment_percentages?.negative || 0}%`}
                        icon="❌"
                        variant="danger"
                      />
                      <StatCard
                        title="Trung Tính"
                        value={results.summary?.neutral_count || results.summary?.sentiment_counts?.neutral || 0}
                        subtitle={`${results.summary?.sentiment_percentages?.neutral || 0}%`}
                        icon="⚪"
                        variant="info"
                      />
                      {results.summary?.average_score && (
                        <StatCard
                          title="Điểm TB"
                          value={results.summary.average_score.toFixed(3)}
                          subtitle="sentiment score"
                          icon="📊"
                          variant="info"
                        />
                      )}
                    </>
                  ) : (
                    <>
                      <StatCard
                        title="Tổng Sản Phẩm"
                        value={results.total_products}
                        subtitle={`${results.successful} thành công, ${results.failed} lỗi`}
                        icon="📦"
                        variant="info"
                      />
                      <StatCard
                        title="Tổng Đánh Giá"
                        value={results.summary?.total_reviews || 0}
                        subtitle={`từ ${results.summary?.total_products || 0} sản phẩm`}
                        icon="📝"
                        variant="info"
                      />
                      {results.summary?.avg_rating && (
                        <StatCard
                          title="Đánh Giá TB"
                          value={results.summary.avg_rating}
                          subtitle="trên 5 sao"
                          icon="⭐"
                          variant="success"
                        />
                      )}
                      <StatCard
                        title="Tích Cực"
                        value={results.summary?.sentiment_counts?.positive || 0}
                        subtitle={`${results.summary?.sentiment_percentages?.positive || 0}%`}
                        icon="✅"
                        variant="success"
                      />
                      <StatCard
                        title="Tiêu Cực"
                        value={results.summary?.sentiment_counts?.negative || 0}
                        subtitle={`${results.summary?.sentiment_percentages?.negative || 0}%`}
                        icon="❌"
                        variant="danger"
                      />
                    </>
                  )}
            </div>

                {summaryChartData && (
                  <div className="charts-section-modern" style={{ marginTop: '24px' }}>
                    <div className="chart-card-modern">
                      <h3>📊 Phân Bố Cảm Xúc Tổng Hợp</h3>
                      <div style={{ height: '300px', position: 'relative' }}>
                        <Doughnut
                          data={summaryChartData}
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
          </div>
                )}
              </>
            )}

            {/* Results List - Products or Texts */}
            {results.mode === 'texts' ? (
              <div className="section-card" style={{ marginTop: '24px' }}>
            <div className="section-card-header">
                  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', width: '100%', flexWrap: 'wrap', gap: '16px' }}>
                    <div>
                      <h2>📋 Chi Tiết Comments</h2>
                      <p>{results.total || results.processed} comments - {results.successful || results.analyzed} thành công, {results.failed} lỗi</p>
                    </div>
                    <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
                      <input
                        type="text"
                        placeholder="🔍 Tìm kiếm comment..."
                        value={searchText}
                        onChange={e => setSearchText(e.target.value)}
                        className="form-input"
                        style={{ minWidth: '200px' }}
                      />
                      <select
                        value={filterSentiment}
                        onChange={e => setFilterSentiment(e.target.value)}
                        className="form-input"
                        style={{ minWidth: '150px' }}
                      >
                        <option value="all">Tất cả cảm xúc</option>
                        <option value="positive">Tích cực</option>
                        <option value="negative">Tiêu cực</option>
                        <option value="neutral">Trung tính</option>
                      </select>
                    </div>
                  </div>
            </div>
            
            <div className="table-container">
              <table className="modern-table">
                <thead>
                  <tr>
                    <th>STT</th>
                        <th>Comment</th>
                        <th>Kết quả</th>
                        <th>Điểm</th>
                    <th>Độ tin cậy</th>
                        <th>Trạng thái</th>
                  </tr>
                </thead>
                <tbody>
                      {(() => {
                        // Filter and search
                        let filtered = results.results || [];
                        
                        if (debouncedSearchText) {
                          const searchLower = debouncedSearchText.toLowerCase();
                          filtered = filtered.filter(r => 
                            (r.text || r.text_preview || '').toLowerCase().includes(searchLower)
                          );
                        }
                        
                        if (filterSentiment !== 'all') {
                          filtered = filtered.filter(r => {
                            if (filterSentiment === 'positive') return r.is_positive === true;
                            if (filterSentiment === 'negative') return r.is_negative === true;
                            if (filterSentiment === 'neutral') return !r.is_positive && !r.is_negative;
                            return true;
                          });
                        }
                        
                        return filtered.slice(0, 100).map((r, idx) => (
                    <tr key={idx}>
                      <td>{idx + 1}</td>
                          <td className="text-cell" title={r.text || r.text_preview}>
                            <div style={{ maxWidth: '400px', wordBreak: 'break-word' }}>
                              {r.text_preview || r.text || '-'}
                            </div>
                      </td>
                      <td>
                            <span className={`badge-modern ${
                              r.is_positive ? 'badge-success' : 
                              r.is_positive === false ? 'badge-danger' : 
                              r.sentiment_label?.toLowerCase().includes('pos') ? 'badge-success' :
                              r.sentiment_label?.toLowerCase().includes('neg') ? 'badge-danger' : 'badge-info'
                        }`}>
                              {r.sentiment_category || 
                               (r.is_positive ? 'Tích cực' : r.is_positive === false ? 'Tiêu cực' : 'Trung tính') ||
                               (r.sentiment_label?.toLowerCase().includes('pos') ? 'Tích cực' : 
                                r.sentiment_label?.toLowerCase().includes('neg') ? 'Tiêu cực' : 'Trung tính') ||
                               r.verdict || '-'}
                        </span>
                      </td>
                      <td>
                            <strong>{r.sentiment_score !== undefined ? r.sentiment_score.toFixed(3) : 
                                     r.score !== undefined ? r.score.toFixed(3) : '-'}</strong>
                          </td>
                          <td>
                            {(() => {
                              const score = r.sentiment_score !== undefined ? r.sentiment_score : r.score;
                              const confidence = score > 0.8 ? 'Cao' : score > 0.6 ? 'Trung bình' : 'Thấp';
                              return (
                                <span className={`badge-modern ${
                                  confidence === 'Cao' ? 'badge-success' :
                                  confidence === 'Trung bình' ? 'badge-warning' : 'badge-danger'
                                }`}>
                                  {r.confidence_level || confidence}
                                </span>
                              );
                            })()}
                      </td>
                          <td>
                            {r.error ? (
                              <span className="badge-modern badge-danger" title={r.error}>
                                ❌ Lỗi
                              </span>
                            ) : (
                              <span className="badge-modern badge-success">✅ Thành công</span>
                            )}
                          </td>
                    </tr>
                      ));
                      })()}
                </tbody>
              </table>
                  {(() => {
                    let filtered = results.results || [];
                    if (debouncedSearchText) {
                      const searchLower = debouncedSearchText.toLowerCase();
                      filtered = filtered.filter(r => 
                        (r.text || r.text_preview || '').toLowerCase().includes(searchLower)
                      );
                    }
                    if (filterSentiment !== 'all') {
                      filtered = filtered.filter(r => {
                        if (filterSentiment === 'positive') return r.is_positive === true;
                        if (filterSentiment === 'negative') return r.is_negative === true;
                        if (filterSentiment === 'neutral') return !r.is_positive && !r.is_negative;
                        return true;
                      });
                    }
                    return filtered.length > 100 ? (
                      <div style={{ padding: '16px', textAlign: 'center', color: 'var(--gray)' }}>
                        Hiển thị 100/{filtered.length} comments (từ {results.results.length} tổng cộng). Export để xem tất cả.
                      </div>
                    ) : null;
                  })()}
                </div>
              </div>
            ) : (
              <div className="section-card" style={{ marginTop: '24px' }}>
                <div className="section-card-header">
                  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', width: '100%', flexWrap: 'wrap', gap: '16px' }}>
                    <div>
                      <h2>📋 Chi Tiết Sản Phẩm</h2>
                      <p>{results.products?.length || 0} sản phẩm - {results.successful} thành công, {results.failed} lỗi</p>
                    </div>
                  </div>
            </div>
            
                <div className="table-container">
                  <table className="modern-table">
                    <thead>
                      <tr>
                        <th>STT</th>
                        <th>URL</th>
                        <th>Item ID</th>
                        <th>Tổng đánh giá</th>
                        <th>Đánh giá TB</th>
                        <th>Tích cực</th>
                        <th>Tiêu cực</th>
                        <th>Tỷ lệ tích cực</th>
                        <th>Trạng thái</th>
                      </tr>
                    </thead>
                    <tbody>
                      {results.products?.map((p, idx) => (
                        <tr key={idx}>
                          <td>{idx + 1}</td>
                          <td className="text-cell" title={p.product_url}>
                            {p.error ? (
                              <span style={{ color: 'var(--gray)' }}>{p.product_url?.substring(0, 50) || '-'}...</span>
                            ) : (
                              <a href={p.product_url} target="_blank" rel="noopener noreferrer" style={{ color: 'var(--primary)' }}>
                                {p.product_url?.substring(0, 50) || '-'}...
                              </a>
                            )}
                          </td>
                          <td><code style={{ fontSize: '12px', background: '#f8fafc', padding: '2px 6px', borderRadius: '4px' }}>{p.error ? '-' : (p.product?.item_id || '-')}</code></td>
                          <td><strong>{p.error ? '-' : (p.product?.total_reviews || 0)}</strong></td>
                          <td>
                            {p.error ? '-' : (p.product?.avg_rating ? (
                              <span className="badge-modern badge-success">
                                {p.product.avg_rating} ⭐
                              </span>
                            ) : '-')}
                          </td>
                          <td>
                            <span style={{ color: 'var(--success)', fontWeight: '600' }}>
                              {p.error ? '-' : (p.product?.sentiment_counts?.positive || 0)}
                            </span>
                          </td>
                          <td>
                            <span style={{ color: 'var(--danger)', fontWeight: '600' }}>
                              {p.error ? '-' : (p.product?.sentiment_counts?.negative || 0)}
                            </span>
                          </td>
                          <td>
                            {p.error ? '-' : (
                              <span className={`badge-modern ${
                                parseFloat(p.product?.sentiment_percentages?.positive || 0) > 70 ? 'badge-success' :
                                parseFloat(p.product?.sentiment_percentages?.positive || 0) > 50 ? 'badge-warning' : 'badge-danger'
                              }`}>
                                {p.product?.sentiment_percentages?.positive || 0}%
                              </span>
                            )}
                          </td>
                          <td>
                            {p.error ? (
                              <span className="badge-modern badge-danger" title={p.error}>
                                ❌ Lỗi
                              </span>
                            ) : (
                              <span className="badge-modern badge-success">✅ Thành công</span>
                            )}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Compare View */}
      {compareData && (
        <div className="section-card">
          <div className="section-card-header">
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', width: '100%' }}>
              <div>
                <h2>🔄 So Sánh Jobs</h2>
                <p>So sánh {compareData.jobs.length} jobs</p>
              </div>
              <button
                onClick={() => {
                  setCompareData(null)
                  setSelectedJobs([])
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
                  {compareData.jobs.map((j, idx) => (
                    <th key={idx}>Job {j.id.split('_')[1]}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td><strong>Tổng sản phẩm</strong></td>
                  {compareData.jobs.map((j, idx) => (
                    <td key={idx}>{j.total_products}</td>
                  ))}
                </tr>
                {compareData.jobs[0].summary && (
                  <>
                    <tr>
                      <td><strong>Tổng đánh giá</strong></td>
                      {compareData.jobs.map((j, idx) => (
                        <td key={idx}>{j.summary?.total_reviews || 0}</td>
                      ))}
                    </tr>
                    <tr>
                      <td><strong>Đánh giá TB</strong></td>
                      {compareData.jobs.map((j, idx) => (
                        <td key={idx}>
                          {j.summary?.avg_rating ? (
                            <span className="badge-modern badge-success">
                              {j.summary.avg_rating} ⭐
                            </span>
                          ) : '-'}
                        </td>
                      ))}
                    </tr>
                    <tr>
                      <td><strong>Tích cực</strong></td>
                      {compareData.jobs.map((j, idx) => (
                        <td key={idx}>
                          {j.summary?.sentiment_counts?.positive || 0} ({j.summary?.sentiment_percentages?.positive || 0}%)
                        </td>
                      ))}
                    </tr>
                    <tr>
                      <td><strong>Tiêu cực</strong></td>
                      {compareData.jobs.map((j, idx) => (
                        <td key={idx}>
                          {j.summary?.sentiment_counts?.negative || 0} ({j.summary?.sentiment_percentages?.negative || 0}%)
                        </td>
                      ))}
                    </tr>
                  </>
                )}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Empty State */}
      {!results && !loading && jobHistory.length === 0 && (
        <div className="section-card">
          <div className="empty-state">
            <span className="empty-icon">📦</span>
            <h3>Bắt Đầu Xử Lý Hàng Loạt</h3>
            <p>Nhập danh sách URL sản phẩm Shopee ở trên để bắt đầu phân tích hàng loạt</p>
          </div>
        </div>
      )}
    </div>
  )
}
