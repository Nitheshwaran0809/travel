"""
Itinerary service for managing travel plans
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_
from fastapi import HTTPException, status
from datetime import datetime, timedelta

from app.db.models import Itinerary, ItineraryDay, Activity, Hotel, User
from app.db.schemas import (
    ItineraryCreate, ItineraryUpdate, ItineraryResponse,
    AIItineraryRequest, ActivityCreate, HotelCreate
)
from app.services.ai_planner import ai_planner


class ItineraryService:
    """Service for managing itineraries"""
    
    @staticmethod
    def create_itinerary(db: Session, itinerary: ItineraryCreate, user_id: int) -> Itinerary:
        """Create a new itinerary"""
        db_itinerary = Itinerary(
            user_id=user_id,
            title=itinerary.title,
            destination=itinerary.destination,
            start_date=itinerary.start_date,
            end_date=itinerary.end_date,
            duration_days=itinerary.duration_days,
            budget_range=itinerary.budget_range,
            budget_amount=itinerary.budget_amount,
            interests=itinerary.interests,
            number_of_travelers=itinerary.number_of_travelers,
            travel_dates=itinerary.travel_dates,
            ai_generated=False
        )
        
        db.add(db_itinerary)
        db.commit()
        db.refresh(db_itinerary)
        return db_itinerary
    
    @staticmethod
    async def generate_ai_itinerary(db: Session, request: AIItineraryRequest, user_id: int) -> Itinerary:
        """Generate an AI-powered itinerary"""
        try:
            # Generate itinerary using AI
            ai_result = await ai_planner.generate_itinerary(request)
            
            # Create the main itinerary
            title = f"AI Trip to {request.destination}"
            db_itinerary = Itinerary(
                user_id=user_id,
                title=title,
                destination=request.destination,
                duration_days=request.duration_days,
                budget_range=request.budget_range,
                budget_amount=request.budget_amount,
                interests=request.interests,
                number_of_travelers=request.number_of_travelers,
                travel_dates=request.travel_dates,
                ai_generated=True,
                status="completed"
            )
            
            db.add(db_itinerary)
            db.commit()
            db.refresh(db_itinerary)
            
            # Create itinerary days and activities
            for day_data in ai_result.get('days', []):
                db_day = ItineraryDay(
                    itinerary_id=db_itinerary.id,
                    day_number=day_data.get('day_number', 1),
                    theme=day_data.get('theme'),
                    notes=day_data.get('notes')
                )
                
                db.add(db_day)
                db.commit()
                db.refresh(db_day)
                
                # Add activities for this day
                for activity_data in day_data.get('activities', []):
                    db_activity = Activity(
                        day_id=db_day.id,
                        name=activity_data.get('name', 'Unnamed Activity'),
                        description=activity_data.get('description'),
                        category=activity_data.get('category'),
                        location=activity_data.get('location'),
                        estimated_cost=activity_data.get('estimated_cost'),
                        duration_hours=activity_data.get('duration_hours'),
                        time_slot=activity_data.get('time_slot'),
                        start_time=activity_data.get('start_time'),
                        end_time=activity_data.get('end_time'),
                        priority=activity_data.get('priority', 1),
                        booking_required=activity_data.get('booking_required', False),
                        booking_url=activity_data.get('booking_url'),
                        tips=activity_data.get('tips')
                    )
                    
                    db.add(db_activity)
            
            # Create hotel recommendations
            for hotel_data in ai_result.get('hotels', []):
                db_hotel = Hotel(
                    itinerary_id=db_itinerary.id,
                    name=hotel_data.get('name', 'Recommended Hotel'),
                    description=hotel_data.get('description'),
                    location=hotel_data.get('location'),
                    price_range=hotel_data.get('price_range'),
                    price_per_night=hotel_data.get('price_per_night'),
                    rating=hotel_data.get('rating'),
                    amenities=hotel_data.get('amenities', []),
                    booking_url=hotel_data.get('booking_url'),
                    recommended_for=hotel_data.get('recommended_for'),
                    distance_from_center=hotel_data.get('distance_from_center')
                )
                
                db.add(db_hotel)
            
            db.commit()
            db.refresh(db_itinerary)
            
            return db_itinerary
            
        except Exception as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to generate AI itinerary: {str(e)}"
            )
    
    @staticmethod
    def get_user_itineraries(db: Session, user_id: int, skip: int = 0, limit: int = 100) -> List[Itinerary]:
        """Get all itineraries for a user"""
        return db.query(Itinerary).filter(
            Itinerary.user_id == user_id
        ).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_itinerary(db: Session, itinerary_id: int, user_id: int) -> Optional[Itinerary]:
        """Get a specific itinerary"""
        return db.query(Itinerary).filter(
            and_(Itinerary.id == itinerary_id, Itinerary.user_id == user_id)
        ).first()
    
    @staticmethod
    def update_itinerary(db: Session, itinerary_id: int, user_id: int, itinerary_update: ItineraryUpdate) -> Optional[Itinerary]:
        """Update an itinerary"""
        db_itinerary = db.query(Itinerary).filter(
            and_(Itinerary.id == itinerary_id, Itinerary.user_id == user_id)
        ).first()
        
        if not db_itinerary:
            return None
        
        # Update fields
        update_data = itinerary_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_itinerary, field, value)
        
        db.commit()
        db.refresh(db_itinerary)
        return db_itinerary
    
    @staticmethod
    def delete_itinerary(db: Session, itinerary_id: int, user_id: int) -> bool:
        """Delete an itinerary"""
        db_itinerary = db.query(Itinerary).filter(
            and_(Itinerary.id == itinerary_id, Itinerary.user_id == user_id)
        ).first()
        
        if not db_itinerary:
            return False
        
        db.delete(db_itinerary)
        db.commit()
        return True
    
    @staticmethod
    def add_activity_to_day(db: Session, day_id: int, activity: ActivityCreate, user_id: int) -> Optional[Activity]:
        """Add an activity to a specific day"""
        # Verify the day belongs to the user
        db_day = db.query(ItineraryDay).join(Itinerary).filter(
            and_(ItineraryDay.id == day_id, Itinerary.user_id == user_id)
        ).first()
        
        if not db_day:
            return None
        
        db_activity = Activity(
            day_id=day_id,
            **activity.dict()
        )
        
        db.add(db_activity)
        db.commit()
        db.refresh(db_activity)
        return db_activity
    
    @staticmethod
    def update_activity(db: Session, activity_id: int, activity_update: Dict[str, Any], user_id: int) -> Optional[Activity]:
        """Update an activity"""
        db_activity = db.query(Activity).join(ItineraryDay).join(Itinerary).filter(
            and_(Activity.id == activity_id, Itinerary.user_id == user_id)
        ).first()
        
        if not db_activity:
            return None
        
        # Update fields
        for field, value in activity_update.items():
            if hasattr(db_activity, field):
                setattr(db_activity, field, value)
        
        db.commit()
        db.refresh(db_activity)
        return db_activity
    
    @staticmethod
    def delete_activity(db: Session, activity_id: int, user_id: int) -> bool:
        """Delete an activity"""
        db_activity = db.query(Activity).join(ItineraryDay).join(Itinerary).filter(
            and_(Activity.id == activity_id, Itinerary.user_id == user_id)
        ).first()
        
        if not db_activity:
            return False
        
        db.delete(db_activity)
        db.commit()
        return True
    
    @staticmethod
    def add_hotel_to_itinerary(db: Session, itinerary_id: int, hotel: HotelCreate, user_id: int) -> Optional[Hotel]:
        """Add a hotel to an itinerary"""
        # Verify the itinerary belongs to the user
        db_itinerary = db.query(Itinerary).filter(
            and_(Itinerary.id == itinerary_id, Itinerary.user_id == user_id)
        ).first()
        
        if not db_itinerary:
            return None
        
        db_hotel = Hotel(
            itinerary_id=itinerary_id,
            **hotel.dict()
        )
        
        db.add(db_hotel)
        db.commit()
        db.refresh(db_hotel)
        return db_hotel
    
    @staticmethod
    async def regenerate_day(db: Session, day_id: int, user_id: int) -> Optional[ItineraryDay]:
        """Regenerate activities for a specific day using AI"""
        # Get the day and its itinerary
        db_day = db.query(ItineraryDay).join(Itinerary).filter(
            and_(ItineraryDay.id == day_id, Itinerary.user_id == user_id)
        ).first()
        
        if not db_day:
            return None
        
        itinerary = db_day.itinerary
        
        try:
            # Create AI request for single day
            ai_request = AIItineraryRequest(
                destination=itinerary.destination,
                duration_days=1,  # Single day
                budget_range=itinerary.budget_range,
                budget_amount=itinerary.budget_amount,
                interests=itinerary.interests,
                number_of_travelers=itinerary.number_of_travelers,
                travel_dates=itinerary.travel_dates
            )
            
            # Generate new activities
            ai_result = await ai_planner.generate_itinerary(ai_request)
            
            # Delete existing activities
            db.query(Activity).filter(Activity.day_id == day_id).delete()
            
            # Add new activities
            if ai_result.get('days') and len(ai_result['days']) > 0:
                day_data = ai_result['days'][0]
                
                for activity_data in day_data.get('activities', []):
                    db_activity = Activity(
                        day_id=day_id,
                        name=activity_data.get('name', 'Unnamed Activity'),
                        description=activity_data.get('description'),
                        category=activity_data.get('category'),
                        location=activity_data.get('location'),
                        estimated_cost=activity_data.get('estimated_cost'),
                        duration_hours=activity_data.get('duration_hours'),
                        time_slot=activity_data.get('time_slot'),
                        start_time=activity_data.get('start_time'),
                        end_time=activity_data.get('end_time'),
                        priority=activity_data.get('priority', 1),
                        booking_required=activity_data.get('booking_required', False),
                        booking_url=activity_data.get('booking_url'),
                        tips=activity_data.get('tips')
                    )
                    
                    db.add(db_activity)
            
            db.commit()
            db.refresh(db_day)
            
            return db_day
            
        except Exception as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to regenerate day: {str(e)}"
            )


# Global instance
itinerary_service = ItineraryService()
