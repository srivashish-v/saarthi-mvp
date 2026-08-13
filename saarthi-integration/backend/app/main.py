from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.core.database import engine
from app.api.auth import router as auth_router
from app.api.resume import router as resume_router
from app.api.resume_creator import router as resume_creator_router
from app.api.interview import router as interview_router
from app.api.career_profile import router as career_profile_router
from app.api.career_plan import router as career_plan_router
from app.api.roadmap import router as roadmap_router
from app.api.chat import router as chat_router
from app.api.coding_assessment import router as coding_assessment_router
from app.api.dashboard import router as dashboard_router

app = FastAPI(title="SAARTHI API", version="0.1.0")

# Development origins used by the SAARTHI V1 frontend.
# Keep production origins explicit rather than using '*'.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
        "http://localhost:8080",
        "http://localhost:8081",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(resume_router)
app.include_router(resume_creator_router)
app.include_router(interview_router)
app.include_router(career_profile_router)
app.include_router(career_plan_router)
app.include_router(roadmap_router)
app.include_router(chat_router)
app.include_router(coding_assessment_router)
app.include_router(dashboard_router)

@app.get("/")
def root():
    return {"name": "SAARTHI", "version": "0.1.0", "status": "running"}

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.get("/db-test")
def db_test():
    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1"))
        value = result.scalar()
    return {"database": "connected", "test": value}
