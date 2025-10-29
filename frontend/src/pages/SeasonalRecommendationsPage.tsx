import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Calendar, MapPin, Thermometer, Droplets, Sun, Snowflake, Leaf, ArrowRight } from 'lucide-react';

interface SeasonalDestination {
  name: string;
  season: string;
  temperature: string;
  highlights: string[];
  bestFor: string[];
  image: string;
  description: string;
  events: string[];
}

const SEASONAL_DESTINATIONS: SeasonalDestination[] = [
  // Winter Destinations (Dec-Feb)
  {
    name: 'Munnar, Kerala',
    season: 'Winter',
    temperature: '15-25°C',
    highlights: ['Tea Gardens', 'Misty Hills', 'Eravikulam National Park'],
    bestFor: ['Honeymoon', 'Nature Lovers', 'Photography'],
    image: 'munnar tea gardens kerala',
    description: 'Perfect winter getaway with cool climate and lush tea plantations.',
    events: ['Neelakurinji Blooming (12 years cycle)', 'Tea Festival']
  },
  {
    name: 'Ooty, Tamil Nadu',
    season: 'Winter',
    temperature: '10-20°C',
    highlights: ['Botanical Gardens', 'Toy Train', 'Doddabetta Peak'],
    bestFor: ['Family', 'Hill Station', 'Colonial Architecture'],
    image: 'ooty toy train nilgiri',
    description: 'Queen of Hill Stations with pleasant weather and scenic beauty.',
    events: ['Summer Festival (May)', 'Flower Show']
  },
  {
    name: 'Kodaikanal, Tamil Nadu',
    season: 'Winter',
    temperature: '8-20°C',
    highlights: ['Kodai Lake', 'Coaker\'s Walk', 'Pillar Rocks'],
    bestFor: ['Couples', 'Trekking', 'Boating'],
    image: 'kodaikanal lake hills',
    description: 'Princess of Hill Stations with misty mountains and serene lakes.',
    events: ['Summer Festival', 'Kodai Flower Show']
  },
  
  // Spring Destinations (Mar-May)
  {
    name: 'Ladakh, Jammu & Kashmir',
    season: 'Spring/Summer',
    temperature: '15-30°C',
    highlights: ['Pangong Lake', 'Nubra Valley', 'Monasteries'],
    bestFor: ['Adventure', 'Biking', 'Spiritual'],
    image: 'ladakh pangong lake mountains',
    description: 'Land of high passes with stunning landscapes and Buddhist culture.',
    events: ['Hemis Festival (June-July)', 'Ladakh Festival (September)']
  },
  {
    name: 'Kashmir Valley',
    season: 'Spring',
    temperature: '15-25°C',
    highlights: ['Dal Lake', 'Gulmarg', 'Pahalgam'],
    bestFor: ['Honeymoon', 'Houseboats', 'Skiing'],
    image: 'kashmir dal lake shikara',
    description: 'Paradise on Earth with blooming gardens and pristine lakes.',
    events: ['Tulip Festival (April)', 'Shikara Festival']
  },
  
  // Monsoon Destinations (Jun-Sep)
  {
    name: 'Western Ghats, Kerala',
    season: 'Monsoon',
    temperature: '20-28°C',
    highlights: ['Backwaters', 'Waterfalls', 'Spice Plantations'],
    bestFor: ['Ayurveda', 'Monsoon Lovers', 'Green Tourism'],
    image: 'kerala backwaters monsoon',
    description: 'God\'s Own Country comes alive during monsoons with lush greenery.',
    events: ['Onam Festival (Aug-Sep)', 'Boat Race Season']
  },
  {
    name: 'Coorg, Karnataka',
    season: 'Monsoon',
    temperature: '18-25°C',
    highlights: ['Coffee Plantations', 'Abbey Falls', 'Dubare Elephant Camp'],
    bestFor: ['Coffee Lovers', 'Nature Walks', 'Wildlife'],
    image: 'coorg coffee plantation monsoon',
    description: 'Scotland of India with aromatic coffee estates and misty hills.',
    events: ['Cauvery Sankramana', 'Keil Poldu Festival']
  },
  
  // Autumn/Winter Destinations (Oct-Nov)
  {
    name: 'Rajasthan (Jaipur, Udaipur)',
    season: 'Autumn/Winter',
    temperature: '20-30°C',
    highlights: ['Palaces', 'Forts', 'Desert Safari'],
    bestFor: ['History', 'Architecture', 'Royal Experience'],
    image: 'rajasthan jaipur palace',
    description: 'Land of Kings with magnificent palaces and rich cultural heritage.',
    events: ['Diwali Festival', 'Pushkar Fair (November)', 'Desert Festival']
  },
  {
    name: 'Goa',
    season: 'Winter',
    temperature: '20-32°C',
    highlights: ['Beaches', 'Portuguese Architecture', 'Nightlife'],
    bestFor: ['Beach Lovers', 'Parties', 'Water Sports'],
    image: 'goa beaches sunset',
    description: 'Beach paradise with vibrant culture and laid-back atmosphere.',
    events: ['Christmas & New Year', 'Carnival (February)', 'Sunburn Festival']
  }
];

