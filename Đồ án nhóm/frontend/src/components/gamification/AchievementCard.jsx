import React from 'react'

/**
 * AchievementCard - Display a single achievement
 * @param {Object} achievement - Achievement data
 * @param {boolean} showProgress - Show progress bar
 */
export default function AchievementCard({ achievement, showProgress = true }) {
  if (!achievement) return null
  
  const {
    icon,
    name,
    description,
    rarity = 'common',
    points_reward,
    is_unlocked = false,
    progress = 0,
    requirement = 1,
    progress_percentage = 0,
    unlocked_at
  } = achievement
  
  const rarityStyles = {
    common: {
      gradient: 'linear-gradient(135deg, #868E96 0%, #ADB5BD 100%)',
      border: '#868E96',
      glow: '0 0 0 rgba(134, 142, 150, 0)'
    },
    rare: {
      gradient: 'linear-gradient(135deg, #339AF0 0%, #1C7ED6 100%)',
      border: '#339AF0',
      glow: '0 0 10px rgba(51, 154, 240, 0.3)'
    },
    epic: {
      gradient: 'linear-gradient(135deg, #9775FA 0%, #7C3AED 100%)',
      border: '#9775FA',
      glow: '0 0 15px rgba(151, 117, 250, 0.4)'
    },
    legendary: {
      gradient: 'linear-gradient(135deg, #FFD43B 0%, #FCC419 100%)',
      border: '#FFD43B',
      glow: '0 0 20px rgba(255, 212, 59, 0.5)'
    }
  }
  
  const style = rarityStyles[rarity] || rarityStyles.common
  
  return (
    <div
      className={`achievement-card ${is_unlocked ? 'unlocked' : 'locked'}`}
      style={{
        background: style.gradient,
        border: `2px solid ${style.border}`,
        boxShadow: is_unlocked ? style.glow : 'none',
        opacity: is_unlocked ? 1 : 0.6
      }}
    >
      <div className="achievement-icon">{icon || '🏆'}</div>
      <div className="achievement-content">
        <div className="achievement-name">{name}</div>
        <div className="achievement-description">{description}</div>
        
        {showProgress && !is_unlocked && requirement > 0 && (
          <div className="achievement-progress">
            <div className="achievement-progress-bar">
              <div
                className="achievement-progress-fill"
                style={{
                  width: `${Math.min(progress_percentage || 0, 100)}%`,
                  background: style.border
                }}
              />
            </div>
            <div className="achievement-progress-text">
              {progress || 0} / {requirement}
            </div>
          </div>
        )}
        
        {is_unlocked && (
          <div className="achievement-unlocked-badge">
            ✓ Đã mở khóa
          </div>
        )}
        
        {points_reward > 0 && (
          <div className="achievement-points">
            +{points_reward} điểm
          </div>
        )}
      </div>
    </div>
  )
}

