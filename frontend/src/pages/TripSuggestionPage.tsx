import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Sparkles, MapPin, Calendar, Users, DollarSign, Heart, Loader2, ArrowRight } from 'lucide-react';
import { toast } from 'react-hot-toast';

interface SuggestionForm {
  mood: string;
  interests: string[];
  budget_range: string;
  duration_days: number;
  travel_style: string;
  season_preference: string;
}

interface DestinationSuggestion {
  destination: string;
  reason: string;
  highlights: string[];
  best_time: string;
  estimated_budget: string;
}

const MOOD_OPTIONS = [
  { value: 'adventurous', label: 'Adventurous', icon: '🏔️', description: 'Seeking thrills and excitement' },
  { value: 'relaxing', label: 'Relaxing', icon: '🏖️', description: 'Want to unwind and de-stress' },
  { value: 'cultural', label: 'Cultural', icon: '🏛️', description: 'Explore history and traditions' },
  { value: 'romantic', label: 'Romantic', icon: '💕', description: 'Perfect for couples' },
  { value: 'spiritual', label: 'Spiritual', icon: '🕉️', description: 'Seeking inner peace' },
  { value: 'foodie', label: 'Foodie', icon: '🍜', description: 'Culinary adventures' }
];

const TRAVEL_STYLE_OPTIONS = [
  { value: 'luxury', label: 'Luxury', icon: '✨' },
  { value: 'backpacking', label: 'Backpacking', icon: '🎒' },
  { value: 'family', label: 'Family-Friendly', icon: '👨‍👩‍👧‍👦' },
  { value: 'solo', label: 'Solo Travel', icon: '🚶‍♂️' },
  { value: 'group', label: 'Group Travel', icon: '👥' }
];

const SEASON_OPTIONS = [
  { value: 'winter', label: 'Winter (Dec-Feb)', icon: '❄️' },
  { value: 'spring', label: 'Spring (Mar-May)', icon: '🌸' },
  { value: 'monsoon', label: 'Monsoon (Jun-Sep)', icon: '🌧️' },
  { value: 'autumn', label: 'Autumn (Oct-Nov)', icon: '🍂' },
  { value: 'anytime', label: 'Anytime', icon: '🌍' }
];

const INTEREST_OPTIONS = [
  'Adventure', 'Culture', 'Food', 'History', 'Nature', 'Photography',
  'Shopping', 'Nightlife', 'Museums', 'Architecture', 'Beach', 'Mountains',
  'Art', 'Music', 'Sports', 'Wellness', 'Wildlife', 'Local Experiences'
];

