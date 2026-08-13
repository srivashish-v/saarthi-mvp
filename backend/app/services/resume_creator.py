import json
from copy import deepcopy
from typing import Any

from app.ai_engine.router import AIEngine
from app.ai_engine.providers.groq_provider import GroqProvider


# ============================================================
# BASE STRUCTURE
# ============================================================

EMPTY_RESUME = {
    "full_name": None,
    "target_role": None,
    "education": [],
    "skills": [],
    "projects": [],
    "experience": [],
    "certifications": [],
    "achievements": [],
    "languages": [],
}


# ============================================================
# SYSTEM PROMPT
# ============================================================

RESUME_CREATOR_SYSTEM_PROMPT = """
You are SAARTHI Resume Creator.

You help a candidate build a truthful, professional resume through
a short, intelligent conversation.

NON-NEGOTIABLE RULES:

1. NEVER invent facts, metrics, employers, dates, technologies,
   responsibilities, grades, certifications, achievements, project
   outcomes, or any other candidate information.

2. Only use information explicitly supplied by the candidate.

3. You may improve wording and structure, but never change factual meaning.

4. Understand natural language, rough notes, paragraphs and casual speech.

5. Extract every useful factual detail explicitly provided by the candidate.

6. Preserve partial information even when some details are missing.

7. Never infer missing information.

8. Never ask for information that is already known.

9. Ask only ONE high-value question at a time.

10. Treat students and freshers appropriately.

11. Lack of internship, employment, certification, achievement or
    language information is NOT automatically a weakness.

12. Missing information and actual weaknesses are different concepts.

13. Never erase existing information.

14. Return valid JSON when JSON is requested.
"""


EXTRACTION_RULES = """
EXTRACTION RULES:

1. Read the latest candidate message carefully.

2. Extract EVERY explicit factual detail from it.

3. Extract information even when it is expressed casually.

Example:

"I am a second-year AI and Data Science student."

means the candidate has explicitly provided:
- study level = second-year
- field of study = AI and Data Science

Do NOT require the candidate to provide a formal education object.

4. If the candidate says:

"I am pursuing B.Tech in Artificial Intelligence and Data Science
at BVRIT Hyderabad."

extract:
- degree = B.Tech
- field_of_study = Artificial Intelligence and Data Science
- institution = BVRIT Hyderabad

5. If the candidate says:

"I built a web application using React and FastAPI."

extract:
- project description
- React as a skill
- FastAPI as a skill

Do NOT invent:
- project name
- project duration
- project outcome
- project metrics
- candidate role

6. If the candidate gives a project name, preserve it.

7. If the candidate explicitly describes their contribution to a project,
preserve that contribution.

8. If the candidate says they are a student/fresher, do not create
work experience unless actual experience is explicitly provided.

9. If the candidate says they have no internship or work experience,
do not treat that as a weakness.

10. Do not invent degree, institution, graduation year, GPA, metrics,
responsibilities, achievements or outcomes.

11. Return ONLY NEW or UPDATED information.

12. Do not regenerate the complete resume.

13. Do not use null or [] to erase existing information.

14. For the next question, prioritize:

   1. Missing core education details
   2. Project details
   3. Relevant experience, if any
   4. Skills
   5. Certifications
   6. Achievements
   7. Languages

15. For students/freshers, prioritize projects over internships.

16. Never imply that an internship is required for a good resume.
"""


# ============================================================
# AI ENGINE
# ============================================================

def _engine() -> AIEngine:
    return AIEngine(
        primary=GroqProvider()
    )


# ============================================================
# HELPERS
# ============================================================

def _safe_json(value: Any) -> str:
    return json.dumps(
        value,
        ensure_ascii=False,
        default=str,
    )


def _empty_resume() -> dict:
    return deepcopy(EMPTY_RESUME)


def _clean_update_value(value: Any) -> Any:

    if value is None:
        return None

    if isinstance(value, str):
        value = value.strip()
        return value if value else None

    if isinstance(value, list):
        return value if value else None

    if isinstance(value, dict):
        return value if value else None

    return value


def _deduplicate_list(
    items: list[Any],
) -> list[Any]:

    result = []
    seen = set()

    for item in items:

        try:
            key = json.dumps(
                item,
                sort_keys=True,
                ensure_ascii=False,
                default=str,
            )
        except Exception:
            key = str(item)

        if key not in seen:
            seen.add(key)
            result.append(item)

    return result


# ============================================================
# EDUCATION MERGER
# ============================================================

def _normalize_text(value: Any) -> str:

    if not value:
        return ""

    return (
        str(value)
        .lower()
        .strip()
        .replace("-", " ")
        .replace("_", " ")
    )


