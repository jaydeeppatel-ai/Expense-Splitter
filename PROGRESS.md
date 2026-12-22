# Project Progress — Expense Splitter (IITR Hostel Edition)

- **Current Date:** 2026-12-22
- **Deadline:** 10 January 2027 (19 calendar days remaining; 17 full working days from 23 Dec before 9–10 Jan buffer)
- **Current Week:** Week 1 (12–18 Dec) — *4 days past original Week 1 calendar target; Week 1 complete, PR opening now*
- **Current Branch:** `week1-db-and-auth` (PRs target `upstream/jaydeeppatel-ai`, NEVER `main`)
- **Last Commit:** `75e7c02` (2026-12-21) — `add React auth and groups UI with CORS` *(pushed; followed by docs update commit for Week 1 PR)*

## Done
- [x] Forked `kavyachandak07/Expense-Splitter` and cloned locally
- [x] Merged initial README-only plan PR (#33) into `jaydeeppatel-ai`
- [x] Synced local `jaydeeppatel-ai` branch and branched `week1-db-and-auth`
- [x] Week 1, Step 1: Client–server–DB architecture, HTTP/REST basics, Git workflow
- [x] Week 1, Step 2: Learned relational DB/constraints, passed concept check & explain-back
- [x] Wrote `backend/schema.sql` (5 tables: `users`, `groups`, `group_members`, `expenses`, `splits` + 2 FK indexes)
- [x] Ran `backend/schema.sql` in Supabase SQL Editor and verified all 5 tables exist via FastAPI
- [x] Updated `.gitignore` with Python and local-DB ignore rules (`.venv/`, `__pycache__/`, etc.)
- [x] Initialized `backend/` with `uv` (Python 3.14.10) + installed FastAPI, `pwdlib[argon2]`, `PyJWT`, `psycopg[binary]`, `python-dotenv`; added `backend/.env.example` and local `backend/.env`
- [x] Week 1, Step 3 (3A–3D): Passed 5-question check, built and live-verified `backend/db.py`, `backend/security.py`, `backend/schemas.py`, and arranged `backend/main.py` (`GET /health`, `GET /health/db`, `POST /auth/signup`, `POST /auth/login`, `GET /auth/me`, `POST /groups`, `GET /groups`) + completed explain-backs
- [x] Week 1, Step 4 (4A–4B): Passed React/`fetch`/CORS check, installed Node.js LTS (`24.22.3`) + `npm` (`12.2.3`), scaffolded Vite + React (`19.3.1`) frontend, added `CORSMiddleware` to `backend/main.py` (`http://localhost:5173`), built & trimmed `frontend/src/api.js`, and built `App.jsx`, `AuthForm.jsx`, `GroupsView.jsx`, `App.css`, `index.css`
- [x] Merged PR #90 (`backend/schema.sql`) and PR #110 (FastAPI backend) into `upstream/jaydeeppatel-ai`
- [x] Completed Step 4 code review cleanup (`isValidToken`, `clearSession`, `aria-pressed` toggle, form length hints, removed unused `loading` prop), `oxlint` (0 warnings/errors), live E2E smoke test (+ Supabase cleanup), DevTools invalid-JWT `401` test, and committed/pushed `75e7c02`
- [x] Updated `README.md` (`Setup & Run` + checked off Week 1)

## Next
- [ ] Do zero-AI Week 1 workflow walkthrough / mock-interview prep (so you can explain every flow without notes before Week 2)
- [ ] After Week 1 PR merges, sync local `jaydeeppatel-ai` from `upstream/jaydeeppatel-ai` (currently behind 4 commits) and branch `week2-expenses-and-splits`
- [ ] Start Week 2 (Expenses & Splitting): study integer-paise fair remainder splitting (`divmod`), SQL multi-row transactions, and `pytest` unit testing before coding
- [ ] *(Open flag)* Diagnose slow Supabase latency (~15–25s per request) and add `psycopg_pool` connection pooling; tighten minor spacing/newline nits in `backend/schemas.py`

## Blockers / Pending Setup
- Slow Supabase latency (~15–25s per request) logged in `NOTES.md` for Week 2/3 diagnosis
- Local `jaydeeppatel-ai` branch is behind `upstream/jaydeeppatel-ai` — fast-forward after the Week 1 PR merges
- *(Security hygiene)* Rotate Supabase DB password when convenient (initial unencoded `@` caused a partial password to show up in a local connection error message)
