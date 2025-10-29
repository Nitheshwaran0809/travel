"""
Pydantic schemas for API requests and responses
"""

from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


# Enums
class BudgetRange(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CUSTOM = "custom"


class TimeSlot(str, Enum):
    MORNING = "morning"
    AFTERNOON = "afternoon"
    EVENING = "evening"


class ItineraryStatus(str, Enum):
    DRAFT = "draft"
    COMPLETED = "completed"
    ARCHIVED = "archived"


# Base schemas
class UserBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr


class UserCreate(UserBase):
    password: str = Field(..., min_length=6)


class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


# Authentication schemas
class Token(BaseModel):
    access_token: str
    token_type: str
    user: Optional[UserResponse]
class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    email: Optional[str] = None


# Activity schemas
class ActivityBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    category: Optional[str] = None
    location: Optional[str] = None
    estimated_cost: Optional[float] = Field(None, ge=0)
    duration_hours: Optional[float] = Field(None, ge=0, le=24)
    time_slot: Optional[TimeSlot] = None
    start_time: Optional[str] = Field(None, pattern=r'^([0-1]?[0-9]|2[0-3]):[0-5][0-9]$')
    end_time: Optional[str] = Field(None, pattern=r'^([0-1]?[0-9]|2[0-3]):[0-5][0-9]$')
    priority: int = Field(1, ge=1, le=5)
    booking_required: bool = False
    booking_url: Optional[str] = None
    tips: Optional[str] = None


class ActivityCreate(ActivityBase):
    pass


class ActivityUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    category: Optional[str] = None
    location: Optional[str] = None
    estimated_cost: Optional[float] = Field(None, ge=0)
    duration_hours: Optional[float] = Field(None, ge=0, le=24)
    time_slot: Optional[TimeSlot] = None
    start_time: Optional[str] = Field(None, pattern=r'^([0-1]?[0-9]|2[0-3]):[0-5][0-9]$')
    end_time: Optional[str] = Field(None, pattern=r'^([0-1]?[0-9]|2[0-3]):[0-5][0-9]$')
    priority: Optional[int] = Field(None, ge=1, le=5)
    booking_required: Optional[bool] = None
    booking_url: Optional[str] = None
    tips: Optional[str] = None


class ActivityResponse(ActivityBase):
    id: int
    day_id: int
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True


# Hotel schemas
class HotelBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    location: Optional[str] = None
    price_range: Optional[str] = None
    price_per_night: Optional[float] = Field(None, ge=0)
    rating: Optional[float] = Field(None, ge=0, le=5)
    amenities: Optional[List[str]] = None
    booking_url: Optional[str] = None
    image_url: Optional[str] = None
    recommended_for: Optional[str] = None
    distance_from_center: Optional[float] = Field(None, ge=0)


class HotelCreate(HotelBase):
    pass


class HotelResponse(HotelBase):
    id: int
    itinerary_id: int
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True


# Itinerary Day schemas
class ItineraryDayBase(BaseModel):
    day_number: int = Field(..., ge=1)
    date: Optional[datetime] = None
    theme: Optional[str] = None
    notes: Optional[str] = None


class ItineraryDayCreate(ItineraryDayBase):
    activities: Optional[List[ActivityCreate]] = []


class ItineraryDayUpdate(BaseModel):
    theme: Optional[str] = None
    notes: Optional[str] = None


class ItineraryDayResponse(ItineraryDayBase):
    id: int
    itinerary_id: int
    activities: List[ActivityResponse] = []
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True


# Itinerary schemas
class ItineraryBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    destination: str = Field(..., min_length=1, max_length=200)
    duration_days: int = Field(..., ge=1, le=30)
    budget_range: BudgetRange
    budget_amount: Optional[float] = Field(None, ge=0)
    interests: List[str] = Field(..., min_items=1)
    number_of_travelers: int = Field(1, ge=1, le=20)
    travel_dates: Optional[str] = None


class ItineraryCreate(ItineraryBase):
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None


class ItineraryUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    destination: Optional[str] = Field(None, min_length=1, max_length=200)
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    duration_days: Optional[int] = Field(None, ge=1, le=30)
    budget_range: Optional[BudgetRange] = None
    budget_amount: Optional[float] = Field(None, ge=0)
    interests: Optional[List[str]] = None
    number_of_travelers: Optional[int] = Field(None, ge=1, le=20)
    travel_dates: Optional[str] = None
    status: Optional[ItineraryStatus] = None


class ItineraryResponse(ItineraryBase):
    id: int
    user_id: int
    start_date: Optional[datetime]
    end_date: Optional[datetime]
    status: ItineraryStatus
    ai_generated: bool
    days: List[ItineraryDayResponse] = []
    hotels: List[HotelResponse] = []
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True


# AI Generation Request
class AIItineraryRequest(BaseModel):
    destination: str = Field(..., min_length=1, max_length=200)
    duration_days: int = Field(..., ge=1, le=30)
    budget_range: BudgetRange
    budget_amount: Optional[float] = Field(None, ge=0)
    interests: List[str] = Field(..., min_items=1)
    number_of_travelers: int = Field(1, ge=1, le=20)
    travel_dates: Optional[str] = None
    additional_preferences: Optional[str] = None


# Travel Tips schema
class TravelTipResponse(BaseModel):
    id: int
    destination: str
    category: str
    title: str
    content: str
    priority: int
    
    class Config:
        from_attributes = True


# PDF Export schema
class PDFExportRequest(BaseModel):
    itinerary_id: int
    include_budget_breakdown: bool = True
    include_travel_tips: bool = True
    custom_notes: Optional[str] = None


# Error schemas
class ErrorResponse(BaseModel):
    detail: str
    error_code: Optional[str] = None


# Success schemas
class SuccessResponse(BaseModel):
    message: str
    data: Optional[Dict[str, Any]] = None
