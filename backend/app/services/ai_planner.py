"""
AI Travel Planner
Uses Groq API for intelligent itinerary generation
"""

from typing import Dict, List, Any, Optional
from langchain_groq import ChatGroq
import json
import asyncio
from datetime import datetime, timedelta
from app.core.config import settings
from app.db.schemas import AIItineraryRequest


class AITravelPlanner:
    """AI-powered travel planner using Groq"""
    
    def __init__(self):
        self.llm = ChatGroq(
            groq_api_key=settings.GROQ_API_KEY,
            model_name="llama-3.1-70b-versatile",
            temperature=0.7,
            max_tokens=4000
        )
    
    async def generate_itinerary(self, request: AIItineraryRequest) -> Dict[str, Any]:
        """Generate a complete travel itinerary"""
        
        try:
            # Create a comprehensive prompt for itinerary generation
            prompt = f"""
            Create a detailed {request.duration_days}-day travel itinerary for {request.destination}.
            
            Trip Details:
            - Destination: {request.destination}
            - Duration: {request.duration_days} days
            - Budget: {request.budget_range}
            - Travelers: {request.number_of_travelers}
            - Interests: {', '.join(request.interests)}
            
            Please provide a complete itinerary with:
            1. Daily activities with specific times
            2. Restaurant recommendations for meals
            3. Hotel suggestions
            4. Transportation tips
            5. Estimated costs
            6. Local tips and cultural insights
            
            Format the response as a structured itinerary with clear day-by-day breakdown.
            """
            
            from langchain_core.messages import HumanMessage, SystemMessage
            
            messages = [
                SystemMessage(content="You are an expert travel planner with extensive knowledge of global destinations. Create detailed, practical itineraries."),
                HumanMessage(content=prompt)
            ]
            
            response = await self.llm.ainvoke(messages)
            
            # Return a structured response
            return {
                "destination": request.destination,
                "duration_days": request.duration_days,
                "budget_range": request.budget_range,
                "generated_content": response.content,
                "status": "success"
            }
            
        except Exception as e:
            return {
                "destination": request.destination,
                "duration_days": request.duration_days,
                "error": f"Failed to generate itinerary: {str(e)}",
                "status": "error"
            }


# Create global instance
ai_planner = AITravelPlanner()
