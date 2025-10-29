import React, { useState, useEffect } from 'react';
import { useAuth } from '@/contexts/AuthContext';
import { MapPin, Plus, Calendar, Users, DollarSign } from 'lucide-react';
import { Link } from 'react-router-dom';

interface Itinerary {
  id: number;
  title: string;
  destination: string;
  duration_days: number;
  budget_range: string;
  created_at: string;
  total_budget?: number;
  status: string;
}

export const DashboardPage: React.FC = () => {
  const { user } = useAuth();
  const [itineraries, setItineraries] = useState<Itinerary[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchItineraries = async () => {
      try {
        const token = localStorage.getItem('access_token');
        
        if (!token) {
          console.error('No access token found');
          window.location.href = '/login';
          return;
        }

        console.log('Fetching itineraries with token:', token.substring(0, 20) + '...');
        
        const response = await fetch('http://127.0.0.1:8000/api/itineraries', {
          method: 'GET',
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
          }
        });
        
        console.log('Response status:', response.status);
        
        if (response.ok) {
          const data = await response.json();
          console.log('Itineraries received:', data);
          setItineraries(Array.isArray(data) ? data : []);
          setError(null);
        } else if (response.status === 401) {
          console.error('Unauthorized - token may be invalid');
          localStorage.removeItem('access_token');
          window.location.href = '/login';
        } else {
          const errorText = await response.text();
          console.error('Error response:', errorText);
          setError(`Failed to load trips (${response.status})`);
          setItineraries([]);
        }
      } catch (error) {
        console.error('Error fetching itineraries:', error);
        setError('Cannot connect to server. Please ensure the backend is running.');
        setItineraries([]);
      } finally {
        setLoading(false);
      }
    };

    fetchItineraries();
  }, []);

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-turquoise-500 mx-auto mb-4"></div>
          <p className="text-gray-600">Loading your trips...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Welcome Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">
            Welcome back, {user?.name || 'Traveler'}! 🎉
          </h1>
          <p className="text-gray-600 mt-2">
            Ready to plan your next adventure? Let's create something amazing together.
          </p>
        </div>

        {/* Error Message */}
        {error && (
          <div className="mb-6 bg-red-50 border border-red-200 rounded-lg p-4">
            <div className="flex items-center">
              <div className="flex-shrink-0">
                <svg className="h-5 w-5 text-red-400" viewBox="0 0 20 20" fill="currentColor">
                  <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
                </svg>
              </div>
              <div className="ml-3">
                <p className="text-sm text-red-800">{error}</p>
                <p className="text-xs text-red-600 mt-1">
                  Make sure the backend server is running on http://127.0.0.1:8000
                </p>
              </div>
            </div>
          </div>
        )}

        {/* Quick Actions */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-8">
          <Link 
            to="/create"
            className="bg-gradient-to-r from-blue-500 to-turquoise-500 rounded-xl p-6 text-white hover:shadow-lg transition-all duration-300 transform hover:-translate-y-1"
          >
            <div className="flex items-center justify-between">
              <div>
                <h3 className="text-lg font-semibold mb-2">Create New Trip</h3>
                <p className="text-blue-100">Start planning with AI assistance</p>
              </div>
              <Plus className="h-8 w-8" />
            </div>
          </Link>

          <Link
            to="/my-trips"
            className="bg-white rounded-xl p-6 shadow-sm border border-gray-200 hover:shadow-md transition-shadow"
          >
            <div className="flex items-center justify-between">
              <div>
                <h3 className="text-lg font-semibold text-gray-900 mb-2">My Trips</h3>
                <p className="text-gray-600">View and manage itineraries</p>
              </div>
              <MapPin className="h-8 w-8 text-gray-400" />
            </div>
          </Link>

          <Link
            to="/seasonal"
            className="bg-white rounded-xl p-6 shadow-sm border border-gray-200 hover:shadow-md transition-shadow"
          >
            <div className="flex items-center justify-between">
              <div>
                <h3 className="text-lg font-semibold text-gray-900 mb-2">Seasonal Guide</h3>
                <p className="text-gray-600">Best destinations now</p>
              </div>
              <Calendar className="h-8 w-8 text-gray-400" />
            </div>
          </Link>
        </div>

        {/* Recent Activity */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-4">Recent Activity</h2>
          
          {itineraries.length === 0 ? (
            <div className="text-center py-12">
              <Users className="h-12 w-12 text-gray-400 mx-auto mb-4" />
              <p className="text-gray-500 mb-4">No trips created yet</p>
              <Link 
                to="/create"
                className="btn-primary inline-flex items-center"
              >
                <Plus className="h-4 w-4 mr-2" />
                Create Your First Trip
              </Link>
            </div>
          ) : (
            <div className="space-y-4">
              {itineraries.slice(0, 3).map((itinerary) => (
                <Link
                  key={itinerary.id}
                  to={`/itinerary/${itinerary.id}`}
                  className="block p-4 border border-gray-200 rounded-lg hover:border-turquoise-300 hover:shadow-md transition-all"
                >
                  <div className="flex justify-between items-start">
                    <div className="flex-1">
                      <h3 className="font-semibold text-gray-900 mb-1">{itinerary.title}</h3>
                      <div className="flex items-center text-sm text-gray-500 space-x-4">
                        <div className="flex items-center">
                          <MapPin className="h-4 w-4 mr-1" />
                          {itinerary.destination}
                        </div>
                        <div className="flex items-center">
                          <Calendar className="h-4 w-4 mr-1" />
                          {itinerary.duration_days} days
                        </div>
                        <div className="flex items-center">
                          <DollarSign className="h-4 w-4 mr-1" />
                          {itinerary.budget_range}
                        </div>
                      </div>
                    </div>
                    <div className="text-right">
                      <div className="text-sm text-gray-500">
                        {new Date(itinerary.created_at).toLocaleDateString()}
                      </div>
                      {itinerary.total_budget && (
                        <div className="text-sm font-semibold text-turquoise-600">
                          ₹{Math.round(itinerary.total_budget)}
                        </div>
                      )}
                    </div>
                  </div>
                </Link>
              ))}
              
              {itineraries.length > 3 && (
                <div className="text-center pt-4">
                  <Link 
                    to="/my-trips" 
                    className="text-turquoise-600 hover:text-turquoise-700 font-medium"
                  >
                    View All Trips ({itineraries.length})
                  </Link>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};