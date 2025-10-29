"""
Smart Travel Planner with PostgreSQL Database and LangGraph
Main FastAPI application with enhanced location search
"""

from fastapi import FastAPI, HTTPException, Depends, Header, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import psycopg2
import psycopg2.extras
import json
import hashlib
import uvicorn
import asyncio
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage

# Import the LangGraph planner
from langgraph_travel_planner import TravelPlannerGraph, generate_destination_suggestions

# Database configuration
DATABASE_CONFIG = {
    'host': 'localhost',
    'database': 'smart_travel_planner',
    'user': 'postgres',
    'password': '1234',
    'port': 5433
}

# API Keys
GROQ_API_KEY = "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"
TAVILY_API_KEY = None  # Optional: Add your Tavily API key for better search results
# Get free Tavily API key from https://tavily.com

# Initialize FastAPI app
app = FastAPI(title="Smart Travel Planner API", version="3.0.0")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174", 
        "http://localhost:5175",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
        "http://127.0.0.1:5175"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Simple session storage
user_sessions = {}

# Initialize AI components
AI_ENABLED = False
groq_llm = None
travel_planner = None

try:
    groq_llm = ChatGroq(
        groq_api_key=GROQ_API_KEY,
        model_name="llama-3.1-8b-instant",  # Current working model
        temperature=0.7
    )
    
    # Initialize LangGraph travel planner
    travel_planner = TravelPlannerGraph(
        groq_api_key=GROQ_API_KEY,
        tavily_api_key=TAVILY_API_KEY
    )
    
    AI_ENABLED = True
    print("✅ Groq AI and LangGraph initialized successfully")
    if TAVILY_API_KEY:
        print("✅ Tavily search enabled for real location data")
    else:
        print("ℹ️ Running without Tavily - using LLM-based search")
except Exception as e:
    print(f"❌ Failed to initialize AI: {e}")
    AI_ENABLED = False

# Pydantic models
class UserCreate(BaseModel):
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
    number_of_travelers: int = 1
    interests: List[str]
    travel_dates: Optional[str] = None
    start_date: Optional[str] = None

class TripSuggestionRequest(BaseModel):
    mood: str
    interests: List[str]
    budget_range: str
    duration_days: int
    travel_style: str
    season_preference: Optional[str] = 'anytime'

class TripCompletionRequest(BaseModel):
    rating: int
    review: Optional[str] = None
    photos: Optional[List[str]] = None

# Database helper functions
def get_db_connection():
    """Get PostgreSQL database connection"""
    try:
        conn = psycopg2.connect(**DATABASE_CONFIG)
        conn.autocommit = True
        return conn
    except Exception as e:
        print(f"Database connection error: {e}")
        raise HTTPException(status_code=500, detail=f"Database connection failed: {str(e)}")

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def get_current_user_id(authorization: str = Header(None)) -> int:
    """Get current user ID from session"""
    if not authorization:
        raise HTTPException(status_code=401, detail="Authorization header missing")
    
    if not authorization.startswith('Bearer '):
        raise HTTPException(status_code=401, detail="Invalid authorization format")
    
    token = authorization.replace('Bearer ', '').strip()
    
    if not token:
        raise HTTPException(status_code=401, detail="Empty token")
    
    user_id = user_sessions.get(token)
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid or expired token. Please login again.")
    
    return user_id

def create_user_session(user_id: int) -> str:
    """Create a simple session token"""
    import secrets
    token = secrets.token_urlsafe(32)
    user_sessions[token] = user_id
    print(f"✅ Created session for user {user_id}")
    return token

# AI Generation Functions
async def generate_ai_itinerary(request: ItineraryCreate) -> dict:
    """Generate AI-powered travel itinerary using LangGraph"""
    if not AI_ENABLED or not travel_planner:
        print("⚠️ AI not available, using fallback")
        return generate_fallback_itinerary(request)
    
    try:
        print(f"🤖 Using LangGraph to generate itinerary for {request.destination}")
        print(f"   Duration: {request.duration_days} days")
        print(f"   Interests: {', '.join(request.interests)}")
        print(f"   Budget: {request.budget_range}")
        
        # Prepare request data for LangGraph
        request_data = {
            "destination": request.destination,
            "duration_days": request.duration_days,
            "budget_range": request.budget_range,
            "number_of_travelers": request.number_of_travelers,
            "interests": request.interests
        }
        
        # Generate plan using LangGraph workflow
        result = await travel_planner.generate_travel_plan(request_data)
        
        print(f"✅ LangGraph generated plan for {request.destination}")
        return result
        
    except Exception as e:
        print(f"❌ LangGraph generation error: {e}")
        import traceback
        traceback.print_exc()
        return await generate_fallback_itinerary(request)

