-- Smart Travel Planner PostgreSQL Database Setup
-- Execute these commands in psql shell

-- Create database
CREATE DATABASE smart_travel_planner;

-- Connect to the database
\c smart_travel_planner;

-- Create users table
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create itineraries table
CREATE TABLE itineraries (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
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
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create travel_history table
CREATE TABLE travel_history (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    itinerary_id INTEGER REFERENCES itineraries(id),
    destination TEXT NOT NULL,
    travel_dates TEXT,
    rating INTEGER CHECK (rating >= 1 AND rating <= 5),
    review TEXT,
    photos TEXT,
    completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better performance
CREATE INDEX idx_itineraries_user_id ON itineraries(user_id);
CREATE INDEX idx_itineraries_status ON itineraries(status);
CREATE INDEX idx_travel_history_user_id ON travel_history(user_id);
CREATE INDEX idx_travel_history_rating ON travel_history(rating);

-- Insert sample users
INSERT INTO users (name, email, password_hash) VALUES 
('John Doe', 'john@example.com', 'hashed_password_123'),
('Jane Smith', 'jane@example.com', 'hashed_password_456'),
('Travel Enthusiast', 'traveler@example.com', 'hashed_password_789');

-- Grant permissions (adjust as needed)
-- GRANT ALL PRIVILEGES ON DATABASE smart_travel_planner TO your_username;
-- GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO your_username;
-- GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO your_username;

-- Display created tables
\dt

-- Show table structures
\d users
\d itineraries
\d travel_history

-- Sample queries to verify setup
SELECT 'Database setup completed successfully!' as status;
SELECT COUNT(*) as user_count FROM users;
