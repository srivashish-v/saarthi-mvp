from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user

from app.models.user import User
from app.models.career_profile import CareerProfile
from app.models.interview import Interview
from app.models.interview_turn import InterviewTurn

from app.schemas.interview import SubmitAnswerRequest

from app.services.interview_report import generate_interview_report
from app.services.interview_intelligence import generate_interview_questions
from app.services.interview_evaluator import evaluate_answer


router = APIRouter(
    prefix="/interview",
    tags=["Interview"],
)


@router.post("/start")
def start_interview(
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
            detail="Career profile not found. Upload a resume first.",
        )

    # -----------------------------------------
    # 2. Build profile for AI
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

    total_questions = 5

    # -----------------------------------------
    # 3. Generate personalized questions
    # -----------------------------------------

    try:
        result = generate_interview_questions(
            profile,
            total_questions=total_questions,
        )

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Interview generation failed: {str(exc)}",
        )

    questions = result.get("questions", [])

    if not questions:
        raise HTTPException(
            status_code=500,
            detail="AI did not generate any interview questions.",
        )

    # -----------------------------------------
    # 4. Create Interview
    # -----------------------------------------

    interview = Interview(
        user_id=current_user.id,
        career_profile_id=career_profile.id,
        role=career_profile.target_role or "General",
        interview_type="ai_adaptive",
        status="created",
        total_questions=total_questions,
        context={
            "generated_by": "SAARTHI",
            "question_generation_version": "v1",
        },
    )

    db.add(interview)
    db.flush()

    # -----------------------------------------
    # 5. Create ONLY the first Interview Turn
    # -----------------------------------------

    first_item = questions[0]

    first_turn = InterviewTurn(
        interview_id=interview.id,
        question_number=1,
        question=first_item["question"],
        question_type=first_item.get("question_type"),
    )

    db.add(first_turn)

    # -----------------------------------------
    # 6. Save
    # -----------------------------------------

    db.commit()
    db.refresh(interview)

    # -----------------------------------------
    # 7. Get first question
    # -----------------------------------------

    first_question = db.scalar(
        select(InterviewTurn)
        .where(
            InterviewTurn.interview_id == interview.id,
            InterviewTurn.question_number == 1,
        )
    )

    return {
        "message": "Interview created successfully",
        "interview_id": str(interview.id),
        "role": interview.role,
        "interview_type": interview.interview_type,
        "total_questions": interview.total_questions,
        "status": interview.status,
        "first_question": {
            "question_number": first_question.question_number,
            "question": first_question.question,
            "question_type": first_question.question_type,
        },
    }


