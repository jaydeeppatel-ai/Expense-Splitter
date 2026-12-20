# Project Progress — Expense Splitter (IITR Hostel Edition)

- **Current Date:** 2026-12-20
- **Deadline:** 10 January 2027 (21 days remaining; 19 full working days from 21 Dec before 9–10 Jan buffer)
- **Current Week:** Week 1 (12–18 Dec) — *2 days behind original Week 1 target; backend complete (uncommitted), Step 4 left*
- **Current Branch:** `week1-db-and-auth` (PRs target `upstream/jaydeeppatel-ai`)
- **Last Commit:** `ea18c14` (2026-12-17) — `add PostgreSQL schema with indexes and update tracking notes` *(Step 3 work is still uncommitted on disk)*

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

## Next
- [ ] Commit & push Step 3 files + updated `PROGRESS.md` and `NOTES.md` on `week1-db-and-auth`
- [ ] Week 1, Step 4 (Stage 3 — study first): React basics (`useState`, `useEffect`, forms), `fetch` with Bearer tokens, and FastAPI `CORSMiddleware` → understanding check
- [ ] Install Node.js LTS, scaffold React (Vite) frontend, add CORS to FastAPI, build minimal UI (signup/login/create & list groups), and open Week 1 PR targeting `upstream/jaydeeppatel-ai`
- [ ] *(Later, Week 3/4 polish)* Add `psycopg_pool` connection pooling for faster Supabase queries, and clean up minor spacing/newline nits in `backend/schemas.py`

## Blockers / Pending Setup
- Node.js LTS needs to be installed before Week 1, Step 4 (React setup)
- Step 3 work is not committed/pushed yet (`ea18c14` is still `HEAD`)
- *(Security hygiene)* Rotate Supabase DB password when convenient (initial unencoded `@` caused a partial password to show up in a local connection error message)
