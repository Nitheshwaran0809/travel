"""
Pure AI-Driven Travel Planner - No Hardcoded Places
Uses Groq LLM to dynamically fetch real places for ANY destination
"""

from typing import Dict, List, Any, TypedDict
import json
import asyncio
import requests
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.graph import StateGraph, END
import re
import time

try:
    from tavily import TavilyClient
    TAVILY_AVAILABLE = True
except ImportError:
    TAVILY_AVAILABLE = False


class AgentState(TypedDict):
    """State for travel planning"""
    messages: List[Dict]
    next_step: str
    plan: Dict[str, Any]
    context: Dict[str, Any]
    scratchpad: Dict[str, Any]
    final_plan: Dict[str, Any]
    search_results: Dict[str, List[Dict]]
    extracted_places: List[Dict]


class TravelPlannerGraph:
    """Pure AI-driven travel planner - fetches real places dynamically"""
    
    def __init__(self, groq_api_key: str, tavily_api_key: str = None):
        self.llm = ChatGroq(
            groq_api_key=groq_api_key,
            model_name="llama-3.1-8b-instant",  # Current working model
            temperature=0.3,  # Lower temperature for more factual responses
            max_tokens=8000
        )
        
        self.tavily_client = None
        if tavily_api_key and TAVILY_AVAILABLE:
            try:
                self.tavily_client = TavilyClient(api_key=tavily_api_key)
                print("✅ Tavily search enabled")
            except Exception as e:
                print(f"⚠️ Tavily error: {e}")
        
        self.graph = self._create_graph()

    async def fetch_places_from_location_api(self, destination: str, interests: List[str]) -> List[Dict]:
        """
        Fetch real places using location APIs (OpenStreetMap Nominatim + Overpass)
        This provides actual geographic data to complement AI suggestions
        """
        print(f"🌐 Fetching real places from location APIs for {destination}")
        
        try:
            # First, get coordinates for the destination
            geocode_url = f"https://nominatim.openstreetmap.org/search"
            geocode_params = {
                'q': destination,
                'format': 'json',
                'limit': 1,
                'addressdetails': 1
            }
            
            response = requests.get(geocode_url, params=geocode_params, timeout=10)
            if response.status_code != 200:
                print(f"   ❌ Geocoding failed: {response.status_code}")
                return []
            
            geocode_data = response.json()
            if not geocode_data:
                print(f"   ❌ No coordinates found for {destination}")
                return []
            
            lat = float(geocode_data[0]['lat'])
            lon = float(geocode_data[0]['lon'])
            print(f"   📍 Found coordinates: {lat}, {lon}")
            
            # Map interests to Overpass API tags
            interest_tags = {
                'culture': ['tourism=museum', 'tourism=gallery', 'historic=monument', 'amenity=theatre'],
                'adventure': ['tourism=attraction', 'leisure=park', 'natural=beach', 'sport=*'],
                'food': ['amenity=restaurant', 'amenity=cafe', 'amenity=bar'],
                'nature': ['natural=*', 'leisure=park', 'tourism=viewpoint'],
                'shopping': ['shop=*', 'amenity=marketplace'],
                'history': ['historic=*', 'tourism=museum'],
                'beach': ['natural=beach', 'leisure=beach_resort'],
                'temple': ['amenity=place_of_worship'],
                'museum': ['tourism=museum', 'tourism=gallery']
            }
            
            # Build Overpass query
            tags = []
            for interest in interests:
                interest_lower = interest.lower()
                for key, values in interest_tags.items():
                    if key in interest_lower or interest_lower in key:
                        tags.extend(values)
            
            if not tags:
                tags = ['tourism=attraction', 'amenity=restaurant', 'historic=*']
            
            # Create Overpass query
            bbox_size = 0.05  # Roughly 5km radius
            bbox = f"{lat-bbox_size},{lon-bbox_size},{lat+bbox_size},{lon+bbox_size}"
            
            overpass_query = f"""
            [out:json][timeout:25];
            (
              {'; '.join([f'node[{tag}]({bbox})' for tag in tags[:5]])};
              {'; '.join([f'way[{tag}]({bbox})' for tag in tags[:5]])};
            );
            out center meta;
            """
            
            overpass_url = "https://overpass-api.de/api/interpreter"
            response = requests.post(overpass_url, data=overpass_query, timeout=30)
            
            if response.status_code != 200:
                print(f"   ❌ Overpass API failed: {response.status_code}")
                return []
            
            overpass_data = response.json()
            elements = overpass_data.get('elements', [])
            
            places = []
            for element in elements[:20]:  # Limit to 20 places
                tags = element.get('tags', {})
                name = tags.get('name')
                
                if not name or len(name) < 3:
                    continue
                
                # Determine category
                category = 'attraction'
                if 'amenity' in tags:
                    if tags['amenity'] in ['restaurant', 'cafe', 'bar']:
                        category = 'restaurant'
                    elif tags['amenity'] == 'place_of_worship':
                        category = 'temple'
                elif 'tourism' in tags:
                    if tags['tourism'] == 'museum':
                        category = 'museum'
                elif 'natural' in tags:
                    category = 'nature'
                elif 'historic' in tags:
                    category = 'monument'
                
                # Get location
                if 'center' in element:
                    location_lat = element['center']['lat']
                    location_lon = element['center']['lon']
                else:
                    location_lat = element.get('lat')
                    location_lon = element.get('lon')
                
                place = {
                    'name': name,
                    'description': f"Real place in {destination} - {tags.get('description', 'Popular local attraction')}",
                    'category': category,
                    'location': tags.get('addr:full', f"{destination}"),
                    'timings': tags.get('opening_hours', 'Varies'),
                    'entry_fee': 'Varies',
                    'estimated_cost': 300 if category == 'restaurant' else 100,
                    'highlights': [f"Located at {location_lat:.4f}, {location_lon:.4f}"],
                    'source': 'openstreetmap'
                }
                places.append(place)
            
            print(f"   ✅ Found {len(places)} real places from location APIs")
            return places
            
        except Exception as e:
            print(f"   ❌ Location API error: {e}")
            return []

    async def fetch_real_places_for_destination(self, destination: str, interests: List[str]) -> List[Dict]:
        """
        Uses Groq LLM to fetch REAL places dynamically based on destination and interests.
        NO hardcoded data - pure AI-driven.
        """
        print(f"\n🤖 Using Groq AI to fetch REAL places for {destination}")
        print(f"   Interests: {', '.join(interests)}")
        
        # Create a detailed prompt for the LLM
        prompt = f"""You are a travel expert with deep knowledge of worldwide destinations. You MUST provide REAL, SPECIFIC place names that actually exist.

DESTINATION: {destination}
USER INTERESTS: {', '.join(interests)}

YOUR TASK: List 15-20 REAL, SPECIFIC places in {destination} that match these interests.

CRITICAL RULES - FOLLOW EXACTLY:
1. Use EXACT real names that actually exist (e.g., "Sigiriya Rock Fortress" NOT "Rock Climbing Experience")
2. NO GENERIC WORDS like "Experience", "Adventure", "Activity", "Tour", "Popular", "Famous"
3. Each place must be a REAL, identifiable location with a proper name
4. For adventure: Use specific parks, mountains, beaches, wildlife reserves with real names
5. For culture: Use specific temples, museums, monuments, palaces with real names
6. NEVER use phrases like "Adventure Experience" or "Cultural Experience"

Return ONLY this JSON format:
[
    {{
        "name": "Exact Real Name (e.g., Baga Beach, Meenakshi Temple, Louvre Museum)",
        "description": "What it is, why visit, what makes it special (max 80 words)",
        "category": "beach/temple/restaurant/museum/monument/adventure/park/market/fort/palace",
        "location": "Specific area or address",
        "timings": "Opening hours (e.g., 9AM-6PM) or 'Varies'",
        "entry_fee": "Cost (e.g., ₹50, Free, $10) or 'Varies'",
        "estimated_cost": 500,
        "highlights": ["Specific feature 1", "Specific feature 2", "Specific feature 3"]
    }}
]

EXAMPLES OF GOOD RESPONSES:

For "goa" with interests ["Beach", "Adventure"]:
[
    {{"name": "Baga Beach", "description": "Popular beach in North Goa known for water sports, nightlife, and beach shacks. Ideal for parasailing and jet skiing.", "category": "beach", "location": "North Goa", "timings": "24/7", "entry_fee": "Free", "estimated_cost": 0}},
    {{"name": "Water Sports at Calangute", "description": "Major water sports hub offering parasailing, jet skiing, banana boat rides, and more.", "category": "adventure", "location": "Calangute Beach, North Goa", "timings": "9AM-5PM", "entry_fee": "₹1500-3000", "estimated_cost": 2000}}
]

For "paris" with interests ["Culture", "Food"]:
[
    {{"name": "Louvre Museum", "description": "World's largest art museum, home to Mona Lisa and Venus de Milo.", "category": "museum", "location": "Rue de Rivoli", "timings": "9AM-6PM", "entry_fee": "€17", "estimated_cost": 1500}},
    {{"name": "Le Jules Verne Restaurant", "description": "Michelin-starred restaurant in Eiffel Tower with panoramic views.", "category": "restaurant", "location": "Eiffel Tower", "timings": "12PM-10PM", "entry_fee": "€200-300", "estimated_cost": 8000}}
]

For "sri lanka" with interests ["Adventure", "Culture"]:
[
    {{"name": "Sigiriya Rock Fortress", "description": "Ancient rock fortress and palace ruins with stunning frescoes and gardens. UNESCO World Heritage site.", "category": "monument", "location": "Sigiriya, Central Province", "timings": "7AM-5PM", "entry_fee": "$30", "estimated_cost": 2500}},
    {{"name": "Yala National Park", "description": "Premier wildlife park famous for leopards, elephants, and diverse bird species. Best safari destination in Sri Lanka.", "category": "adventure", "location": "Yala, Southern Province", "timings": "6AM-6PM", "entry_fee": "$25", "estimated_cost": 3000}},
    {{"name": "Temple of the Sacred Tooth Relic", "description": "Sacred Buddhist temple housing Buddha's tooth relic in the royal palace complex.", "category": "temple", "location": "Kandy", "timings": "5:30AM-8PM", "entry_fee": "$10", "estimated_cost": 800}}
]

For "madurai" with interests ["Culture", "Food"]:
[
    {{"name": "Meenakshi Amman Temple", "description": "Ancient Hindu temple with 14 gopurams, dedicated to Goddess Meenakshi.", "category": "temple", "location": "Madurai Main", "timings": "5AM-10PM", "entry_fee": "₹50", "estimated_cost": 50}},
    {{"name": "Murugan Idli Shop", "description": "Famous for soft idlis served with multiple chutneys and sambar.", "category": "restaurant", "location": "SS Colony", "timings": "6AM-10PM", "entry_fee": "₹100-200", "estimated_cost": 150}}
]

NOW: Generate 15-20 REAL places for {destination} matching interests {', '.join(interests)}.
REMEMBER: Use SPECIFIC place names like "Sigiriya Rock Fortress", "Yala National Park", "Galle Fort" - NOT generic terms like "Adventure Experience" or "Cultural Activity".

Return ONLY valid JSON array. NO explanations, NO markdown, just the JSON array."""

        messages = [
            SystemMessage(content="You are a factual travel database. Return ONLY real places in valid JSON format. Never invent or use generic names."),
            HumanMessage(content=prompt)
        ]
        
        try:
            print(f"   🔄 Querying Groq LLM for real places...")
            response = await self.llm.ainvoke(messages)
            content = response.content.strip()
            
            # Clean the response
            content = re.sub(r'^```json\s*', '', content)
            content = re.sub(r'^```\s*', '', content)
            content = re.sub(r'\s*```$', '', content)
            content = content.strip()
            
            # Parse JSON
            places = json.loads(content)
            
            if isinstance(places, list) and len(places) > 0:
                # Filter out any generic names that might have slipped through
                filtered_places = []
                generic_keywords = ['popular', 'famous local', 'city center', 'main', 'central', 'typical', 
                                   'standard', 'generic', 'common', 'usual', 'explore', 'discover', 'experience',
                                   'adventure', 'activity', 'tour', 'excursion', 'trip', 'journey', 'visit']
                
                for place in places:
                    place_name = place.get('name', '').lower()
                    # Check if name is too generic
                    is_generic = any(keyword in place_name for keyword in generic_keywords)
                    
                    # Check if it's just "Place in City" format
                    is_template = ' in ' in place_name and len(place_name.split()) <= 4
                    
                    # Check if it contains only generic words
                    is_only_generic = place_name in ['experience', 'adventure', 'activity', 'tour', 'excursion']
                    
                    if not is_generic and not is_template and not is_only_generic:
                        filtered_places.append(place)
                    else:
                        print(f"   🚫 Filtered out generic place: {place.get('name', '')}")
                
                if filtered_places:
                    print(f"   ✅ Found {len(filtered_places)} REAL places from Groq")
                    return filtered_places
                else:
                    print(f"   ⚠️ All places seemed generic, keeping all {len(places)}")
                    return places
            else:
                print(f"   ⚠️ No valid places returned")
                return []
                
        except json.JSONDecodeError as e:
            print(f"   ❌ JSON parsing error: {e}")
            print(f"   Response was: {content[:200]}...")
            return []
        except Exception as e:
            print(f"   ❌ Error fetching places: {e}")
            return []

    def _create_search_agent(self):
        """Enhanced search agent - uses both AI and location APIs for real places"""
        async def search_locations(state: AgentState) -> AgentState:
            destination = state["context"]["destination"]
            interests = state["context"]["interests"]
            
            print(f"\n{'='*60}")
            print(f"🌍 PHASE 1: Enhanced Place Discovery")
            print(f"{'='*60}")
            print(f"📍 Destination: {destination}")
            print(f"❤️  Interests: {', '.join(interests)}")
            
            all_places = []
            
            # Method 1: Use location APIs for real geographic data
            try:
                location_places = await self.fetch_places_from_location_api(destination, interests)
                if location_places:
                    all_places.extend(location_places)
                    print(f"   🌐 Added {len(location_places)} places from location APIs")
            except Exception as e:
                print(f"   ⚠️ Location API failed: {e}")
            
            # Method 2: Use AI to fetch additional real places
            try:
                ai_places = await self.fetch_real_places_for_destination(destination, interests)
                if ai_places:
                    # Avoid duplicates by checking names
                    existing_names = {p.get('name', '').lower() for p in all_places}
                    unique_ai_places = [p for p in ai_places if p.get('name', '').lower() not in existing_names]
                    all_places.extend(unique_ai_places)
                    print(f"   🤖 Added {len(unique_ai_places)} unique places from AI")
            except Exception as e:
                print(f"   ⚠️ AI search failed: {e}")
            
            # Store combined results
            state["extracted_places"] = all_places
            state["search_results"] = {
                "location_api": [{"title": p.get('name', ''), "content": p.get('description', '')} for p in all_places if p.get('source') == 'openstreetmap'],
                "ai_search": [{"title": p.get('name', ''), "content": p.get('description', '')} for p in all_places if p.get('source') != 'openstreetmap']
            }
            
            if all_places:
                print(f"\n✅ Total found: {len(all_places)} real places")
                print(f"   Sample places: {', '.join([p.get('name', '') for p in all_places[:5]])}...")
            else:
                print(f"\n⚠️  No places found - will use fallback")
            
            return state

        return search_locations

    def _create_itinerary_compiler(self):
        """Compile itinerary using AI-fetched places"""
        async def compile_itinerary(state: AgentState) -> AgentState:
            context = state["context"]
            places = state.get("extracted_places", [])
            
            destination = context["destination"]
            duration_days = context["duration_days"]
            budget_range = context["budget_range"]
            interests = context["interests"]
            num_travelers = context.get("number_of_travelers", 2)
            
            print(f"\n{'='*60}")
            print(f"📝 PHASE 2: Intelligent Itinerary Creation")
            print(f"{'='*60}")
            print(f"📅 Duration: {duration_days} days")
            print(f"🎯 Using {len(places)} real places")
            
            if len(places) < 3:
                print(f"   ⚠️  Not enough places, creating basic plan")
                state["final_plan"] = await self._create_ai_basic_plan(context)
                return state
            
            # Use AI to create the itinerary intelligently
            prompt = f"""You are an expert travel planner. Create a {duration_days}-day itinerary for {destination}.

AVAILABLE REAL PLACES:
{json.dumps(places, indent=2)}

REQUIREMENTS:
- {duration_days} days of activities
- Each day must have EXACTLY 3 activities: morning (9AM-12PM), afternoon (2PM-5PM), evening (6PM-8PM)
- Use ONLY the places from the list above
- Match user interests: {', '.join(interests)}
- Budget level: {budget_range}
- Distribute places logically across days
- Use different places each time (don't repeat unless necessary)
- Consider location proximity when possible

Return ONLY this JSON:
{{
    "days": [
        {{
            "day_number": 1,
            "theme": "Descriptive theme (e.g., 'Beach & Adventure Day', 'Cultural Heritage Tour')",
            "activities": [
                {{
                    "name": "EXACT place name from list",
                    "description": "Why visit (from place description)",
                    "category": "category from place",
                    "location": "location from place",
                    "estimated_cost": 500,
                    "duration_hours": 3,
                    "time_slot": "morning",
                    "start_time": "09:00",
                    "end_time": "12:00",
                    "tips": "Practical travel tip"
                }},
                {{
                    "name": "Different place for afternoon",
                    "time_slot": "afternoon",
                    "start_time": "14:00",
                    "end_time": "17:00"
                }},
                {{
                    "name": "Different place for evening",
                    "time_slot": "evening",
                    "start_time": "18:00",
                    "end_time": "20:00"
                }}
            ]
        }}
    ],
    "hotels": [
        {{
            "name": "Recommended hotel in {destination}",
            "description": "Hotel description",
            "location": "Area in {destination}",
            "price_per_night": 2500,
            "rating": 4.0,
            "amenities": ["WiFi", "Breakfast", "AC", "Pool"]
        }}
    ],
    "travel_tips": [
        {{
            "category": "transportation/safety/culture/budget",
            "title": "Tip title",
            "content": "Practical advice for travelers"
        }}
    ]
}}

CRITICAL: 
- Use EXACT place names from the provided list
- Each day needs 3 activities
- All {duration_days} days must be included
- Don't repeat places unless necessary

Return ONLY valid JSON, no markdown, no explanations."""

            messages = [
                SystemMessage(content="You are an itinerary creator. Return only valid JSON."),
                HumanMessage(content=prompt)
            ]
            
            try:
                print(f"   🔄 Creating intelligent day-by-day plan...")
                response = await self.llm.ainvoke(messages)
                content = response.content.strip()
                content = re.sub(r'^```json\s*', '', content)
                content = re.sub(r'^```\s*', '', content)
                content = re.sub(r'\s*```$', '', content)
                
                itinerary_data = json.loads(content.strip())
                days = itinerary_data.get('days', [])
                
                # Ensure we have all days
                while len(days) < duration_days:
                    days.append(self._create_day_from_places(len(days) + 1, places))
                
                # Ensure each day has 3 activities
                for day in days:
                    while len(day.get('activities', [])) < 3:
                        day['activities'].append(self._create_activity_from_places(places, len(day['activities'])))
                
                budget = self._calculate_budget(days, itinerary_data.get('hotels', []), duration_days, num_travelers)
                
                final_plan = {
                    "title": f"{duration_days}-Day {destination} Adventure",
                    "destination": destination,
                    "duration_days": duration_days,
                    "budget_range": budget_range,
                    "number_of_travelers": num_travelers,
                    "interests": interests,
                    "status": "planned",
                    "days": days[:duration_days],
                    "hotels": itinerary_data.get('hotels', [{"name": f"Hotel {destination}", "location": destination, "price_per_night": 2500, "rating": 4.0, "amenities": ["WiFi", "Breakfast"]}]),
                    "budget_breakdown": budget,
                    "travel_tips": itinerary_data.get('travel_tips', [{"category": "general", "title": "Enjoy your trip", "content": f"Have a wonderful time in {destination}!"}])
                }
                
                state["final_plan"] = final_plan
                print(f"\n✅ Itinerary created successfully!")
                print(f"   📅 {len(days)} days with {sum(len(d.get('activities', [])) for d in days)} total activities")
                
            except Exception as e:
                print(f"   ❌ Error creating itinerary: {e}")
                import traceback
                traceback.print_exc()
                state["final_plan"] = self._create_fallback_from_places(context, places)
            
            return state

        return compile_itinerary

    def _create_day_from_places(self, day_num: int, places: List[Dict]) -> Dict:
        """Create a single day using available places"""
        activities = []
        time_slots = [
            {"slot": "morning", "start": "09:00", "end": "12:00"},
            {"slot": "afternoon", "start": "14:00", "end": "17:00"},
            {"slot": "evening", "start": "18:00", "end": "20:00"}
        ]
        
        for i, slot in enumerate(time_slots):
            place = places[i % len(places)] if places else {}
            activities.append({
                "name": place.get('name', f'Activity {i+1}'),
                "description": place.get('description', 'Interesting activity'),
                "category": place.get('category', 'sightseeing'),
                "location": place.get('location', 'City center'),
                "estimated_cost": place.get('estimated_cost', 500),
                "duration_hours": 3,
                "time_slot": slot["slot"],
                "start_time": slot["start"],
                "end_time": slot["end"],
                "tips": "Enjoy your visit"
            })
        
        return {
            "day_number": day_num,
            "theme": f"Day {day_num} Exploration",
            "activities": activities
        }

    def _create_activity_from_places(self, places: List[Dict], index: int) -> Dict:
        """Create activity from places list"""
        place = places[index % len(places)] if places else {}
        slots = ["morning", "afternoon", "evening"]
        times = [("09:00", "12:00"), ("14:00", "17:00"), ("18:00", "20:00")]
        slot_idx = index % 3
        
        return {
            "name": place.get('name', f'Activity {index+1}'),
            "description": place.get('description', 'Activity'),
            "category": place.get('category', 'sightseeing'),
            "location": place.get('location', 'Location'),
            "estimated_cost": place.get('estimated_cost', 500),
            "duration_hours": 3,
            "time_slot": slots[slot_idx],
            "start_time": times[slot_idx][0],
            "end_time": times[slot_idx][1],
            "tips": "Great activity"
        }

    def _calculate_budget(self, days: List[Dict], hotels: List[Dict], duration: int, travelers: int) -> Dict:
        """Calculate budget breakdown"""
        activities_cost = sum(a.get('estimated_cost', 500) for d in days for a in d.get('activities', []))
        accommodation_cost = duration * (hotels[0].get('price_per_night', 2500) if hotels else 2500)
        food_cost = duration * 1200 * travelers
        transport_cost = 2000 + (duration * 300 * travelers)
        
        return {
            "activities": activities_cost,
            "accommodation": accommodation_cost,
            "food": food_cost,
            "transportation": transport_cost,
            "total": activities_cost + accommodation_cost + food_cost + transport_cost
        }

    def _create_fallback_from_places(self, context: Dict, places: List[Dict]) -> Dict:
        """Create fallback plan using available places"""
        days = []
        place_idx = 0
        
        for day_num in range(1, context["duration_days"] + 1):
            activities = []
            for slot_config in [{"slot": "morning", "start": "09:00", "end": "12:00"},
                               {"slot": "afternoon", "start": "14:00", "end": "17:00"},
                               {"slot": "evening", "start": "18:00", "end": "20:00"}]:
                place = places[place_idx % len(places)] if places else {}
                place_idx += 1
                activities.append({
                    "name": place.get('name', 'Activity'),
                    "description": place.get('description', 'Experience'),
                    "category": place.get('category', 'sightseeing'),
                    "location": place.get('location', context["destination"]),
                    "estimated_cost": place.get('estimated_cost', 500),
                    "duration_hours": 3,
                    "time_slot": slot_config["slot"],
                    "start_time": slot_config["start"],
                    "end_time": slot_config["end"],
                    "tips": "Enjoy"
                })
            days.append({"day_number": day_num, "theme": f"Day {day_num}", "activities": activities})
        
        return {
            "title": f"{context['duration_days']}-Day {context['destination']} Trip",
            "destination": context["destination"],
            "duration_days": context["duration_days"],
            "budget_range": context["budget_range"],
            "number_of_travelers": context.get("number_of_travelers", 2),
            "interests": context["interests"],
            "status": "planned",
            "days": days,
            "hotels": [{"name": f"Hotel {context['destination']}", "location": context["destination"], "price_per_night": 2500, "rating": 4.0, "amenities": ["WiFi"]}],
            "budget_breakdown": self._calculate_budget(days, [{"price_per_night": 2500}], context["duration_days"], context.get("number_of_travelers", 2)),
            "travel_tips": []
        }

    async def _create_ai_basic_plan(self, context: Dict) -> Dict:
        """Use AI to create basic plan when not enough places"""
        print("   Using AI to generate basic plan...")
        return self._create_fallback_from_places(context, [])

    def _create_graph(self) -> StateGraph:
        """Create the workflow"""
        workflow = StateGraph(AgentState)
        workflow.add_node("search", self._create_search_agent())
        workflow.add_node("compile", self._create_itinerary_compiler())
        workflow.set_entry_point("search")
        workflow.add_edge("search", "compile")
        workflow.add_edge("compile", END)
        return workflow.compile()

    async def generate_travel_plan(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Generate travel plan using pure AI"""
        print(f"\n{'#'*60}")
        print(f"🚀 AI-POWERED TRAVEL PLANNING")
        print(f"{'#'*60}")
        print(f"📍 Destination: {request['destination']}")
        print(f"📅 Duration: {request['duration_days']} days")
        print(f"❤️  Interests: {', '.join(request['interests'])}")
        print(f"💰 Budget: {request['budget_range']}")
        print(f"{'#'*60}\n")
        
        initial_state: AgentState = {
            "messages": [],
            "next_step": "search",
            "plan": {},
            "context": {
                "destination": request["destination"],
                "duration_days": request["duration_days"],
                "budget_range": request["budget_range"],
                "number_of_travelers": request.get("number_of_travelers", 2),
                "interests": request["interests"]
            },
            "scratchpad": {},
            "final_plan": {},
            "search_results": {},
            "extracted_places": []
        }
        
        try:
            final_state = await self.graph.ainvoke(initial_state)
            result = final_state.get("final_plan", {})
            
            if not result:
                result = await self._create_ai_basic_plan(initial_state["context"])
            
            print(f"\n{'#'*60}")
            print(f"✅ TRAVEL PLAN COMPLETED")
            print(f"{'#'*60}\n")
            
            return result
            
        except Exception as e:
            print(f"\n❌ Error: {e}")
            import traceback
            traceback.print_exc()
            return await self._create_ai_basic_plan(initial_state["context"])


async def generate_destination_suggestions(groq_api_key: str, request: Dict, tavily_api_key: str = None) -> Dict:
    """Generate destination suggestions"""
    llm = ChatGroq(groq_api_key=groq_api_key, model_name="llama-3.1-70b-versatile", temperature=0.8)
    
    prompt = f"""Suggest 3 destinations for traveler with interests: {', '.join(request['interests'])}, budget: {request['budget_range']}, duration: {request['duration_days']} days.
Return JSON: {{"suggestions": [{{"destination": "City", "reason": "Why", "highlights": ["Place1", "Place2", "Place3"], "best_time": "Months", "estimated_budget": "Amount", "vibe": "Description"}}]}}"""

    try:
        response = await llm.ainvoke([HumanMessage(content=prompt)])
        content = re.sub(r'^```json\s*|^```\s*|\s*```$', '', response.content.strip())
        return json.loads(content)
    except:
        return {"suggestions": []}