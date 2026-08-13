from app.ai_engine.router import AIEngine
from app.ai_engine.providers.groq_provider import GroqProvider


REPORT_PROMPT = """
You are SAARTHI, an AI interview report generator.

Create a final interview performance report using ONLY the interview
information provided below.

Do not invent candidate experience, skills, achievements, or performance.

Return ONLY valid JSON.

Use exactly this structure:

{
    "overall_summary": "",
    "overall_score": 0,
    "performance_level": "",
    "strengths": [],
    "weaknesses": [],
    "technical_assessment": "",
    "communication_assessment": "",
    "problem_solving_assessment": "",
    "recommendations": []
}

Rules:

1. overall_score must be an integer from 0 to 100.
2. Base the report only on the supplied interview data.
3. Do not invent information.
4. strengths and weaknesses must be arrays of strings.
5. recommendations must be an array of strings.
6. Keep the report concise but useful.
7. Return JSON only.

INTERVIEW DATA:

"""


def generate_interview_report(
    role: str,
    career_profile: dict,
    turns: list[dict],
    overall_score: float,
) -> dict:

    ai = AIEngine(
        primary=GroqProvider()
    )

    interview_data = {
        "role": role,
        "career_profile": career_profile,
        "overall_score_from_answers": overall_score,
        "turns": turns,
    }

    prompt = (
        REPORT_PROMPT
        + "\n"
        + str(interview_data)
    )

    return ai.generate_json(
        prompt,
        temperature=0.1,
        max_tokens=2500,
    )