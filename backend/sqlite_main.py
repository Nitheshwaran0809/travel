"""
Complete Smart Travel Planner Backend with SQLite and AI Integration
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
import sqlite3
import json
import os
from datetime import datetime
import hashlib
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage

# Initialize FastAPI app
app = FastAPI(title="Smart Travel Planner API")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# SQLite database setup
DATABASE_PATH = "travel_planner.db"

def init_database():
    """Initialize SQLite database with tables"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            hashed_password TEXT NOT NULL,
            is_active BOOLEAN DEFAULT TRUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Itineraries table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS itineraries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            title TEXT NOT NULL,
            destination TEXT NOT NULL,
            duration_days INTEGER NOT NULL,
            budget_range TEXT NOT NULL,
            number_of_travelers INTEGER DEFAULT 1,
            interests TEXT NOT NULL,
            travel_dates TEXT,
            start_date TEXT,
            status TEXT DEFAULT 'planned',
            ai_generated BOOLEAN DEFAULT TRUE,
            itinerary_data TEXT NOT NULL,
            completed_at TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    # Travel History table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS travel_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            itinerary_id INTEGER,
            destination TEXT NOT NULL,
            travel_dates TEXT,
            rating INTEGER,
            review TEXT,
            photos TEXT,
            completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (itinerary_id) REFERENCES itineraries (id)
        )
    ''')
    
    conn.commit()
    conn.close()

# Initialize database on startup
init_database()

# Initialize Groq AI
try:
    groq_llm = ChatGroq(
        groq_api_key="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",
        model_name="llama-3.1-70b-versatile",
        temperature=0.7,
        max_tokens=4000
    )
    AI_ENABLED = True
    print("✅ Groq AI initialized successfully!")
except Exception as e:
    print(f"⚠️ AI initialization failed: {e}")
    AI_ENABLED = False

# Pydantic models
class UserRegister(BaseModel):
    name: str
    email: str
    password: str

class UserLogin(BaseModel):
    email: str
    password: str

class ItineraryCreate(BaseModel):
    destination: str
    duration_days: int
    budget_range: str
    number_of_travelers: int
    interests: List[str]
    travel_dates: Optional[str] = None

class TripSuggestionRequest(BaseModel):
    mood: str
    interests: List[str]
    budget_range: str
    duration_days: int
    travel_style: str  # adventure, relaxation, cultural, etc.

class TripCompletionRequest(BaseModel):
    rating: int
    review: Optional[str] = None
    photos: Optional[List[str]] = None

# Helper functions
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def get_db_connection():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

async def generate_ai_itinerary(request: ItineraryCreate) -> dict:
    """Generate itinerary using Groq AI"""
    if not AI_ENABLED:
        return create_fallback_itinerary(request)
    
    try:
        prompt = f"""
        You are a local travel expert for {request.destination}. Create a UNIQUE and DETAILED {request.duration_days}-day travel itinerary with REAL places, attractions, restaurants, and experiences specific to {request.destination}.
        
        IMPORTANT REQUIREMENTS:
        1. Each day must be COMPLETELY DIFFERENT with unique activities
        2. Use REAL place names, addresses, and attractions in {request.destination}
        3. Include specific restaurant names, museums, landmarks
        4. Vary the themes and areas explored each day
        5. Make activities realistic and location-specific
        6. Include actual costs in Indian Rupees (₹)
        
        Trip Details:
        - Destination: {request.destination}
        - Duration: {request.duration_days} days
        - Budget: {request.budget_range}
        - Travelers: {request.number_of_travelers}
        - Interests: {', '.join(request.interests)}
        - Travel Dates: {request.travel_dates or 'Flexible'}
        
        Create a comprehensive itinerary in JSON format with this structure:
        {{
            "days": [
                {{
                    "day_number": 1,
                    "theme": "Day theme",
                    "activities": [
                        {{
                            "name": "REAL specific activity name",
                            "description": "Detailed description with real information",
                            "category": "sightseeing/food/culture/adventure/etc",
                            "location": "Real address or landmark name",
                            "estimated_cost": 1500.0,
                            "duration_hours": 3.0,
                            "time_slot": "morning/afternoon/evening", 
                            "start_time": "09:00",
                            "end_time": "12:00",
                            "image_search": "search term for place image",
                            "booking_url": "relevant booking or info website",
                            "tips": "Specific local tips"
                        }}
                    ]
                }}
            ],
            "hotels": [
                {{
                    "name": "REAL hotel name in {request.destination}",
                    "description": "Detailed hotel description",
                    "location": "Specific area/address in {request.destination}",
                    "price_range": "{request.budget_range}",
                    "price_per_night": 5000.0,
                    "rating": 4.2,
                    "amenities": ["WiFi", "Breakfast", "Pool"],
                    "booking_url": "hotel booking website",
                    "image_search": "hotel name for image search"
                }}
            ],
            "travel_tips": [
                {{
                    "category": "transportation",
                    "title": "Getting Around",
                    "content": "Transportation tips"
                }}
            ]
        }}
        
        CRITICAL: Make each day completely unique with different areas of {request.destination}. 
        - Day 1: Focus on main city center attractions
        - Day 2: Explore cultural/historical sites  
        - Day 3: Local markets, food tours, neighborhoods
        - Day 4: Nature/outdoor activities if available
        - Day 5+: Hidden gems, day trips, unique experiences
        
        Use REAL place names like specific temples, markets, restaurants, museums in {request.destination}.
        All costs must be in Indian Rupees (₹). Make each activity genuinely different and location-specific.
        """
        
        messages = [
            SystemMessage(content="You are an expert travel planner with extensive knowledge of global destinations. Create detailed, practical itineraries with real places and accurate information."),
            HumanMessage(content=prompt)
        ]
        
        response = await groq_llm.ainvoke(messages)
        
        # Try to parse JSON response
        try:
            # Extract JSON from response
            content = response.content.strip()
            if content.startswith('```json'):
                content = content[7:-3].strip()
            elif content.startswith('```'):
                content = content[3:-3].strip()
            
            ai_data = json.loads(content)
            
            # Validate and enhance the response
            if 'days' not in ai_data:
                raise ValueError("Missing days in AI response")
            
            return ai_data
            
        except (json.JSONDecodeError, ValueError) as e:
            print(f"AI JSON parsing error: {e}")
            print(f"AI Response: {response.content[:500]}...")
            return create_fallback_itinerary(request)
            
    except Exception as e:
        print(f"AI generation error: {e}")
        return create_fallback_itinerary(request)

def create_fallback_itinerary(request: ItineraryCreate) -> dict:
    """Create a fallback itinerary when AI fails"""
    
    # Different themes for each day
    day_themes = [
        "City Center Exploration",
        "Cultural Heritage Tour", 
        "Local Markets & Food",
        "Nature & Outdoor Activities",
        "Hidden Gems & Local Life",
        "Art & Museums",
        "Shopping & Entertainment"
    ]
    
    # Different activity types for variety
    morning_activities = [
        "Historic Landmark Visit", "Temple/Religious Site Tour", "Market Exploration", 
        "Museum Visit", "Park/Garden Walk", "Architecture Tour", "Local Neighborhood Walk"
    ]
    
    afternoon_activities = [
        "Cultural Experience", "Adventure Activity", "Food Tour", "Shopping Experience",
        "Art Gallery Visit", "Local Workshop", "Scenic Viewpoint"
    ]
    
    return {
        "days": [
            {
                "day_number": i + 1,
                "theme": f"Day {i + 1} - {day_themes[i % len(day_themes)]}",
                "activities": [
                    {
                        "name": f"{morning_activities[i % len(morning_activities)]} - Day {i + 1}",
                        "description": f"Explore {request.destination}'s {morning_activities[i % len(morning_activities)].lower()}",
                        "category": "sightseeing",
                        "location": f"{request.destination} - {['City Center', 'Old Town', 'Cultural District', 'Historic Area', 'Main Square'][i % 5]}",
                        "estimated_cost": 1500.0 + (i * 200),  # Indian Rupees
                        "duration_hours": 3.0,
                        "time_slot": "morning",
                        "start_time": "09:00",
                        "end_time": "12:00",
                        "image_search": f"{request.destination} {morning_activities[i % len(morning_activities)]}",
                        "booking_url": "https://www.google.com/search?q=" + request.destination.replace(" ", "+"),
                        "tips": f"Best visited in the morning when it's less crowded"
                    },
                    {
                        "name": f"Local Cuisine Experience - Day {i + 1}",
                        "description": f"Taste authentic {request.destination} specialties",
                        "category": "food",
                        "location": f"Popular Restaurant Area in {request.destination}",
                        "estimated_cost": 800.0 + (i * 100),  # Indian Rupees
                        "duration_hours": 1.5,
                        "time_slot": "afternoon",
                        "start_time": "12:30",
                        "end_time": "14:00",
                        "image_search": f"{request.destination} local food",
                        "booking_url": "https://www.zomato.com",
                        "tips": f"Try the local specialties unique to {request.destination}"
                    },
                    {
                        "name": f"{afternoon_activities[i % len(afternoon_activities)]} - Day {i + 1}",
                        "description": f"Enjoy {afternoon_activities[i % len(afternoon_activities)].lower()} in {request.destination}",
                        "category": request.interests[i % len(request.interests)].lower() if request.interests else "culture",
                        "location": f"{request.destination} - {['Downtown', 'Riverside', 'Historic Quarter', 'Arts District', 'Local Area'][i % 5]}",
                        "estimated_cost": 2000.0 + (i * 300),  # Indian Rupees
                        "duration_hours": 4.0,
                        "time_slot": "afternoon",
                        "start_time": "14:30",
                        "end_time": "18:30",
                        "image_search": f"{request.destination} {afternoon_activities[i % len(afternoon_activities)]}",
                        "booking_url": "https://www.tripadvisor.com",
                        "tips": f"Perfect afternoon activity to experience local {afternoon_activities[i % len(afternoon_activities)].lower()}"
                    }
                ]
            }
            for i in range(request.duration_days)
        ],
        "hotels": [
            {
                "name": f"Recommended Hotel in {request.destination}",
                "description": f"Comfortable accommodation in the heart of {request.destination}",
                "location": f"{request.destination} City Center",
                "price_range": request.budget_range,
                "price_per_night": 4000.0 if request.budget_range == "medium" else (2500.0 if request.budget_range == "low" else 8000.0),  # Indian Rupees
                "rating": 4.2,
                "amenities": ["WiFi", "Breakfast", "Air Conditioning", "24/7 Reception"],
                "booking_url": "https://www.booking.com",
                "image_search": f"{request.destination} hotels"
            }
        ],
        "travel_tips": [
            {
                "category": "transportation",
                "title": "Getting Around",
                "content": f"Use public transportation in {request.destination} for cost-effective travel. Consider getting a day pass for unlimited rides."
            },
            {
                "category": "culture",
                "title": "Local Customs",
                "content": f"Research local customs and traditions in {request.destination}. Learning a few basic phrases in the local language is always appreciated."
            },
            {
                "category": "safety",
                "title": "Stay Safe",
                "content": f"Keep copies of important documents and stay aware of your surroundings in {request.destination}. Emergency numbers should be saved in your phone."
            }
        ]
    }

# API Routes

@app.post("/api/auth/register")
async def register(user: UserRegister):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Check if user exists
        cursor.execute("SELECT id FROM users WHERE email = ?", (user.email,))
        if cursor.fetchone():
            raise HTTPException(status_code=400, detail="Email already registered")
        
        # Create user
        hashed_pw = hash_password(user.password)
        cursor.execute(
            "INSERT INTO users (name, email, hashed_password) VALUES (?, ?, ?)",
            (user.name, user.email, hashed_pw)
        )
        conn.commit()
        
        return {"message": "User registered successfully", "user": {"name": user.name, "email": user.email}}
    
    finally:
        conn.close()

@app.post("/api/auth/login")
async def login(credentials: UserLogin):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            "SELECT id, name, email, hashed_password FROM users WHERE email = ?",
            (credentials.email,)
        )
        user = cursor.fetchone()
        
        if not user or user['hashed_password'] != hash_password(credentials.password):
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        return {
            "access_token": f"token_{user['id']}",
            "token_type": "bearer",
            "user": {"id": user['id'], "name": user['name'], "email": user['email']}
        }
    
    finally:
        conn.close()

@app.get("/api/auth/me")
async def get_current_user():
    return {"name": "Test User", "email": "test@example.com"}

@app.post("/api/suggest-destination")
async def suggest_destination(request: TripSuggestionRequest):
    """Suggest destinations based on user preferences"""
    
    if not AI_ENABLED:
        # Fallback suggestions
        suggestions = [
            {"destination": "Goa", "reason": "Perfect for relaxation with beaches and local culture"},
            {"destination": "Kerala", "reason": "Great for nature lovers with backwaters and hills"},
            {"destination": "Rajasthan", "reason": "Rich cultural heritage and historical sites"}
        ]
        return {"suggestions": suggestions}
    
    try:
        prompt = f"""
        Based on the following preferences, suggest 3-5 perfect travel destinations:
        
        User Preferences:
        - Mood: {request.mood}
        - Interests: {', '.join(request.interests)}
        - Budget: {request.budget_range}
        - Duration: {request.duration_days} days
        - Travel Style: {request.travel_style}
        
        Provide suggestions in JSON format:
        {{
            "suggestions": [
                {{
                    "destination": "Destination Name",
                    "reason": "Why this destination matches their preferences",
                    "highlights": ["Key attraction 1", "Key attraction 2", "Key attraction 3"],
                    "best_time": "Best time to visit",
                    "estimated_budget": "Budget range in Indian Rupees"
                }}
            ]
        }}
        
        Focus on destinations that truly match their mood and interests.
        """
        
        messages = [
            SystemMessage(content="You are a travel expert who suggests perfect destinations based on user preferences."),
            HumanMessage(content=prompt)
        ]
        
        response = await groq_llm.ainvoke(messages)
        
        try:
            content = response.content.strip()
            if content.startswith('```json'):
                content = content[7:-3].strip()
            elif content.startswith('```'):
                content = content[3:-3].strip()
            
            suggestions_data = json.loads(content)
            return suggestions_data
            
        except json.JSONDecodeError:
            # Fallback
            return {
                "suggestions": [
                    {"destination": "Kerala", "reason": "Matches your interests perfectly", "highlights": ["Backwaters", "Hill stations", "Beaches"]},
                    {"destination": "Goa", "reason": "Great for your travel style", "highlights": ["Beaches", "Nightlife", "Culture"]},
                    {"destination": "Rajasthan", "reason": "Perfect cultural experience", "highlights": ["Palaces", "Forts", "Desert"]}
                ]
            }
            
    except Exception as e:
        print(f"Destination suggestion error: {e}")
        return {
            "suggestions": [
                {"destination": "Mumbai", "reason": "Vibrant city with diverse experiences"},
                {"destination": "Bangalore", "reason": "Perfect blend of modern and traditional"},
                {"destination": "Chennai", "reason": "Rich culture and coastal beauty"}
            ]
        }

@app.post("/api/itineraries/generate")
async def generate_itinerary(request: ItineraryCreate):
    """Generate an AI-powered itinerary"""
    
    print(f"🚀 Generating itinerary for {request.destination}")
    
    try:
        # Generate AI itinerary
        ai_data = await generate_ai_itinerary(request)
        
        # Calculate budget in Indian Rupees
        total_activities = sum(
            sum(activity.get('estimated_cost', 0) for activity in day.get('activities', []))
            for day in ai_data.get('days', [])
        ) * request.number_of_travelers
        
        hotel_cost = ai_data.get('hotels', [{}])[0].get('price_per_night', 4000) * request.duration_days
        food_cost = request.duration_days * 2000 * request.number_of_travelers  # ₹2000 per day per person
        transport_cost = 3000 * request.number_of_travelers  # ₹3000 per person for local transport
        
        budget_breakdown = {
            "activities": total_activities,
            "accommodation": hotel_cost,
            "food": food_cost,
            "transportation": transport_cost,
            "total": total_activities + hotel_cost + food_cost + transport_cost
        }
        
        # Create complete itinerary
        itinerary = {
            "title": f"{request.duration_days}-Day Trip to {request.destination}",
            "destination": request.destination,
            "duration_days": request.duration_days,
            "budget_range": request.budget_range,
            "number_of_travelers": request.number_of_travelers,
            "interests": request.interests,
            "travel_dates": request.travel_dates,
            "status": "completed",
            "days": ai_data.get('days', []),
            "hotels": ai_data.get('hotels', []),
            "budget_breakdown": budget_breakdown,
            "travel_tips": ai_data.get('travel_tips', []),
            "created_at": datetime.now().isoformat()
        }
        
        # Save to database
        conn = get_db_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO itineraries 
                (user_id, title, destination, duration_days, budget_range, number_of_travelers, 
                 interests, travel_dates, itinerary_data) 
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                1,  # Default user ID
                itinerary["title"],
                request.destination,
                request.duration_days,
                request.budget_range,
                request.number_of_travelers,
                json.dumps(request.interests),
                request.travel_dates,
                json.dumps(itinerary)
            ))
            
            itinerary_id = cursor.lastrowid
            conn.commit()
            
            itinerary["id"] = itinerary_id
            
            print(f"✅ Itinerary saved with ID: {itinerary_id}")
            
            return {
                "message": "Itinerary generated successfully!",
                "itinerary": itinerary
            }
        
        finally:
            conn.close()
            
    except Exception as e:
        print(f"❌ Error generating itinerary: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to generate itinerary: {str(e)}")

@app.get("/api/itineraries")
async def get_user_itineraries():
    """Get all itineraries"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT * FROM itineraries ORDER BY created_at DESC")
        rows = cursor.fetchall()
        
        itineraries = []
        for row in rows:
            itinerary_data = json.loads(row['itinerary_data'])
            itinerary_data['id'] = row['id']
            itineraries.append(itinerary_data)
        
        return itineraries
    
    finally:
        conn.close()

@app.get("/api/itineraries/{itinerary_id}")
async def get_itinerary(itinerary_id: int):
    """Get a specific itinerary"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT * FROM itineraries WHERE id = ?", (itinerary_id,))
        row = cursor.fetchone()
        
        if not row:
            raise HTTPException(status_code=404, detail="Itinerary not found")
        
        itinerary = json.loads(row['itinerary_data'])
        itinerary['id'] = row['id']
        
        return itinerary
    
    finally:
        conn.close()

@app.get("/")
async def root():
    return {
        "message": "Smart Travel Planner API with SQLite & AI",
        "status": "running",
        "ai_enabled": AI_ENABLED,
        "database": "SQLite"
    }

@app.post("/api/itineraries/{itinerary_id}/complete")
async def complete_trip(itinerary_id: int, completion: TripCompletionRequest):
    """Mark a trip as completed and add to travel history"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Get itinerary details
        cursor.execute("SELECT * FROM itineraries WHERE id = ?", (itinerary_id,))
        itinerary = cursor.fetchone()
        
        if not itinerary:
            raise HTTPException(status_code=404, detail="Itinerary not found")
        
        # Update itinerary status
        cursor.execute(
            "UPDATE itineraries SET status = 'completed', completed_at = CURRENT_TIMESTAMP WHERE id = ?",
            (itinerary_id,)
        )
        
        # Add to travel history
        cursor.execute('''
            INSERT INTO travel_history 
            (user_id, itinerary_id, destination, travel_dates, rating, review, photos) 
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            1,  # Default user ID
            itinerary_id,
            itinerary['destination'],
            itinerary['travel_dates'],
            completion.rating,
            completion.review,
            json.dumps(completion.photos) if completion.photos else None
        ))
        
        conn.commit()
        
        return {"message": "Trip completed successfully!", "status": "completed"}
    
    finally:
        conn.close()

