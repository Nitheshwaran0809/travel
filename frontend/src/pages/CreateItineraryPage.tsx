import React, { useState, useEffect } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { MapPin, Calendar, Users, DollarSign, Heart, Loader2, Sparkles } from 'lucide-react';
import { toast } from 'react-hot-toast';

interface ItineraryForm {
  destination: string;
  duration_days: number;
  budget_range: string;
  number_of_travelers: number;
  interests: string[];
  travel_dates: string;
  start_date: string;
}

const INTEREST_OPTIONS = [
  'Adventure', 'Culture', 'Food', 'History', 'Nature', 'Photography',
  'Shopping', 'Nightlife', 'Museums', 'Architecture', 'Beach', 'Mountains',
  'Art', 'Music', 'Sports', 'Wellness', 'Wildlife', 'Local Experiences'
];

const BUDGET_RANGES = [
  { value: 'low', label: 'Budget ($50-100/day)', icon: '💰' },
  { value: 'medium', label: 'Moderate ($100-200/day)', icon: '💳' },
  { value: 'high', label: 'Luxury ($200+/day)', icon: '💎' },
];

export const CreateItineraryPage: React.FC = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const [isLoading, setIsLoading] = useState(false);
  const [formData, setFormData] = useState<ItineraryForm>({
    destination: '',
    duration_days: 3,
    budget_range: 'medium',
    number_of_travelers: 2,
    interests: [],
    travel_dates: '',
    start_date: ''
  });

  // Handle pre-filled data from AI suggestions or edit mode
  useEffect(() => {
    if (location.state) {
      const { 
        editMode, 
        prefilledDestination, 
        prefilledInterests, 
        prefilledBudget, 
        prefilledDuration,
        prefilledTravelers 
      } = location.state as any;
      
      setFormData(prev => ({
        ...prev,
        destination: prefilledDestination || prev.destination,
        interests: prefilledInterests || prev.interests,
        budget_range: prefilledBudget || prev.budget_range,
        duration_days: prefilledDuration || prev.duration_days,
        number_of_travelers: prefilledTravelers || prev.number_of_travelers
      }));
    }
  }, [location.state]);

  const handleInterestToggle = (interest: string) => {
    setFormData(prev => ({
      ...prev,
      interests: prev.interests.includes(interest)
        ? prev.interests.filter(i => i !== interest)
        : [...prev.interests, interest]
    }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!formData.destination.trim()) {
      toast.error('Please enter a destination');
      return;
    }
    
    if (formData.interests.length === 0) {
      toast.error('Please select at least one interest');
      return;
    }

    // Check if user is authenticated
    const token = localStorage.getItem('access_token');
    if (!token) {
      toast.error('Please login to create an itinerary');
      navigate('/login');
      return;
    }

    setIsLoading(true);
    
    try {
      console.log('Sending itinerary request:', formData);
      console.log('Using token:', token.substring(0, 20) + '...');
      
      const response = await fetch('http://127.0.0.1:8000/api/itineraries/generate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Accept': 'application/json',
          'Authorization': `Bearer ${token}` // THIS WAS MISSING!
        },
        body: JSON.stringify(formData)
      });

      console.log('Response status:', response.status);

      if (!response.ok) {
        if (response.status === 401) {
          toast.error('Session expired. Please login again.');
          localStorage.removeItem('access_token');
          localStorage.removeItem('user');
          navigate('/login');
          return;
        }
        
        const errorData = await response.json().catch(() => ({ detail: 'Unknown error' }));
        console.error('API Error:', errorData);
        throw new Error(errorData.detail || `Failed to generate itinerary: ${response.status}`);
      }

      const result = await response.json();
      console.log('API Response:', result);
      
      toast.success('🎉 Your itinerary has been generated!');
      
      // Navigate to the itinerary detail page
      // The API returns the full itinerary with an id field
      if (result.id) {
        navigate(`/itinerary/${result.id}`);
      } else {
        console.error('No itinerary ID in response:', result);
        toast.error('Itinerary created but navigation failed. Check My Trips.');
        navigate('/my-trips');
      }
      
    } catch (error: any) {
      console.error('Error creating itinerary:', error);
      toast.error(error.message || 'Failed to create itinerary. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-turquoise-50 py-8">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="text-center mb-8">
          <div className="flex items-center justify-center mb-4">
            <Sparkles className="h-8 w-8 text-turquoise-500 mr-2" />
            <h1 className="text-3xl font-bold text-gray-900">Create Your Dream Trip</h1>
          </div>
          <p className="text-gray-600 max-w-2xl mx-auto">
            Tell us about your travel preferences and let our AI create a personalized itinerary just for you!
          </p>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className="bg-white rounded-2xl shadow-xl p-8">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            
            {/* Destination */}
            <div className="md:col-span-2">
              <label className="flex items-center text-lg font-semibold text-gray-900 mb-3">
                <MapPin className="h-5 w-5 mr-2 text-turquoise-500" />
                Where do you want to go?
              </label>
              <input
                type="text"
                value={formData.destination}
                onChange={(e) => setFormData(prev => ({ ...prev, destination: e.target.value }))}
                placeholder="e.g., Paris, Tokyo, New York..."
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-turquoise-500 focus:border-transparent text-lg"
                required
              />
            </div>

            {/* Duration */}
            <div>
              <label className="flex items-center text-lg font-semibold text-gray-900 mb-3">
                <Calendar className="h-5 w-5 mr-2 text-turquoise-500" />
                How many days?
              </label>
              <select
                value={formData.duration_days}
                onChange={(e) => setFormData(prev => ({ ...prev, duration_days: parseInt(e.target.value) }))}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-turquoise-500 focus:border-transparent text-lg"
              >
                {[1,2,3,4,5,6,7,8,9,10,14,21].map(days => (
                  <option key={days} value={days}>
                    {days} {days === 1 ? 'day' : 'days'}
                  </option>
                ))}
              </select>
            </div>

            {/* Travelers */}
            <div>
              <label className="flex items-center text-lg font-semibold text-gray-900 mb-3">
                <Users className="h-5 w-5 mr-2 text-turquoise-500" />
                Number of travelers
              </label>
              <select
                value={formData.number_of_travelers}
                onChange={(e) => setFormData(prev => ({ ...prev, number_of_travelers: parseInt(e.target.value) }))}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-turquoise-500 focus:border-transparent text-lg"
              >
                {[1,2,3,4,5,6,8,10].map(num => (
                  <option key={num} value={num}>
                    {num} {num === 1 ? 'person' : 'people'}
                  </option>
                ))}
              </select>
            </div>

            {/* Budget Range */}
            <div className="md:col-span-2">
              <label className="flex items-center text-lg font-semibold text-gray-900 mb-3">
                <DollarSign className="h-5 w-5 mr-2 text-turquoise-500" />
                What's your budget range?
              </label>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                {BUDGET_RANGES.map(budget => (
                  <label
                    key={budget.value}
                    className={`relative cursor-pointer rounded-lg border p-4 focus:outline-none ${
                      formData.budget_range === budget.value
                        ? 'border-turquoise-500 bg-turquoise-50 ring-2 ring-turquoise-500'
                        : 'border-gray-300 hover:border-gray-400'
                    }`}
                  >
                    <input
                      type="radio"
                      value={budget.value}
                      checked={formData.budget_range === budget.value}
                      onChange={(e) => setFormData(prev => ({ ...prev, budget_range: e.target.value }))}
                      className="sr-only"
                    />
                    <div className="text-center">
                      <div className="text-2xl mb-2">{budget.icon}</div>
                      <div className="font-medium text-gray-900">{budget.label}</div>
                    </div>
                  </label>
                ))}
              </div>
            </div>

            {/* Start Date */}
            <div>
              <label className="flex items-center text-lg font-semibold text-gray-900 mb-3">
                <Calendar className="h-5 w-5 mr-2 text-turquoise-500" />
                Trip Start Date
              </label>
              <input
                type="date"
                value={formData.start_date}
                onChange={(e) => setFormData(prev => ({ ...prev, start_date: e.target.value }))}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-turquoise-500 focus:border-transparent text-lg"
                min={new Date().toISOString().split('T')[0]}
              />
            </div>

            {/* Travel Dates */}
            <div>
              <label className="flex items-center text-lg font-semibold text-gray-900 mb-3">
                <Calendar className="h-5 w-5 mr-2 text-turquoise-500" />
                Additional Notes (Optional)
              </label>
              <input
                type="text"
                value={formData.travel_dates}
                onChange={(e) => setFormData(prev => ({ ...prev, travel_dates: e.target.value }))}
                placeholder="e.g., Flexible dates, Special occasions..."
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-turquoise-500 focus:border-transparent text-lg"
              />
            </div>

            {/* Interests */}
            <div className="md:col-span-2">
              <label className="flex items-center text-lg font-semibold text-gray-900 mb-3">
                <Heart className="h-5 w-5 mr-2 text-turquoise-500" />
                What are you interested in?
              </label>
              <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-3">
                {INTEREST_OPTIONS.map(interest => (
                  <label
                    key={interest}
                    className={`cursor-pointer rounded-lg border px-4 py-2 text-center transition-all ${
                      formData.interests.includes(interest)
                        ? 'border-turquoise-500 bg-turquoise-100 text-turquoise-700'
                        : 'border-gray-300 hover:border-gray-400 hover:bg-gray-50'
                    }`}
                  >
                    <input
                      type="checkbox"
                      checked={formData.interests.includes(interest)}
                      onChange={() => handleInterestToggle(interest)}
                      className="sr-only"
                    />
                    <span className="text-sm font-medium">{interest}</span>
                  </label>
                ))}
              </div>
              <p className="text-sm text-gray-500 mt-2">
                Selected: {formData.interests.length} interests
              </p>
            </div>
          </div>

          {/* Submit Button */}
          <div className="mt-8 text-center">
            <button
              type="submit"
              disabled={isLoading}
              className="btn-primary inline-flex items-center px-8 py-4 text-lg font-semibold disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {isLoading ? (
                <>
                  <Loader2 className="h-5 w-5 mr-2 animate-spin" />
                  Creating Your Itinerary...
                </>
              ) : (
                <>
                  <Sparkles className="h-5 w-5 mr-2" />
                  Create My Itinerary
                </>
              )}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};