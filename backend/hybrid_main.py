"""
Smart Travel Planner with Hybrid Database Support
Automatically switches between PostgreSQL and SQLite based on availability
"""

from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import json
import hashlib
import uvicorn
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
import os

# Try PostgreSQL first, fallback to SQLite
USE_POSTGRESQL = False
try:
    import psycopg2
    import psycopg2.extras
    
    # Test PostgreSQL connection
    test_conn = psycopg2.connect(
        host='localhost',
        database='smart_travel_planner',
        user='postgres',
        password='1234',
        port=5433
    )
    test_conn.close()
    USE_POSTGRESQL = True
    print("✅ Using PostgreSQL database")
except Exception as e:
    print(f"⚠️  PostgreSQL not available ({e}), falling back to SQLite")
    import sqlite3

# Database configuration
if USE_POSTGRESQL:
    DATABASE_CONFIG = {
        'host': 'localhost',
        'database': 'smart_travel_planner',
        'user': 'postgres',
        'password': '1234',
        'port': 5433
    }
else:
    DATABASE_PATH = "travel_planner.db"

# Initialize FastAPI app
app = FastAPI(title="Smart Travel Planner API", version="2.0.0")

# Security
security = HTTPBearer()

# Simple session storage (in production, use Redis or database)
user_sessions = {}

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174", "http://localhost:5175", "http://127.0.0.1:5173", "http://127.0.0.1:5174", "http://127.0.0.1:5175"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Groq AI
AI_ENABLED = False
groq_llm = None

try:
    groq_api_key = os.getenv("GROQ_API_KEY", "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")
    if groq_api_key and groq_api_key != "your_groq_api_key_here":
        groq_llm = ChatGroq(
            groq_api_key=groq_api_key,
            model_name="llama-3.1-70b-versatile",
            temperature=0.7,
            max_tokens=4000
        )
        AI_ENABLED = True
        print("✅ Groq AI initialized successfully")
    else:
        print("⚠️  Groq API key not found, using fallback responses")
except Exception as e:
    print(f"⚠️  Groq AI initialization failed: {e}")

# Database connection functions
def get_db_connection():
    """Get database connection (PostgreSQL or SQLite)"""
    if USE_POSTGRESQL:
        try:
            conn = psycopg2.connect(**DATABASE_CONFIG)
            conn.autocommit = True
            return conn
        except Exception as e:
            print(f"PostgreSQL connection error: {e}")
            raise HTTPException(status_code=500, detail="Database connection failed")
    else:
        try:
            conn = sqlite3.connect(DATABASE_PATH)
            conn.row_factory = sqlite3.Row
            return conn
        except Exception as e:
            print(f"SQLite connection error: {e}")
            raise HTTPException(status_code=500, detail="Database connection failed")

