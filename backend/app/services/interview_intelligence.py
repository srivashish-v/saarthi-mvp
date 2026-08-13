from app.ai_engine.router import AIEngine
from app.ai_engine.providers.groq_provider import GroqProvider


INTERVIEW_GENERATION_PROMPT = """
You are SAARTHI, an AI interviewer.

Your job is to create a personalized interview based ONLY on the candidate
career profile provided below.

Do NOT invent candidate experience, projects, skills, education, or achievements.

Generate interview questions that progressively test the candidate.

Return ONLY valid JSON.

Use exactly this structure:

{
    "questions": [
        {
            "question_number": 1,
            "question": "",
            "question_type": "",
            "reason": ""
        }
    ]
}

Rules:

1. Generate exactly the requested number of questions.
2. Questions must be personalized to the candidate.
3. Start with an appropriate warm-up question.
4. Include questions about the candidate's actual projects or experience.
5. Include technical questions based on the candidate's actual skills.
6. Include at least one scenario/problem-solving question.
7. Do not ask about skills that are not present in the profile unless clearly
   framed as a gap or optional challenge.
8. Avoid duplicate questions.
9. Increase difficulty gradually.
10. question_type must be one of:
   - introduction
   - experience
   - project
   - technical
   - behavioral
   - problem_solving
11. Keep each question concise.
12. Return JSON only.

CANDIDATE PROFILE:

"""


def generate_interview_questions(
    career_profile: dict,
    total_questions: int = 5,
) -> dict:

    ai = AIEngine(
        primary=GroqProvider()
    )

    prompt = (
        INTERVIEW_GENERATION_PROMPT
        + f"\nGenerate exactly {total_questions} questions.\n\n"
        + str(career_profile)
    )

    return ai.generate_json(
        prompt,
        temperature=0.3,
        max_tokens=2500,
    )