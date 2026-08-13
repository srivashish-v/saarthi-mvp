import uuid
import hashlib
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user

from app.models.user import User
from app.models.resume import Resume
from app.models.resume_analysis import ResumeAnalysis
from app.models.career_profile import CareerProfile

from app.services.resume_intelligence import analyze_resume


router = APIRouter(
    prefix="/resume",
    tags=["Resume"],
)


@router.post("/upload")
def upload_resume(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # --------------------------------------------------
    # 1. Validate file type
    # --------------------------------------------------

    allowed_extensions = {".pdf", ".docx", ".doc"}

    extension = Path(file.filename or "").suffix.lower()

    if extension not in allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF, DOCX, and DOC files are supported.",
        )

    # --------------------------------------------------
    # 2. Read file
    # --------------------------------------------------

    contents = file.file.read()

    if not contents:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty.",
        )

    # --------------------------------------------------
    # 3. Calculate SHA-256 hash
    # --------------------------------------------------

    file_hash = hashlib.sha256(contents).hexdigest()

    # --------------------------------------------------
    # 4. Check duplicate resume BEFORE calling Groq
    # --------------------------------------------------

    existing_resume = db.scalar(
        select(Resume).where(
            Resume.user_id == current_user.id,
            Resume.file_hash == file_hash,
        )
    )

    if existing_resume:

        existing_analysis = db.scalar(
            select(ResumeAnalysis).where(
                ResumeAnalysis.resume_id == existing_resume.id
            )
        )

        return {
            "message": "Resume already exists",
            "resume_id": str(existing_resume.id),
            "file_name": existing_resume.file_name,
            "career_profile_id": str(existing_resume.career_profile_id),
            "user_id": str(current_user.id),
            "cached": True,
            "analysis": (
                {
                    "overall_score": existing_analysis.overall_score,
                    "ats_score": existing_analysis.ats_score,
                    "strengths": existing_analysis.strengths,
                    "weaknesses": existing_analysis.weaknesses,
                    "missing_skills": existing_analysis.missing_skills,
                    "recommendations": existing_analysis.recommendations,
                    "notes": existing_analysis.notes,
                }
                if existing_analysis
                else None
            ),
        }

    # --------------------------------------------------
    # 5. Find or create career profile
    # --------------------------------------------------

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
        db.flush()

    # --------------------------------------------------
    # 6. Save uploaded file
    # --------------------------------------------------

    upload_dir = Path("uploads/resumes")
    upload_dir.mkdir(parents=True, exist_ok=True)

    stored_filename = f"{uuid.uuid4()}{extension}"
    file_path = upload_dir / stored_filename

    file_path.write_bytes(contents)

    # --------------------------------------------------
    # 7. Create resume record
    # --------------------------------------------------

    resume = Resume(
        user_id=current_user.id,
        career_profile_id=career_profile.id,
        title=Path(file.filename or "Resume").stem,
        source_type="upload",
        file_name=file.filename,
        file_path=str(file_path),
        file_hash=file_hash,
        version=1,
    )

    db.add(resume)
    db.flush()

    # --------------------------------------------------
    # 8. Run AI analysis
    # --------------------------------------------------

    try:
        analysis_result = analyze_resume(str(file_path))

    except Exception as exc:
        db.rollback()

        if file_path.exists():
            file_path.unlink()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Resume analysis failed: {str(exc)}",
        )

    # --------------------------------------------------
    # 9. Extract AI results
    # --------------------------------------------------

    career_data = analysis_result.get(
        "career_profile",
        {},
    )

    analysis_data = analysis_result.get(
        "analysis",
        {},
    )

    # --------------------------------------------------
    # 10. Update career profile
    # --------------------------------------------------

    career_profile.target_role = career_data.get("target_role")
    career_profile.education = career_data.get("education", [])
    career_profile.skills = career_data.get("skills", [])
    career_profile.projects = career_data.get("projects", [])
    career_profile.experience = career_data.get("experience", [])
    career_profile.certifications = career_data.get("certifications", [])
    career_profile.achievements = career_data.get("achievements", [])
    career_profile.languages = career_data.get("languages", [])

    # --------------------------------------------------
    # 11. Create analysis record
    # --------------------------------------------------

    resume_analysis = ResumeAnalysis(
        resume_id=resume.id,
        overall_score=analysis_data.get("overall_score"),
        ats_score=analysis_data.get("ats_score"),
        strengths=analysis_data.get("strengths", []),
        weaknesses=analysis_data.get("weaknesses", []),
        missing_skills=analysis_data.get("missing_skills", []),
        recommendations=analysis_data.get("recommendations", []),
        extracted_data=career_data,
        analysis_version="v1",
        notes=analysis_data.get("notes"),
    )

    db.add(resume_analysis)

    # --------------------------------------------------
    # 12. Commit everything
    # --------------------------------------------------

    db.commit()

    db.refresh(resume)
    db.refresh(career_profile)
    db.refresh(resume_analysis)

    # --------------------------------------------------
    # 13. Return result
    # --------------------------------------------------

    return {
        "message": "Resume uploaded and analyzed successfully",
        "resume_id": str(resume.id),
        "file_name": resume.file_name,
        "career_profile_id": str(career_profile.id),
        "user_id": str(current_user.id),
        "cached": False,
        "analysis": {
            "overall_score": resume_analysis.overall_score,
            "ats_score": resume_analysis.ats_score,
            "strengths": resume_analysis.strengths,
            "weaknesses": resume_analysis.weaknesses,
            "missing_skills": resume_analysis.missing_skills,
            "recommendations": resume_analysis.recommendations,
            "notes": resume_analysis.notes,
        },
    }