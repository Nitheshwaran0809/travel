import React, { useState, useEffect } from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import { MapPin, Calendar, Users, DollarSign, Clock, Star, ArrowLeft, Download, CheckCircle, Edit } from 'lucide-react';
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
  image_search?: string;
  booking_url?: string;
  tips?: string;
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
  price_range: string;
  price_per_night: number;
  rating: number;
  amenities: string[];
  booking_url?: string;
  image_search?: string;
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
  budget_breakdown: {
    activities: number;
    accommodation: number;
    food: number;
    transportation: number;
    total: number;
  };
  travel_tips: Array<{
    category: string;
    title: string;
    content: string;
  }>;
}

export const ItineraryDetailPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [itinerary, setItinerary] = useState<Itinerary | null>(null);
  const [loading, setLoading] = useState(true);
  const [showCompletionModal, setShowCompletionModal] = useState(false);
  const [completionData, setCompletionData] = useState({
    rating: 5,
    review: '',
    photos: [] as string[]
  });

  const handleExportPDF = () => {
    // Enhanced PDF export with better formatting
    const printContent = `
      <!DOCTYPE html>
      <html>
      <head>
        <title>${itinerary?.title} - Travel Itinerary</title>
        <style>
          body { font-family: 'Segoe UI', Arial, sans-serif; margin: 0; padding: 20px; color: #333; }
          .header { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; border-radius: 10px; margin-bottom: 30px; }
          .header h1 { margin: 0; font-size: 28px; }
          .header p { margin: 5px 0; opacity: 0.9; }
          .section { margin-bottom: 30px; }
          .section h2 { color: #667eea; border-bottom: 2px solid #667eea; padding-bottom: 10px; }
          .day-card { background: #f8f9ff; border-left: 4px solid #667eea; padding: 20px; margin-bottom: 20px; border-radius: 5px; }
          .day-title { font-size: 18px; font-weight: bold; color: #667eea; margin-bottom: 15px; }
          .activity { margin-bottom: 15px; padding: 10px; background: white; border-radius: 5px; }
          .activity-name { font-weight: bold; color: #333; }
          .activity-time { color: #666; font-size: 14px; }
          .activity-desc { margin: 5px 0; }
          .activity-details { font-size: 14px; color: #666; }
          .budget-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 15px; }
          .budget-item { background: #f0f4ff; padding: 15px; border-radius: 5px; text-align: center; }
          .budget-amount { font-size: 20px; font-weight: bold; color: #667eea; }
          .budget-label { font-size: 14px; color: #666; }
          .total-budget { background: #667eea; color: white; padding: 20px; border-radius: 10px; text-align: center; margin-top: 20px; }
          .hotels { background: #fff8f0; padding: 20px; border-radius: 10px; margin-bottom: 20px; }
          .hotel { margin-bottom: 15px; padding: 10px; background: white; border-radius: 5px; }
          .tips { background: #f0fff4; padding: 20px; border-radius: 10px; }
          .tip { margin-bottom: 10px; }
          @media print { body { margin: 0; } }
        </style>
      </head>
      <body>
        <div class="header">
          <h1>${itinerary?.title}</h1>
          <p><strong>📍 Destination:</strong> ${itinerary?.destination}</p>
          <p><strong>📅 Duration:</strong> ${itinerary?.duration_days} days | <strong>👥 Travelers:</strong> ${itinerary?.number_of_travelers} | <strong>💰 Budget:</strong> ${itinerary?.budget_range}</p>
          <p><strong>🎯 Interests:</strong> ${itinerary?.interests.join(', ')}</p>
        </div>

        <div class="section">
          <h2>📋 Daily Itinerary</h2>
          ${itinerary?.days.map(day => `
            <div class="day-card">
              <div class="day-title">Day ${day.day_number} - ${day.theme}</div>
              ${day.activities.map(activity => `
                <div class="activity">
                  <div class="activity-name">${activity.name}</div>
                  <div class="activity-time">⏰ ${activity.start_time} - ${activity.end_time} (${activity.duration_hours}h)</div>
                  <div class="activity-desc">${activity.description}</div>
                  <div class="activity-details">📍 ${activity.location} | 💰 ₹${activity.estimated_cost}/person | 🏷️ ${activity.category}</div>
                  ${activity.tips ? `<div style="background: #e3f2fd; padding: 8px; border-radius: 4px; margin-top: 8px; font-size: 14px;">💡 <strong>Tip:</strong> ${activity.tips}</div>` : ''}
                </div>
              `).join('')}
            </div>
          `).join('')}
        </div>

        <div class="section">
          <h2>🏨 Recommended Hotels</h2>
          <div class="hotels">
            ${itinerary?.hotels.map(hotel => `
              <div class="hotel">
                <div style="font-weight: bold; color: #333;">${hotel.name}</div>
                <div style="color: #666; margin: 5px 0;">${hotel.description}</div>
                <div style="font-size: 14px; color: #666;">📍 ${hotel.location} | ⭐ ${hotel.rating}/5 | 💰 ₹${Math.round(hotel.price_per_night)}/night</div>
                <div style="margin-top: 5px;">🏷️ ${hotel.amenities.join(', ')}</div>
              </div>
            `).join('')}
          </div>
        </div>

        <div class="section">
          <h2>💰 Budget Breakdown</h2>
          <div class="budget-grid">
            <div class="budget-item">
              <div class="budget-amount">₹${Math.round(itinerary?.budget_breakdown.activities || 0)}</div>
              <div class="budget-label">Activities</div>
            </div>
            <div class="budget-item">
              <div class="budget-amount">₹${Math.round(itinerary?.budget_breakdown.accommodation || 0)}</div>
              <div class="budget-label">Accommodation</div>
            </div>
            <div class="budget-item">
              <div class="budget-amount">₹${Math.round(itinerary?.budget_breakdown.food || 0)}</div>
              <div class="budget-label">Food</div>
            </div>
            <div class="budget-item">
              <div class="budget-amount">₹${Math.round(itinerary?.budget_breakdown.transportation || 0)}</div>
              <div class="budget-label">Transportation</div>
            </div>
          </div>
          <div class="total-budget">
            <div style="font-size: 24px; font-weight: bold;">Total Budget: ₹${Math.round(itinerary?.budget_breakdown.total || 0)}</div>
            <div style="opacity: 0.9; margin-top: 5px;">For ${itinerary?.number_of_travelers} travelers</div>
          </div>
        </div>

        <div class="section">
          <h2>💡 Travel Tips</h2>
          <div class="tips">
            ${itinerary?.travel_tips.map(tip => `
              <div class="tip">
                <strong>${tip.title}:</strong> ${tip.content}
              </div>
            `).join('')}
          </div>
        </div>

        <div style="text-align: center; margin-top: 40px; padding: 20px; background: #f5f5f5; border-radius: 10px;">
          <p style="margin: 0; color: #666;">Generated by Smart Travel Planner</p>
          <p style="margin: 5px 0 0 0; font-size: 14px; color: #999;">Created on ${new Date().toLocaleDateString()}</p>
        </div>
      </body>
      </html>
    `;
    
    const printWindow = window.open('', '_blank');
    if (printWindow) {
      printWindow.document.write(printContent);
      printWindow.document.close();
      
      // Add a small delay to ensure content is loaded before printing
      setTimeout(() => {
        printWindow.print();
        toast.success('📄 PDF export ready! Use Ctrl+P or Cmd+P to save as PDF');
      }, 500);
    } else {
      toast.error('Please allow popups to export PDF');
    }
  };

  const handleEditTrip = () => {
    // Navigate to create page with pre-filled data for editing
    navigate('/create', {
      state: {
        editMode: true,
        itineraryId: id,
        prefilledDestination: itinerary?.destination,
        prefilledInterests: itinerary?.interests,
        prefilledBudget: itinerary?.budget_range,
        prefilledDuration: itinerary?.duration_days,
        prefilledTravelers: itinerary?.number_of_travelers
      }
    });
  };

  const handleCompleteTrip = async () => {
    try {
      const response = await fetch(`http://127.0.0.1:8000/api/itineraries/${id}/complete`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(completionData)
      });

      if (!response.ok) {
        throw new Error('Failed to complete trip');
      }

      toast.success('🎉 Trip marked as completed!');
      setShowCompletionModal(false);
      
      // Refresh itinerary data
      if (id) {
        const refreshResponse = await fetch(`http://127.0.0.1:8000/api/itineraries/${id}`);
        if (refreshResponse.ok) {
          const data = await refreshResponse.json();
          setItinerary(data);
        }
      }
    } catch (error) {
      console.error('Error completing trip:', error);
      toast.error('Failed to complete trip. Please try again.');
    }
  };

  useEffect(() => {
    const fetchItinerary = async () => {
      try {
        const response = await fetch(`http://127.0.0.1:8000/api/itineraries/${id}`);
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

    if (id) {
      fetchItinerary();
    }
  }, [id]);

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-turquoise-500 mx-auto mb-4"></div>
          <p className="text-gray-600">Loading your itinerary...</p>
        </div>
      </div>
    );
  }

  if (!itinerary) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <h1 className="text-2xl font-bold text-gray-900 mb-4">Itinerary Not Found</h1>
          <Link to="/dashboard" className="btn-primary">
            Back to Dashboard
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-gradient-to-br from-purple-600 via-blue-600 to-turquoise-500 text-white relative overflow-hidden">
        <div className="absolute inset-0 bg-black opacity-20"></div>
        <div className="absolute inset-0 bg-gradient-to-r from-purple-600/30 to-transparent"></div>
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          <Link 
            to="/my-trips" 
            className="inline-flex items-center text-white/80 hover:text-white mb-6 transition-colors bg-white/10 backdrop-blur-sm px-4 py-2 rounded-lg"
          >
            <ArrowLeft className="h-4 w-4 mr-2" />
            Back to My Trips
          </Link>
          
          <div className="bg-white rounded-xl shadow-sm p-6">
        <div className="flex justify-between items-start mb-4">
          <div>
            <h1 className="text-3xl font-bold text-gray-900 mb-2">{itinerary.title}</h1>
            <div className="flex flex-wrap gap-4 text-gray-600">
              <div className="flex items-center">
                <MapPin className="h-4 w-4 mr-1" />
                {itinerary.destination}
              </div>
              <div className="flex items-center">
                <Calendar className="h-4 w-4 mr-1" />
                {itinerary.duration_days} days
              </div>
              <div className="flex items-center">
                <Users className="h-4 w-4 mr-1" />
                {itinerary.number_of_travelers} travelers
              </div>
              <div className="flex items-center">
                <DollarSign className="h-4 w-4 mr-1" />
                {itinerary.budget_range} budget
              </div>
            </div>
          </div>
          <div className="flex space-x-3">
            <button 
              onClick={() => handleExportPDF()}
              className="btn-secondary inline-flex items-center"
            >
              <Download className="h-4 w-4 mr-2" />
              Export PDF
            </button>
            
            <button 
              onClick={handleEditTrip}
              className="bg-blue-500 text-white px-4 py-2 rounded-lg font-medium hover:bg-blue-600 transition-colors inline-flex items-center"
            >
              <Edit className="h-4 w-4 mr-2" />
              Edit Trip
            </button>
            
            {itinerary.status !== 'completed' && (
              <button 
                onClick={() => setShowCompletionModal(true)}
                className="bg-green-500 text-white px-4 py-2 rounded-lg font-medium hover:bg-green-600 transition-colors inline-flex items-center"
              >
                <CheckCircle className="h-4 w-4 mr-2" />
                Complete Trip
              </button>
            )}
            
            {itinerary.status === 'completed' && (
              <div className="inline-flex items-center px-4 py-2 bg-green-100 text-green-800 rounded-lg">
                <CheckCircle className="h-4 w-4 mr-2" />
                Completed
              </div>
            )}
          </div>
        </div>
        
        <div className="flex flex-wrap gap-2">
          {itinerary.interests.map((interest, index) => (
            <span key={index} className="px-3 py-1 bg-turquoise-100 text-turquoise-700 rounded-full text-sm">
              {interest}
            </span>
          ))}
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Main Content */}
          <div className="lg:col-span-2 space-y-6">
        {/* Daily Itinerary */}
        <div className="bg-white rounded-xl shadow-sm p-6">
          <h2 className="text-2xl font-bold text-gray-900 mb-6">Daily Itinerary</h2>
          
          {itinerary.days.map((day, dayIndex) => (
            <div key={dayIndex} className="mb-8 last:mb-0">
              <div className="flex items-center mb-4">
                <div className="w-8 h-8 bg-turquoise-500 text-white rounded-full flex items-center justify-center font-semibold mr-3">
                  {day.day_number}
                <div className="flex flex-wrap gap-4 text-gray-600">
                  <div className="flex items-center">
                    <MapPin className="h-4 w-4 mr-1" />
                    {itinerary.destination}
                  </div>
                  <div className="flex items-center">
                    <Calendar className="h-4 w-4 mr-1" />
                    {itinerary.duration_days} days
                  </div>
                  <div className="flex items-center">
                    <Users className="h-4 w-4 mr-1" />
                    {itinerary.number_of_travelers} travelers
                  </div>
                  <div className="flex items-center">
                    <DollarSign className="h-4 w-4 mr-1" />
                    {itinerary.budget_range} budget
                  </div>
                </div>
              </div>
              <div className="flex space-x-3">
                <button 
                  onClick={() => handleExportPDF()}
                  className="btn-secondary inline-flex items-center"
                >
                  <Download className="h-4 w-4 mr-2" />
                  Export PDF
                </button>
                
                <button 
                  onClick={handleEditTrip}
                  className="bg-blue-500 text-white px-4 py-2 rounded-lg font-medium hover:bg-blue-600 transition-colors inline-flex items-center"
                >
                  <Edit className="h-4 w-4 mr-2" />
                  Edit Trip
                </button>
                
                {itinerary.status !== 'completed' && (
                  <button 
                    onClick={() => setShowCompletionModal(true)}
                    className="bg-green-500 text-white px-4 py-2 rounded-lg font-medium hover:bg-green-600 transition-colors inline-flex items-center"
                  >
                    <CheckCircle className="h-4 w-4 mr-2" />
                    Complete Trip
                  </button>
                )}
                
                {itinerary.status === 'completed' && (
                  <div className="inline-flex items-center px-4 py-2 bg-green-100 text-green-800 rounded-lg">
                    <CheckCircle className="h-4 w-4 mr-2" />
                    Completed
                  </div>
                )}
              </div>
            </div>
            
            <div className="flex flex-wrap gap-2">
              {itinerary.interests.map((interest, index) => (
                <span key={index} className="px-3 py-1 bg-turquoise-100 text-turquoise-700 rounded-full text-sm">
                  {interest}
                </span>
              ))}
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Main Content */}
          <div className="lg:col-span-2 space-y-6">
            {/* Daily Itinerary */}
            <div className="bg-white rounded-xl shadow-sm p-6">
              <h2 className="text-2xl font-bold text-gray-900 mb-6">Daily Itinerary</h2>
              
              {itinerary.days.map((day, dayIndex) => (
                <div key={dayIndex} className="mb-8 last:mb-0">
                  <div className="flex items-center mb-4">
                    <div className="w-8 h-8 bg-turquoise-500 text-white rounded-full flex items-center justify-center font-semibold mr-3">
                      {day.day_number}
                    </div>
                    <h3 className="text-xl font-semibold text-gray-900">{day.theme}</h3>
                  </div>
                  
                  <div className="space-y-4 ml-11">
                    {day.activities.map((activity, actIndex) => (
                      <div key={actIndex} className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow">
                        <div className="flex justify-between items-start mb-2">
                          <h4 className="font-semibold text-gray-900">{activity.name}</h4>
                          <div className="flex items-center text-sm text-gray-500">
                            <Clock className="h-4 w-4 mr-1" />
                            {activity.start_time} - {activity.end_time}
                          </div>
                        </div>
                        
                        {/* Activity Image */}
                        {activity.image_search && (
                          <div className="mb-3">
                            <img 
                              src={`https://source.unsplash.com/400x200/?${encodeURIComponent(activity.image_search)}`}
                              alt={activity.name}
                              className="w-full h-32 object-cover rounded-lg"
                              onError={(e) => {
                                e.currentTarget.style.display = 'none';
                              }}
                            />
                          </div>
                        )}
                        
                        <p className="text-gray-600 mb-2">{activity.description}</p>
                        
                        {activity.tips && (
                          <div className="bg-blue-50 p-3 rounded-lg mb-3">
                            <p className="text-sm text-blue-800">💡 <strong>Tip:</strong> {activity.tips}</p>
                          </div>
                        )}
                        
                        <div className="flex flex-wrap gap-4 text-sm text-gray-500 mb-3">
                          <span className="capitalize">{activity.category}</span>
                          <span>{activity.location}</span>
                          <span>₹{activity.estimated_cost}/person</span>
                          <span>{activity.duration_hours}h duration</span>
                        </div>
                        
                        {activity.booking_url && (
                          <div className="flex justify-end">
                            <a 
                              href={activity.booking_url}
                              target="_blank"
                              rel="noopener noreferrer"
                              className="text-turquoise-600 hover:text-turquoise-700 text-sm font-medium"
                            >
                              Book Now →
                            </a>
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              ))}
            </div>

            {/* Travel Tips */}
            <div className="bg-white rounded-xl shadow-sm p-6">
              <h2 className="text-2xl font-bold text-gray-900 mb-6">Travel Tips</h2>
              <div className="space-y-4">
                {itinerary.travel_tips.map((tip, index) => (
                  <div key={index} className="border-l-4 border-turquoise-500 pl-4">
                    <h3 className="font-semibold text-gray-900 mb-1">{tip.title}</h3>
                    <p className="text-gray-600">{tip.content}</p>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Sidebar */}
          <div className="space-y-6">
            {/* Budget Breakdown */}
            <div className="bg-white rounded-xl shadow-sm p-6">
              <h2 className="text-xl font-bold text-gray-900 mb-4">Budget Breakdown</h2>
              <div className="space-y-3">
                <div className="flex justify-between">
                  <span className="text-gray-600">Activities</span>
                  <span className="font-semibold">₹{Math.round(itinerary.budget_breakdown.activities)}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Accommodation</span>
                  <span className="font-semibold">₹{Math.round(itinerary.budget_breakdown.accommodation)}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Food & Dining</span>
                  <span className="font-semibold">₹{Math.round(itinerary.budget_breakdown.food)}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Transportation</span>
                  <span className="font-semibold">₹{Math.round(itinerary.budget_breakdown.transportation)}</span>
                </div>
                <div className="border-t pt-3 flex justify-between">
                  <span className="font-semibold text-gray-900">Total</span>
                  <span className="font-bold text-turquoise-600">₹{Math.round(itinerary.budget_breakdown.total)}</span>
                </div>
              </div>
            </div>

            {/* Hotel Recommendations */}
            <div className="bg-white rounded-xl shadow-sm p-6">
              <h2 className="text-xl font-bold text-gray-900 mb-4">Recommended Hotels</h2>
              <div className="space-y-4">
                {itinerary.hotels.map((hotel, index) => (
                  <div key={index} className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow">
                    <div className="flex justify-between items-start mb-2">
                      <h3 className="font-semibold text-gray-900">{hotel.name}</h3>
                      <div className="flex items-center">
                        <Star className="h-4 w-4 text-yellow-400 mr-1" />
                        <span className="text-sm text-gray-600">{hotel.rating}</span>
                      </div>
                    </div>
                    
                    {/* Hotel Image */}
                    {hotel.image_search && (
                      <div className="mb-3">
                        <img 
                          src={`https://source.unsplash.com/400x200/?${encodeURIComponent(hotel.image_search)}`}
                          alt={hotel.name}
                          className="w-full h-32 object-cover rounded-lg"
                          onError={(e) => {
                            e.currentTarget.style.display = 'none';
                          }}
                        />
                      </div>
                    )}
                    
                    <p className="text-gray-600 text-sm mb-2">{hotel.description}</p>
                    <div className="text-sm text-gray-500 mb-2">{hotel.location}</div>
                    <div className="flex justify-between items-center mb-3">
                      <span className="font-semibold text-turquoise-600">₹{Math.round(hotel.price_per_night)}/night</span>
                      <span className="text-sm text-gray-500">{hotel.price_range}</span>
                    </div>
                    <div className="flex flex-wrap gap-1 mb-3">
                      {hotel.amenities.slice(0, 3).map((amenity, i) => (
                        <span key={i} className="px-2 py-1 bg-gray-100 text-gray-600 rounded text-xs">
                          {amenity}
                        </span>
                      ))}
                    </div>
                    
                    {hotel.booking_url && (
                      <div className="flex justify-end">
                        <a 
                          href={hotel.booking_url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="bg-turquoise-500 text-white px-4 py-2 rounded-lg text-sm font-medium hover:bg-turquoise-600 transition-colors"
                        >
                          Book Hotel →
                        </a>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Trip Completion Modal */}
      {showCompletionModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-xl p-6 max-w-md w-full mx-4">
            <h3 className="text-xl font-bold text-gray-900 mb-4">Complete Your Trip</h3>
            
            <div className="space-y-4">
              {/* Rating */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  How would you rate this trip?
                </label>
                <div className="flex space-x-1">
                  {[1, 2, 3, 4, 5].map((rating) => (
                    <button
                      key={rating}
                      onClick={() => setCompletionData(prev => ({ ...prev, rating }))}
                      className={`text-2xl ${
                        rating <= completionData.rating ? 'text-yellow-400' : 'text-gray-300'
                      }`}
                    >
                      ★
                    </button>
                  ))}
                </div>
              </div>

              {/* Review */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Share your experience (optional)
                </label>
                <textarea
                  value={completionData.review}
                  onChange={(e) => setCompletionData(prev => ({ ...prev, review: e.target.value }))}
                  rows={3}
                  className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
                  placeholder="Tell us about your trip..."
                />
              </div>
            </div>

            <div className="flex justify-end space-x-3 mt-6">
              <button
                onClick={() => setShowCompletionModal(false)}
                className="px-4 py-2 text-gray-600 hover:text-gray-800 transition-colors"
              >
                Cancel
              </button>
              <button
                onClick={handleCompleteTrip}
                className="bg-green-500 text-white px-6 py-2 rounded-lg font-medium hover:bg-green-600 transition-colors"
              >
                Complete Trip
              </button>
            </div>
          </div>
        </div>
      )}
        </div>
      </div>
    </div>
  );
};
