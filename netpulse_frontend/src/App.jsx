import React from 'react'
import { BrowserRouter as Router, Routes, Route, useLocation } from 'react-router-dom'
import { AnimatePresence, motion } from 'framer-motion'
import { AuthProvider } from './contexts/AuthContext'
import { SearchProvider } from './contexts/SearchContext'
import ProtectedRoute from './components/ProtectedRoute'
import ErrorBoundary from './components/ErrorBoundary'
import Navbar from './components/Navbar'
import HomePage from './pages/HomePage'
import ContactPage from './pages/ContactPage'
import SignInPage from './pages/SignInPage'
import SignUpPage from './pages/SignUpPage'
import DashboardLayout from './components/DashboardLayout'

// Conditional Header Component
const ConditionalHeader = () => {
  const location = useLocation()
  const standalone = ['/login', '/signup', '/contact', '/dashboard', '/dashboard/sentiment', '/dashboard/trends', '/dashboard/alerts', '/dashboard/user'].includes(location.pathname)
  
  return !standalone ? <Navbar /> : null
}

// Wrapper for page transitions
const PageWrapper = ({ children }) => (
  <motion.div
    initial={{ opacity: 0, y: 12 }}
    animate={{ opacity: 1, y: 0 }}
    exit={{ opacity: 0, y: -12 }}
    transition={{ duration: 0.25, ease: 'easeOut' }}
  >
    {children}
  </motion.div>
)

// Animate route changes
const AnimatedRoutes = () => {
  const location = useLocation()
  return (
    <AnimatePresence mode="wait">
      <Routes location={location} key={location.pathname}>
        <Route path="/" element={<PageWrapper><HomePage /></PageWrapper>} />
        <Route path="/contact" element={<PageWrapper><ContactPage /></PageWrapper>} />
        <Route path="/login" element={<PageWrapper><SignInPage /></PageWrapper>} />
        <Route path="/signup" element={<PageWrapper><SignUpPage /></PageWrapper>} />
        <Route path="/dashboard" element={
          <ProtectedRoute>
            <PageWrapper><DashboardLayout /></PageWrapper>
          </ProtectedRoute>
        } />
        <Route path="/dashboard/sentiment" element={
          <ProtectedRoute>
            <PageWrapper><DashboardLayout /></PageWrapper>
          </ProtectedRoute>
        } />
        <Route path="/dashboard/trends" element={
          <ProtectedRoute>
            <PageWrapper><DashboardLayout /></PageWrapper>
          </ProtectedRoute>
        } />
        <Route path="/dashboard/alerts" element={
          <ProtectedRoute>
            <PageWrapper><DashboardLayout /></PageWrapper>
          </ProtectedRoute>
        } />
        <Route path="/dashboard/user" element={
          <ProtectedRoute>
            <PageWrapper><DashboardLayout /></PageWrapper>
          </ProtectedRoute>
        } />
      </Routes>
    </AnimatePresence>
  )
}

// Main App Component
function App() {
  return (
    <ErrorBoundary>
      <div className="min-h-screen bg-gradient-to-br from-white to-gray-100 relative overflow-x-hidden">
        <Router>
          <AuthProvider>
            <SearchProvider>
              <ConditionalHeader />
              <HashScrollHandler />
              <AnimatedRoutes />
            </SearchProvider>
          </AuthProvider>
        </Router>
      </div>
    </ErrorBoundary>
  )
}

export default App

// Smoothly handle hash navigation like /#hero across routes
function HashScrollHandler() {
  const location = useLocation()
  React.useEffect(() => {
    if (location.hash) {
      const id = location.hash.replace('#', '')
      const element = document.getElementById(id)
      if (element) {
        element.scrollIntoView({ behavior: 'smooth', block: 'start' })
      }
    }
  }, [location])
  return null
}