async def generate_fallback_itinerary(request: ItineraryCreate) -> dict:
    """Generate fallback itinerary - try AI first, then basic fallback"""
    print(f"ℹ️ Generating fallback itinerary for {request.destination}")
    
    # Try to use AI even in fallback mode
    if AI_ENABLED and travel_planner:
        try:
            print("🤖 Attempting AI generation in fallback mode...")
            request_data = {
                "destination": request.destination,
                "duration_days": request.duration_days,
                "budget_range": request.budget_range,
                "number_of_travelers": request.number_of_travelers,
                "interests": request.interests
            }
            result = await travel_planner.generate_travel_plan(request_data)
            if result and result.get('days'):
                print("✅ AI fallback successful!")
                return result
        except Exception as e:
            print(f"⚠️ AI fallback failed: {e}")
    
    # Basic fallback with better place names
    daily_themes = [
        "Historic Landmarks",
        "Cultural Heritage", 
        "Local Markets",
        "Nature & Scenic Beauty",
        "Hidden Gems",
        "Adventure Activities",
        "Shopping & Crafts"
    ]
    
    # Better activity names based on destination
    destination_lower = request.destination.lower()
    if 'sri lanka' in destination_lower or 'srilanka' in destination_lower:
        activity_templates = [
            ("Sigiriya Rock Fortress", "Ancient rock fortress with stunning views and historical significance"),
            ("Kandy Temple Visit", "Sacred Buddhist temple and cultural center"),
            ("Yala Safari Adventure", "Wildlife safari to spot leopards and elephants"),
            ("Galle Fort Exploration", "Historic Dutch fort and coastal views"),
            ("Tea Plantation Tour", "Visit scenic tea estates in the hill country"),
            ("Colombo City Tour", "Explore the vibrant capital city"),
            ("Beach Relaxation", "Enjoy pristine beaches and water activities")
        ]
    else:
        activity_templates = [
            (f"{request.destination} Heritage Walk", f"Explore the historic heart of {request.destination}"),
            (f"Local Market Visit", f"Experience authentic local culture and cuisine"),
            (f"Scenic Viewpoint", f"Enjoy panoramic views of {request.destination}"),
            (f"Cultural Center", f"Learn about local traditions and history"),
            (f"Nature Reserve", f"Discover local wildlife and natural beauty"),
            (f"Traditional Restaurant", f"Taste authentic local cuisine"),
            (f"Artisan Workshop", f"See local crafts and traditional skills")
        ]
    
    days = []
    for day_num in range(1, request.duration_days + 1):
        theme = daily_themes[(day_num - 1) % len(daily_themes)]
        
        activities = []
        for i, (time_slot, start_time, end_time) in enumerate([
            ("morning", "09:00", "12:00"),
            ("afternoon", "14:00", "17:00"), 
            ("evening", "18:00", "20:00")
        ]):
            template_idx = ((day_num - 1) * 3 + i) % len(activity_templates)
            name, description = activity_templates[template_idx]
            
            activities.append({
                "name": name,
                "description": description,
                "category": "sightseeing",
                "location": request.destination,
                "estimated_cost": 500 + (i * 200),
                "duration_hours": 3 if i < 2 else 2,
                "time_slot": time_slot,
                "start_time": start_time,
                "end_time": end_time,
                "tips": f"Great {time_slot} activity in {request.destination}"
            })
        
        days.append({
            "day_number": day_num,
            "theme": theme,
            "activities": activities
        })
    
    total_activities = sum(act["estimated_cost"] for day in days for act in day["activities"])
    accommodation = request.duration_days * 2500
    food = request.duration_days * 1200
    transport = 2000 + (request.duration_days * 300)
    
    return {
        "title": f"{request.duration_days}-Day {request.destination} Adventure",
        "destination": request.destination,
        "duration_days": request.duration_days,
        "budget_range": request.budget_range,
        "number_of_travelers": request.number_of_travelers,
        "interests": request.interests,
        "status": "planned",
        "days": days,
        "hotels": [
            {
                "name": f"Comfort Stay {request.destination}",
                "description": "Well-located hotel with modern amenities",
                "location": f"Central {request.destination}",
                "price_per_night": 2500,
                "rating": 4.1,
                "amenities": ["WiFi", "AC", "Restaurant"]
            }
        ],
        "budget_breakdown": {
            "activities": total_activities,
            "accommodation": accommodation,
            "food": food,
            "transportation": transport,
            "total": total_activities + accommodation + food + transport
        },
        "travel_tips": [
            {
                "category": "transportation",
                "title": "Getting Around",
                "content": f"Use local transport in {request.destination}"
            }
        ]
    }

