/**
 * Utility functions for Shopping Support features
 */

import React from 'react'

/**
 * Estimate reading time based on content length
 * @param {string} content - Article/tip content
 * @returns {number} Estimated reading time in minutes
 */
export function estimateReadingTime(content) {
  if (!content) return 0
  
  // Average reading speed: 200 words per minute
  // Vietnamese: ~5 characters per word average
  const words = content.length / 5
  const minutes = Math.ceil(words / 200)
  
  return Math.max(1, minutes) // At least 1 minute
}

/**
 * Format reading time for display
 * @param {number} minutes - Reading time in minutes
 * @returns {string} Formatted reading time
 */
export function formatReadingTime(minutes) {
  if (minutes < 1) return 'Dưới 1 phút'
  if (minutes === 1) return '1 phút'
  return `${minutes} phút`
}

/**
 * Highlight search terms in text
 * @param {string} text - Text to highlight
 * @param {string} searchQuery - Search query
 * @returns {Array} Array of text parts with highlights
 */
export function highlightSearchTerms(text, searchQuery) {
  if (!searchQuery || !text) return [text]
  
  const regex = new RegExp(`(${searchQuery})`, 'gi')
  const parts = text.split(regex)
  
  return parts.map((part, index) => {
    if (regex.test(part)) {
      return <mark key={index}>{part}</mark>
    }
    return part
  })
}

/**
 * Truncate text with ellipsis
 * @param {string} text - Text to truncate
 * @param {number} [maxLength=150] - Maximum length
 * @returns {string} Truncated text
 */
export function truncateText(text, maxLength = 150) {
  if (!text || text.length <= maxLength) return text
  return text.substring(0, maxLength).trim() + '...'
}

/**
 * Format date for display
 * @param {string|Date} date - Date to format
 * @returns {string} Formatted date
 */
export function formatDate(date) {
  if (!date) return 'N/A'
  
  const dateObj = typeof date === 'string' ? new Date(date) : date
  
  if (isNaN(dateObj.getTime())) return 'N/A'
  
  return dateObj.toLocaleDateString('vi-VN', {
    year: 'numeric',
    month: 'long',
    day: 'numeric'
  })
}

/**
 * Get category display name with icon
 * @param {string} category - Category name
 * @returns {object} Category info with icon and display name
 */
export function getCategoryInfo(category) {
  const categoryMap = {
    'fashion': { icon: '👗', name: 'Thời Trang' },
    'electronics': { icon: '📱', name: 'Điện Tử' },
    'beauty': { icon: '✨', name: 'Làm Đẹp' },
    'home': { icon: '🏠', name: 'Nhà Cửa' },
    'guides': { icon: '📖', name: 'Hướng Dẫn' },
  }
  
  return categoryMap[category?.toLowerCase()] || { icon: '📄', name: category || 'Khác' }
}

/**
 * Get article type display name
 * @param {string} type - Article type
 * @returns {string} Display name
 */
export function getArticleTypeName(type) {
  const typeMap = {
    'review': 'Đánh Giá',
    'case-study': 'Case Study',
    'guide': 'Hướng Dẫn',
    'article': 'Bài Viết'
  }
  
  return typeMap[type?.toLowerCase()] || type || 'Bài Viết'
}

/**
 * Extract keywords from tags string
 * @param {string} tags - Comma-separated tags
 * @returns {Array} Array of tag strings
 */
export function extractTags(tags) {
  if (!tags) return []
  
  return tags
    .split(',')
    .map(tag => tag.trim())
    .filter(tag => tag.length > 0)
}

/**
 * Share content to social media
 * @param {string} platform - Social platform (facebook, twitter, etc.)
 * @param {object} content - Content to share
 */
export function shareToSocial(platform, content) {
  const { title, url } = content
  const shareUrl = encodeURIComponent(url || window.location.href)
  const shareText = encodeURIComponent(title)
  
  const shareLinks = {
    facebook: `https://www.facebook.com/sharer/sharer.php?u=${shareUrl}`,
    twitter: `https://twitter.com/intent/tweet?url=${shareUrl}&text=${shareText}`,
    linkedin: `https://www.linkedin.com/sharing/share-offsite/?url=${shareUrl}`,
    copy: null // Handle separately
  }
  
  if (platform === 'copy') {
    navigator.clipboard.writeText(url || window.location.href)
    return
  }
  
  if (shareLinks[platform]) {
    window.open(shareLinks[platform], '_blank', 'width=600,height=400')
  }
}

