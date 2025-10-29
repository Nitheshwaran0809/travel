# PostgreSQL Setup Instructions

## Prerequisites
1. Install PostgreSQL on your system
2. Make sure PostgreSQL service is running
3. Know your PostgreSQL username and password

## Step 1: Open psql Shell
```bash
# Windows
psql -U postgres

# Or if you have a different username
psql -U your_username
```

## Step 2: Execute Database Setup
```sql
-- Copy and paste the entire content of postgresql_setup.sql
-- Or run the file directly:
\i C:/Users/user1/Desktop/travel/backend/postgresql_setup.sql
```

## Step 3: Update Database Configuration
Edit `postgresql_main.py` and update the DATABASE_CONFIG:

```python
DATABASE_CONFIG = {
    'host': 'localhost',
    'database': 'smart_travel_planner',
    'user': 'your_postgres_username',     # Change this
    'password': 'your_postgres_password', # Change this
    'port': 5432
}
```

## Step 4: Install Python Dependencies
```bash
pip install psycopg2-binary
# or
pip install psycopg2
```

## Step 5: Run the PostgreSQL Backend
```bash
cd backend
python postgresql_main.py
```

## Step 6: Verify Setup
- Backend should start at: http://127.0.0.1:8000
- Check health endpoint: http://127.0.0.1:8000/health
- Database should show "PostgreSQL" in the response

## Commands to Execute in psql Shell:

```sql
-- Create database
CREATE DATABASE smart_travel_planner;

-- Connect to database
\c smart_travel_planner;

-- Create all tables (copy from postgresql_setup.sql)
-- ... (all the CREATE TABLE statements)

-- Verify tables created
\dt

-- Check table structures
\d users
\d itineraries
\d travel_history

-- Insert sample data if needed
INSERT INTO users (name, email, password_hash) VALUES 
('Test User', 'test@example.com', 'hashed_password_123');
```

## Troubleshooting:
1. **Connection Error**: Check PostgreSQL service is running
2. **Permission Error**: Make sure user has CREATE DATABASE privileges
3. **Module Error**: Install psycopg2-binary: `pip install psycopg2-binary`
