import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'

const TOUR_STEPS = [
  {
    id: 'welcome',
    title: 'Chào mừng đến với Sentiview AI! 🎉',
    content: 'Hệ thống phân tích cảm xúc tiếng Việt đa nền tảng. Hãy cùng khám phá các tính năng chính.',
    target: null,
    position: 'center'
  },
  {
    id: 'analysis',
    title: 'Phân Tích Sản Phẩm',
    content: 'Phân tích reviews từ Shopee, TikTok Shop và đưa ra khuyến nghị mua hàng thông minh.',
    target: 'nav-analysis',
    position: 'bottom'
  },
  {
    id: 'dashboard',
    title: 'Dashboard & Báo Cáo',
    content: 'Xem tổng quan thống kê, trends và insights chi tiết về sản phẩm của bạn.',
    target: 'nav-dashboard',
    position: 'bottom'
  },
  {
    id: 'batch',
    title: 'Phân Tích Hàng Loạt',
    content: 'Phân tích nhiều sản phẩm cùng lúc để tiết kiệm thời gian.',
    target: 'nav-batch',
    position: 'bottom'
  },
  {
    id: 'history',
    title: 'Lịch Sử Phân Tích',
    content: 'Xem lại tất cả các phân tích đã thực hiện và theo dõi thay đổi theo thời gian.',
    target: 'nav-history',
    position: 'bottom'
  },
  {
    id: 'profile',
    title: 'Hồ Sơ & Cài Đặt',
    content: 'Quản lý thông tin cá nhân, bảo mật và cài đặt tài khoản.',
    target: 'nav-profile',
    position: 'bottom'
  },
  {
    id: 'complete',
    title: 'Hoàn Tất! 🎊',
    content: 'Bạn đã sẵn sàng sử dụng Sentiview AI. Chúc bạn có trải nghiệm tuyệt vời!',
    target: null,
    position: 'center'
  }
]

export default function OnboardingTour({ isOpen, onClose }) {
  const [currentStep, setCurrentStep] = useState(0)
  const [highlightedElement, setHighlightedElement] = useState(null)
  const navigate = useNavigate()

  useEffect(() => {
    if (!isOpen) return

    // Check if user has completed tour before
    const hasCompletedTour = localStorage.getItem('onboarding_tour_completed')
    if (hasCompletedTour === 'true') {
      onClose()
      return
    }

    // Start tour
    setCurrentStep(0)
    highlightStep(0)
  }, [isOpen, onClose])

  function highlightStep(stepIndex) {
    const step = TOUR_STEPS[stepIndex]
    if (!step || !step.target) {
      setHighlightedElement(null)
      return
    }

    // Find target element
    const element = document.querySelector(`[data-tour="${step.target}"]`)
    if (element) {
      setHighlightedElement(element)
      // Scroll into view
      element.scrollIntoView({ behavior: 'smooth', block: 'center' })
    } else {
      setHighlightedElement(null)
    }
  }

  function nextStep() {
    if (currentStep < TOUR_STEPS.length - 1) {
      const next = currentStep + 1
      setCurrentStep(next)
      highlightStep(next)

      // Navigate if needed
      const step = TOUR_STEPS[next]
      if (step && step.navigateTo) {
        navigate(step.navigateTo)
      }
    } else {
      completeTour()
    }
  }

  function prevStep() {
    if (currentStep > 0) {
      const prev = currentStep - 1
      setCurrentStep(prev)
      highlightStep(prev)
    }
  }

  function skipTour() {
    completeTour()
  }

  function completeTour() {
    localStorage.setItem('onboarding_tour_completed', 'true')
    setHighlightedElement(null)
    onClose()
  }

  if (!isOpen) return null

  const step = TOUR_STEPS[currentStep]
  const isFirst = currentStep === 0
  const isLast = currentStep === TOUR_STEPS.length - 1

  return (
    <>
      {/* Overlay */}
      <div 
        className="onboarding-overlay"
        onClick={isLast ? completeTour : undefined}
        style={{
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          backgroundColor: 'rgba(0, 0, 0, 0.7)',
          zIndex: 9998,
          transition: 'opacity 0.3s'
        }}
      />

      {/* Highlight box */}
      {highlightedElement && (
        <div
          className="onboarding-highlight"
          style={{
            position: 'fixed',
            border: '3px solid #4CAF50',
            borderRadius: '8px',
            boxShadow: '0 0 0 9999px rgba(0, 0, 0, 0.7)',
            zIndex: 9999,
            pointerEvents: 'none',
            transition: 'all 0.3s',
            ...getElementPosition(highlightedElement)
          }}
        />
      )}

      {/* Tour Card */}
      <div
        className="onboarding-card"
        style={{
          position: 'fixed',
          zIndex: 10000,
          backgroundColor: 'white',
          borderRadius: '12px',
          padding: '24px',
          maxWidth: '400px',
          boxShadow: '0 8px 32px rgba(0, 0, 0, 0.3)',
          ...getCardPosition(step, highlightedElement)
        }}
      >
        <div className="onboarding-header">
          <h3 style={{ margin: '0 0 8px 0', fontSize: '20px', fontWeight: 'bold' }}>
            {step.title}
          </h3>
          <p style={{ margin: '0 0 16px 0', color: '#666', lineHeight: '1.5' }}>
            {step.content}
          </p>
        </div>

        <div className="onboarding-progress" style={{ marginBottom: '16px' }}>
          <div style={{ 
            width: '100%', 
            height: '4px', 
            backgroundColor: '#e0e0e0', 
            borderRadius: '2px',
            overflow: 'hidden'
          }}>
            <div style={{
              width: `${((currentStep + 1) / TOUR_STEPS.length) * 100}%`,
              height: '100%',
              backgroundColor: '#4CAF50',
              transition: 'width 0.3s'
            }} />
          </div>
          <div style={{ 
            marginTop: '8px', 
            fontSize: '12px', 
            color: '#999',
            textAlign: 'center'
          }}>
            Bước {currentStep + 1} / {TOUR_STEPS.length}
          </div>
        </div>

        <div className="onboarding-actions" style={{ 
          display: 'flex', 
          gap: '8px', 
          justifyContent: 'flex-end' 
        }}>
          {!isFirst && (
            <button
              onClick={prevStep}
              className="btn-secondary"
              style={{ padding: '8px 16px' }}
            >
              ← Trước
            </button>
          )}
          <button
            onClick={skipTour}
            className="btn-secondary"
            style={{ padding: '8px 16px' }}
          >
            Bỏ qua
          </button>
          <button
            onClick={isLast ? completeTour : nextStep}
            className="btn-primary"
            style={{ padding: '8px 16px' }}
          >
            {isLast ? 'Hoàn tất ✓' : 'Tiếp theo →'}
          </button>
        </div>
      </div>
    </>
  )
}

