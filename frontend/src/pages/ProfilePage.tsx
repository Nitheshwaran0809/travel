import React, { useState, useEffect } from 'react';
import { useAuth } from '@/contexts/AuthContext';
import { User, Mail, Calendar, MapPin, Settings, Camera, Save, Star } from 'lucide-react';
import { toast } from 'react-hot-toast';

interface TravelHistory {
  id: number;
  destination: string;
  title: string;
  rating: number;
  review: string;
  completed_at: string;
  duration_days: number;
}

export const ProfilePage: React.FC = () => {
  const { user } = useAuth();
  const [isEditing, setIsEditing] = useState(false);
  const [travelHistory, setTravelHistory] = useState<TravelHistory[]>([]);
  const [formData, setFormData] = useState({
    name: user?.name || '',
    email: user?.email || '',
    bio: 'Travel enthusiast exploring the world one destination at a time.',
    location: 'India',
    joinDate: '2024',
    totalTrips: 0,
    favoriteDestinations: ['Kerala', 'Goa', 'Rajasthan'],
    travelStyle: 'Adventure & Culture',
    languages: ['English', 'Hindi']
  });

  useEffect(() => {
    const fetchTravelHistory = async () => {
      try {
        const response = await fetch('http://127.0.0.1:8000/api/travel-history');
        if (response.ok) {
          const history = await response.json();
          setTravelHistory(history);
          setFormData(prev => ({ ...prev, totalTrips: history.length }));
        }
      } catch (error) {
        console.error('Error fetching travel history:', error);
      }
    };

    fetchTravelHistory();
  }, []);

  const handleSave = () => {
    // In a real app, this would save to the backend
    toast.success('Profile updated successfully!');
    setIsEditing(false);
  };

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Profile Header */}
        <div className="bg-white rounded-xl shadow-sm p-8 mb-8">
          <div className="flex items-start justify-between mb-6">
            <div className="flex items-center space-x-6">
              {/* Profile Picture */}
              <div className="relative">
                <div className="w-24 h-24 bg-gradient-to-r from-turquoise-500 to-blue-500 rounded-full flex items-center justify-center">
                  <User className="h-12 w-12 text-white" />
                </div>
                <button className="absolute bottom-0 right-0 bg-white rounded-full p-2 shadow-lg hover:shadow-xl transition-shadow">
                  <Camera className="h-4 w-4 text-gray-600" />
                </button>
              </div>
              
              {/* Basic Info */}
              <div>
                {isEditing ? (
                  <input
                    type="text"
                    value={formData.name}
                    onChange={(e) => setFormData(prev => ({ ...prev, name: e.target.value }))}
                    className="text-2xl font-bold text-gray-900 border-b border-gray-300 focus:border-turquoise-500 outline-none bg-transparent"
                  />
                ) : (
                  <h1 className="text-2xl font-bold text-gray-900">{formData.name}</h1>
                )}
                
                <div className="flex items-center text-gray-600 mt-1">
                  <Mail className="h-4 w-4 mr-2" />
                  {isEditing ? (
                    <input
                      type="email"
                      value={formData.email}
                      onChange={(e) => setFormData(prev => ({ ...prev, email: e.target.value }))}
                      className="border-b border-gray-300 focus:border-turquoise-500 outline-none bg-transparent"
                    />
                  ) : (
                    <span>{formData.email}</span>
                  )}
                </div>
                
                <div className="flex items-center text-gray-600 mt-1">
                  <MapPin className="h-4 w-4 mr-2" />
                  {isEditing ? (
                    <input
                      type="text"
                      value={formData.location}
                      onChange={(e) => setFormData(prev => ({ ...prev, location: e.target.value }))}
                      className="border-b border-gray-300 focus:border-turquoise-500 outline-none bg-transparent"
                    />
                  ) : (
                    <span>{formData.location}</span>
                  )}
                </div>
                
                <div className="flex items-center text-gray-600 mt-1">
                  <Calendar className="h-4 w-4 mr-2" />
                  <span>Joined {formData.joinDate}</span>
                </div>
              </div>
            </div>
            
            {/* Edit Button */}
            <div className="flex space-x-2">
              {isEditing ? (
                <>
                  <button
                    onClick={handleSave}
                    className="btn-primary inline-flex items-center"
                  >
                    <Save className="h-4 w-4 mr-2" />
                    Save Changes
                  </button>
                  <button
                    onClick={() => setIsEditing(false)}
                    className="btn-secondary"
                  >
                    Cancel
                  </button>
                </>
              ) : (
                <button
                  onClick={() => setIsEditing(true)}
                  className="btn-secondary inline-flex items-center"
                >
                  <Settings className="h-4 w-4 mr-2" />
                  Edit Profile
                </button>
              )}
            </div>
          </div>
          
          {/* Bio */}
          <div>
            <h3 className="text-sm font-semibold text-gray-900 mb-2">About</h3>
            {isEditing ? (
              <textarea
                value={formData.bio}
                onChange={(e) => setFormData(prev => ({ ...prev, bio: e.target.value }))}
                rows={3}
                className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-turquoise-500 focus:border-transparent resize-none"
              />
            ) : (
              <p className="text-gray-600">{formData.bio}</p>
            )}
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Travel Stats */}
          <div className="bg-white rounded-xl shadow-sm p-6">
            <h2 className="text-xl font-bold text-gray-900 mb-6">Travel Statistics</h2>
            
            <div className="grid grid-cols-2 gap-4">
              <div className="text-center p-4 bg-turquoise-50 rounded-lg">
                <div className="text-2xl font-bold text-turquoise-600">{formData.totalTrips}</div>
                <div className="text-sm text-gray-600">Total Trips</div>
              </div>
              <div className="text-center p-4 bg-blue-50 rounded-lg">
                <div className="text-2xl font-bold text-blue-600">{formData.favoriteDestinations.length}</div>
                <div className="text-sm text-gray-600">Destinations</div>
              </div>
            </div>
            
            <div className="mt-6">
              <h3 className="font-semibold text-gray-900 mb-3">Travel Style</h3>
              {isEditing ? (
                <input
                  type="text"
                  value={formData.travelStyle}
                  onChange={(e) => setFormData(prev => ({ ...prev, travelStyle: e.target.value }))}
                  className="w-full p-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-turquoise-500 focus:border-transparent"
                />
              ) : (
                <span className="px-3 py-1 bg-turquoise-100 text-turquoise-700 rounded-full text-sm">
                  {formData.travelStyle}
                </span>
              )}
            </div>
          </div>

          {/* Preferences */}
          <div className="bg-white rounded-xl shadow-sm p-6">
            <h2 className="text-xl font-bold text-gray-900 mb-6">Travel Preferences</h2>
            
            <div className="space-y-6">
              <div>
                <h3 className="font-semibold text-gray-900 mb-3">Favorite Destinations</h3>
                <div className="flex flex-wrap gap-2">
                  {formData.favoriteDestinations.map((destination, index) => (
                    <span key={index} className="px-3 py-1 bg-blue-100 text-blue-700 rounded-full text-sm">
                      {destination}
                    </span>
                  ))}
                </div>
              </div>
              
              <div>
                <h3 className="font-semibold text-gray-900 mb-3">Languages</h3>
                <div className="flex flex-wrap gap-2">
                  {formData.languages.map((language, index) => (
                    <span key={index} className="px-3 py-1 bg-green-100 text-green-700 rounded-full text-sm">
                      {language}
                    </span>
                  ))}
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Travel History */}
        <div className="bg-white rounded-xl shadow-sm p-6 mt-8">
          <h2 className="text-xl font-bold text-gray-900 mb-6">Travel History</h2>
          
          {travelHistory.length === 0 ? (
            <div className="text-center py-12">
              <div className="text-gray-400 mb-4">
                <MapPin className="h-12 w-12 mx-auto" />
              </div>
              <p className="text-gray-500">No completed trips yet</p>
              <p className="text-sm text-gray-400 mt-2">Start planning your next adventure!</p>
            </div>
          ) : (
            <div className="space-y-4">
              {travelHistory.map((trip) => (
                <div key={trip.id} className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow">
                  <div className="flex justify-between items-start mb-2">
                    <div>
                      <h3 className="font-semibold text-gray-900">{trip.title}</h3>
                      <p className="text-gray-600">{trip.destination}</p>
                    </div>
                    <div className="flex items-center">
                      <div className="flex items-center mr-4">
                        {[1, 2, 3, 4, 5].map((star) => (
                          <Star
                            key={star}
                            className={`h-4 w-4 ${
                              star <= trip.rating ? 'text-yellow-400 fill-current' : 'text-gray-300'
                            }`}
                          />
                        ))}
                      </div>
                      <span className="text-sm text-gray-500">
                        {new Date(trip.completed_at).toLocaleDateString()}
                      </span>
                    </div>
                  </div>
                  
                  {trip.review && (
                    <p className="text-gray-700 text-sm mb-2">"{trip.review}"</p>
                  )}
                  
                  <div className="flex items-center text-sm text-gray-500">
                    <Calendar className="h-4 w-4 mr-1" />
                    {trip.duration_days} days
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
