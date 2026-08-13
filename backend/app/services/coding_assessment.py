import json
from typing import Any

from app.ai_engine.router import AIEngine
from app.ai_engine.providers.groq_provider import GroqProvider


CODING_SYSTEM_PROMPT = """
You are SAARTHI Coding Assessment AI.

Your job is to create and evaluate coding assessments for candidates.

NON-NEGOTIABLE RULES:

1. Never invent candidate experience.
2. Use the candidate's career profile to choose an appropriate difficulty.
3. Prefer practical problems relevant to the candidate's target role.
4. Do not reveal hidden evaluation criteria.
5. Do not create ambiguous or impossible requirements.
6. Return ONLY valid JSON.
7. Do not provide the solution when generating a problem.
8. When evaluating code, never claim that code was actually executed unless
   an execution result is explicitly supplied.
"""


def _engine() -> AIEngine:
    return AIEngine(
        primary=GroqProvider()
    )


def _safe_json(value: Any) -> str:
    return json.dumps(
        value,
        ensure_ascii=False,
        default=str,
    )


def generate_coding_problem(
    *,
    target_role: str | None,
    skills: list,
    projects: list,
    language: str,
) -> dict:

    prompt = f"""
{CODING_SYSTEM_PROMPT}

Generate ONE coding assessment appropriate for this candidate.

TARGET ROLE:
{target_role or "General Software Role"}

KNOWN SKILLS:
{_safe_json(skills)}

PROJECTS:
{_safe_json(projects)}

PROGRAMMING LANGUAGE:
{language}

Choose a difficulty appropriate for the candidate.

The problem should test practical programming ability relevant to
the target role.

Return EXACTLY:

{{
    "problem_title": "",
    "problem_statement": "",
    "difficulty": "easy|medium|hard",
    "input_format": "",
    "output_format": "",
    "constraints": [],
    "examples": [
        {{
            "input": "",
            "output": "",
            "explanation": ""
        }}
    ]
}}

IMPORTANT:

- Do not provide solution code.
- Do not provide pseudocode.
- Do not provide the answer.
- Do not invent candidate achievements.
"""

    result = _engine().generate_json(
        prompt,
        temperature=0.2,
        max_tokens=2500,
    )

    if not isinstance(result, dict):
        raise ValueError(
            "AI returned an invalid coding problem."
        )

    return result


def evaluate_coding_solution(
    *,
    target_role: str | None,
    language: str,
    problem_title: str,
    problem_statement: str,
    submitted_code: str,
) -> dict:

    prompt = f"""
{CODING_SYSTEM_PROMPT}

Evaluate the candidate's submitted coding solution.

TARGET ROLE:
{target_role or "General Software Role"}

LANGUAGE:
{language}

PROBLEM TITLE:
{problem_title}

PROBLEM STATEMENT:
{problem_statement}

SUBMITTED CODE:
{submitted_code}

Evaluate the solution for:

- correctness
- problem understanding
- algorithm quality
- time complexity
- space complexity
- code quality
- edge cases

IMPORTANT:

This V1 evaluation does NOT execute arbitrary candidate code.

Therefore:

- Do not claim the code passed actual test cases.
- Do not claim actual runtime measurements.
- Infer correctness from static reasoning.
- Clearly identify potential issues.

Return EXACTLY:

{{
    "score": 0,
    "correctness": 0,
    "code_quality": 0,
    "algorithm": 0,
    "edge_cases": 0,
    "time_complexity": "",
    "space_complexity": "",
    "strengths": [],
    "weaknesses": [],
    "recommendations": [],
    "summary": "",
    "passed": false
}}

Rules:

- All numeric scores must be integers from 0 to 100.
- score is the overall score.
- passed should be true only when the solution appears sufficiently
  correct based on static analysis.
"""

    result = _engine().generate_json(
        prompt,
        temperature=0.1,
        max_tokens=2500,
    )

    if not isinstance(result, dict):
        raise ValueError(
            "AI returned an invalid coding evaluation."
        )

    return result