@app.get("/api/travel-history")
async def get_travel_history():
    """Get user's travel history"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            SELECT th.*, i.title, i.duration_days 
            FROM travel_history th
            JOIN itineraries i ON th.itinerary_id = i.id
            ORDER BY th.completed_at DESC
        ''')
        
        history = []
        for row in cursor.fetchall():
            history_item = dict(row)
            if history_item['photos']:
                history_item['photos'] = json.loads(history_item['photos'])
            history.append(history_item)
        
        return history
    
    finally:
        conn.close()

@app.get("/api/user-preferences")
async def get_user_preferences():
    """Get user preferences based on travel history for AI recommendations"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Get completed trips and their ratings
        cursor.execute('''
            SELECT i.destination, i.interests, i.budget_range, th.rating
            FROM travel_history th
            JOIN itineraries i ON th.itinerary_id = i.id
            WHERE th.rating >= 4
            ORDER BY th.completed_at DESC
            LIMIT 10
        ''')
        
        preferences = {
            "favorite_destinations": [],
            "preferred_interests": [],
            "preferred_budget": "medium",
            "travel_style_insights": []
        }
        
        for row in cursor.fetchall():
            preferences["favorite_destinations"].append(row['destination'])
            if row['interests']:
                interests = json.loads(row['interests'])
                preferences["preferred_interests"].extend(interests)
        
        # Remove duplicates and get most common
        preferences["favorite_destinations"] = list(set(preferences["favorite_destinations"]))
        preferences["preferred_interests"] = list(set(preferences["preferred_interests"]))
        
        return preferences
    
    finally:
        conn.close()

@app.get("/health")
async def health():
    return {"status": "healthy", "ai_enabled": AI_ENABLED}

if __name__ == "__main__":
    print("🚀 Starting Smart Travel Planner with SQLite & AI...")
    uvicorn.run("sqlite_main:app", host="127.0.0.1", port=8000, reload=True)
