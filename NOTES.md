# Project Notes — Expense Splitter (IITR Hostel Edition)

## Tools Used

- **Version Control:** Git (`2.56.1`), GitHub CLI (`gh 2.106.1`)
- **Database:** PostgreSQL via Supabase (`backend/schema.sql`)
- **Backend (planned):** Python (`3.14.10`), `uv`, FastAPI
- **Frontend (planned):** React (JavaScript)

## What Broke & How I Fixed It

*(Log bugs, error messages, and root fixes here as we build.)*

## What I Learned

- **2026-12-12 (Web Architecture):** Learned that React code runs in the browser, so anyone can inspect it or modify requests. That's why database credentials and important validations should stay on the backend (FastAPI) instead of the frontend.

- **2026-12-12 (Git Workflow):** Understood the difference between `origin` (my fork) and `upstream` (the original repository). Also learned how to open the initial PR against `main` and target my personal branch (`jaydeeppatel-ai`) for all future PRs.

- **2026-12-17 (PostgreSQL & Schema Design):**
  - Used a separate `group_members` table to handle the many-to-many relationship between users and groups. Added `UNIQUE (group_id, user_id)` to make sure the same user can't join a group more than once.
  - Decided to store money as `BIGINT` in paise instead of using `FLOAT`, since floating-point values can cause rounding issues and `INTEGER` has a smaller storage range. Also used `TIMESTAMPTZ` for timestamps so they are handled with time zone information and stored in UTC.
  - Used `ON DELETE CASCADE` for dependent records like `splits`, `group_members`, and `expenses` when a group is deleted. Avoided cascading deletes on user foreign keys to prevent accidentally deleting financial history.
  - Learned that PostgreSQL automatically creates indexes for primary keys and unique constraints, but not for every foreign key. So I added indexes on `group_members.user_id` and `expenses.group_id` to make lookups more efficient.
  - Understood that SQL `CHECK` constraints can only validate the current row, not data across multiple rows. So checking whether the sum of all splits equals the original expense amount needs to be handled in FastAPI inside a database transaction.
