import React from 'react'

/**
 * StatCard - Professional statistic card component
 * @param {string} title - Card title
 * @param {string|number} value - Main value to display
 * @param {string} subtitle - Subtitle or description
 * @param {string} icon - Icon emoji or text
 * @param {string} variant - Color variant: 'primary' | 'success' | 'danger' | 'warning' | 'info'
 * @param {string} trend - Trend indicator: 'up' | 'down' | 'neutral'
 * @param {string} trendValue - Trend value to display
 */
export default function StatCard({ 
  title, 
  value, 
  subtitle, 
  icon, 
  variant = 'primary',
  trend,
  trendValue 
}) {
  const variantStyles = {
    primary: {
      gradient: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
      border: '#667eea'
    },
    success: {
      gradient: 'linear-gradient(135deg, #2F9E44 0%, #51CF66 100%)',
      border: '#2F9E44'
    },
    danger: {
      gradient: 'linear-gradient(135deg, #E03131 0%, #C92A2A 100%)',
      border: '#E03131'
    },
    warning: {
      gradient: 'linear-gradient(135deg, #FFD43B 0%, #FCC419 100%)',
      border: '#FFD43B'
    },
    info: {
      gradient: 'linear-gradient(135deg, #339AF0 0%, #1C7ED6 100%)',
      border: '#339AF0'
    }
  }

  const style = variantStyles[variant] || variantStyles.primary

  return (
    <div 
      className="stat-card-modern"
      style={{
        background: style.gradient,
        borderLeft: `4px solid ${style.border}`
      }}
    >
      <div className="stat-card-header">
        {icon && <span className="stat-card-icon">{icon}</span>}
        <div className="stat-card-content">
          <div className="stat-card-label">{title}</div>
          <div className="stat-card-value">
            {typeof value === 'number' ? value.toLocaleString('vi-VN') : value}
          </div>
          {subtitle && (
            <div className="stat-card-subtitle">{subtitle}</div>
          )}
          {trend && trendValue && (
            <div className={`stat-card-trend trend-${trend}`}>
              {trend === 'up' && '↑'}
              {trend === 'down' && '↓'}
              {trend === 'neutral' && '→'}
              {trendValue}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

