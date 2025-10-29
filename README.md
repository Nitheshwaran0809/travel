# Smart Travel Planner

An AI-powered travel planner that generates personalized trip itineraries using LangGraph and Groq.

## Features

- 🤖 AI-powered itinerary generation using LangGraph + Groq
- 📅 Day-wise detailed planning with activities and recommendations
- 🏨 Hotel suggestions based on budget and preferences
- 💰 Budget optimization and cost breakdown
- 📄 PDF export for itineraries
- 💾 Save and manage multiple trip plans
- 📱 Responsive design for all devices

## Tech Stack

- **Frontend**: React + Vite + TypeScript
- **Backend**: FastAPI + Python
- **Database**: PostgreSQL + SQLAlchemy
- **AI Engine**: LangGraph + Groq API
- **PDF Generation**: ReportLab

## Project Structure

```
travel/
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── api/            # API routes
│   │   ├── core/           # Core configuration
│   │   ├── db/             # Database models and connection
│   │   ├── services/       # Business logic
│   │   └── utils/          # Utility functions
│   ├── requirements.txt
│   └── main.py
├── frontend/               # React frontend
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── pages/          # Page components
│   │   ├── services/       # API services
│   │   ├── types/          # TypeScript types
│   │   └── utils/          # Utility functions
│   ├── package.json
│   └── vite.config.ts
├── .env.example
└── README.md
```

## Setup Instructions

### Prerequisites

- Python 3.8+
- Node.js 16+
- PostgreSQL 12+

### Backend Setup

1. Navigate to backend directory:
   ```bash
   cd backend
   ```

2. Create virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up environment variables:
   ```bash
   cp ../.env.example .env
   # Edit .env with your configuration
   ```

5. Run the backend:
   ```bash
   uvicorn main:app --reload
   ```

### Frontend Setup

1. Navigate to frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Start development server:
   ```bash
   npm run dev
   ```

### Database Setup

1. Create PostgreSQL database named 'travel'
2. Update database URL in .env file
3. Run migrations (automatically handled by SQLAlchemy)

## API Documentation

Once the backend is running, visit `http://localhost:8000/docs` for interactive API documentation.

## Environment Variables

See `.env.example` for required environment variables.

## License

MIT License
