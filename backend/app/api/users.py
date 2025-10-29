"""
User management API routes
"""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.schemas import UserResponse, UserCreate
from app.services.auth import auth_service
from app.api.auth import get_current_user

router = APIRouter()


@router.get("/profile", response_model=UserResponse)
def get_user_profile(current_user: UserResponse = Depends(get_current_user)):
    """Get user profile"""
    return current_user


@router.put("/profile", response_model=UserResponse)
def update_user_profile(
    user_update: dict,
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update user profile"""
    user = auth_service.get_user_by_id(db, current_user.id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Update allowed fields
    if "name" in user_update:
        user.name = user_update["name"]
    
    db.commit()
    db.refresh(user)
    return user


@router.delete("/profile")
def delete_user_account(
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete user account"""
    user = auth_service.get_user_by_id(db, current_user.id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    db.delete(user)
    db.commit()
    
    return {"message": "Account deleted successfully"}
