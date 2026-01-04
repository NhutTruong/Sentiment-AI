import React from 'react'
import { Bar } from 'react-chartjs-2'

/**
 * RatingChart - Professional rating distribution chart
 * @param {Object} ratingDistribution - Object with keys 1-5 and count values
 * @param {string} title - Chart title
 * @param {number} height - Chart height
 */
export default function RatingChart({ ratingDistribution, title = "Phân Bố Đánh Giá Sao", height = 300 }) {
  if (!ratingDistribution) {
    return (
      <div className="chart-empty">
        <p>Không có dữ liệu đánh giá</p>
      </div>
    )
  }

  const labels = ['1 sao', '2 sao', '3 sao', '4 sao', '5 sao']
  const data = [
    ratingDistribution[1] || 0,
    ratingDistribution[2] || 0,
    ratingDistribution[3] || 0,
    ratingDistribution[4] || 0,
    ratingDistribution[5] || 0
  ]

  const total = data.reduce((a, b) => a + b, 0)
  const percentages = data.map(d => total > 0 ? ((d / total) * 100).toFixed(1) : 0)

  const chartData = {
    labels,
    datasets: [
      {
        label: 'Số lượng đánh giá',
        data,
        backgroundColor: [
          'rgba(224, 49, 49, 0.8)',   // 1 sao - đỏ
          'rgba(255, 107, 107, 0.8)', // 2 sao - đỏ nhạt
          'rgba(255, 212, 59, 0.8)',  // 3 sao - vàng
          'rgba(81, 207, 102, 0.8)',  // 4 sao - xanh lá
          'rgba(47, 158, 68, 0.8)'    // 5 sao - xanh lá đậm
        ],
        borderColor: [
          '#E03131',
          '#FF6B6B',
          '#FFD43B',
          '#51CF66',
          '#2F9E44'
        ],
        borderWidth: 2,
        borderRadius: 8,
        borderSkipped: false,
      }
    ]
  }

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        display: false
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
            const label = context.dataset.label || ''
            const value = context.parsed.y
            const percent = percentages[context.dataIndex]
            return `${label}: ${value} (${percent}%)`
          }
        }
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
          color: 'rgba(0, 0, 0, 0.05)'
        }
      },
      x: {
        ticks: {
          font: {
            size: 12,
            weight: '500'
          }
        },
        grid: {
          display: false
        }
      }
    }
  }

  return (
    <div className="chart-container">
      <div className="chart-header">
        <h3>{title}</h3>
        {total > 0 && (
          <div className="chart-summary">
            <span>Tổng: {total}</span>
          </div>
        )}
      </div>
      <div style={{ height: `${height}px`, position: 'relative' }}>
        <Bar data={chartData} options={options} />
      </div>
      {total > 0 && (
        <div className="chart-legend">
          {labels.map((label, idx) => (
            <div key={idx} className="chart-legend-item">
              <span 
                className="chart-legend-color"
                style={{ 
                  backgroundColor: chartData.datasets[0].backgroundColor[idx]
                }}
              ></span>
              <span className="chart-legend-label">{label}</span>
              <span className="chart-legend-value">{data[idx]} ({percentages[idx]}%)</span>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