function getElementPosition(element) {
  const rect = element.getBoundingClientRect()
  return {
    top: `${rect.top}px`,
    left: `${rect.left}px`,
    width: `${rect.width}px`,
    height: `${rect.height}px`
  }
}

function getCardPosition(step, highlightedElement) {
  if (step.position === 'center') {
    return {
      top: '50%',
      left: '50%',
      transform: 'translate(-50%, -50%)'
    }
  }

  if (highlightedElement) {
    const rect = highlightedElement.getBoundingClientRect()
    const cardWidth = 400
    const cardHeight = 200
    const spacing = 20

    let top, left

    switch (step.position) {
      case 'bottom':
        top = `${rect.bottom + spacing}px`
        left = `${Math.max(20, rect.left + (rect.width / 2) - (cardWidth / 2))}px`
        break
      case 'top':
        top = `${rect.top - cardHeight - spacing}px`
        left = `${Math.max(20, rect.left + (rect.width / 2) - (cardWidth / 2))}px`
        break
      case 'left':
        top = `${rect.top + (rect.height / 2) - (cardHeight / 2)}px`
        left = `${rect.left - cardWidth - spacing}px`
        break
      case 'right':
        top = `${rect.top + (rect.height / 2) - (cardHeight / 2)}px`
        left = `${rect.right + spacing}px`
        break
      default:
        top = `${rect.bottom + spacing}px`
        left = `${Math.max(20, rect.left + (rect.width / 2) - (cardWidth / 2))}px`
    }

    // Ensure card stays within viewport
    const maxLeft = window.innerWidth - cardWidth - 20
    const maxTop = window.innerHeight - cardHeight - 20

    return {
      top: `${Math.min(parseFloat(top), maxTop)}px`,
      left: `${Math.min(Math.max(20, parseFloat(left)), maxLeft)}px`,
      position: 'fixed'
    }
  }

  return {
    top: '50%',
    left: '50%',
    transform: 'translate(-50%, -50%)'
  }
}