@router.post("/{interview_id}/answer")
def submit_answer(
    interview_id: str,
    data: SubmitAnswerRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # -----------------------------------------
    # 1. Find interview
    # -----------------------------------------

    interview = db.scalar(
        select(Interview).where(
            Interview.id == interview_id,
            Interview.user_id == current_user.id,
        )
    )

    if not interview:
        raise HTTPException(
            status_code=404,
            detail="Interview not found.",
        )

    # -----------------------------------------
    # 2. Find current unanswered question
    # -----------------------------------------

    current_turn = db.scalar(
        select(InterviewTurn)
        .where(
            InterviewTurn.interview_id == interview.id,
            InterviewTurn.answer.is_(None),
        )
        .order_by(InterviewTurn.question_number)
    )

    if not current_turn:
        raise HTTPException(
            status_code=400,
            detail="No unanswered question remains.",
        )

    if not data.answer.strip():
        raise HTTPException(
            status_code=400,
            detail="Answer cannot be empty.",
        )

    # -----------------------------------------
    # 3. Get career profile
    # -----------------------------------------

    career_profile = db.scalar(
        select(CareerProfile).where(
            CareerProfile.id == interview.career_profile_id
        )
    )

    if not career_profile:
        raise HTTPException(
            status_code=404,
            detail="Career profile not found.",
        )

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
    # 4. Evaluate answer with AI
    # -----------------------------------------

    try:
        evaluation = evaluate_answer(
            career_profile=profile,
            current_question=current_turn.question,
            current_question_type=current_turn.question_type or "technical",
            candidate_answer=data.answer,
        )

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Answer evaluation failed: {str(exc)}",
        )

    # -----------------------------------------
    # 5. Save candidate answer and evaluation
    # -----------------------------------------

    current_turn.answer = data.answer
    current_turn.score = evaluation.get("score")
    current_turn.feedback = evaluation.get("feedback")

    current_turn.evaluation = {
        "strengths": evaluation.get("strengths", []),
        "weaknesses": evaluation.get("weaknesses", []),
    }

    current_turn.answered_at = datetime.utcnow()

    # -----------------------------------------
    # 6. Check whether interview is complete
    # -----------------------------------------

    if current_turn.question_number >= interview.total_questions:

        interview.status = "completed"
        interview.completed_at = datetime.utcnow()

        db.commit()

        return {
            "message": "Interview completed",
            "interview_id": str(interview.id),
            "status": "completed",
            "evaluation": {
                "score": current_turn.score,
                "feedback": current_turn.feedback,
                "strengths": evaluation.get("strengths", []),
                "weaknesses": evaluation.get("weaknesses", []),
            },
        }

    # -----------------------------------------
    # 7. Get adaptive next question
    # -----------------------------------------

    next_question = evaluation.get("next_question")

    if not next_question:
        raise HTTPException(
            status_code=500,
            detail="AI did not provide the next question.",
        )

    next_number = current_turn.question_number + 1

    next_turn = InterviewTurn(
        interview_id=interview.id,
        question_number=next_number,
        question=next_question["question"],
        question_type=next_question.get("question_type"),
    )

    db.add(next_turn)

    # -----------------------------------------
    # 8. Update interview status
    # -----------------------------------------

    interview.status = "in_progress"

    if not interview.started_at:
        interview.started_at = datetime.utcnow()

    # -----------------------------------------
    # 9. Commit
    # -----------------------------------------

    db.commit()

    db.refresh(current_turn)
    db.refresh(next_turn)

    # -----------------------------------------
    # 10. Return result
    # -----------------------------------------

    return {
        "message": "Answer evaluated successfully",
        "interview_id": str(interview.id),
        "status": interview.status,
        "evaluation": {
            "score": current_turn.score,
            "feedback": current_turn.feedback,
            "strengths": evaluation.get("strengths", []),
            "weaknesses": evaluation.get("weaknesses", []),
        },
        "next_question": {
            "question_number": next_turn.question_number,
            "question": next_turn.question,
            "question_type": next_turn.question_type,
        },
    }

@router.get("/{interview_id}/report")
def get_interview_report(
    interview_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # -----------------------------------------
    # 1. Find interview
    # -----------------------------------------

    interview = db.scalar(
        select(Interview).where(
            Interview.id == interview_id,
            Interview.user_id == current_user.id,
        )
    )

    if not interview:
        raise HTTPException(
            status_code=404,
            detail="Interview not found.",
        )

    # -----------------------------------------
    # 2. Interview must be completed
    # -----------------------------------------

    if interview.status != "completed":
        raise HTTPException(
            status_code=400,
            detail="Interview is not completed yet.",
        )

    # -----------------------------------------
    # 3. Get career profile
    # -----------------------------------------

    career_profile = db.scalar(
        select(CareerProfile).where(
            CareerProfile.id == interview.career_profile_id
        )
    )

    if not career_profile:
        raise HTTPException(
            status_code=404,
            detail="Career profile not found.",
        )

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
    # 4. Get all interview turns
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
    # 5. Build report data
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
    # 6. Calculate overall score
    # -----------------------------------------

    if scores:
        average_score = sum(scores) / len(scores)
    else:
        average_score = 0

    overall_score = round(average_score * 10, 1)

    # -----------------------------------------
    # 7. Generate final AI report
    # -----------------------------------------

    try:
        report = generate_interview_report(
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
    # 8. Return final report
    # -----------------------------------------

    return {
        "message": "Interview report generated successfully",
        "interview_id": str(interview.id),
        "role": interview.role,
        "status": interview.status,
        "completed_at": interview.completed_at,
        "questions_answered": len(turns),
        "overall_score": overall_score,
        "report": report,
        "question_breakdown": turn_data,
    }