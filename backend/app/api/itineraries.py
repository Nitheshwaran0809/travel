"""
Itinerary management API routes
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.schemas import (
    ItineraryResponse, ItineraryCreate, ItineraryUpdate,
    AIItineraryRequest, ActivityCreate, ActivityUpdate, ActivityResponse,
    HotelCreate, HotelResponse, SuccessResponse
)
from app.services.itinerary_service import itinerary_service
from app.services.pdf_service import pdf_service
from app.api.auth import get_current_user
from app.db.models import User

router = APIRouter()


@router.post("/generate", response_model=ItineraryResponse)
async def generate_ai_itinerary(
    request: AIItineraryRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate an AI-powered itinerary"""
    try:
        itinerary = await itinerary_service.generate_ai_itinerary(db, request, current_user.id)
        return itinerary
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.post("/", response_model=ItineraryResponse)
def create_itinerary(
    itinerary: ItineraryCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new manual itinerary"""
    return itinerary_service.create_itinerary(db, itinerary, current_user.id)


@router.get("/", response_model=List[ItineraryResponse])
def get_user_itineraries(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all itineraries for the current user"""
    return itinerary_service.get_user_itineraries(db, current_user.id, skip, limit)


@router.get("/{itinerary_id}", response_model=ItineraryResponse)
def get_itinerary(
    itinerary_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific itinerary"""
    itinerary = itinerary_service.get_itinerary(db, itinerary_id, current_user.id)
    if not itinerary:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Itinerary not found"
        )
    return itinerary


@router.put("/{itinerary_id}", response_model=ItineraryResponse)
def update_itinerary(
    itinerary_id: int,
    itinerary_update: ItineraryUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update an itinerary"""
    itinerary = itinerary_service.update_itinerary(db, itinerary_id, current_user.id, itinerary_update)
    if not itinerary:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Itinerary not found"
        )
    return itinerary


@router.delete("/{itinerary_id}")
def delete_itinerary(
    itinerary_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete an itinerary"""
    success = itinerary_service.delete_itinerary(db, itinerary_id, current_user.id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Itinerary not found"
        )
    return {"message": "Itinerary deleted successfully"}


@router.post("/{itinerary_id}/hotels", response_model=HotelResponse)
def add_hotel_to_itinerary(
    itinerary_id: int,
    hotel: HotelCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Add a hotel to an itinerary"""
    db_hotel = itinerary_service.add_hotel_to_itinerary(db, itinerary_id, hotel, current_user.id)
    if not db_hotel:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Itinerary not found"
        )
    return db_hotel


@router.post("/days/{day_id}/activities", response_model=ActivityResponse)
def add_activity_to_day(
    day_id: int,
    activity: ActivityCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Add an activity to a specific day"""
    db_activity = itinerary_service.add_activity_to_day(db, day_id, activity, current_user.id)
    if not db_activity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Day not found"
        )
    return db_activity


@router.put("/activities/{activity_id}", response_model=ActivityResponse)
def update_activity(
    activity_id: int,
    activity_update: ActivityUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update an activity"""
    update_data = activity_update.dict(exclude_unset=True)
    db_activity = itinerary_service.update_activity(db, activity_id, update_data, current_user.id)
    if not db_activity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Activity not found"
        )
    return db_activity


@router.delete("/activities/{activity_id}")
def delete_activity(
    activity_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete an activity"""
    success = itinerary_service.delete_activity(db, activity_id, current_user.id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Activity not found"
        )
    return {"message": "Activity deleted successfully"}


@router.post("/days/{day_id}/regenerate", response_model=SuccessResponse)
async def regenerate_day(
    day_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Regenerate activities for a specific day using AI"""
    try:
        day = await itinerary_service.regenerate_day(db, day_id, current_user.id)
        if not day:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Day not found"
            )
        return SuccessResponse(
            message="Day regenerated successfully",
            data={"day_id": day_id}
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/{itinerary_id}/export-pdf")
def export_itinerary_pdf(
    itinerary_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Export itinerary as PDF"""
    from fastapi.responses import FileResponse
    
    filename = pdf_service.generate_itinerary_pdf(db, itinerary_id, current_user.id)
    if not filename:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Itinerary not found"
        )
    
    filepath = f"storage/pdfs/{filename}"
    return FileResponse(
        path=filepath,
        filename=filename,
        media_type='application/pdf'
    )
