import React from 'react';
import { Link } from 'react-router-dom';
import { 
  MapPin, 
  Calendar, 
  DollarSign, 
  Users, 
  Sparkles, 
  Mountain, 
  Compass, 
  Camera,
  ArrowRight,
  CheckCircle,
  Star
} from 'lucide-react';

export const LandingPage: React.FC = () => {
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-turquoise-50 to-green-50">
      {/* Hero Section */}
      <section className="relative overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-r from-blue-600/10 to-turquoise-500/10"></div>
        
        {/* Adventure Background Pattern */}
        <div className="absolute inset-0 opacity-5">
          <div className="adventure-pattern h-full w-full"></div>
        </div>
        
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-20 pb-16">
          <div className="grid lg:grid-cols-2 gap-12 items-center">
            {/* Left Content */}
            <div className="space-y-8">
              <div className="space-y-4">
                <h1 className="text-5xl lg:text-6xl font-bold text-gray-900 leading-tight">
                  Plan unforgettable trips in
                  <span className="text-transparent bg-clip-text bg-gradient-to-r from-blue-600 to-turquoise-500">
                    {" "}minutes
                  </span>
                </h1>
                <p className="text-xl text-gray-600 leading-relaxed">
                  Discover your next adventure with AI-powered itinerary generation. 
                  From mountain peaks to hidden beaches, we'll craft the perfect journey 
                  tailored to your wanderlust.
                </p>
              </div>
              
              <div className="flex flex-col sm:flex-row gap-4">
                <Link 
                  to="/register" 
                  className="btn-primary text-lg px-8 py-4 rounded-xl shadow-lg hover:shadow-xl transition-all duration-300 transform hover:-translate-y-1"
                >
                  Start Planning
                  <ArrowRight className="ml-2 h-5 w-5" />
                </Link>
                <Link 
                  to="/login" 
                  className="btn-outline text-lg px-8 py-4 rounded-xl border-2 hover:border-blue-500 transition-all duration-300"
                >
                  Sign In
                </Link>
              </div>
              
              <div className="flex items-center space-x-6 text-sm text-gray-500">
                <div className="flex items-center">
                  <CheckCircle className="h-4 w-4 text-green-500 mr-2" />
                  Free to start
                </div>
                <div className="flex items-center">
                  <CheckCircle className="h-4 w-4 text-green-500 mr-2" />
                  AI-powered
                </div>
                <div className="flex items-center">
                  <CheckCircle className="h-4 w-4 text-green-500 mr-2" />
                  Instant results
                </div>
              </div>
            </div>
            
            {/* Right Content - Adventure Image */}
            <div className="relative">
              <div className="relative z-10 bg-white rounded-2xl shadow-2xl p-8 transform rotate-3 hover:rotate-0 transition-transform duration-500">
                <div className="space-y-6">
                  <div className="flex items-center justify-between">
                    <h3 className="text-xl font-semibold text-gray-900">Your Adventure Awaits</h3>
                    <Mountain className="h-8 w-8 text-turquoise-500" />
                  </div>
                  
                  <div className="space-y-4">
                    <div className="flex items-center space-x-3">
                      <MapPin className="h-5 w-5 text-blue-500" />
                      <span className="text-gray-700">Discover hidden gems</span>
                    </div>
                    <div className="flex items-center space-x-3">
                      <Calendar className="h-5 w-5 text-green-500" />
                      <span className="text-gray-700">Perfect timing</span>
                    </div>
                    <div className="flex items-center space-x-3">
                      <Camera className="h-5 w-5 text-purple-500" />
                      <span className="text-gray-700">Memorable moments</span>
                    </div>
                    <div className="flex items-center space-x-3">
                      <Compass className="h-5 w-5 text-orange-500" />
                      <span className="text-gray-700">Expert guidance</span>
                    </div>
                  </div>
                  
                  <div className="bg-gradient-to-r from-turquoise-500 to-blue-500 rounded-xl p-4 text-white">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm opacity-90">Next Adventure</p>
                        <p className="font-semibold">Mountain Hiking Trail</p>
                      </div>
                      <div className="text-right">
                        <p className="text-sm opacity-90">Duration</p>
                        <p className="font-semibold">5 Days</p>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
              
              {/* Floating Elements */}
              <div className="absolute -top-4 -right-4 w-20 h-20 bg-gradient-to-br from-yellow-400 to-orange-500 rounded-full flex items-center justify-center floating">
                <Sparkles className="h-8 w-8 text-white" />
              </div>
              
              <div className="absolute -bottom-6 -left-6 w-16 h-16 bg-gradient-to-br from-green-400 to-turquoise-500 rounded-full flex items-center justify-center floating" style={{ animationDelay: '1s' }}>
                <Mountain className="h-6 w-6 text-white" />
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Everything You Need Section */}
      <section className="py-20 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold text-gray-900 mb-4">
              Everything You Need for the Perfect Trip
            </h2>
            <p className="text-xl text-gray-600 max-w-3xl mx-auto">
              Our AI-powered platform handles every detail of your journey, 
              from discovering hidden gems to optimizing your budget.
            </p>
          </div>
          
          <div className="grid md:grid-cols-3 gap-8">
            <div className="text-center p-6 rounded-xl hover:shadow-lg transition-shadow duration-300">
              <div className="w-16 h-16 bg-gradient-to-br from-blue-500 to-turquoise-500 rounded-full flex items-center justify-center mx-auto mb-6">
                <Sparkles className="h-8 w-8 text-white" />
              </div>
              <h3 className="text-xl font-semibold text-gray-900 mb-3">Smart Itinerary</h3>
              <p className="text-gray-600">
                AI analyzes millions of travel data points to create personalized day-by-day plans 
                that match your interests and budget perfectly.
              </p>
            </div>
            
            <div className="text-center p-6 rounded-xl hover:shadow-lg transition-shadow duration-300">
              <div className="w-16 h-16 bg-gradient-to-br from-green-500 to-turquoise-500 rounded-full flex items-center justify-center mx-auto mb-6">
                <MapPin className="h-8 w-8 text-white" />
              </div>
              <h3 className="text-xl font-semibold text-gray-900 mb-3">Local Optimization</h3>
              <p className="text-gray-600">
                Discover authentic local experiences, hidden gems, and the best routes 
                to maximize your adventure while minimizing travel time.
              </p>
            </div>
            
            <div className="text-center p-6 rounded-xl hover:shadow-lg transition-shadow duration-300">
              <div className="w-16 h-16 bg-gradient-to-br from-purple-500 to-blue-500 rounded-full flex items-center justify-center mx-auto mb-6">
                <DollarSign className="h-8 w-8 text-white" />
              </div>
              <h3 className="text-xl font-semibold text-gray-900 mb-3">Budget Tracking</h3>
              <p className="text-gray-600">
                Smart budget optimization ensures you get the most value from every dollar, 
                with transparent cost breakdowns and money-saving tips.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* From Dream to Reality Section */}
      <section className="py-20 bg-gradient-to-r from-turquoise-50 to-blue-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold text-gray-900 mb-4">
              From Dream to Reality in 3 Steps
            </h2>
          </div>
          
          <div className="grid md:grid-cols-3 gap-8">
            <div className="bg-white rounded-xl p-8 shadow-lg hover:shadow-xl transition-shadow duration-300">
              <div className="w-12 h-12 bg-blue-500 text-white rounded-lg flex items-center justify-center text-xl font-bold mb-6">
                1
              </div>
              <h3 className="text-xl font-semibold text-gray-900 mb-3">Tell us your dreams</h3>
              <p className="text-gray-600 mb-4">
                Share your destination, interests, budget, and travel style. 
                Whether you're seeking mountain adventures or beach relaxation, we've got you covered.
              </p>
              <div className="flex flex-wrap gap-2">
                <span className="px-3 py-1 bg-blue-100 text-blue-700 rounded-full text-sm">Adventure</span>
                <span className="px-3 py-1 bg-green-100 text-green-700 rounded-full text-sm">Nature</span>
                <span className="px-3 py-1 bg-purple-100 text-purple-700 rounded-full text-sm">Culture</span>
              </div>
            </div>
            
            <div className="bg-white rounded-xl p-8 shadow-lg hover:shadow-xl transition-shadow duration-300">
              <div className="w-12 h-12 bg-turquoise-500 text-white rounded-lg flex items-center justify-center text-xl font-bold mb-6">
                2
              </div>
              <h3 className="text-xl font-semibold text-gray-900 mb-3">AI works its magic</h3>
              <p className="text-gray-600 mb-4">
                Our advanced AI analyzes your preferences and creates a detailed itinerary 
                with activities, accommodations, and local insights tailored just for you.
              </p>
              <div className="space-y-2">
                <div className="flex items-center text-sm text-gray-600">
                  <CheckCircle className="h-4 w-4 text-green-500 mr-2" />
                  Day-by-day planning
                </div>
                <div className="flex items-center text-sm text-gray-600">
                  <CheckCircle className="h-4 w-4 text-green-500 mr-2" />
                  Hotel recommendations
                </div>
                <div className="flex items-center text-sm text-gray-600">
                  <CheckCircle className="h-4 w-4 text-green-500 mr-2" />
                  Budget optimization
                </div>
              </div>
            </div>
            
            <div className="bg-white rounded-xl p-8 shadow-lg hover:shadow-xl transition-shadow duration-300">
              <div className="w-12 h-12 bg-green-500 text-white rounded-lg flex items-center justify-center text-xl font-bold mb-6">
                3
              </div>
              <h3 className="text-xl font-semibold text-gray-900 mb-3">Pack & explore</h3>
              <p className="text-gray-600 mb-4">
                Download your personalized itinerary, make any adjustments you want, 
                and embark on your perfectly planned adventure with confidence.
              </p>
              <div className="flex items-center space-x-4">
                <div className="flex items-center text-sm text-gray-600">
                  <Star className="h-4 w-4 text-yellow-500 mr-1" />
                  PDF Export
                </div>
                <div className="flex items-center text-sm text-gray-600">
                  <Star className="h-4 w-4 text-yellow-500 mr-1" />
                  Mobile Ready
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* See What AI Can Create Section */}
      <section className="py-20 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold text-gray-900 mb-4">
              See What AI Can Create
            </h2>
          </div>
          
          <div className="grid md:grid-cols-3 gap-8">
            <div className="bg-gradient-to-br from-blue-50 to-turquoise-50 rounded-xl p-6">
              <div className="bg-blue-500 text-white px-3 py-1 rounded-full text-sm inline-block mb-4">
                5-Day Trip
              </div>
              <h3 className="text-xl font-semibold text-gray-900 mb-2">Mountain Adventure</h3>
              <p className="text-gray-600 mb-4">
                Hiking trails, scenic viewpoints, cozy mountain lodges, and local cuisine experiences.
              </p>
              <div className="space-y-2 text-sm text-gray-600">
                <div>🏔️ Alpine hiking trails</div>
                <div>🏨 Mountain lodge stays</div>
                <div>🍲 Local mountain cuisine</div>
                <div>📸 Scenic photography spots</div>
              </div>
            </div>
            
            <div className="bg-gradient-to-br from-green-50 to-turquoise-50 rounded-xl p-6">
              <div className="bg-green-500 text-white px-3 py-1 rounded-full text-sm inline-block mb-4">
                7-Day Trip
              </div>
              <h3 className="text-xl font-semibold text-gray-900 mb-2">Coastal Exploration</h3>
              <p className="text-gray-600 mb-4">
                Beach activities, water sports, seaside dining, and coastal town discoveries.
              </p>
              <div className="space-y-2 text-sm text-gray-600">
                <div>🏖️ Pristine beaches</div>
                <div>🚤 Water activities</div>
                <div>🦞 Seafood experiences</div>
                <div>🌅 Sunrise viewpoints</div>
              </div>
            </div>
            
            <div className="bg-gradient-to-br from-purple-50 to-blue-50 rounded-xl p-6">
              <div className="bg-purple-500 text-white px-3 py-1 rounded-full text-sm inline-block mb-4">
                3-Day Trip
              </div>
              <h3 className="text-xl font-semibold text-gray-900 mb-2">Urban Discovery</h3>
              <p className="text-gray-600 mb-4">
                City landmarks, cultural sites, local markets, and vibrant nightlife experiences.
              </p>
              <div className="space-y-2 text-sm text-gray-600">
                <div>🏛️ Historic landmarks</div>
                <div>🎨 Art galleries</div>
                <div>🍜 Street food tours</div>
                <div>🌃 Rooftop experiences</div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Why Smart Travelers Choose Us */}
      <section className="py-20 bg-gray-900 text-white relative overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-r from-blue-900/50 to-turquoise-900/50"></div>
        
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid lg:grid-cols-2 gap-12 items-center">
            <div>
              <h2 className="text-4xl font-bold mb-6">
                Why Smart Travelers Choose Us
              </h2>
              
              <div className="space-y-6">
                <div className="flex items-start space-x-4">
                  <div className="w-8 h-8 bg-turquoise-500 rounded-full flex items-center justify-center flex-shrink-0 mt-1">
                    <Sparkles className="h-4 w-4" />
                  </div>
                  <div>
                    <h3 className="text-lg font-semibold mb-2">Intelligent Planning</h3>
                    <p className="text-gray-300">
                      Our AI considers weather patterns, local events, crowd levels, and seasonal variations 
                      to optimize your travel experience.
                    </p>
                  </div>
                </div>
                
                <div className="flex items-start space-x-4">
                  <div className="w-8 h-8 bg-blue-500 rounded-full flex items-center justify-center flex-shrink-0 mt-1">
                    <Users className="h-4 w-4" />
                  </div>
                  <div>
                    <h3 className="text-lg font-semibold mb-2">Authentic Experiences</h3>
                    <p className="text-gray-300">
                      Connect with local culture through carefully curated experiences that go beyond 
                      typical tourist attractions.
                    </p>
                  </div>
                </div>
                
                <div className="flex items-start space-x-4">
                  <div className="w-8 h-8 bg-green-500 rounded-full flex items-center justify-center flex-shrink-0 mt-1">
                    <Mountain className="h-4 w-4" />
                  </div>
                  <div>
                    <h3 className="text-lg font-semibold mb-2">Adventure Ready</h3>
                    <p className="text-gray-300">
                      Whether you're seeking adrenaline-pumping activities or peaceful nature retreats, 
                      we'll craft the perfect adventure for your spirit.
                    </p>
                  </div>
                </div>
              </div>
            </div>
            
            <div className="text-center">
              <div className="grid grid-cols-2 gap-8">
                <div>
                  <div className="text-4xl font-bold text-turquoise-400 mb-2">10,000+</div>
                  <div className="text-gray-300">Happy Travelers</div>
                </div>
                <div>
                  <div className="text-4xl font-bold text-blue-400 mb-2">32%</div>
                  <div className="text-gray-300">Time Saved</div>
                </div>
                <div>
                  <div className="text-4xl font-bold text-green-400 mb-2">95%</div>
                  <div className="text-gray-300">Satisfaction Rate</div>
                </div>
                <div>
                  <div className="text-4xl font-bold text-yellow-400 mb-2">120+</div>
                  <div className="text-gray-300">Destinations</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Ready to Plan CTA */}
      <section className="py-20 bg-gradient-to-r from-turquoise-500 to-blue-600 text-white text-center">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
          <h2 className="text-4xl font-bold mb-6">
            Ready to Plan Your Next Adventure?
          </h2>
          <p className="text-xl mb-8 opacity-90">
            Join thousands of travelers who've discovered the joy of AI-powered trip planning. 
            Your perfect adventure is just minutes away.
          </p>
          
          <Link 
            to="/register" 
            className="inline-flex items-center bg-white text-blue-600 px-8 py-4 rounded-xl text-lg font-semibold hover:bg-gray-100 transition-colors duration-300 shadow-lg hover:shadow-xl transform hover:-translate-y-1"
          >
            Start Planning Now
            <ArrowRight className="ml-2 h-5 w-5" />
          </Link>
        </div>
      </section>
    </div>
  );
};