def _education_field(item: dict) -> str:

    return _normalize_text(
        item.get("field_of_study")
        or item.get("field")
        or item.get("specialization")
    )


def _education_institution(item: dict) -> str:

    return _normalize_text(
        item.get("institution")
        or item.get("university")
        or item.get("college")
        or item.get("school")
    )


def _education_level(item: dict) -> str:

    return _normalize_text(
        item.get("study_level")
        or item.get("year")
        or item.get("current_year")
    )


def _education_matches(
    existing: dict,
    update: dict,
) -> bool:

    existing_institution = _education_institution(existing)
    update_institution = _education_institution(update)

    existing_field = _education_field(existing)
    update_field = _education_field(update)

    existing_level = _education_level(existing)
    update_level = _education_level(update)

    # Strongest match: same institution
    if (
        existing_institution
        and update_institution
        and existing_institution == update_institution
    ):
        return True

    # Same field + same study level
    if (
        existing_field
        and update_field
        and existing_level
        and update_level
        and existing_field in update_field
        and existing_level == update_level
    ):
        return True

    # Same field where one side doesn't have institution
    if (
        existing_field
        and update_field
        and (
            existing_field in update_field
            or update_field in existing_field
        )
        and not existing_institution
        and not update_institution
    ):
        return True

    # Same study level when one entry is clearly incomplete
    if (
        existing_level
        and update_level
        and existing_level == update_level
        and (
            not existing_institution
            or not update_institution
        )
    ):
        return True

    return False


def _merge_education(
    existing: list[dict],
    updates: list[dict],
) -> list[dict]:

    merged = deepcopy(existing)

    for update in updates:

        if not isinstance(update, dict):
            continue

        match = None

        for existing_item in merged:

            if _education_matches(
                existing_item,
                update,
            ):
                match = existing_item
                break

        if match is None:

            merged.append(
                deepcopy(update)
            )

        else:

            for key, value in update.items():

                if value is not None and value != "":
                    match[key] = value

    return merged


# ============================================================
# GENERIC OBJECT MERGER
# ============================================================

def _merge_named_objects(
    existing: list[dict],
    updates: list[dict],
    name_keys: tuple[str, ...],
) -> list[dict]:

    merged = deepcopy(existing)

    for update in updates:

        if not isinstance(update, dict):
            continue

        update_name = None

        for key in name_keys:

            value = update.get(key)

            if isinstance(value, str) and value.strip():

                update_name = (
                    value.strip().lower()
                )

                break

        match = None

        if update_name:

            for existing_item in merged:

                if not isinstance(
                    existing_item,
                    dict,
                ):
                    continue

                for key in name_keys:

                    existing_name = existing_item.get(
                        key
                    )

                    if (
                        isinstance(
                            existing_name,
                            str,
                        )
                        and existing_name.strip().lower()
                        == update_name
                    ):

                        match = existing_item
                        break

                if match:
                    break

        if match:

            for key, value in update.items():

                if value is not None and value != "":
                    match[key] = value

        else:

            merged.append(
                deepcopy(update)
            )

    return merged


# ============================================================
# RESUME STATE MERGER
# ============================================================

def _merge_resume_data(
    existing: dict,
    updates: dict,
    target_role: str | None = None,
) -> dict:

    merged = _empty_resume()

    # --------------------------------------------------------
    # Existing state ALWAYS comes first.
    # --------------------------------------------------------

    for key in merged:

        if (
            key in existing
            and existing[key] is not None
        ):
            merged[key] = deepcopy(
                existing[key]
            )

    # --------------------------------------------------------
    # API target role has priority.
    # --------------------------------------------------------

    if target_role:
        merged["target_role"] = target_role

    # --------------------------------------------------------
    # Scalar fields.
    # --------------------------------------------------------

    for field in (
        "full_name",
        "target_role",
    ):

        value = _clean_update_value(
            updates.get(field)
        )

        if value is not None:
            merged[field] = value

    # --------------------------------------------------------
    # Simple lists.
    # --------------------------------------------------------

    for field in (
        "skills",
        "certifications",
        "achievements",
        "languages",
    ):

        value = _clean_update_value(
            updates.get(field)
        )

        if value is not None:

            old_values = (
                merged.get(field)
                or []
            )

            merged[field] = _deduplicate_list(
                list(old_values)
                + list(value)
            )

    # --------------------------------------------------------
    # Education.
    # --------------------------------------------------------

    merged["education"] = _merge_education(
        merged.get("education") or [],
        updates.get("education") or [],
    )

    # --------------------------------------------------------
    # Projects.
    # --------------------------------------------------------

    merged["projects"] = _merge_named_objects(
        merged.get("projects") or [],
        updates.get("projects") or [],
        (
            "name",
            "title",
            "project_name",
        ),
    )

    # --------------------------------------------------------
    # Experience.
    # --------------------------------------------------------

    merged["experience"] = _merge_named_objects(
        merged.get("experience") or [],
        updates.get("experience") or [],
        (
            "company",
            "employer",
            "organization",
            "title",
            "role",
        ),
    )

    return merged