# API Routes
@app.get("/")
async def root():
    return {
        "message": "Smart Travel Planner API with LangGraph",
        "version": "3.0.0",
        "status": "running",
        "features": ["Real location search", "AI-powered itineraries", "Web search integration"]
    }

@app.get("/health")
async def health_check():
    try:
        conn = get_db_connection()
        conn.close()
        db_status = "Connected"
    except Exception as e:
        db_status = f"Error: {str(e)}"
    
    return {
        "status": "healthy",
        "database": db_status,
        "ai_enabled": AI_ENABLED,
        "langgraph_enabled": travel_planner is not None,
        "search_enabled": TAVILY_API_KEY is not None or AI_ENABLED,
        "active_sessions": len(user_sessions)
    }

@app.post("/api/auth/register")
async def register_user(user: UserCreate):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT id FROM users WHERE email = %s", (user.email,))
        if cursor.fetchone():
            raise HTTPException(status_code=400, detail="Email already registered")
        
        password_hash = hash_password(user.password)
        cursor.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s) RETURNING id",
            (user.name, user.email, password_hash)
        )
        user_id = cursor.fetchone()[0]
        
        return {
            "message": "User registered successfully",
            "user": {"id": user_id, "name": user.name, "email": user.email}
        }
    finally:
        conn.close()

@app.post("/api/auth/login")
async def login_user(username: str = Form(...), password: str = Form(...)):
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    
    try:
        password_hash = hash_password(password)
        cursor.execute(
            "SELECT id, name, email FROM users WHERE email = %s AND password_hash = %s",
            (username, password_hash)
        )
        user = cursor.fetchone()
        
        if not user:
            raise HTTPException(status_code=401, detail="Invalid email or password")
        
        token = create_user_session(user['id'])
        
        return {
            "access_token": token,
            "token_type": "bearer",
            "user": {
                "id": user['id'],
                "name": user['name'],
                "email": user['email']
            }
        }
    finally:
        conn.close()

