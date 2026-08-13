from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user

from app.models.user import User
from app.models.career_profile import CareerProfile
from app.models.resume import Resume
from app.models.resume_analysis import ResumeAnalysis
from app.models.coding_assessment import CodingAssessment
from app.models.interview import Interview
from app.models.body_language_analysis import BodyLanguageAnalysis
from app.models.roadmap import Roadmap

from app.schemas.dashboard import DashboardResponse


router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"],
)


# =========================================================
# Helpers
# =========================================================


def _latest_resume(
    db: Session,
    user_id,
):
    return db.scalar(
        select(Resume)
        .where(Resume.user_id == user_id)
        .order_by(desc(Resume.updated_at))
    )


def _latest_resume_analysis(
    db: Session,
    resume_id,
):
    if not resume_id:
        return None

    return db.scalar(
        select(ResumeAnalysis)
        .where(
            ResumeAnalysis.resume_id == resume_id
        )
        .order_by(desc(ResumeAnalysis.created_at))
    )


def _latest_coding_assessment(
    db: Session,
    user_id,
):
    return db.scalar(
        select(CodingAssessment)
        .where(
            CodingAssessment.user_id == user_id
        )
        .order_by(desc(CodingAssessment.created_at))
    )


def _latest_interview(
    db: Session,
    user_id,
):
    return db.scalar(
        select(Interview)
        .where(
            Interview.user_id == user_id
        )
        .order_by(desc(Interview.created_at))
    )


def _latest_body_language(
    db: Session,
    interview_id,
):
    if not interview_id:
        return None

    return db.scalar(
        select(BodyLanguageAnalysis)
        .where(
            BodyLanguageAnalysis.interview_id == interview_id
        )
        .order_by(desc(BodyLanguageAnalysis.created_at))
    )


def _get_roadmap(
    db: Session,
    user_id,
):
    return db.scalar(
        select(Roadmap)
        .where(
            Roadmap.user_id == user_id
        )
        .order_by(desc(Roadmap.updated_at))
    )


def _calculate_skelly_score(
    analysis: BodyLanguageAnalysis | None,
) -> float | None:

    if not analysis:
        return None

    scores = [
        analysis.posture_score,
        analysis.eye_contact_score,
        analysis.movement_score,
        analysis.presence_score,
        analysis.confidence_signal,
    ]

    valid_scores = [
        float(score)
        for score in scores
        if score is not None
    ]

    if not valid_scores:
        return None

    return round(
        sum(valid_scores) / len(valid_scores),
        1,
    )


def _extract_roadmap_progress(
    roadmap_data: dict | None,
) -> dict[str, Any]:

    if not roadmap_data:
        return {
            "current_week": None,
            "total_weeks": None,
            "progress": 0,
            "current_focus": None,
        }

    data = roadmap_data

    # -----------------------------------------------------
    # Try common progress field names
    # -----------------------------------------------------

    progress = data.get("progress")

    if progress is None:
        progress = data.get("progress_percentage")

    if progress is None:
        progress = data.get("completion_percentage")

    if isinstance(progress, dict):
        progress = (
            progress.get("percentage")
            or progress.get("progress")
            or 0
        )

    try:
        progress = float(progress or 0)
    except (TypeError, ValueError):
        progress = 0

    progress = max(
        0,
        min(100, progress),
    )

    # -----------------------------------------------------
    # Current week
    # -----------------------------------------------------

    current_week = (
        data.get("current_week")
        or data.get("week")
        or data.get("currentWeek")
    )

    total_weeks = (
        data.get("total_weeks")
        or data.get("weeks")
        or data.get("duration_weeks")
    )

    # -----------------------------------------------------
    # Try extracting from weeks list
    # -----------------------------------------------------

    weeks = data.get("weeks")

    if isinstance(weeks, list):

        if total_weeks is None:
            total_weeks = len(weeks)

        if current_week is None:

            for index, week in enumerate(weeks):

                if not isinstance(week, dict):
                    continue

                completed = week.get("completed")

                status = str(
                    week.get("status", "")
                ).lower()

                if completed is True:
                    continue

                if status in {
                    "completed",
                    "done",
                    "complete",
                }:
                    continue

                current_week = (
                    week.get("week")
                    or week.get("week_number")
                    or index + 1
                )

                break

            if current_week is None and weeks:
                current_week = 1

    # -----------------------------------------------------
    # Current focus
    # -----------------------------------------------------

    current_focus = (
        data.get("current_focus")
        or data.get("currentFocus")
        or data.get("focus")
    )

    if current_focus is None and isinstance(weeks, list):

        try:
            week_index = int(current_week) - 1

            if (
                0 <= week_index < len(weeks)
                and isinstance(
                    weeks[week_index],
                    dict,
                )
            ):
                current = weeks[week_index]

                current_focus = (
                    current.get("title")
                    or current.get("name")
                    or current.get("focus")
                    or current.get("topic")
                )

        except (
            TypeError,
            ValueError,
        ):
            pass

    return {
        "current_week": current_week,
        "total_weeks": total_weeks,
        "progress": round(progress, 1),
        "current_focus": current_focus,
    }


