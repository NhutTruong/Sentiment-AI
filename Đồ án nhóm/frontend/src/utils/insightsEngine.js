/**
 * Insights Engine - Generate actionable insights based on analysis results
 */

/**
 * Generate insights from stats data
 * @param {Object} stats - Stats object from Dashboard
 * @returns {Array} Array of insight objects
 */
export function generateInsights(stats) {
  const insights = []
  
  if (!stats) return insights
  
  const overview = stats.overview || {}
  const sentiment = stats.sentimentPercentages || {}
  
  // High activity insight
  if (overview.average_per_day > 10) {
    insights.push({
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
    insights.push({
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
    insights.push({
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
      insights.push({
        type: 'info',
        icon: '🔬',
        title: 'Sử dụng đa dạng các loại phân tích',
        message: `Bạn đã sử dụng ${types.length} loại phân tích khác nhau. Rất tốt!`,
        action: 'Xem chi tiết',
        actionFn: () => window.location.href = '/history',
        priority: 3
      })
    }
  }
  
  // Low activity insight
  if (overview.total_analyses < 5) {
    insights.push({
      type: 'info',
      icon: '💡',
      title: 'Bắt đầu phân tích nhiều hơn',
      message: 'Bạn đã thực hiện ít phân tích. Hãy thử các tính năng phân tích để có nhiều insights hơn!',
      action: 'Phân tích ngay',
      actionFn: () => window.location.href = '/predict',
      priority: 2
    })
  }
  
  // Sort by priority (lower number = higher priority)
  insights.sort((a, b) => (a.priority || 99) - (b.priority || 99))
  
  return insights
}

