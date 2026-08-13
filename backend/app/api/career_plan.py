from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user

from app.models.user import User
from app.models.career_profile import CareerProfile
from app.models.career_plan import CareerPlan

from app.schemas.career_plan import CareerPlanRequest


router = APIRouter(
    prefix="/career-plan",
    tags=["Career Plan"],
)


@router.post("/")
def create_or_update_career_plan(
    data: CareerPlanRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    career_profile = db.scalar(
        select(CareerProfile).where(
            CareerProfile.user_id == current_user.id
        )
    )

    if not career_profile:
        raise HTTPException(
            status_code=404,
            detail="Career profile not found. Upload a resume first.",
        )

    career_plan = db.scalar(
        select(CareerPlan).where(
            CareerPlan.user_id == current_user.id
        )
    )

    if not career_plan:
        career_plan = CareerPlan(
            user_id=current_user.id,
            career_profile_id=career_profile.id,
        )
        db.add(career_plan)

    career_plan.goal = data.goal.strip()
    career_plan.target_date = data.target_date.strip()
    career_plan.priority_areas = [
        area.strip()
        for area in data.priority_areas
        if area.strip()
    ]
    career_plan.additional_context = (
        data.additional_context.strip()
        if data.additional_context
        else None
    )

    db.commit()
    db.refresh(career_plan)

    return {
        "message": "Career plan saved successfully",
        "career_plan_id": str(career_plan.id),
        "goal": career_plan.goal,
        "target_date": career_plan.target_date,
        "priority_areas": career_plan.priority_areas,
        "additional_context": career_plan.additional_context,
    }