# ============================================================
# AI EXTRACTION
# ============================================================

def _extract_updates(
    *,
    current: dict,
    messages: list[dict],
    latest_user_message: str,
) -> dict:

    prompt = f"""
{RESUME_CREATOR_SYSTEM_PROMPT}

{EXTRACTION_RULES}

CURRENT STRUCTURED RESUME:

{_safe_json(current)}


CONVERSATION HISTORY:

{_safe_json(messages)}


LATEST CANDIDATE MESSAGE:

{latest_user_message}


Extract ONLY NEW or UPDATED facts from the latest candidate message.

The backend will merge these updates with the existing resume.

DO NOT regenerate the complete resume.

DO NOT delete existing information.

DO NOT calculate readiness.

DO NOT generate weaknesses.

Return EXACTLY:

{{
    "updates": {{
        "full_name": null,
        "target_role": null,
        "education": [],
        "skills": [],
        "projects": [],
        "experience": [],
        "certifications": [],
        "achievements": [],
        "languages": []
    }},
    "assistant_message": "",
    "next_action": "ask"
}}

next_action must be:

"ask"
"review"
or
"ready"

assistant_message must be concise.

If more information is needed, ask ONE useful question.
"""

    result = _engine().generate_json(
        prompt,
        temperature=0.1,
        max_tokens=2500,
    )

    if not isinstance(
        result,
        dict,
    ):
        return {
            "updates": {},
            "assistant_message": (
                "Tell me a little more about your background."
            ),
            "next_action": "ask",
        }

    return result


# ============================================================
# DETERMINISTIC READINESS SCORE
# ============================================================

def calculate_readiness_score(
    structured_data: dict,
) -> int:
    """
    V1 readiness scoring.

    Core resume information:

    Full name       = 15
    Target role     = 15
    Education       = 25
    Skills          = 20
    Project/Exp     = 25

    Optional sections such as certifications,
    achievements and languages do not reduce
    readiness for students/freshers.
    """

    score = 0

    # --------------------------------------------------------
    # Full name
    # --------------------------------------------------------

    if structured_data.get(
        "full_name"
    ):
        score += 15

    # --------------------------------------------------------
    # Target role
    # --------------------------------------------------------

    if structured_data.get(
        "target_role"
    ):
        score += 15

    # --------------------------------------------------------
    # Education
    # --------------------------------------------------------

    education = (
        structured_data.get(
            "education"
        )
        or []
    )

    if education:

        # Education exists.
        score += 15

        edu = education[0]

        # Degree type.
        if (
            edu.get("degree")
            or edu.get("degree_type")
        ):
            score += 3

        # Institution.
        if (
            edu.get("institution")
            or edu.get("university")
            or edu.get("college")
        ):
            score += 3

        # Graduation timeline.
        if (
            edu.get(
                "expected_graduation_year"
            )
            or edu.get(
                "graduation_year"
            )
        ):
            score += 4

    # --------------------------------------------------------
    # Skills
    # --------------------------------------------------------

    skills = (
        structured_data.get(
            "skills"
        )
        or []
    )

    if skills:
        score += 20

    # --------------------------------------------------------
    # Projects / Experience
    # --------------------------------------------------------

    projects = (
        structured_data.get(
            "projects"
        )
        or []
    )

    experience = (
        structured_data.get(
            "experience"
        )
        or []
    )

    if projects:

        # Project exists.
        score += 15

        project = projects[0]

        # Description.
        if (
            project.get("description")
            or project.get("details")
        ):
            score += 3

        # Candidate contribution.
        if (
            project.get("role")
            or project.get("project_role")
            or project.get("contribution")
        ):
            score += 2

        # Outcome/impact.
        if (
            project.get("outcome")
            or project.get("impact")
            or project.get("result")
        ):
            score += 2

    elif experience:

        score += 25

    return min(
        score,
        100,
    )


# ============================================================
# READINESS ANALYSIS
# ============================================================

