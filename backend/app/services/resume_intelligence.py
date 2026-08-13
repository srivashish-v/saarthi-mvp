from app.ai_engine.router import AIEngine
from app.ai_engine.providers.groq_provider import GroqProvider
from app.services.resume_parser import extract_resume_text


RESUME_ANALYSIS_PROMPT = """
You are SAARTHI, an AI career and interview preparation assistant.

Analyze the following resume carefully.

Return ONLY valid JSON.

Use exactly this structure:

{
  "career_profile": {
    "target_role": null,
    "education": [],
    "skills": [],
    "projects": [],
    "experience": [],
    "certifications": [],
    "achievements": [],
    "languages": []
  },
  "analysis": {
    "overall_score": 0,
    "ats_score": 0,
    "strengths": [],
    "weaknesses": [],
    "missing_skills": [],
    "recommendations": [],
    "notes": ""
  }
}

Rules:

1. Extract information only from the resume.
2. Do not invent experience, education, skills, projects, or achievements.
3. If information is missing, use null or [].
4. overall_score must be an integer from 0 to 100.
5. ats_score must be an integer from 0 to 100.
6. strengths, weaknesses, missing_skills and recommendations must be arrays of strings.
7. Keep extracted information concise.
8. Return JSON only. No markdown. No explanation outside JSON.

RESUME:

"""


def analyze_resume(file_path: str) -> dict:
    """
    Extract resume text and analyze it using the configured AI provider.
    """

    resume_text = extract_resume_text(file_path)

    if not resume_text.strip():
        raise ValueError("Could not extract any text from the resume.")

    ai = AIEngine(
        primary=GroqProvider()
    )

    prompt = RESUME_ANALYSIS_PROMPT + resume_text

    return ai.generate_json(
        prompt,
        temperature=0.1,
        max_tokens=4000,
    )