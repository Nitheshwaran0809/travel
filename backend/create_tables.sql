-- Smart Travel Planner Database Schema
-- Run these commands in pgAdmin Query Tool

-- Create Users table
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE
);

-- Create index on email for faster lookups
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);

-- Create Itineraries table
CREATE TABLE IF NOT EXISTS itineraries (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(200) NOT NULL,
    destination VARCHAR(200) NOT NULL,
    start_date TIMESTAMP,
    end_date TIMESTAMP,
    duration_days INTEGER NOT NULL,
    budget_range VARCHAR(50) NOT NULL,
    budget_amount FLOAT,
    interests JSONB NOT NULL,
    number_of_travelers INTEGER DEFAULT 1,
    travel_dates VARCHAR(100),
    status VARCHAR(20) DEFAULT 'draft',
    ai_generated BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE
);

-- Create Itinerary Days table
CREATE TABLE IF NOT EXISTS itinerary_days (
    id SERIAL PRIMARY KEY,
    itinerary_id INTEGER NOT NULL REFERENCES itineraries(id) ON DELETE CASCADE,
    day_number INTEGER NOT NULL,
    date TIMESTAMP,
    theme VARCHAR(100),
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE
);

-- Create Activities table
CREATE TABLE IF NOT EXISTS activities (
    id SERIAL PRIMARY KEY,
    day_id INTEGER NOT NULL REFERENCES itinerary_days(id) ON DELETE CASCADE,
    name VARCHAR(200) NOT NULL,
    description TEXT,
    category VARCHAR(50),
    location VARCHAR(200),
    estimated_cost FLOAT,
    duration_hours FLOAT,
    time_slot VARCHAR(20),
    start_time VARCHAR(10),
    end_time VARCHAR(10),
    priority INTEGER DEFAULT 1,
    booking_required BOOLEAN DEFAULT FALSE,
    booking_url VARCHAR(500),
    tips TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE
);

-- Create Hotels table
CREATE TABLE IF NOT EXISTS hotels (
    id SERIAL PRIMARY KEY,
    itinerary_id INTEGER NOT NULL REFERENCES itineraries(id) ON DELETE CASCADE,
    name VARCHAR(200) NOT NULL,
    description TEXT,
    location VARCHAR(200),
    price_range VARCHAR(50),
    price_per_night FLOAT,
    rating FLOAT,
    amenities JSONB,
    booking_url VARCHAR(500),
    image_url VARCHAR(500),
    recommended_for VARCHAR(100),
    distance_from_center FLOAT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE
);

-- Create Travel Tips table
CREATE TABLE IF NOT EXISTS travel_tips (
    id SERIAL PRIMARY KEY,
    destination VARCHAR(200) NOT NULL,
    category VARCHAR(50) NOT NULL,
    title VARCHAR(200) NOT NULL,
    content TEXT NOT NULL,
    priority INTEGER DEFAULT 1,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE
);

-- Create index on destination for faster lookups
CREATE INDEX IF NOT EXISTS idx_travel_tips_destination ON travel_tips(destination);

-- Insert sample users (chandra and nitheshwaran)
INSERT INTO users (name, email, hashed_password) VALUES 
('chandra', 'chandra@example.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj/SJx/6yvgO'),
('nitheshwaran', 'nitheshwaran@example.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj/SJx/6yvgO')
ON CONFLICT (email) DO NOTHING;

-- Verify tables were created
SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' ORDER BY table_name;

-- Check users
SELECT id, name, email, created_at FROM users ORDER BY created_at;