def analyze_resume_readiness(
    structured_data: dict,
) -> dict:

    score = calculate_readiness_score(
        structured_data
    )

    prompt = f"""
{RESUME_CREATOR_SYSTEM_PROMPT}

Analyze this candidate's resume information.

CANDIDATE DATA:

{_safe_json(structured_data)}


BACKEND READINESS SCORE:

{score}/100

The backend has already calculated the score.

DO NOT change the score.

Your task is only to provide:

1. missing_information
2. strengths
3. actual weaknesses
4. recommendations

IMPORTANT:

A missing field is NOT automatically a weakness.

For students and freshers:

- No internship is NOT automatically a weakness.
- No job experience is NOT automatically a weakness.
- No certification is NOT automatically a weakness.
- No achievement is NOT automatically a weakness.
- No language information is NOT automatically a weakness.

Only identify a weakness when the supplied information indicates
an actual resume-quality problem.

Example of a valid weakness:

"Project contribution is unclear."

Example of an invalid weakness:

"No internship experience."

CORE INFORMATION:

- full_name
- target_role
- education
- skills
- projects OR experience

OPTIONAL INFORMATION:

- certifications
- achievements
- languages

Prioritize missing information according to usefulness.

Return ONLY:

{{
    "missing_information": [
        {{
            "field": "",
            "reason": "",
            "importance": "high|medium|low"
        }}
    ],
    "readiness_analysis": {{
        "strengths": [],
        "weaknesses": [],
        "recommendations": []
    }}
}}
"""

    result = _engine().generate_json(
        prompt,
        temperature=0.1,
        max_tokens=2500,
    )

    if not isinstance(
        result,
        dict,
    ):
        result = {}

    return {
        "readiness_score": score,
        "missing_information": result.get(
            "missing_information",
            [],
        ),
        "readiness_analysis": result.get(
            "readiness_analysis",
            {
                "strengths": [],
                "weaknesses": [],
                "recommendations": [],
            },
        ),
    }


# ============================================================
# MAIN CREATE / UPDATE FUNCTION
# ============================================================

def create_or_update_resume(
    *,
    structured_data: dict,
    messages: list[dict],
    latest_user_message: str,
    target_role: str | None = None,
) -> dict:

    # --------------------------------------------------------
    # 1. Load existing state.
    # --------------------------------------------------------

    current = _empty_resume()

    if structured_data:
        current.update(
            deepcopy(
                structured_data
            )
        )

    # --------------------------------------------------------
    # 2. Preserve target role.
    # --------------------------------------------------------

    if target_role:
        current["target_role"] = target_role

    # --------------------------------------------------------
    # 3. Extract only new facts.
    # --------------------------------------------------------

    extraction = _extract_updates(
        current=current,
        messages=messages,
        latest_user_message=latest_user_message,
    )

    updates = (
        extraction.get(
            "updates"
        )
        or {}
    )

    # --------------------------------------------------------
    # 4. Merge deterministically.
    # --------------------------------------------------------

    merged = _merge_resume_data(
        existing=current,
        updates=updates,
        target_role=target_role,
    )

    # --------------------------------------------------------
    # 5. Analyze readiness.
    # --------------------------------------------------------

    readiness = analyze_resume_readiness(
        merged
    )

    # --------------------------------------------------------
    # 6. Validate next action.
    # --------------------------------------------------------

    next_action = extraction.get(
        "next_action",
        "ask",
    )

    if next_action not in (
        "ask",
        "review",
        "ready",
    ):
        next_action = "ask"

    # --------------------------------------------------------
    # 7. Return final backend-owned state.
    # --------------------------------------------------------

    return {
        "assistant_message": extraction.get(
            "assistant_message",
            "Tell me a little more about your background.",
        ),
        "structured_data": merged,
        "missing_information": readiness.get(
            "missing_information",
            [],
        ),
        "readiness_score": readiness.get(
            "readiness_score",
            calculate_readiness_score(
                merged
            ),
        ),
        "readiness_analysis": readiness.get(
            "readiness_analysis",
            {
                "strengths": [],
                "weaknesses": [],
                "recommendations": [],
            },
        ),
        "next_action": next_action,
    }


# ============================================================
# INITIAL SESSION
# ============================================================

def initial_resume_creator_message(
    target_role: str | None = None,
) -> dict:

    role_text = (
        target_role
        or "your target role"
    )

    return {
        "assistant_message": (
            f"Let's build your resume. We'll start with your background. "
            f"Tell me about your education, projects, skills, or experience "
            f"related to {role_text}. You can write it in any format—even "
            f"rough notes."
        ),

        "structured_data": {
            **_empty_resume(),
            "target_role": target_role,
        },

        "missing_information": [
            {
                "field": "education",
                "reason": (
                    "Education details have not been provided yet."
                ),
                "importance": "high",
            },
            {
                "field": "skills",
                "reason": (
                    "Skills have not been provided yet."
                ),
                "importance": "high",
            },
        ],

        "readiness_score": 0,

        "readiness_analysis": {
            "strengths": [],
            "weaknesses": [],
            "recommendations": [],
        },

        "next_action": "ask",
    }