export const TripSuggestionPage: React.FC = () => {
  const navigate = useNavigate();
  const [isLoading, setIsLoading] = useState(false);
  const [suggestions, setSuggestions] = useState<DestinationSuggestion[]>([]);
  const [formData, setFormData] = useState<SuggestionForm>({
    mood: '',
    interests: [],
    budget_range: 'medium',
    duration_days: 3,
    travel_style: '',
    season_preference: 'anytime'
  });

  const handleInterestToggle = (interest: string) => {
    setFormData(prev => ({
      ...prev,
      interests: prev.interests.includes(interest)
        ? prev.interests.filter(i => i !== interest)
        : [...prev.interests, interest]
    }));
  };

  const handleGetSuggestions = async () => {
    if (!formData.mood || !formData.travel_style || formData.interests.length === 0) {
      toast.error('Please fill in all required fields');
      return;
    }

    // Check if user is authenticated
    const token = localStorage.getItem('access_token');
    if (!token) {
      toast.error('Please login to get suggestions');
      navigate('/login');
      return;
    }

    setIsLoading(true);
    
    try {
      console.log('Sending suggestion request:', formData);
      
      const response = await fetch('http://127.0.0.1:8000/api/suggest-destination', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Accept': 'application/json',
          'Authorization': `Bearer ${token}` // Added Authorization header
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
        throw new Error(errorData.detail || 'Failed to get suggestions');
      }

      const result = await response.json();
      console.log('Suggestions received:', result);
      
      setSuggestions(result.suggestions || []);
      toast.success('🎯 Perfect destinations found for you!');
      
    } catch (error: any) {
      console.error('Error getting suggestions:', error);
      toast.error(error.message || 'Failed to get suggestions. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const handlePlanTrip = (destination: string) => {
    // Navigate to create itinerary with pre-filled destination
    navigate('/create', { 
      state: { 
        prefilledDestination: destination,
        prefilledInterests: formData.interests,
        prefilledBudget: formData.budget_range,
        prefilledDuration: formData.duration_days,
        prefilledTravelers: formData.travel_style === 'solo' ? 1 : 2
      }
    });
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-50 to-pink-50 py-8">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="text-center mb-8">
          <div className="flex items-center justify-center mb-4">
            <Sparkles className="h-8 w-8 text-purple-500 mr-2" />
            <h1 className="text-3xl font-bold text-gray-900">AI Trip Suggestions</h1>
          </div>
          <p className="text-gray-600 max-w-2xl mx-auto">
            Don't know where to go? Tell us your mood and interests, and our AI will suggest perfect destinations for you!
          </p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Form Section */}
          <div className="bg-white rounded-2xl shadow-xl p-8">
            <h2 className="text-2xl font-bold text-gray-900 mb-6">Tell Us About Your Ideal Trip</h2>
            
            {/* Mood Selection */}
            <div className="mb-6">
              <label className="flex items-center text-lg font-semibold text-gray-900 mb-3">
                <Heart className="h-5 w-5 mr-2 text-purple-500" />
                What's your travel mood? *
              </label>
              <div className="grid grid-cols-2 gap-3">
                {MOOD_OPTIONS.map(mood => (
                  <label
                    key={mood.value}
                    className={`cursor-pointer rounded-lg border p-4 transition-all ${
                      formData.mood === mood.value
                        ? 'border-purple-500 bg-purple-50 ring-2 ring-purple-500'
                        : 'border-gray-300 hover:border-gray-400'
                    }`}
                  >
                    <input
                      type="radio"
                      value={mood.value}
                      checked={formData.mood === mood.value}
                      onChange={(e) => setFormData(prev => ({ ...prev, mood: e.target.value }))}
                      className="sr-only"
                    />
                    <div className="text-center">
                      <div className="text-2xl mb-1">{mood.icon}</div>
                      <div className="font-medium text-gray-900">{mood.label}</div>
                      <div className="text-xs text-gray-500">{mood.description}</div>
                    </div>
                  </label>
                ))}
              </div>
            </div>

            {/* Travel Style */}
            <div className="mb-6">
              <label className="flex items-center text-lg font-semibold text-gray-900 mb-3">
                <Users className="h-5 w-5 mr-2 text-purple-500" />
                Travel Style *
              </label>
              <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
                {TRAVEL_STYLE_OPTIONS.map(style => (
                  <label
                    key={style.value}
                    className={`cursor-pointer rounded-lg border p-3 text-center transition-all ${
                      formData.travel_style === style.value
                        ? 'border-purple-500 bg-purple-50 ring-2 ring-purple-500'
                        : 'border-gray-300 hover:border-gray-400'
                    }`}
                  >
                    <input
                      type="radio"
                      value={style.value}
                      checked={formData.travel_style === style.value}
                      onChange={(e) => setFormData(prev => ({ ...prev, travel_style: e.target.value }))}
                      className="sr-only"
                    />
                    <div className="text-xl mb-1">{style.icon}</div>
                    <div className="text-sm font-medium">{style.label}</div>
                  </label>
                ))}
              </div>
            </div>

            {/* Season Preference */}
            <div className="mb-6">
              <label className="flex items-center text-lg font-semibold text-gray-900 mb-3">
                <Calendar className="h-5 w-5 mr-2 text-purple-500" />
                Preferred Season
              </label>
              <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
                {SEASON_OPTIONS.map(season => (
                  <label
                    key={season.value}
                    className={`cursor-pointer rounded-lg border p-3 text-center transition-all ${
                      formData.season_preference === season.value
                        ? 'border-purple-500 bg-purple-50 ring-2 ring-purple-500'
                        : 'border-gray-300 hover:border-gray-400'
                    }`}
                  >
                    <input
                      type="radio"
                      value={season.value}
                      checked={formData.season_preference === season.value}
                      onChange={(e) => setFormData(prev => ({ ...prev, season_preference: e.target.value }))}
                      className="sr-only"
                    />
                    <div className="text-lg mb-1">{season.icon}</div>
                    <div className="text-xs font-medium">{season.label}</div>
                  </label>
                ))}
              </div>
            </div>

            {/* Duration & Budget */}
            <div className="grid grid-cols-2 gap-4 mb-6">
              <div>
                <label className="flex items-center text-lg font-semibold text-gray-900 mb-3">
                  <Calendar className="h-5 w-5 mr-2 text-purple-500" />
                  Duration
                </label>
                <select
                  value={formData.duration_days}
                  onChange={(e) => setFormData(prev => ({ ...prev, duration_days: parseInt(e.target.value) }))}
                  className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"
                >
                  {[1,2,3,4,5,6,7,8,9,10,14,21].map(days => (
                    <option key={days} value={days}>
                      {days} {days === 1 ? 'day' : 'days'}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="flex items-center text-lg font-semibold text-gray-900 mb-3">
                  <DollarSign className="h-5 w-5 mr-2 text-purple-500" />
                  Budget
                </label>
                <select
                  value={formData.budget_range}
                  onChange={(e) => setFormData(prev => ({ ...prev, budget_range: e.target.value }))}
                  className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"
                >
                  <option value="low">Budget (₹2000-5000/day)</option>
                  <option value="medium">Moderate (₹5000-10000/day)</option>
                  <option value="high">Luxury (₹10000+/day)</option>
                </select>
              </div>
            </div>

            {/* Interests */}
            <div className="mb-6">
              <label className="flex items-center text-lg font-semibold text-gray-900 mb-3">
                <Heart className="h-5 w-5 mr-2 text-purple-500" />
                Your Interests *
              </label>
              <div className="grid grid-cols-2 md:grid-cols-3 gap-2">
                {INTEREST_OPTIONS.map(interest => (
                  <label
                    key={interest}
                    className={`cursor-pointer rounded-lg border px-3 py-2 text-center transition-all ${
                      formData.interests.includes(interest)
                        ? 'border-purple-500 bg-purple-100 text-purple-700'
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

            {/* Submit Button */}
            <button
              onClick={handleGetSuggestions}
              disabled={isLoading}
              className="w-full bg-purple-500 text-white px-6 py-4 rounded-lg font-semibold hover:bg-purple-600 disabled:opacity-50 disabled:cursor-not-allowed transition-colors inline-flex items-center justify-center"
            >
              {isLoading ? (
                <>
                  <Loader2 className="h-5 w-5 mr-2 animate-spin" />
                  Finding Perfect Destinations...
                </>
              ) : (
                <>
                  <Sparkles className="h-5 w-5 mr-2" />
                  Get AI Suggestions
                </>
              )}
            </button>
          </div>

          {/* Suggestions Section */}
          <div className="bg-white rounded-2xl shadow-xl p-8">
            <h2 className="text-2xl font-bold text-gray-900 mb-6">Perfect Destinations for You</h2>
            
            {!suggestions || suggestions.length === 0 ? (
              <div className="text-center py-12">
                <MapPin className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                <p className="text-gray-500 mb-2">No suggestions yet</p>
                <p className="text-sm text-gray-400">Fill the form and click "Get AI Suggestions"</p>
              </div>
            ) : (
              <div className="space-y-4">
                {suggestions.map((suggestion, index) => (
                  <div key={index} className="border border-gray-200 rounded-lg p-6 hover:shadow-md transition-shadow">
                    <div className="flex justify-between items-start mb-3">
                      <h3 className="text-xl font-bold text-gray-900">{suggestion.destination}</h3>
                      <span className="text-sm text-purple-600 font-medium">{suggestion.estimated_budget}</span>
                    </div>
                    
                    <p className="text-gray-600 mb-3">{suggestion.reason}</p>
                    
                    <div className="mb-3">
                      <h4 className="font-semibold text-gray-900 mb-2">Highlights:</h4>
                      <div className="flex flex-wrap gap-2">
                        {suggestion.highlights && suggestion.highlights.map((highlight, i) => (
                          <span key={i} className="px-2 py-1 bg-purple-100 text-purple-700 rounded-full text-sm">
                            {highlight}
                          </span>
                        ))}
                      </div>
                    </div>
                    
                    <div className="flex justify-between items-center">
                      <span className="text-sm text-gray-500">
                        <Calendar className="h-4 w-4 inline mr-1" />
                        Best time: {suggestion.best_time}
                      </span>
                      <button
                        onClick={() => handlePlanTrip(suggestion.destination)}
                        className="bg-purple-500 text-white px-4 py-2 rounded-lg font-medium hover:bg-purple-600 transition-colors inline-flex items-center"
                      >
                        Plan This Trip
                        <ArrowRight className="h-4 w-4 ml-2" />
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};