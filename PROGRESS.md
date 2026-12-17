# Project Progress — Expense Splitter (IITR Hostel Edition)

- **Current Date:** 2026-12-17
- **Deadline:** 2026-01-10 (24 days remaining; 22 working days before 9–10 Jan buffer)
- **Current Week:** Week 1 (12–18 Dec) — *Behind schedule; catching up over 17–18 Dec*
- **Current Branch:** `week1-db-and-auth` (PRs target `upstream/jaydeeppatel-ai`)
- **Last Commit:** `aaf795e` (2026-12-12) — `Merge pull request #33 from jaydeeppatel-ai/docs/initial-plan`

## Done
- [x] Forked `kavyachandak07/Expense-Splitter` and cloned locally
- [x] Merged initial README-only plan PR (#33) into `jaydeeppatel-ai`
- [x] Synced local `jaydeeppatel-ai` branch and branched `week1-db-and-auth`
- [x] Week 1, Step 1: Client–server–DB architecture, HTTP/REST basics, Git workflow
- [x] Week 1, Step 2: Learned relational DB/constraints, passed concept check & explain-back
- [x] Wrote `backend/schema.sql` (5 tables: `users`, `groups`, `group_members`, `expenses`, `splits` + 2 FK indexes)

## Next
- [ ] Run `backend/schema.sql` in Supabase SQL Editor, verify 5 tables, and commit checkpoint
- [ ] Week 1, Step 3: Study FastAPI Request Body, Security (`pwdlib` + `PyJWT`), & Psycopg 3 → build signup/login + create group endpoints
- [ ] Week 1, Step 4: Install Node.js LTS + React (Vite) minimal UI for auth & groups + Week 1 PR to `jaydeeppatel-ai`

## Blockers / Pending Setup
- Node.js LTS needs to be installed before Week 1, Step 4 (React setup)
- Supabase project connection string (`DATABASE_URL`) needed for Step 2/3
