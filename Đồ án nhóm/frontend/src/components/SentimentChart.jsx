import React from 'react'
import { Doughnut, Pie } from 'react-chartjs-2'

/**
 * SentimentChart - Professional sentiment analysis chart
 * @param {Object} sentimentData - Object with positive, negative, neutral counts
 * @param {Object} sentimentPercentages - Object with percentages
 * @param {string} title - Chart title
 * @param {string} type - Chart type: 'doughnut' | 'pie'
 * @param {boolean} showDetails - Show detailed breakdown
 */
export default function SentimentChart({ 
  sentimentData, 
  sentimentPercentages,
  title = "Phân Bố Cảm Xúc",
  type = 'doughnut',
  showDetails = true
}) {
  if (!sentimentData) {
    return (
      <div className="chart-empty">
        <p>Không có dữ liệu cảm xúc</p>
      </div>
    )
  }

  const { positive = 0, negative = 0, neutral = 0 } = sentimentData
  const total = positive + negative + neutral

  const chartData = {
    labels: ['Tích Cực', 'Tiêu Cực', 'Trung Tính'],
    datasets: [{
      data: [positive, negative, neutral],
      backgroundColor: [
        'rgba(47, 158, 68, 0.9)',   // Positive - green
        'rgba(224, 49, 49, 0.9)',   // Negative - red
        'rgba(134, 142, 150, 0.9)'  // Neutral - gray
      ],
      borderColor: [
        '#2F9E44',
        '#E03131',
        '#868E96'
      ],
      borderWidth: 3,
      hoverOffset: 8
    }]
  }

  const options = {
    responsive: true,
    maintainAspectRatio: true,
    plugins: {
      legend: {
        position: 'bottom',
        labels: {
          padding: 15,
          font: {
            size: 13,
            weight: '500'
          },
          usePointStyle: true,
          pointStyle: 'circle'
        }
      },
      tooltip: {
        backgroundColor: 'rgba(0, 0, 0, 0.8)',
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
            const label = context.label || ''
            const value = context.parsed || 0
            const percent = total > 0 ? ((value / total) * 100).toFixed(1) : 0
            return `${label}: ${value} (${percent}%)`
          }
        }
      }
    },
    cutout: type === 'doughnut' ? '60%' : 0
  }

  const ChartComponent = type === 'doughnut' ? Doughnut : Pie

  return (
    <div className="sentiment-chart-container">
      <div className="chart-header">
        <h3>{title}</h3>
        {total > 0 && (
          <div className="chart-summary">
            <span>Tổng: {total}</span>
          </div>
        )}
      </div>
      
      <div className="sentiment-chart-wrapper">
        <div className="sentiment-chart-visual">
          <ChartComponent data={chartData} options={options} />
        </div>
        
        {showDetails && sentimentPercentages && (
          <div className="sentiment-details">
            <div className="sentiment-detail-item sentiment-positive">
              <div className="sentiment-detail-header">
                <span className="sentiment-detail-label">Tích Cực</span>
                <span className="sentiment-detail-percentage">
                  {sentimentPercentages.positive?.toFixed(1) || 0}%
                </span>
              </div>
              <div className="sentiment-detail-bar">
                <div 
                  className="sentiment-detail-bar-fill"
                  style={{ 
                    width: `${sentimentPercentages.positive || 0}%`,
                    backgroundColor: '#2F9E44'
                  }}
                ></div>
              </div>
              <div className="sentiment-detail-value">{positive} phản hồi</div>
            </div>

            <div className="sentiment-detail-item sentiment-negative">
              <div className="sentiment-detail-header">
                <span className="sentiment-detail-label">Tiêu Cực</span>
                <span className="sentiment-detail-percentage">
                  {sentimentPercentages.negative?.toFixed(1) || 0}%
                </span>
              </div>
              <div className="sentiment-detail-bar">
                <div 
                  className="sentiment-detail-bar-fill"
                  style={{ 
                    width: `${sentimentPercentages.negative || 0}%`,
                    backgroundColor: '#E03131'
                  }}
                ></div>
              </div>
              <div className="sentiment-detail-value">{negative} phản hồi</div>
            </div>

            <div className="sentiment-detail-item sentiment-neutral">
              <div className="sentiment-detail-header">
                <span className="sentiment-detail-label">Trung Tính</span>
                <span className="sentiment-detail-percentage">
                  {sentimentPercentages.neutral?.toFixed(1) || 0}%
                </span>
              </div>
              <div className="sentiment-detail-bar">
                <div 
                  className="sentiment-detail-bar-fill"
                  style={{ 
                    width: `${sentimentPercentages.neutral || 0}%`,
                    backgroundColor: '#868E96'
                  }}
                ></div>
              </div>
              <div className="sentiment-detail-value">{neutral} phản hồi</div>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

