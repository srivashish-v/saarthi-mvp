SAARTHI FINAL INTEGRATION PATCH

Apply to EXISTING project only. Do not replace backend/database/migrations.

Copy:
1) src/api/* -> frontend/src/api/
2) src/pages/* -> frontend/src/pages/
3) src/components/Chatbot.tsx -> frontend/src/components/Chatbot.tsx
4) src/App.tsx -> frontend/src/App.tsx

Keep your current backend main.py because you already applied the working CORS fix.

Flow:
Login -> Role Selection -> Resume Upload OR Resume Creator -> Dashboard -> Interview + SKEELY -> Coding -> Final Report -> Career Plan / Roadmap Questions -> Roadmap -> Dashboard.

Global chat uses POST /chat/message with current page context.
SKEELY: supplied backend has no dedicated HTTP router; the interview page can show local camera UI and dashboard shows backend SKEELY metrics when available. Do not claim the browser camera is being uploaded to the backend unless a SKEELY endpoint is added later.
