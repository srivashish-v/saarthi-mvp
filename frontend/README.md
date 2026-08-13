# SAARTHI V1 frontend

Install and run with `npm install` then `npm run dev`. Set `VITE_API_BASE_URL` to the FastAPI origin (no trailing slash).

The API modules isolate all backend integration. Auth endpoints are wired to the supplied contract. Other module functions intentionally require endpoint paths to be supplied by the actual backend contract, so the UI never guesses production APIs or fabricates backend results.
