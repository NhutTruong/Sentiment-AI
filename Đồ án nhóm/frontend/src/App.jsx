import React, { useState, Suspense, lazy } from 'react'
import { Routes, Route } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import ChatWidget from './components/ChatWidget'
import LayoutShell from './components/LayoutShell'
import ErrorBoundary from './components/ErrorBoundary'
import CommandPalette from './components/CommandPalette'
import KeyboardShortcuts from './components/KeyboardShortcuts'
import OnboardingTour from './components/OnboardingTour'
import { ToastProvider } from './components/Toast'
import { ThemeProvider } from './contexts/ThemeContext'
import Skeleton from './components/Skeleton'
import { useKeyboardShortcuts } from './hooks/useKeyboardShortcuts'

// Setup React Query
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 30000, // 30 seconds
      cacheTime: 300000, // 5 minutes
      retry: 1,
      refetchOnWindowFocus: false,
    },
  },
})

// Lazy load pages for code splitting and performance
const Home = lazy(() => import('./pages/Home'))
const Dashboard = lazy(() => import('./pages/Dashboard'))
const Chatbot = lazy(() => import('./pages/Chatbot'))
const PlatformManager = lazy(() => import('./pages/PlatformManager'))
const ShopeeAnalysis = lazy(() => import('./pages/ShopeeAnalysis'))
const Predict = lazy(() => import('./pages/Predict'))
const Analysis = lazy(() => import('./pages/Analysis'))
const Batch = lazy(() => import('./pages/Batch'))
const Report = lazy(() => import('./pages/Report'))
const Settings = lazy(() => import('./pages/Settings'))
const Login = lazy(() => import('./pages/Login'))
const History = lazy(() => import('./pages/History'))
const Profile = lazy(() => import('./pages/Profile'))
const SearchResults = lazy(() => import('./pages/SearchResults'))
const ShoppingSupport = lazy(() => import('./pages/ShoppingSupport'))
const Gamification = lazy(() => import('./pages/Gamification'))
const Leaderboard = lazy(() => import('./pages/Leaderboard'))
const ProductComparison = lazy(() => import('./pages/ProductComparison'))

// Loading fallback component
function PageLoader() {
  return (
    <div className="page-loader" style={{ padding: '40px', minHeight: '400px' }}>
      <div style={{ textAlign: 'center' }}>
        <div className="spinner-modern" style={{ margin: '0 auto 20px' }}></div>
        <p style={{ color: '#666' }}>Đang tải...</p>
      </div>
      <Skeleton />
    </div>
  )
}

export default function App(){
  const [commandPaletteOpen, setCommandPaletteOpen] = useState(false)
  const [shortcutsOpen, setShortcutsOpen] = useState(false)
  const [tourOpen, setTourOpen] = useState(false)
  
  // Enable keyboard shortcuts
  useKeyboardShortcuts()

  // Check if user should see onboarding tour
  React.useEffect(() => {
    const hasCompletedTour = localStorage.getItem('onboarding_tour_completed')
    if (!hasCompletedTour) {
      // Show tour after a short delay
      const timer = setTimeout(() => {
        setTourOpen(true)
      }, 1000)
      return () => clearTimeout(timer)
    }
  }, [])

  // Global keyboard shortcuts
  React.useEffect(() => {
    const handleKeyDown = (e) => {
      const isMac = navigator.platform.toUpperCase().indexOf('MAC') >= 0
      const modifier = isMac ? e.metaKey : e.ctrlKey
      
      // Cmd/Ctrl + K for command palette
      if (modifier && e.key === 'k') {
        e.preventDefault()
        setCommandPaletteOpen(prev => !prev)
      }
      
      // ? for keyboard shortcuts (only if not typing in input)
      if (e.key === '?' && !['INPUT', 'TEXTAREA'].includes(e.target.tagName)) {
        e.preventDefault()
        setShortcutsOpen(prev => !prev)
      }
    }

    window.addEventListener('keydown', handleKeyDown)
    return () => window.removeEventListener('keydown', handleKeyDown)
  }, [])

  return (
    <ErrorBoundary>
      <QueryClientProvider client={queryClient}>
        <ThemeProvider>
          <ToastProvider>
            <div className="app">
            <LayoutShell onOpenCommandPalette={() => setCommandPaletteOpen(true)}>
              <Suspense fallback={<PageLoader />}>
                <Routes>
                  <Route path="/" element={<Home/>} />
                  <Route path="/dashboard" element={<Dashboard/>} />
                  <Route path="/chatbot" element={<Chatbot/>} />
                  <Route path="/platforms" element={<PlatformManager/>} />
                  <Route path="/shopee" element={<ShopeeAnalysis/>} />
                  <Route path="/predict" element={<Predict/>} />
                  <Route path="/analysis" element={<Analysis/>} />
                  <Route path="/batch" element={<Batch/>} />
                  <Route path="/report" element={<Report/>} />
                  <Route path="/settings" element={<Settings/>} />
                  <Route path="/history" element={<History/>} />
                  <Route path="/profile" element={<Profile/>} />
                  <Route path="/search" element={<SearchResults/>} />
                  <Route path="/shopping" element={<ShoppingSupport/>} />
                  <Route path="/gamification" element={<Gamification/>} />
                  <Route path="/leaderboard" element={<Leaderboard/>} />
                  <Route path="/compare" element={<ProductComparison/>} />
                  <Route path="/login" element={<Login/>} />
                </Routes>
              </Suspense>
            </LayoutShell>
            <ChatWidget />
            <CommandPalette 
              isOpen={commandPaletteOpen} 
              onClose={() => setCommandPaletteOpen(false)} 
            />
            <KeyboardShortcuts
              isOpen={shortcutsOpen}
              onClose={() => setShortcutsOpen(false)}
            />
            <OnboardingTour
              isOpen={tourOpen}
              onClose={() => setTourOpen(false)}
            />
          </div>
        </ToastProvider>
      </ThemeProvider>
      </QueryClientProvider>
    </ErrorBoundary>
  )
}
