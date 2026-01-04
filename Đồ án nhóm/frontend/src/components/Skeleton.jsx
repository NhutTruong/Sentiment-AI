import React from 'react'

export function Skeleton({ width, height, circle = false, className = '', count = 1, style: customStyle = {} }) {
  const baseStyle = {
    width: width || '100%',
    height: height || '20px',
    borderRadius: circle ? '50%' : '8px',
    ...customStyle
  }

  // If count is provided and > 1, render multiple skeletons
  if (count > 1) {
    return (
      <div className={className}>
        {Array.from({ length: count }).map((_, i) => (
          <div 
            key={i}
            className="skeleton-loader"
            style={{ ...baseStyle, marginBottom: i < count - 1 ? '12px' : '0' }}
          />
        ))}
      </div>
    )
  }

  // Single skeleton
  return (
    <div 
      className={`skeleton-loader ${className}`}
      style={baseStyle}
    />
  )
}

export function SkeletonCard({ lines = 3 }) {
  return (
    <div className="skeleton-card-modern">
      <Skeleton height="24px" width="60%" />
      {Array.from({ length: lines }).map((_, i) => (
        <Skeleton key={i} height="16px" width={i === lines - 1 ? '80%' : '100%'} />
      ))}
    </div>
  )
}

export function SkeletonTable({ rows = 5, cols = 4 }) {
  return (
    <div className="skeleton-table-modern">
      <div className="skeleton-table-header">
        {Array.from({ length: cols }).map((_, i) => (
          <Skeleton key={i} height="20px" width="100px" />
        ))}
      </div>
      {Array.from({ length: rows }).map((_, i) => (
        <div key={i} className="skeleton-table-row">
          {Array.from({ length: cols }).map((_, j) => (
            <Skeleton key={j} height="16px" width="80%" />
          ))}
        </div>
      ))}
    </div>
  )
}

export function SkeletonChart() {
  return (
    <div className="skeleton-chart-modern">
      <Skeleton height="24px" width="40%" style={{ marginBottom: '20px' }} />
      <div className="skeleton-chart-bars">
        {Array.from({ length: 5 }).map((_, i) => (
          <div key={i} className="skeleton-bar">
            <Skeleton 
              height={`${Math.random() * 60 + 20}%`} 
              width="100%"
              style={{ alignSelf: 'flex-end' }}
            />
          </div>
        ))}
      </div>
    </div>
  )
}

// Default export for backward compatibility
export default Skeleton

