from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user

from app.models.user import User
from app.models.career_profile import CareerProfile
from app.models.coding_assessment import CodingAssessment

from app.schemas.coding_assessment import (
    StartCodingAssessmentRequest,
    SubmitCodingAssessmentRequest,
)

from app.services.coding_assessment import (
    generate_coding_problem,
    evaluate_coding_solution,
)


router = APIRouter(
    prefix="/coding",
    tags=["Coding Assessment"],
)


@router.post("/start")
def start_coding_assessment(
    data: StartCodingAssessmentRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    # ---------------------------------------------------------
    # 1. Career profile
    # ---------------------------------------------------------

    career_profile = db.scalar(
        select(CareerProfile)
        .where(
            CareerProfile.user_id == current_user.id
        )
    )

    if not career_profile:
        raise HTTPException(
            status_code=404,
            detail="Career profile not found. Complete your resume/profile first.",
        )

    # ---------------------------------------------------------
    # 2. Generate problem
    # ---------------------------------------------------------

    try:

        problem = generate_coding_problem(
            target_role=career_profile.target_role,
            skills=career_profile.skills or [],
            projects=career_profile.projects or [],
            language=data.language,
        )

    except Exception as exc:

        raise HTTPException(
            status_code=500,
            detail=f"Coding problem generation failed: {str(exc)}",
        )

    if not problem.get("problem_title"):
        raise HTTPException(
            status_code=500,
            detail="AI did not generate a valid coding problem.",
        )

    # ---------------------------------------------------------
    # 3. Create assessment
    # ---------------------------------------------------------

    assessment = CodingAssessment(
        user_id=current_user.id,
        language=data.language,
        problem_title=problem["problem_title"],
        problem_statement=problem["problem_statement"],
        status="in_progress",
        started_at=datetime.utcnow(),
        total_test_cases=len(
            problem.get("examples", [])
        ),
        execution_result={
            "difficulty": problem.get("difficulty"),
            "input_format": problem.get("input_format"),
            "output_format": problem.get("output_format"),
            "constraints": problem.get("constraints", []),
            "examples": problem.get("examples", []),
        },
    )

    db.add(assessment)

    db.commit()

    db.refresh(assessment)

    # ---------------------------------------------------------
    # 4. Return frontend-safe assessment
    # ---------------------------------------------------------

    return {
        "message": "Coding assessment started",
        "assessment_id": str(assessment.id),
        "status": assessment.status,
        "language": assessment.language,
        "problem": {
            "title": assessment.problem_title,
            "statement": assessment.problem_statement,
            "difficulty": problem.get("difficulty"),
            "input_format": problem.get("input_format"),
            "output_format": problem.get("output_format"),
            "constraints": problem.get("constraints", []),
            "examples": problem.get("examples", []),
        },
    }


@router.post("/{assessment_id}/submit")
def submit_coding_assessment(
    assessment_id: str,
    data: SubmitCodingAssessmentRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    # ---------------------------------------------------------
    # 1. Find assessment owned by user
    # ---------------------------------------------------------

    assessment = db.scalar(
        select(CodingAssessment)
        .where(
            CodingAssessment.id == assessment_id,
            CodingAssessment.user_id == current_user.id,
        )
    )

    if not assessment:
        raise HTTPException(
            status_code=404,
            detail="Coding assessment not found.",
        )

    if assessment.status == "completed":
        raise HTTPException(
            status_code=400,
            detail="Coding assessment has already been submitted.",
        )

    if not data.code.strip():
        raise HTTPException(
            status_code=400,
            detail="Code cannot be empty.",
        )

    # ---------------------------------------------------------
    # 2. Get career profile
    # ---------------------------------------------------------

    career_profile = db.scalar(
        select(CareerProfile)
        .where(
            CareerProfile.user_id == current_user.id
        )
    )

    if not career_profile:
        raise HTTPException(
            status_code=404,
            detail="Career profile not found.",
        )

    # ---------------------------------------------------------
    # 3. Evaluate
    # ---------------------------------------------------------

    try:

        evaluation = evaluate_coding_solution(
            target_role=career_profile.target_role,
            language=assessment.language,
            problem_title=assessment.problem_title,
            problem_statement=assessment.problem_statement,
            submitted_code=data.code,
        )

    except Exception as exc:

        raise HTTPException(
            status_code=500,
            detail=f"Coding evaluation failed: {str(exc)}",
        )

    # ---------------------------------------------------------
    # 4. Save
    # ---------------------------------------------------------

    assessment.submitted_code = data.code

    assessment.score = float(
        evaluation.get("score", 0)
    )

    assessment.status = "completed"

    assessment.submitted_at = datetime.utcnow()

    assessment.evaluation = evaluation

    assessment.test_cases_passed = (
        None
    )

    # V1 does not execute code on the host.
    assessment.execution_result = {
        "execution_mode": "ai_evaluation",
        "executed": False,
    }

    db.commit()

    db.refresh(assessment)

    # ---------------------------------------------------------
    # 5. Return result
    # ---------------------------------------------------------

    return {
        "message": "Coding assessment completed",
        "assessment_id": str(assessment.id),
        "status": assessment.status,
        "score": assessment.score,
        "evaluation": evaluation,
    }


@router.get("/{assessment_id}")
def get_coding_assessment(
    assessment_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    assessment = db.scalar(
        select(CodingAssessment)
        .where(
            CodingAssessment.id == assessment_id,
            CodingAssessment.user_id == current_user.id,
        )
    )

    if not assessment:
        raise HTTPException(
            status_code=404,
            detail="Coding assessment not found.",
        )

    metadata = (
        assessment.execution_result
        or {}
    )

    return {
        "assessment_id": str(assessment.id),
        "status": assessment.status,
        "language": assessment.language,
        "problem": {
            "title": assessment.problem_title,
            "statement": assessment.problem_statement,
            "difficulty": metadata.get("difficulty"),
            "input_format": metadata.get("input_format"),
            "output_format": metadata.get("output_format"),
            "constraints": metadata.get(
                "constraints",
                [],
            ),
            "examples": metadata.get(
                "examples",
                [],
            ),
        },
        "submitted_code": assessment.submitted_code,
        "score": assessment.score,
        "evaluation": assessment.evaluation,
    }


@router.get("/{assessment_id}/result")
def get_coding_result(
    assessment_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    assessment = db.scalar(
        select(CodingAssessment)
        .where(
            CodingAssessment.id == assessment_id,
            CodingAssessment.user_id == current_user.id,
        )
    )

    if not assessment:
        raise HTTPException(
            status_code=404,
            detail="Coding assessment not found.",
        )

    if assessment.status != "completed":
        raise HTTPException(
            status_code=400,
            detail="Coding assessment is not completed yet.",
        )

    return {
        "assessment_id": str(assessment.id),
        "status": assessment.status,
        "score": assessment.score,
        "evaluation": assessment.evaluation,
    }