# =========================================================
# Next Action Engine
# =========================================================


def _determine_next_action(
    *,
    resume: Resume | None,
    resume_analysis: ResumeAnalysis | None,
    coding: CodingAssessment | None,
    interview: Interview | None,
    roadmap: Roadmap | None,
) -> dict[str, Any]:

    # -----------------------------------------------------
    # 1. Resume
    # -----------------------------------------------------

    if not resume:
        return {
            "type": "resume",
            "priority": "high",
            "message": (
                "Create or upload your resume "
                "to build your career profile."
            ),
        }

    # -----------------------------------------------------
    # 2. Resume analysis
    # -----------------------------------------------------

    if not resume_analysis:
        return {
            "type": "resume_analysis",
            "priority": "high",
            "message": (
                "Complete your resume analysis "
                "to identify areas for improvement."
            ),
        }

    # -----------------------------------------------------
    # 3. Coding assessment
    # -----------------------------------------------------

    if not coding:
        return {
            "type": "coding_assessment",
            "priority": "high",
            "message": (
                "Complete your coding assessment "
                "to demonstrate your technical skills."
            ),
        }

    if coding.status != "completed":
        return {
            "type": "coding_assessment",
            "priority": "high",
            "message": (
                "Complete your coding assessment "
                "before starting the interview."
            ),
        }

    # -----------------------------------------------------
    # 4. Interview
    # -----------------------------------------------------

    if not interview:
        return {
            "type": "interview",
            "priority": "high",
            "message": (
                "Start your AI interview "
                "to evaluate your interview readiness."
            ),
        }

    if interview.status != "completed":
        return {
            "type": "interview",
            "priority": "high",
            "message": (
                "Continue your AI interview "
                "to complete your evaluation."
            ),
        }

    # -----------------------------------------------------
    # 5. Roadmap
    # -----------------------------------------------------

    if not roadmap:
        return {
            "type": "roadmap",
            "priority": "medium",
            "message": (
                "Your interview is complete. "
                "Generate your personalized roadmap next."
            ),
        }

    roadmap_info = _extract_roadmap_progress(
        roadmap.roadmap_data
    )

    if roadmap_info["progress"] < 100:

        focus = roadmap_info.get(
            "current_focus"
        )

        if focus:
            message = (
                f"Continue working on "
                f"{focus}."
            )
        else:
            message = (
                "Continue working through "
                "your personalized roadmap."
            )

        return {
            "type": "roadmap",
            "priority": "medium",
            "message": message,
        }

    # -----------------------------------------------------
    # 6. Everything complete
    # -----------------------------------------------------

    return {
        "type": "completed",
        "priority": "low",
        "message": (
            "Your current SAARTHI plan is complete. "
            "Review your results and keep improving."
        ),
    }


# =========================================================
# Dashboard Endpoint
# =========================================================


