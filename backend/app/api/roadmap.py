from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user

from app.models.user import User
from app.models.career_profile import CareerProfile
from app.models.career_plan import CareerPlan
from app.models.interview import Interview
from app.models.interview_turn import InterviewTurn
from app.models.roadmap import Roadmap

from app.services.interview_report import generate_interview_report
from app.services.roadmap_intelligence import generate_roadmap


router = APIRouter(
    prefix="/roadmap",
    tags=["Roadmap"],
)


@router.post("/generate")
def generate_user_roadmap(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # -----------------------------------------
    # 1. Get career profile
    # -----------------------------------------

    career_profile = db.scalar(
        select(CareerProfile).where(
            CareerProfile.user_id == current_user.id
        )
    )

    if not career_profile:
        raise HTTPException(
            status_code=404,
            detail="Career profile not found.",
        )

    # -----------------------------------------
    # 2. Get career plan
    # -----------------------------------------

    career_plan = db.scalar(
        select(CareerPlan).where(
            CareerPlan.user_id == current_user.id
        )
    )

    if not career_plan:
        raise HTTPException(
            status_code=404,
            detail="Career plan not found. Complete career planning first.",
        )

    # -----------------------------------------
    # 3. Get latest completed interview
    # -----------------------------------------

    interview = db.scalar(
        select(Interview)
        .where(
            Interview.user_id == current_user.id,
            Interview.status == "completed",
        )
        .order_by(Interview.completed_at.desc())
    )

    if not interview:
        raise HTTPException(
            status_code=404,
            detail="No completed interview found.",
        )

    # -----------------------------------------
    # 4. Get interview turns
    # -----------------------------------------

    turns = db.scalars(
        select(InterviewTurn)
        .where(
            InterviewTurn.interview_id == interview.id
        )
        .order_by(InterviewTurn.question_number)
    ).all()

    if not turns:
        raise HTTPException(
            status_code=400,
            detail="No interview turns found.",
        )

    # -----------------------------------------
    # 5. Build career profile for AI
    # -----------------------------------------

    profile = {
        "target_role": career_profile.target_role,
        "education": career_profile.education or [],
        "skills": career_profile.skills or [],
        "projects": career_profile.projects or [],
        "experience": career_profile.experience or [],
        "certifications": career_profile.certifications or [],
        "achievements": career_profile.achievements or [],
        "languages": career_profile.languages or [],
    }

    # -----------------------------------------
    # 6. Build career plan for AI
    # -----------------------------------------

    plan = {
        "goal": career_plan.goal,
        "target_date": career_plan.target_date,
        "priority_areas": career_plan.priority_areas or [],
        "additional_context": career_plan.additional_context,
    }

    # -----------------------------------------
    # 7. Build interview data
    # -----------------------------------------

    turn_data = []
    scores = []

    for turn in turns:

        if turn.score is not None:
            scores.append(float(turn.score))

        turn_data.append({
            "question_number": turn.question_number,
            "question": turn.question,
            "question_type": turn.question_type,
            "answer": turn.answer,
            "score": turn.score,
            "feedback": turn.feedback,
            "evaluation": turn.evaluation or {},
        })

    # -----------------------------------------
    # 8. Calculate interview score
    # -----------------------------------------

    if scores:
        average_score = sum(scores) / len(scores)
    else:
        average_score = 0

    overall_score = round(average_score * 10, 1)

    # -----------------------------------------
    # 9. Generate interview report
    # -----------------------------------------

    try:
        interview_report = generate_interview_report(
            role=interview.role,
            career_profile=profile,
            turns=turn_data,
            overall_score=overall_score,
        )

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Interview report generation failed: {str(exc)}",
        )

    # -----------------------------------------
    # 10. Generate personalized roadmap with AI
    # -----------------------------------------

    try:
        roadmap_result = generate_roadmap(
            career_profile=profile,
            career_plan=plan,
            interview_report=interview_report,
        )

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Roadmap generation failed: {str(exc)}",
        )

    # -----------------------------------------
    # 11. Get existing roadmap
    # -----------------------------------------

    roadmap = db.scalar(
        select(Roadmap).where(
            Roadmap.user_id == current_user.id
        )
    )

    # -----------------------------------------
    # 12. Create or update roadmap
    # -----------------------------------------

    if not roadmap:
        roadmap = Roadmap(
            user_id=current_user.id,
            career_plan_id=career_plan.id,
            interview_id=interview.id,
            title=roadmap_result.get(
                "roadmap_title",
                "SAARTHI Career Roadmap",
            ),
            roadmap_data=roadmap_result,
        )

        db.add(roadmap)

    else:
        roadmap.career_plan_id = career_plan.id
        roadmap.interview_id = interview.id
        roadmap.title = roadmap_result.get(
            "roadmap_title",
            "SAARTHI Career Roadmap",
        )
        roadmap.roadmap_data = roadmap_result

    # -----------------------------------------
    # 13. Save
    # -----------------------------------------

    db.commit()
    db.refresh(roadmap)

    # -----------------------------------------
    # 14. Return roadmap
    # -----------------------------------------

    return {
        "message": "Career roadmap generated successfully",
        "roadmap_id": str(roadmap.id),
        "interview_id": str(interview.id),
        "career_plan_id": str(career_plan.id),
        "target_role": career_profile.target_role,
        "roadmap": roadmap.roadmap_data,
    }