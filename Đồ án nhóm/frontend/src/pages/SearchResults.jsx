import React, { useState, useEffect, useCallback } from 'react'
import { useSearchParams, Link } from 'react-router-dom'
import { search } from '../api'
import { useToast } from '../components/Toast'

export default function SearchResults() {
  const [searchParams] = useSearchParams()
  const query = searchParams.get('q') || ''
  const [results, setResults] = useState(null)
  const [loading, setLoading] = useState(true)
  const [filters, setFilters] = useState({
    sentiment: '',
    type: 'all'
  })
  const { showToast } = useToast()

  const performSearch = useCallback(async () => {
    if (!query) {
      setLoading(false)
      setResults(null)
      return
    }
    
    setLoading(true)
    try {
      const res = await search(query, filters.type || 'all', filters.sentiment || null)
      setResults(res)
    } catch (e) {
      console.error('Search error:', e)
      showToast('Tìm kiếm thất bại', 'error')
      setResults(null)
    } finally {
      setLoading(false)
    }
  }, [query, filters.type, filters.sentiment, showToast])
  
  useEffect(() => {
    if (query) {
      performSearch()
    } else {
      setLoading(false)
      setResults(null)
    }
  }, [query, filters, performSearch])

  if (!query) {
    return (
      <div className="search-results-page">
        <div className="search-results-empty">
          <div className="empty-icon">🔍</div>
          <h2>Nhập từ khóa để tìm kiếm</h2>
          <p>Bạn có thể tìm kiếm trong lịch sử phân tích của mình</p>
          <p style={{ marginTop: '12px', fontSize: '14px', color: 'var(--gray)' }}>
            💡 <strong>Lưu ý:</strong> Đăng nhập để tìm kiếm trong lịch sử của bạn
          </p>
        </div>
      </div>
    )
  }

  return (
    <div className="search-results-page">
      <div className="search-results-header">
        <h1>
          <span className="results-icon">🔍</span>
          Kết Quả Tìm Kiếm
        </h1>
        <div className="search-query-display">
          Tìm kiếm: <strong>"{query}"</strong>
        </div>
      </div>

      {/* Filters */}
      <div className="search-filters">
        <div className="filter-group">
          <label>Loại:</label>
          <select
            value={filters.type}
            onChange={e => setFilters({...filters, type: e.target.value})}
            className="filter-select"
          >
            <option value="all">Tất cả</option>
            <option value="history">Lịch sử</option>
          </select>
        </div>
        <div className="filter-group">
          <label>Cảm xúc:</label>
          <select
            value={filters.sentiment}
            onChange={e => setFilters({...filters, sentiment: e.target.value})}
            className="filter-select"
          >
            <option value="">Tất cả</option>
            <option value="positive">Tích cực</option>
            <option value="negative">Tiêu cực</option>
          </select>
        </div>
      </div>

      {/* Results */}
      {loading ? (
        <div className="loading-center">
          <div className="spinner-modern"></div>
          <p>Đang tìm kiếm...</p>
        </div>
      ) : results ? (
        <div className="search-results-content">
          <div className="results-summary">
            Tìm thấy <strong>{results.results?.total || 0}</strong> kết quả
          </div>

          {/* History Results */}
          {results.results?.history && results.results.history.length > 0 && (
            <div className="results-section">
              <h2 className="results-section-title">Lịch Sử Phân Tích</h2>
              <div className="results-list">
                {results.results.history.map((item, idx) => (
                  <Link
                    key={idx}
                    to={item.url || '/history'}
                    className="result-item"
                  >
                    <div className="result-item-header">
                      <span className={`result-sentiment-badge ${item.sentiment?.toLowerCase()}`}>
                        {item.sentiment || 'N/A'}
                      </span>
                      {item.score && (
                        <span className="result-score">
                          Điểm: {item.score.toFixed(2)}
                        </span>
                      )}
                    </div>
                    <div className="result-item-text">{item.text}</div>
                    {item.created_at && (
                      <div className="result-item-meta">
                        {new Date(item.created_at).toLocaleString('vi-VN')}
                      </div>
                    )}
                  </Link>
                ))}
              </div>
            </div>
          )}

          {(!results.results || results.results.total === 0) && (
            <div className="search-results-empty">
              <div className="empty-icon">📭</div>
              <h2>Không tìm thấy kết quả</h2>
              <p>Thử với từ khóa khác hoặc điều chỉnh bộ lọc</p>
              <p style={{ marginTop: '12px', fontSize: '14px', color: 'var(--gray)' }}>
                💡 <strong>Lưu ý:</strong> Đăng nhập để tìm kiếm trong lịch sử phân tích của bạn
              </p>
            </div>
          )}
        </div>
      ) : null}
    </div>
  )
}