@router.get(
    "",
    response_model=DashboardResponse,
)
def get_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    # =====================================================
    # 1. Career profile
    # =====================================================

    career_profile = db.scalar(
        select(CareerProfile)
        .where(
            CareerProfile.user_id
            == current_user.id
        )
    )

    # =====================================================
    # 2. Resume
    # =====================================================

    resume = _latest_resume(
        db,
        current_user.id,
    )

    resume_analysis = _latest_resume_analysis(
        db,
        resume.id if resume else None,
    )

    # =====================================================
    # 3. Coding assessment
    # =====================================================

    coding = _latest_coding_assessment(
        db,
        current_user.id,
    )

    # =====================================================
    # 4. Interview
    # =====================================================

    interview = _latest_interview(
        db,
        current_user.id,
    )

    # =====================================================
    # 5. SKEELY / body language
    # =====================================================

    body_language = _latest_body_language(
        db,
        interview.id if interview else None,
    )

    skelly_score = _calculate_skelly_score(
        body_language
    )

    # =====================================================
    # 6. Roadmap
    # =====================================================

    roadmap = _get_roadmap(
        db,
        current_user.id,
    )

    roadmap_info = _extract_roadmap_progress(
        roadmap.roadmap_data
        if roadmap
        else None
    )

    # =====================================================
    # 7. Next action
    # =====================================================

    next_action = _determine_next_action(
        resume=resume,
        resume_analysis=resume_analysis,
        coding=coding,
        interview=interview,
        roadmap=roadmap,
    )

    # =====================================================
    # 8. Profile response
    # =====================================================

    profile_data = {
        "target_role": (
            career_profile.target_role
            if career_profile
            else None
        ),
        "education": (
            career_profile.education or []
            if career_profile
            else []
        ),
        "skills": (
            career_profile.skills or []
            if career_profile
            else []
        ),
        "projects": (
            career_profile.projects or []
            if career_profile
            else []
        ),
        "experience": (
            career_profile.experience or []
            if career_profile
            else []
        ),
        "certifications": (
            career_profile.certifications or []
            if career_profile
            else []
        ),
        "achievements": (
            career_profile.achievements or []
            if career_profile
            else []
        ),
        "languages": (
            career_profile.languages or []
            if career_profile
            else []
        ),
    }

    # =====================================================
    # 9. Resume response
    # =====================================================

    resume_data = {
        "exists": resume is not None,
        "resume_id": (
            str(resume.id)
            if resume
            else None
        ),
        "title": (
            resume.title
            if resume
            else None
        ),
        "source_type": (
            resume.source_type
            if resume
            else None
        ),
        "version": (
            resume.version
            if resume
            else None
        ),
        "score": (
            resume_analysis.overall_score
            if resume_analysis
            else None
        ),
        "ats_score": (
            resume_analysis.ats_score
            if resume_analysis
            else None
        ),
    }

    # =====================================================
    # 10. Coding response
    # =====================================================

    coding_data = {
        "exists": coding is not None,
        "assessment_id": (
            str(coding.id)
            if coding
            else None
        ),
        "status": (
            coding.status
            if coding
            else "not_started"
        ),
        "language": (
            coding.language
            if coding
            else None
        ),
        "score": (
            coding.score
            if coding
            else None
        ),
    }

    # =====================================================
    # 11. Interview response
    # =====================================================

    interview_data = {
        "exists": interview is not None,
        "interview_id": (
            str(interview.id)
            if interview
            else None
        ),
        "status": (
            interview.status
            if interview
            else "not_started"
        ),
        "role": (
            interview.role
            if interview
            else None
        ),
        "interview_type": (
            interview.interview_type
            if interview
            else None
        ),
        "total_questions": (
            interview.total_questions
            if interview
            else 0
        ),
        "completed_at": (
            interview.completed_at
            if interview
            else None
        ),
    }

    # =====================================================
    # 12. SKEELY response
    # =====================================================

    skelly_data = {
        "exists": body_language is not None,
        "score": skelly_score,
        "posture_score": (
            body_language.posture_score
            if body_language
            else None
        ),
        "eye_contact_score": (
            body_language.eye_contact_score
            if body_language
            else None
        ),
        "movement_score": (
            body_language.movement_score
            if body_language
            else None
        ),
        "presence_score": (
            body_language.presence_score
            if body_language
            else None
        ),
        "confidence_signal": (
            body_language.confidence_signal
            if body_language
            else None
        ),
    }

    # =====================================================
    # 13. Roadmap response
    # =====================================================

    roadmap_data = {
        "exists": roadmap is not None,
        "roadmap_id": (
            str(roadmap.id)
            if roadmap
            else None
        ),
        "title": (
            roadmap.title
            if roadmap
            else None
        ),
        "current_week": roadmap_info[
            "current_week"
        ],
        "total_weeks": roadmap_info[
            "total_weeks"
        ],
        "progress": roadmap_info[
            "progress"
        ],
        "current_focus": roadmap_info[
            "current_focus"
        ],
    }

    # =====================================================
    # 14. Final response
    # =====================================================

    return {
        "profile": profile_data,

        "resume": resume_data,

        "coding_assessment": coding_data,

        "interview": interview_data,

        "skelly": skelly_data,

        "roadmap": roadmap_data,

        "next_action": next_action,

        "chat": {
            "enabled": True,
            "context": "dashboard",
        },
    }