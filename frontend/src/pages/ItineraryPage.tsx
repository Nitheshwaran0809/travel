import React, { useState, useEffect } from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import { MapPin, Calendar, Users, DollarSign, Clock, Star, ArrowLeft, Download, CheckCircle, Edit, Globe, Navigation } from 'lucide-react';
import { toast } from 'react-hot-toast';

interface Activity {
  name: string;
  description: string;
  category: string;
  location: string;
  estimated_cost: number;
  duration_hours: number;
  time_slot: string;
  start_time: string;
  end_time: string;
  tips?: string;
  highlights?: string[];
  source?: string;
}

interface Day {
  day_number: number;
  theme: string;
  activities: Activity[];
}

interface Hotel {
  name: string;
  description: string;
  location: string;
  rating: number;
  price_per_night: number;
  amenities: string[];
}

interface BudgetBreakdown {
  activities: number;
  accommodation: number;
  food: number;
  transportation: number;
  total: number;
}

interface Itinerary {
  id: number;
  title: string;
  destination: string;
  duration_days: number;
  budget_range: string;
  number_of_travelers: number;
  interests: string[];
  status: string;
  days: Day[];
  hotels: Hotel[];
  budget_breakdown: BudgetBreakdown;
  travel_tips: any[];
}

export const ItineraryPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [itinerary, setItinerary] = useState<Itinerary | null>(null);
  const [loading, setLoading] = useState(true);
  const [activeDay, setActiveDay] = useState(1);

  const fetchItinerary = async () => {
    try {
      const response = await fetch(`http://127.0.0.1:8000/api/itineraries/${id}`, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`
        }
      });
      
      if (!response.ok) {
        throw new Error('Failed to fetch itinerary');
      }
      
      const data = await response.json();
      setItinerary(data);
    } catch (error) {
      console.error('Error fetching itinerary:', error);
      toast.error('Failed to load itinerary');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (id) {
      fetchItinerary();
    }
  }, [id]);

  const getCategoryIcon = (category: string) => {
    const icons: { [key: string]: string } = {
      'beach': '🏖️',
      'temple': '🛕',
      'restaurant': '🍽️',
      'museum': '🏛️',
      'monument': '🏛️',
      'adventure': '🎯',
      'park': '🌳',
      'market': '🛒',
      'fort': '🏰',
      'palace': '👑',
      'nature': '🌿',
      'culture': '🎭',
      'attraction': '📍'
    };
    return icons[category] || '📍';
  };

  const getSourceBadge = (source?: string) => {
    if (source === 'openstreetmap') {
      return (
        <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-green-100 text-green-800">
          <Globe className="h-3 w-3 mr-1" />
          Real Place
        </span>
      );
    }
    return (
      <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
        <Star className="h-3 w-3 mr-1" />
        AI Curated
      </span>
    );
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-turquoise-500 mx-auto mb-4"></div>
          <p className="text-gray-600">Loading your personalized itinerary...</p>
        </div>
      </div>
    );
  }

  if (!itinerary) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <h1 className="text-2xl font-bold text-gray-900 mb-4">Itinerary Not Found</h1>
          <Link to="/my-trips" className="btn-primary">
            Back to My Trips
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Enhanced Header */}
      <div className="bg-gradient-to-br from-purple-600 via-blue-600 to-turquoise-500 text-white relative overflow-hidden">
        <div className="absolute inset-0 bg-black opacity-20"></div>
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          <Link 
            to="/my-trips" 
            className="inline-flex items-center text-white/80 hover:text-white mb-6 transition-colors bg-white/10 backdrop-blur-sm px-4 py-2 rounded-lg"
          >
            <ArrowLeft className="h-4 w-4 mr-2" />
            Back to My Trips
          </Link>
          
          <div className="bg-white rounded-xl shadow-sm p-6">
            <h1 className="text-3xl font-bold text-gray-900 mb-4">{itinerary.title}</h1>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-4">
              <div className="flex items-center text-gray-600">
                <MapPin className="h-5 w-5 mr-2 text-turquoise-500" />
                <span className="font-medium">{itinerary.destination}</span>
              </div>
              <div className="flex items-center text-gray-600">
                <Calendar className="h-5 w-5 mr-2 text-turquoise-500" />
                <span>{itinerary.duration_days} days</span>
              </div>
              <div className="flex items-center text-gray-600">
                <Users className="h-5 w-5 mr-2 text-turquoise-500" />
                <span>{itinerary.number_of_travelers} travelers</span>
              </div>
              <div className="flex items-center text-gray-600">
                <DollarSign className="h-5 w-5 mr-2 text-turquoise-500" />
                <span>{itinerary.budget_range}</span>
              </div>
            </div>
            
            <div className="flex flex-wrap gap-2">
              {itinerary.interests.map((interest, index) => (
                <span key={index} className="px-3 py-1 bg-turquoise-100 text-turquoise-700 rounded-full text-sm font-medium">
                  {interest}
                </span>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-8">
          {/* Day Navigation Sidebar */}
          <div className="lg:col-span-1">
            <div className="bg-white rounded-xl shadow-sm p-6 sticky top-8">
              <h3 className="text-lg font-bold text-gray-900 mb-4">Days</h3>
              <div className="space-y-2">
                {itinerary.days.map((day) => (
                  <button
                    key={day.day_number}
                    onClick={() => setActiveDay(day.day_number)}
                    className={`w-full text-left p-3 rounded-lg transition-colors ${
                      activeDay === day.day_number
                        ? 'bg-turquoise-100 text-turquoise-700 border-2 border-turquoise-300'
                        : 'bg-gray-50 hover:bg-gray-100 text-gray-700'
                    }`}
                  >
                    <div className="font-medium">Day {day.day_number}</div>
                    <div className="text-sm opacity-75">{day.theme}</div>
                  </button>
                ))}
              </div>
              
              {/* Budget Summary */}
              <div className="mt-6 pt-6 border-t">
                <h4 className="font-medium text-gray-900 mb-3">Total Budget</h4>
                <div className="text-2xl font-bold text-turquoise-600">
                  ₹{Math.round(itinerary.budget_breakdown.total).toLocaleString()}
                </div>
                <div className="text-sm text-gray-500">for {itinerary.number_of_travelers} travelers</div>
              </div>
            </div>
          </div>

          {/* Day Details */}
          <div className="lg:col-span-3">
            {itinerary.days
              .filter(day => day.day_number === activeDay)
              .map((day) => (
                <div key={day.day_number} className="bg-white rounded-xl shadow-sm p-6">
                  <div className="flex items-center mb-6">
                    <div className="w-12 h-12 bg-turquoise-500 text-white rounded-full flex items-center justify-center font-bold text-lg mr-4">
                      {day.day_number}
                    </div>
                    <div>
                      <h2 className="text-2xl font-bold text-gray-900">Day {day.day_number}</h2>
                      <p className="text-gray-600">{day.theme}</p>
                    </div>
                  </div>
                  
                  <div className="space-y-6">
                    {day.activities.map((activity, actIndex) => (
                      <div key={actIndex} className="border border-gray-200 rounded-xl p-6 hover:shadow-md transition-shadow">
                        <div className="flex justify-between items-start mb-4">
                          <div className="flex items-start space-x-3">
                            <div className="text-2xl">{getCategoryIcon(activity.category)}</div>
                            <div>
                              <h3 className="text-xl font-semibold text-gray-900 mb-1">{activity.name}</h3>
                              <div className="flex items-center space-x-2 mb-2">
                                {getSourceBadge(activity.source)}
                                <span className="text-sm text-gray-500 capitalize">{activity.category}</span>
                              </div>
                            </div>
                          </div>
                          <div className="text-right">
                            <div className="text-lg font-semibold text-turquoise-600">
                              {activity.start_time} - {activity.end_time}
                            </div>
                            <div className="text-sm text-gray-500">{activity.time_slot}</div>
                          </div>
                        </div>
                        
                        <p className="text-gray-700 mb-4">{activity.description}</p>
                        
                        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
                          <div className="flex items-center text-gray-600">
                            <Navigation className="h-4 w-4 mr-2" />
                            <span className="text-sm">{activity.location}</span>
                          </div>
                          <div className="flex items-center text-gray-600">
                            <DollarSign className="h-4 w-4 mr-2" />
                            <span className="text-sm">₹{activity.estimated_cost}/person</span>
                          </div>
                          <div className="flex items-center text-gray-600">
                            <Clock className="h-4 w-4 mr-2" />
                            <span className="text-sm">{activity.duration_hours} hours</span>
                          </div>
                        </div>
                        
                        {activity.highlights && activity.highlights.length > 0 && (
                          <div className="mb-4">
                            <h4 className="font-medium text-gray-900 mb-2">Highlights:</h4>
                            <ul className="list-disc list-inside text-sm text-gray-600 space-y-1">
                              {activity.highlights.map((highlight, idx) => (
                                <li key={idx}>{highlight}</li>
                              ))}
                            </ul>
                          </div>
                        )}
                        
                        {activity.tips && (
                          <div className="bg-blue-50 border-l-4 border-blue-400 p-4 rounded">
                            <div className="flex">
                              <div className="ml-3">
                                <p className="text-sm text-blue-700">
                                  <strong>💡 Tip:</strong> {activity.tips}
                                </p>
                              </div>
                            </div>
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              ))}
          </div>
        </div>
      </div>
    </div>
  );
};
