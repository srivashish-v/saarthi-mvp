from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user

from app.models.user import User
from app.models.career_profile import CareerProfile

from app.schemas.career_profile import RoleSelectionRequest


router = APIRouter(
    prefix="/career-profile",
    tags=["Career Profile"],
)


@router.post("/role")
def select_role(
    data: RoleSelectionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    career_profile = db.scalar(
        select(CareerProfile).where(
            CareerProfile.user_id == current_user.id
        )
    )

    if not career_profile:
        career_profile = CareerProfile(
            user_id=current_user.id,
        )

        db.add(career_profile)

    career_profile.target_role = data.target_role.strip()

    db.commit()
    db.refresh(career_profile)

    return {
        "message": "Target role selected successfully",
        "career_profile_id": str(career_profile.id),
        "target_role": career_profile.target_role,
    }