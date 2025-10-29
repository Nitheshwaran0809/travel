import { Routes, Route } from 'react-router-dom'
import { AuthProvider } from '@/contexts/AuthContext'
import { ProtectedRoute } from '@/components/ProtectedRoute'
import { Navbar } from '@/components/Navbar'
import { LandingPage } from '@/pages/LandingPage'
import { LoginPage } from '@/pages/LoginPage'
import { RegisterPage } from '@/pages/RegisterPage'
import { DashboardPage } from '@/pages/DashboardPage'
import { CreateItineraryPage } from '@/pages/CreateItineraryPage'
import { ItineraryDetailPage } from '@/pages/ItineraryDetailPage'
import { ProfilePage } from '@/pages/ProfilePage'
import { TripSuggestionPage } from '@/pages/TripSuggestionPage'
import { SeasonalRecommendationsPage } from '@/pages/SeasonalRecommendationsPage'
import { MyTripsPage } from '@/pages/MyTripsPage'
import { Toaster } from 'react-hot-toast'

function App() {
  return (
    <AuthProvider>
      <div className="min-h-screen bg-gray-50">
        <Navbar />
        <Routes>
          {/* Public routes */}
          <Route path="/" element={<LandingPage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
          
          {/* Protected routes */}
          <Route path="/dashboard" element={
            <ProtectedRoute>
              <DashboardPage />
            </ProtectedRoute>
          } />
          <Route path="/create" element={
            <ProtectedRoute>
              <CreateItineraryPage />
            </ProtectedRoute>
          } />
          <Route path="/itinerary/:id" element={
            <ProtectedRoute>
              <ItineraryDetailPage />
            </ProtectedRoute>
          } />
          <Route path="/profile" element={
            <ProtectedRoute>
              <ProfilePage />
            </ProtectedRoute>
          } />
          <Route path="/suggest" element={
            <ProtectedRoute>
              <TripSuggestionPage />
            </ProtectedRoute>
          } />
          <Route path="/seasonal" element={
            <ProtectedRoute>
              <SeasonalRecommendationsPage />
            </ProtectedRoute>
          } />
          <Route path="/my-trips" element={
            <ProtectedRoute>
              <MyTripsPage />
            </ProtectedRoute>
          } />
          
          {/* 404 Route - Catch all */}
          <Route path="*" element={
            <div className="min-h-screen flex items-center justify-center bg-gray-50">
              <div className="text-center">
                <h1 className="text-6xl font-bold text-gray-900 mb-4">404</h1>
                <p className="text-xl text-gray-600 mb-8">Page not found</p>
                <a 
                  href="/" 
                  className="inline-flex items-center px-6 py-3 bg-turquoise-500 text-white rounded-lg hover:bg-turquoise-600 transition-colors"
                >
                  Go Home
                </a>
              </div>
            </div>
          } />
        </Routes>
        
        {/* Toast notifications */}
        <Toaster 
          position="top-right"
          toastOptions={{
            duration: 3000,
            style: {
              background: '#363636',
              color: '#fff',
            },
            success: {
              duration: 3000,
              iconTheme: {
                primary: '#10b981',
                secondary: '#fff',
              },
            },
            error: {
              duration: 4000,
              iconTheme: {
                primary: '#ef4444',
                secondary: '#fff',
              },
            },
          }}
        />
      </div>
    </AuthProvider>
  )
}

export default App