@app.post("/api/itineraries/generate")
async def create_itinerary(request: ItineraryCreate, user_id: int = Depends(get_current_user_id)):
    """Generate itinerary using LangGraph with real location search"""
    print(f"\n📍 Creating itinerary for user {user_id}")
    print(f"   Destination: {request.destination}")
    print(f"   Interests: {', '.join(request.interests)}")
    
    # Generate itinerary using LangGraph
    itinerary_data = await generate_ai_itinerary(request)
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO itineraries 
            (user_id, title, destination, duration_days, budget_range, number_of_travelers, 
             interests, travel_dates, start_date, itinerary_data, status) 
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) 
            RETURNING id
        ''', (
            user_id,
            itinerary_data['title'],
            itinerary_data['destination'],
            itinerary_data['duration_days'],
            itinerary_data['budget_range'],
            itinerary_data['number_of_travelers'],
            json.dumps(itinerary_data['interests']),
            request.travel_dates,
            request.start_date,
            json.dumps(itinerary_data),
            'planned'
        ))
        
        itinerary_id = cursor.fetchone()[0]
        itinerary_data['id'] = itinerary_id
        
        print(f"✅ Itinerary {itinerary_id} created successfully")
        return itinerary_data
    finally:
        conn.close()

@app.get("/api/itineraries")
async def get_itineraries(user_id: int = Depends(get_current_user_id)):
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    
    try:
        cursor.execute('''
            SELECT 
                id, title, destination, duration_days, budget_range, 
                number_of_travelers, status, created_at, itinerary_data
            FROM itineraries 
            WHERE user_id = %s
            ORDER BY created_at DESC
        ''', (user_id,))
        
        itineraries = []
        for row in cursor.fetchall():
            itinerary = dict(row)
            
            if itinerary.get('itinerary_data'):
                try:
                    itinerary_json = json.loads(itinerary['itinerary_data'])
                    if 'budget_breakdown' in itinerary_json:
                        itinerary['total_budget'] = itinerary_json['budget_breakdown'].get('total', 0)
                except:
                    itinerary['total_budget'] = 0
            
            del itinerary['itinerary_data']
            itineraries.append(itinerary)
        
        return itineraries
    finally:
        conn.close()

@app.get("/api/itineraries/{itinerary_id}")
async def get_itinerary(itinerary_id: int):
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    
    try:
        cursor.execute("SELECT * FROM itineraries WHERE id = %s", (itinerary_id,))
        row = cursor.fetchone()
        
        if not row:
            raise HTTPException(status_code=404, detail="Itinerary not found")
        
        itinerary = dict(row)
        itinerary_data = json.loads(itinerary['itinerary_data'])
        itinerary_data['id'] = itinerary['id']
        itinerary_data['status'] = itinerary['status']
        
        return itinerary_data
    finally:
        conn.close()

@app.post("/api/suggest-destination")
async def suggest_destination(request: TripSuggestionRequest, user_id: int = Depends(get_current_user_id)):
    """Generate destination suggestions using AI with real location data"""
    if not AI_ENABLED:
        # Fallback suggestions
        return {
            "suggestions": [
                {
                    "destination": "Goa",
                    "reason": f"Perfect for {request.mood} travelers",
                    "highlights": ["Baga Beach", "Fort Aguada", "Dudhsagar Falls"],
                    "best_time": "November to February",
                    "estimated_budget": f"₹{8000 * request.duration_days}-₹{15000 * request.duration_days}"
                }
            ]
        }
    
    try:
        print(f"🎯 Generating destination suggestions for user {user_id}")
        print(f"   Mood: {request.mood}")
        print(f"   Interests: {', '.join(request.interests)}")
        
        request_dict = {
            "mood": request.mood,
            "interests": request.interests,
            "budget_range": request.budget_range,
            "duration_days": request.duration_days,  # FIXED: Removed typo
            "travel_style": request.travel_style,
            "season_preference": request.season_preference
        }
        
        result = await generate_destination_suggestions(
            GROQ_API_KEY,
            request_dict,
            TAVILY_API_KEY
        )
        
        print(f"✅ Generated {len(result.get('suggestions', []))} suggestions")
        return result
        
    except Exception as e:
        print(f"❌ Error generating suggestions: {e}")
        return {
            "suggestions": [
                {
                    "destination": "Kerala",
                    "reason": f"Great for {request.mood} experience",
                    "highlights": ["Backwaters", "Hill Stations", "Beaches"],
                    "best_time": "October to March",
                    "estimated_budget": f"₹{10000 * request.duration_days}-₹{18000 * request.duration_days}"
                }
            ]
        }

@app.post("/api/itineraries/{itinerary_id}/complete")
async def complete_trip(itinerary_id: int, completion: TripCompletionRequest, user_id: int = Depends(get_current_user_id)):
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    
    try:
        cursor.execute("SELECT * FROM itineraries WHERE id = %s", (itinerary_id,))
        itinerary = cursor.fetchone()
        
        if not itinerary:
            raise HTTPException(status_code=404, detail="Itinerary not found")
        
        cursor.execute(
            "UPDATE itineraries SET status = 'completed', completed_at = CURRENT_TIMESTAMP WHERE id = %s",
            (itinerary_id,)
        )
        
        cursor.execute('''
            INSERT INTO travel_history 
            (user_id, itinerary_id, destination, travel_dates, rating, review, photos) 
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        ''', (
            user_id,
            itinerary_id,
            itinerary['destination'],
            itinerary['travel_dates'],
            completion.rating,
            completion.review,
            json.dumps(completion.photos) if completion.photos else None
        ))
        
        return {"message": "Trip completed successfully!", "status": "completed"}
    finally:
        conn.close()

@app.get("/api/travel-history")
async def get_travel_history(user_id: int = Depends(get_current_user_id)):
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    
    try:
        cursor.execute('''
            SELECT th.*, i.title, i.duration_days 
            FROM travel_history th
            JOIN itineraries i ON th.itinerary_id = i.id
            WHERE th.user_id = %s
            ORDER BY th.completed_at DESC
        ''', (user_id,))
        
        history = []
        for row in cursor.fetchall():
            history_item = dict(row)
            if history_item['photos']:
                history_item['photos'] = json.loads(history_item['photos'])
            history.append(history_item)
        
        return history
    finally:
        conn.close()


if __name__ == "__main__":
    print("🚀 Starting Smart Travel Planner with LangGraph...")
    print("📊 Database: PostgreSQL")
    print("🤖 AI: Groq LLaMA 3.1 70B with LangGraph")
    print("🔍 Search: " + ("Tavily enabled" if TAVILY_API_KEY else "LLM-based search"))
    print("\n💡 TIP: Get a free Tavily API key from https://tavily.com for better location search")
    print("   Add it to TAVILY_API_KEY variable in the code\n")
    uvicorn.run("postgresql_main:app", host="127.0.0.1", port=8000, reload=True)