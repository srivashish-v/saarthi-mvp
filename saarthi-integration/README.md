# SAARTHI V1 ↔ MVPP Integration Patch

This patch is regenerated from the uploaded SAARTHI MVPP backend and SAARTHI V1 frontend.

## Apply

Copy the contents of `frontend/src/api/` into your V1 project's `src/api/`.
Copy `frontend/.env` to the V1 project root as `.env`.
Copy `backend/app/main.py` over the existing backend `app/main.py`.

Do NOT replace the whole projects and do NOT replace the database or migrations.

## Start

Backend:

```powershell
cd D:\saarthi-mvp\backend
.\.venv\Scripts\activate
uvicorn app.main:app --reload --port 8000
```

Frontend:

```powershell
cd <your SAARTHI V1 folder>
npm run dev
```

## First end-to-end smoke test

1. Register a new account.
2. Login.
3. Open Dashboard and confirm GET /dashboard succeeds.
4. Select a target role.
5. Upload a real PDF/DOCX resume.
6. Confirm dashboard/profile data changes.
7. Start Resume Creator and send a message.
8. Start Coding Assessment.
9. Start Interview and answer questions.
10. Load interview report after completion.
11. Generate roadmap when prerequisites are satisfied.
12. Open global chat and send a message.

If one step fails, capture the browser Network response and backend terminal traceback; fix that contract before moving on.

## Important actual backend contract

Chat is `/chat/message`, not `/chat`.
Dashboard is `GET /dashboard`.
Resume upload is `POST /resume/upload` multipart.
Resume Creator uses `/resume-creator/start`, `/{session_id}`, `/{session_id}/message`, `/analyze`, `/finalize`.
Interview uses `/interview/start`, `/{id}/answer`, `/{id}/report`.
Coding uses `/coding/start`, `/{id}/submit`, `/{id}`, `/{id}/result`.
Roadmap generation is `POST /roadmap/generate`.

SKEELY currently has no dedicated HTTP router in the supplied backend; its dashboard aggregate is available via `/dashboard`.
