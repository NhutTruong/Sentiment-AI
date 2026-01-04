import React, { useEffect, useRef, useState } from 'react'

/**
 * WordCloud - Interactive word cloud visualization component
 * @param {Array} keywords - Array of {word: string, frequency: number} objects
 * @param {Function} onWordClick - Callback when a word is clicked
 * @param {number} maxWords - Maximum number of words to display
 */
export default function WordCloud({ keywords = [], onWordClick, maxWords = 50 }) {
  const containerRef = useRef(null)
  const [selectedWord, setSelectedWord] = useState(null)
  
  if (!keywords || keywords.length === 0) {
    return (
      <div className="word-cloud-empty">
        <p>Chưa có từ khóa để hiển thị</p>
      </div>
    )
  }
  
  // Sort by frequency and take top words
  const sortedKeywords = [...keywords]
    .sort((a, b) => (b.frequency || 0) - (a.frequency || 0))
    .slice(0, maxWords)
  
  // Calculate min and max frequency for scaling
  const frequencies = sortedKeywords.map(k => k.frequency || 0)
  const minFreq = Math.min(...frequencies)
  const maxFreq = Math.max(...frequencies)
  const range = maxFreq - minFreq || 1
  
  // Calculate font size (12px to 48px)
  const getFontSize = (freq) => {
    const normalized = (freq - minFreq) / range
    return 12 + (normalized * 36) // 12px to 48px
  }
  
  // Get color based on frequency
  const getColor = (freq) => {
    const normalized = (freq - minFreq) / range
    if (normalized > 0.7) return '#E03131' // Red for high frequency
    if (normalized > 0.4) return '#FFD43B' // Yellow for medium-high
    if (normalized > 0.2) return '#339AF0' // Blue for medium
    return '#64748b' // Gray for low
  }
  
  const handleWordClick = (word) => {
    setSelectedWord(word === selectedWord ? null : word)
    if (onWordClick) {
      onWordClick(word)
    }
  }
  
  return (
    <div className="word-cloud-container" ref={containerRef}>
      <div className="word-cloud-header">
        <h3>Word Cloud - Từ Khóa Nổi Bật</h3>
        <p className="word-cloud-subtitle">
          Click vào từ để lọc. Kích thước và màu sắc thể hiện tần suất xuất hiện.
        </p>
      </div>
      
      <div className="word-cloud-content">
        {sortedKeywords.map((item, index) => {
          const word = item.word || item.keyword || item.text || ''
          const frequency = item.frequency || item.count || 0
          const isSelected = selectedWord === word
          
          return (
            <span
              key={`${word}-${index}`}
              className={`word-cloud-item ${isSelected ? 'selected' : ''}`}
              style={{
                fontSize: `${getFontSize(frequency)}px`,
                color: getColor(frequency),
                fontWeight: frequency > (minFreq + range * 0.5) ? '700' : '500',
                cursor: 'pointer',
                opacity: selectedWord && !isSelected ? 0.3 : 1,
                transition: 'all 0.2s ease'
              }}
              onClick={() => handleWordClick(word)}
              title={`${word}: ${frequency} lần xuất hiện`}
            >
              {word}
            </span>
          )
        })}
      </div>
      
      {selectedWord && (
        <div className="word-cloud-selected">
          <span className="selected-label">Đã chọn:</span>
          <span className="selected-word">{selectedWord}</span>
          <button 
            className="clear-selection-btn"
            onClick={() => setSelectedWord(null)}
          >
            ✕ Bỏ chọn
          </button>
        </div>
      )}
    </div>
  )
}