const UPCOMING_EVENTS = [
  {
    name: 'Kedarnath Yatra Opening',
    location: 'Kedarnath, Uttarakhand',
    date: 'May 2024',
    description: 'Sacred pilgrimage to Lord Shiva temple opens after winter closure',
    season: 'Summer',
    difficulty: 'Moderate to Difficult'
  },
  {
    name: 'Amarnath Yatra',
    location: 'Amarnath, Kashmir',
    date: 'July-August 2024',
    description: 'Holy cave pilgrimage to the ice lingam of Lord Shiva',
    season: 'Summer',
    difficulty: 'Difficult'
  },
  {
    name: 'Valley of Flowers Bloom',
    location: 'Uttarakhand',
    date: 'July-September 2024',
    description: 'UNESCO World Heritage site blooms with rare Himalayan flowers',
    season: 'Monsoon',
    difficulty: 'Moderate'
  },
  {
    name: 'Pushkar Camel Fair',
    location: 'Pushkar, Rajasthan',
    date: 'November 2024',
    description: 'Largest camel fair in the world with cultural performances',
    season: 'Winter',
    difficulty: 'Easy'
  }
];

export const SeasonalRecommendationsPage: React.FC = () => {
  const navigate = useNavigate();
  const [selectedSeason, setSelectedSeason] = useState<string>('all');
  const [selectedCategory, setSelectedCategory] = useState<string>('destinations');

  const getCurrentSeason = () => {
    const month = new Date().getMonth() + 1;
    if (month >= 12 || month <= 2) return 'Winter';
    if (month >= 3 && month <= 5) return 'Spring';
    if (month >= 6 && month <= 9) return 'Monsoon';
    return 'Autumn';
  };

  const getSeasonIcon = (season: string) => {
    switch (season.toLowerCase()) {
      case 'winter': return <Snowflake className="h-5 w-5" />;
      case 'spring': case 'summer': return <Sun className="h-5 w-5" />;
      case 'monsoon': return <Droplets className="h-5 w-5" />;
      case 'autumn': return <Leaf className="h-5 w-5" />;
      default: return <Calendar className="h-5 w-5" />;
    }
  };

  const filteredDestinations = selectedSeason === 'all' 
    ? SEASONAL_DESTINATIONS 
    : SEASONAL_DESTINATIONS.filter(dest => 
        dest.season.toLowerCase().includes(selectedSeason.toLowerCase())
      );

  const handlePlanTrip = (destination: string) => {
    navigate('/create', {
      state: {
        prefilledDestination: destination,
        prefilledInterests: ['Nature', 'Culture', 'Photography'],
        prefilledBudget: 'medium',
        prefilledDuration: 4
      }
    });
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-green-50 to-blue-50 py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-900 mb-4">
            🌍 Seasonal Travel Recommendations
          </h1>
          <p className="text-xl text-gray-600 max-w-3xl mx-auto">
            Discover the perfect destinations for every season. From winter hill stations to monsoon getaways, 
            find your ideal travel time and place.
          </p>
          <div className="mt-4 inline-flex items-center px-4 py-2 bg-blue-100 text-blue-800 rounded-full">
            <Thermometer className="h-4 w-4 mr-2" />
            Current Season: {getCurrentSeason()}
          </div>
        </div>

        {/* Category Tabs */}
        <div className="flex justify-center mb-8">
          <div className="bg-white rounded-lg p-1 shadow-sm">
            <button
              onClick={() => setSelectedCategory('destinations')}
              className={`px-6 py-2 rounded-md font-medium transition-colors ${
                selectedCategory === 'destinations'
                  ? 'bg-blue-500 text-white'
                  : 'text-gray-600 hover:text-blue-600'
              }`}
            >
              Seasonal Destinations
            </button>
            <button
              onClick={() => setSelectedCategory('events')}
              className={`px-6 py-2 rounded-md font-medium transition-colors ${
                selectedCategory === 'events'
                  ? 'bg-blue-500 text-white'
                  : 'text-gray-600 hover:text-blue-600'
              }`}
            >
              Upcoming Events
            </button>
          </div>
        </div>

        {selectedCategory === 'destinations' && (
          <>
            {/* Season Filter */}
            <div className="flex justify-center mb-8">
              <div className="flex flex-wrap gap-2 bg-white rounded-lg p-2 shadow-sm">
                {['all', 'winter', 'spring', 'monsoon', 'autumn'].map(season => (
                  <button
                    key={season}
                    onClick={() => setSelectedSeason(season)}
                    className={`px-4 py-2 rounded-md font-medium transition-colors capitalize inline-flex items-center ${
                      selectedSeason === season
                        ? 'bg-blue-500 text-white'
                        : 'text-gray-600 hover:text-blue-600'
                    }`}
                  >
                    {season !== 'all' && <span className="mr-2">{getSeasonIcon(season)}</span>}
                    {season}
                  </button>
                ))}
              </div>
            </div>

            {/* Destinations Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
              {filteredDestinations.map((destination, index) => (
                <div key={index} className="bg-white rounded-2xl shadow-lg overflow-hidden hover:shadow-xl transition-shadow">
                  {/* Image */}
                  <div className="h-48 bg-gray-200 relative overflow-hidden">
                    <img 
                      src={`https://source.unsplash.com/600x400/?${encodeURIComponent(destination.image)}`}
                      alt={destination.name}
                      className="w-full h-full object-cover"
                      onError={(e) => {
                        e.currentTarget.src = `https://source.unsplash.com/600x400/?${encodeURIComponent(destination.name)}`;
                      }}
                    />
                    <div className="absolute top-4 left-4 bg-white/90 backdrop-blur-sm px-3 py-1 rounded-full text-sm font-medium flex items-center">
                      {getSeasonIcon(destination.season)}
                      <span className="ml-2">{destination.season}</span>
                    </div>
                    <div className="absolute top-4 right-4 bg-white/90 backdrop-blur-sm px-3 py-1 rounded-full text-sm font-medium">
                      {destination.temperature}
                    </div>
                  </div>

                  {/* Content */}
                  <div className="p-6">
                    <h3 className="text-xl font-bold text-gray-900 mb-2">{destination.name}</h3>
                    <p className="text-gray-600 mb-4">{destination.description}</p>

                    {/* Highlights */}
                    <div className="mb-4">
                      <h4 className="font-semibold text-gray-900 mb-2">Highlights:</h4>
                      <div className="flex flex-wrap gap-2">
                        {destination.highlights.map((highlight, i) => (
                          <span key={i} className="px-2 py-1 bg-blue-100 text-blue-700 rounded-full text-xs">
                            {highlight}
                          </span>
                        ))}
                      </div>
                    </div>

                    {/* Best For */}
                    <div className="mb-4">
                      <h4 className="font-semibold text-gray-900 mb-2">Best For:</h4>
                      <div className="flex flex-wrap gap-2">
                        {destination.bestFor.map((item, i) => (
                          <span key={i} className="px-2 py-1 bg-green-100 text-green-700 rounded-full text-xs">
                            {item}
                          </span>
                        ))}
                      </div>
                    </div>

                    {/* Events */}
                    {destination.events.length > 0 && (
                      <div className="mb-4">
                        <h4 className="font-semibold text-gray-900 mb-2">Special Events:</h4>
                        <div className="text-sm text-gray-600">
                          {destination.events.join(', ')}
                        </div>
                      </div>
                    )}

                    {/* Plan Trip Button */}
                    <button
                      onClick={() => handlePlanTrip(destination.name)}
                      className="w-full bg-blue-500 text-white px-4 py-3 rounded-lg font-medium hover:bg-blue-600 transition-colors inline-flex items-center justify-center"
                    >
                      Plan Trip to {destination.name.split(',')[0]}
                      <ArrowRight className="h-4 w-4 ml-2" />
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </>
        )}

        {selectedCategory === 'events' && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            {UPCOMING_EVENTS.map((event, index) => (
              <div key={index} className="bg-white rounded-2xl shadow-lg p-6 hover:shadow-xl transition-shadow">
                <div className="flex justify-between items-start mb-4">
                  <h3 className="text-xl font-bold text-gray-900">{event.name}</h3>
                  <span className={`px-3 py-1 rounded-full text-sm font-medium ${
                    event.difficulty === 'Easy' ? 'bg-green-100 text-green-700' :
                    event.difficulty === 'Moderate' ? 'bg-yellow-100 text-yellow-700' :
                    'bg-red-100 text-red-700'
                  }`}>
                    {event.difficulty}
                  </span>
                </div>

                <div className="flex items-center text-gray-600 mb-2">
                  <MapPin className="h-4 w-4 mr-2" />
                  {event.location}
                </div>

                <div className="flex items-center text-gray-600 mb-4">
                  <Calendar className="h-4 w-4 mr-2" />
                  {event.date}
                </div>

                <p className="text-gray-700 mb-4">{event.description}</p>

                <div className="flex items-center justify-between">
                  <div className="flex items-center text-sm text-gray-500">
                    {getSeasonIcon(event.season)}
                    <span className="ml-2">{event.season} Season</span>
                  </div>
                  
                  <button
                    onClick={() => handlePlanTrip(event.location)}
                    className="bg-blue-500 text-white px-4 py-2 rounded-lg font-medium hover:bg-blue-600 transition-colors inline-flex items-center"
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
  );
};