def init_sqlite_db():
    """Initialize SQLite database with tables"""
    if not USE_POSTGRESQL:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        # Create tables
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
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
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS travel_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                itinerary_id INTEGER,
                destination TEXT NOT NULL,
                travel_dates TEXT,
                rating INTEGER CHECK (rating >= 1 AND rating <= 5),
                review TEXT,
                photos TEXT,
                completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id),
                FOREIGN KEY (itinerary_id) REFERENCES itineraries (id)
            )
        ''')
        
        conn.commit()
        conn.close()
        print("✅ SQLite database initialized")

# Initialize database
if not USE_POSTGRESQL:
    init_sqlite_db()

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def get_current_user_id(authorization: str = Header(None)) -> int:
    """Get current user ID from session"""
    if not authorization or not authorization.startswith('Bearer '):
        return 1  # Default user for testing
    
    token = authorization.replace('Bearer ', '')
    user_id = user_sessions.get(token)
    if not user_id:
        return 1  # Default user for testing
    
    return user_id

def create_user_session(user_id: int) -> str:
    """Create a simple session token"""
    import secrets
    token = secrets.token_urlsafe(32)
    user_sessions[token] = user_id
    return token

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
    number_of_travelers: int
    interests: List[str]
    travel_dates: Optional[str] = None
    start_date: Optional[str] = None

class TripSuggestionRequest(BaseModel):
    mood: str
    interests: List[str]
    budget_range: str
    duration_days: int
    travel_style: str
    season_preference: str

class TripCompletionRequest(BaseModel):
    rating: int
    review: str
    photos: List[str] = []

# API Routes
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        conn = get_db_connection()
        conn.close()
        db_status = "PostgreSQL Connected" if USE_POSTGRESQL else "SQLite Connected"
    except Exception as e:
        db_status = f"Database Error: {str(e)}"
    
    return {
        "status": "healthy",
        "message": f"Smart Travel Planner API with {'PostgreSQL' if USE_POSTGRESQL else 'SQLite'} & AI",
        "ai_enabled": AI_ENABLED,
        "database": db_status
    }

@app.post("/api/auth/register")
async def register_user(user: UserCreate):
    conn = get_db_connection()
    
    try:
        if USE_POSTGRESQL:
            cursor = conn.cursor()
            # Check if user already exists
            cursor.execute("SELECT id FROM users WHERE email = %s", (user.email,))
            if cursor.fetchone():
                raise HTTPException(status_code=400, detail="Email already registered")
            
            # Create new user
            password_hash = hash_password(user.password)
            cursor.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s) RETURNING id",
                (user.name, user.email, password_hash)
            )
            user_id = cursor.fetchone()[0]
        else:
            cursor = conn.cursor()
            # Check if user already exists
            cursor.execute("SELECT id FROM users WHERE email = ?", (user.email,))
            if cursor.fetchone():
                raise HTTPException(status_code=400, detail="Email already registered")
            
            # Create new user
            password_hash = hash_password(user.password)
            cursor.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                (user.name, user.email, password_hash)
            )
            user_id = cursor.lastrowid
            conn.commit()
        
        return {"message": "User created successfully", "user_id": user_id}
    
    finally:
        conn.close()

@app.post("/api/auth/login")
async def login_user(credentials: UserLogin):
    conn = get_db_connection()
    
    try:
        password_hash = hash_password(credentials.password)
        
        if USE_POSTGRESQL:
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cursor.execute(
                "SELECT id, name, email FROM users WHERE email = %s AND password_hash = %s",
                (credentials.email, password_hash)
            )
        else:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, name, email FROM users WHERE email = ? AND password_hash = ?",
                (credentials.email, password_hash)
            )
        
        user = cursor.fetchone()
        
        if not user:
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        # Create session token
        user_dict = dict(user) if USE_POSTGRESQL else {"id": user[0], "name": user[1], "email": user[2]}
        token = create_user_session(user_dict['id'])
        
        return {
            "message": "Login successful",
            "user": user_dict,
            "token": token
        }
    
    finally:
        conn.close()

@app.get("/api/itineraries")
async def get_itineraries(user_id: int = Depends(get_current_user_id)):
    """Get user's itineraries"""
    conn = get_db_connection()
    
    try:
        if USE_POSTGRESQL:
            cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cursor.execute('''
                SELECT id, title, destination, duration_days, budget_range, 
                       number_of_travelers, status, created_at,
                       itinerary_data::json->'budget_breakdown'->>'total' as total_budget
                FROM itineraries 
                WHERE user_id = %s
                ORDER BY created_at DESC
            ''', (user_id,))
        else:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, title, destination, duration_days, budget_range, 
                       number_of_travelers, status, created_at,
                       json_extract(itinerary_data, '$.budget_breakdown.total') as total_budget
                FROM itineraries 
                WHERE user_id = ?
                ORDER BY created_at DESC
            ''', (user_id,))
        
        itineraries = []
        for row in cursor.fetchall():
            if USE_POSTGRESQL:
                itinerary = dict(row)
            else:
                itinerary = {
                    "id": row[0],
                    "title": row[1],
                    "destination": row[2],
                    "duration_days": row[3],
                    "budget_range": row[4],
                    "number_of_travelers": row[5],
                    "status": row[6],
                    "created_at": row[7],
                    "total_budget": row[8]
                }
            
            itinerary['total_budget'] = float(itinerary['total_budget']) if itinerary['total_budget'] else 0
            itineraries.append(itinerary)
        
        return itineraries
    
    finally:
        conn.close()

# Simple fallback itinerary for testing
@app.post("/api/itineraries/generate")
async def create_itinerary(request: ItineraryCreate, user_id: int = Depends(get_current_user_id)):
    """Generate and save new itinerary"""
    
    # Simple fallback itinerary
    itinerary_data = {
        "title": f"Amazing {request.duration_days}-Day Trip to {request.destination}",
        "destination": request.destination,
        "duration_days": request.duration_days,
        "budget_range": request.budget_range,
        "number_of_travelers": request.number_of_travelers,
        "interests": request.interests,
        "status": "planned",
        "days": [
            {
                "day_number": i + 1,
                "theme": f"Day {i + 1} - Explore {request.destination}",
                "activities": [
                    {
                        "name": f"Visit Local Attractions",
                        "description": f"Explore the best of {request.destination}",
                        "category": "sightseeing",
                        "location": request.destination,
                        "estimated_cost": 1000,
                        "duration_hours": 4,
                        "time_slot": "morning",
                        "start_time": "09:00",
                        "end_time": "13:00"
                    }
                ]
            } for i in range(request.duration_days)
        ],
        "budget_breakdown": {
            "activities": 5000 * request.duration_days,
            "accommodation": 3000 * request.duration_days,
            "food": 2000 * request.duration_days,
            "transportation": 1000 * request.duration_days,
            "total": 11000 * request.duration_days
        },
        "hotels": [
            {
                "name": f"Best Hotel in {request.destination}",
                "description": "Comfortable accommodation",
                "location": request.destination,
                "rating": 4.5,
                "price_per_night": 3000,
                "amenities": ["WiFi", "Breakfast", "Pool"]
            }
        ],
        "travel_tips": [
            {
                "category": "general",
                "title": "Best Time to Visit",
                "content": f"Plan your visit to {request.destination} during the best season"
            }
        ]
    }
    
    # Save to database
    conn = get_db_connection()
    
    try:
        if USE_POSTGRESQL:
            cursor = conn.cursor()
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
        else:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO itineraries 
                (user_id, title, destination, duration_days, budget_range, number_of_travelers, 
                 interests, travel_dates, start_date, itinerary_data, status) 
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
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
            itinerary_id = cursor.lastrowid
            conn.commit()
        
        itinerary_data['id'] = itinerary_id
        
        return itinerary_data
    
    finally:
        conn.close()

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
