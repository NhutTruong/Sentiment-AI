import React from 'react'

/**
 * ActionableInsights - Display actionable insights based on analysis results
 * @param {Object} stats - Stats object from Dashboard
 * @param {number} maxInsights - Maximum number of insights to show
 * @param {boolean} showPriority - Show priority indicators
 * @param {boolean} collapsible - Allow collapsing the section
 */
export default function ActionableInsights({ stats, maxInsights = 5, showPriority = true, collapsible = false }) {
  const [isCollapsed, setIsCollapsed] = React.useState(false)
  
  if (!stats) return null
  
  const insights = React.useMemo(() => {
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
        actionFn: () => window.location.href = '/history',
        priority: 1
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
        actionFn: () => window.location.href = '/history?is_positive=true',
        priority: 2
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
        actionFn: () => window.location.href = '/history?is_positive=false',
        priority: 1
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
          actionFn: () => window.location.href = '/history',
          priority: 3
        })
      }
    }
    
    // Low activity insight
    if (overview.total_analyses < 5) {
      insightsList.push({
        type: 'info',
        icon: '💡',
        title: 'Bắt đầu phân tích nhiều hơn',
        message: 'Bạn đã thực hiện ít phân tích. Hãy thử các tính năng phân tích để có nhiều insights hơn!',
        action: 'Phân tích ngay',
        actionFn: () => window.location.href = '/predict',
        priority: 2
      })
    }
    
    // Sort by priority
    insightsList.sort((a, b) => (a.priority || 99) - (b.priority || 99))
    
    return insightsList.slice(0, maxInsights)
  }, [stats, maxInsights])
  
  if (insights.length === 0) return null
  
  return (
    <div className="actionable-insights card-modern">
      <div className="insights-header">
        <h3 className="insights-title">
          <span className="insights-icon">💡</span>
          Insights & Hành động
        </h3>
        {collapsible && (
          <button 
            className="insights-toggle"
            onClick={() => setIsCollapsed(!isCollapsed)}
            aria-label={isCollapsed ? 'Mở rộng' : 'Thu gọn'}
          >
            {isCollapsed ? '▶' : '▼'}
          </button>
        )}
      </div>
      
      {!isCollapsed && (
        <div className="insights-list">
          {insights.map((insight, index) => (
            <div 
              key={index} 
              className={`insight-item insight-${insight.type}`}
            >
              <div className="insight-icon">{insight.icon}</div>
              <div className="insight-content">
                <div className="insight-header">
                  <h4 className="insight-title">{insight.title}</h4>
                  {showPriority && insight.priority <= 2 && (
                    <span className="insight-priority">
                      {insight.priority === 1 ? '🔴 Ưu tiên cao' : '🟡 Quan trọng'}
                    </span>
                  )}
                </div>
                <p className="insight-message">{insight.message}</p>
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
      )}
    </div>
  )
}

