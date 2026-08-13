from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.models.career_profile import CareerProfile
from app.models.resume import Resume
from app.models.resume_creator import ResumeCreatorSession
from app.schemas.resume_creator import (
    ResumeCreatorFinalizeRequest,
    ResumeCreatorMessageRequest,
    ResumeCreatorStartRequest,
)
from app.services.resume_creator import (
    analyze_resume_readiness,
    create_or_update_resume,
    initial_resume_creator_message,
)


router = APIRouter(
    prefix="/resume-creator",
    tags=["Resume Creator"],
)


def _get_session(
    session_id: str,
    db: Session,
    current_user: User,
) -> ResumeCreatorSession:
    session = db.scalar(
        select(ResumeCreatorSession).where(
            ResumeCreatorSession.id == session_id,
            ResumeCreatorSession.user_id == current_user.id,
        )
    )
    if not session:
        raise HTTPException(status_code=404, detail="Resume creator session not found.")
    return session


def _response(session: ResumeCreatorSession, assistant_message: str | None = None):
    return {
        "session_id": str(session.id),
        "status": session.status,
        "assistant_message": assistant_message,
        "structured_data": session.structured_data or {},
        "missing_information": session.missing_information or [],
        "readiness_score": session.readiness_score,
        "readiness_analysis": session.readiness_analysis,
        "next_action": (
            "ready"
            if session.status == "ready"
            else "ask"
        ),
        "resume_id": str(session.resume_id) if session.resume_id else None,
    }


@router.post("/start")
def start_resume_creator(
    data: ResumeCreatorStartRequest | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    data = data or ResumeCreatorStartRequest()

    result = initial_resume_creator_message(data.target_role)

    session = ResumeCreatorSession(
        user_id=current_user.id,
        status="active",
        structured_data=result["structured_data"],
        missing_information=result["missing_information"],
        readiness_score=result["readiness_score"],
        readiness_analysis=result["readiness_analysis"],
        messages=[
            {
                "role": "assistant",
                "content": result["assistant_message"],
                "created_at": datetime.utcnow().isoformat(),
            }
        ],
        turn_count=0,
    )

    db.add(session)
    db.commit()
    db.refresh(session)

    return _response(session, result["assistant_message"])


@router.get("/{session_id}")
def get_resume_creator_session(
    session_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = _get_session(session_id, db, current_user)

    return {
        **_response(session),
        "messages": session.messages or [],
    }


@router.post("/{session_id}/message")
def send_resume_creator_message(
    session_id: str,
    data: ResumeCreatorMessageRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = _get_session(session_id, db, current_user)

    if session.status == "finalized":
        raise HTTPException(
            status_code=400,
            detail="This resume creator session has already been finalized.",
        )

    user_message = data.message.strip()

    messages = list(session.messages or [])
    messages.append(
        {
            "role": "user",
            "content": user_message,
            "created_at": datetime.utcnow().isoformat(),
        }
    )

    try:
        result = create_or_update_resume(
            structured_data=session.structured_data or {},
            messages=messages,
            latest_user_message=user_message,
            target_role=(session.structured_data or {}).get("target_role"),
        )
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Resume creator AI failed: {str(exc)}",
        )

    assistant_message = result.get("assistant_message")
    if not assistant_message:
        raise HTTPException(
            status_code=500,
            detail="Resume creator AI did not return an assistant message.",
        )

    messages.append(
        {
            "role": "assistant",
            "content": assistant_message,
            "created_at": datetime.utcnow().isoformat(),
        }
    )

    session.structured_data = result.get(
        "structured_data",
        session.structured_data or {},
    )
    session.missing_information = result.get(
        "missing_information",
        [],
    )
    session.readiness_score = result.get("readiness_score")
    session.readiness_analysis = result.get("readiness_analysis")
    session.turn_count += 1
    session.messages = messages

    next_action = result.get("next_action", "ask")
    session.status = "ready" if next_action in {"ready", "review"} else "active"

    db.commit()
    db.refresh(session)

    return {
        **_response(session, assistant_message),
        "next_action": next_action,
    }


@router.post("/{session_id}/analyze")
def analyze_creator_resume(
    session_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = _get_session(session_id, db, current_user)

    try:
        result = analyze_resume_readiness(session.structured_data or {})
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Resume readiness analysis failed: {str(exc)}",
        )

    session.missing_information = result.get("missing_information", [])
    session.readiness_score = result.get("readiness_score")
    session.readiness_analysis = result.get("readiness_analysis", {})
    session.status = "ready" if (session.readiness_score or 0) >= 70 else "active"

    db.commit()
    db.refresh(session)

    return _response(session)


@router.post("/{session_id}/finalize")
def finalize_resume(
    session_id: str,
    data: ResumeCreatorFinalizeRequest | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    data = data or ResumeCreatorFinalizeRequest()
    session = _get_session(session_id, db, current_user)

    if session.status == "finalized" and session.resume_id:
        return {
            **_response(session),
            "message": "Resume already finalized.",
        }

    structured = session.structured_data or {}

    if not any(
        structured.get(field)
        for field in ("full_name", "education", "skills", "projects", "experience")
    ):
        raise HTTPException(
            status_code=400,
            detail="Not enough information to create a resume.",
        )

    career_profile = db.scalar(
        select(CareerProfile).where(
            CareerProfile.user_id == current_user.id
        )
    )

    if not career_profile:
        career_profile = CareerProfile(user_id=current_user.id)
        db.add(career_profile)
        db.flush()

    # Preserve existing profile information when the creator has no value.
    for field in (
        "full_name",
        "target_role",
        "education",
        "skills",
        "projects",
        "experience",
        "certifications",
        "achievements",
        "languages",
    ):
        value = structured.get(field)
        if value not in (None, "", []):
            setattr(career_profile, field, value)

    title = (
        data.title
        or structured.get("full_name")
        or "SAARTHI Resume"
    )

    resume = Resume(
        user_id=current_user.id,
        career_profile_id=career_profile.id,
        title=title,
        source_type="creator",
        template_name=data.template_name or "classic",
        version=1,
        content=structured,
    )

    db.add(resume)
    db.flush()

    session.resume_id = resume.id
    session.status = "finalized"

    db.commit()
    db.refresh(resume)
    db.refresh(session)

    return {
        **_response(session),
        "message": "Resume created successfully.",
        "resume": {
            "id": str(resume.id),
            "title": resume.title,
            "source_type": resume.source_type,
            "template_name": resume.template_name,
            "version": resume.version,
            "content": resume.content,
        },
    }
