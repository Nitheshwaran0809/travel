"""
SQLAlchemy models for the Smart Travel Planner
"""

from sqlalchemy import Column, Integer, String, DateTime, Text, JSON, ForeignKey, Float, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.database import Base


class User(Base):
    """User model"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    itineraries = relationship("Itinerary", back_populates="user", cascade="all, delete-orphan")


class Itinerary(Base):
    """Itinerary model"""
    __tablename__ = "itineraries"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(200), nullable=False)
    destination = Column(String(200), nullable=False)
    start_date = Column(DateTime, nullable=True)
    end_date = Column(DateTime, nullable=True)
    duration_days = Column(Integer, nullable=False)
    budget_range = Column(String(50), nullable=False)  # low/medium/high or specific amount
    budget_amount = Column(Float, nullable=True)
    interests = Column(JSON, nullable=False)  # List of interests
    number_of_travelers = Column(Integer, default=1)
    travel_dates = Column(String(100), nullable=True)
    status = Column(String(20), default="draft")  # draft, completed, archived
    ai_generated = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="itineraries")
    days = relationship("ItineraryDay", back_populates="itinerary", cascade="all, delete-orphan")
    hotels = relationship("Hotel", back_populates="itinerary", cascade="all, delete-orphan")


class ItineraryDay(Base):
    """Itinerary day model"""
    __tablename__ = "itinerary_days"
    
    id = Column(Integer, primary_key=True, index=True)
    itinerary_id = Column(Integer, ForeignKey("itineraries.id"), nullable=False)
    day_number = Column(Integer, nullable=False)
    date = Column(DateTime, nullable=True)
    theme = Column(String(100), nullable=True)  # e.g., "Cultural Exploration", "Adventure Day"
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    itinerary = relationship("Itinerary", back_populates="days")
    activities = relationship("Activity", back_populates="day", cascade="all, delete-orphan")


class Activity(Base):
    """Activity model"""
    __tablename__ = "activities"
    
    id = Column(Integer, primary_key=True, index=True)
    day_id = Column(Integer, ForeignKey("itinerary_days.id"), nullable=False)
    name = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String(50), nullable=True)  # sightseeing, food, adventure, etc.
    location = Column(String(200), nullable=True)
    estimated_cost = Column(Float, nullable=True)
    duration_hours = Column(Float, nullable=True)
    time_slot = Column(String(20), nullable=True)  # morning, afternoon, evening
    start_time = Column(String(10), nullable=True)  # HH:MM format
    end_time = Column(String(10), nullable=True)  # HH:MM format
    priority = Column(Integer, default=1)  # 1-5, 1 being highest priority
    booking_required = Column(Boolean, default=False)
    booking_url = Column(String(500), nullable=True)
    tips = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    day = relationship("ItineraryDay", back_populates="activities")


class Hotel(Base):
    """Hotel recommendation model"""
    __tablename__ = "hotels"
    
    id = Column(Integer, primary_key=True, index=True)
    itinerary_id = Column(Integer, ForeignKey("itineraries.id"), nullable=False)
    name = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    location = Column(String(200), nullable=True)
    price_range = Column(String(50), nullable=True)  # $, $$, $$$, $$$$
    price_per_night = Column(Float, nullable=True)
    rating = Column(Float, nullable=True)  # 1-5 stars
    amenities = Column(JSON, nullable=True)  # List of amenities
    booking_url = Column(String(500), nullable=True)
    image_url = Column(String(500), nullable=True)
    recommended_for = Column(String(100), nullable=True)  # budget, luxury, family, etc.
    distance_from_center = Column(Float, nullable=True)  # in km
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    itinerary = relationship("Itinerary", back_populates="hotels")


class TravelTip(Base):
    """Travel tips model"""
    __tablename__ = "travel_tips"
    
    id = Column(Integer, primary_key=True, index=True)
    destination = Column(String(200), nullable=False, index=True)
    category = Column(String(50), nullable=False)  # transportation, culture, safety, etc.
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    priority = Column(Integer, default=1)  # 1-5, 1 being most important
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
