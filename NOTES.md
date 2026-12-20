# Project Notes — Expense Splitter (IITR Hostel Edition)

## Tools Used

- **Version Control:** Git (`2.56.1`), GitHub CLI (`gh 2.106.1`)
- **Database:** PostgreSQL via Supabase (`backend/schema.sql`)
- **Backend:** Python (`3.14.10`), `uv` (`0.13.13`), FastAPI (`0.168.3`), Pydantic (`2.14.4`), `pwdlib[argon2]` (`0.4.2`), `PyJWT` (`2.15.1`), `psycopg[binary]` (`3.3.10`), `python-dotenv` (`1.2.4`)
- **Frontend (planned):** React (JavaScript)

## What Broke & How I Fixed It

- **2026-12-20 (`GET /health/db` failed with `500`):** My Supabase database password had a `@` symbol inside `DATABASE_URL`. In a database link (`postgresql://user:password@host:port/db`), `@` separates the password from the server address, so Psycopg read part of the password as the hostname and failed to connect. **Fix:** URL-encoded special characters in the password inside `backend/.env` (`@` → `%40`), and `/health/db` returned `200`. *(Also added `JWT_EXPIRE_MINUTES=60` to `backend/.env`.)*
- **2026-12-20 (`POST /auth/signup` wiring bugs):** Had three mismatches while connecting files: `main.py` imported `schemas` while the file was named `schema.py`, called `get_connection()` instead of `get_conn()`, and `psycopg.connect(...)` returned tuples instead of dicts so Pydantic couldn't match field names. **Fix:** Renamed to `backend/schemas.py`, called `get_conn()`, added `row_factory=dict_row` in `db.py`, loaded `.env` relative to `db.py` using `Path(__file__).with_name(".env")`, and added `logger.exception(...)` in `health_db`.

## What I Learned

- **2026-12-12 (Web Architecture):** Learned that React code runs in the browser, so anyone can inspect it or modify requests. That's why database credentials and important validations should stay on the backend (FastAPI) instead of the frontend.

- **2026-12-12 (Git Workflow):** Understood the difference between `origin` (my fork) and `upstream` (the original repository). Also learned how to open the initial PR against `main` and target my personal branch (`jaydeeppatel-ai`) for all future PRs.

- **2026-12-17 (PostgreSQL & Schema Design):**
  - Used a separate `group_members` table to handle the many-to-many relationship between users and groups. Added `UNIQUE (group_id, user_id)` to make sure the same user can't join a group more than once.
  - Decided to store money as `BIGINT` in paise instead of using `FLOAT`, since floating-point values can cause rounding issues and `INTEGER` has a smaller storage range. Also used `TIMESTAMPTZ` for timestamps so they are handled with time zone information and stored in UTC.
  - Used `ON DELETE CASCADE` for dependent records like `splits`, `group_members`, and `expenses` when a group is deleted. Avoided cascading deletes on user foreign keys to prevent accidentally deleting financial history.
  - Learned that PostgreSQL automatically creates indexes for primary keys and unique constraints, but not for every foreign key. So I added indexes on `group_members.user_id` and `expenses.group_id` to make lookups more efficient.
  - Understood that SQL `CHECK` constraints can only validate the current row, not data across multiple rows. So checking whether the sum of all splits equals the original expense amount needs to be handled in FastAPI inside a database transaction.

- **2026-12-20 (FastAPI, Auth & Groups):**
  - Used separate Pydantic request and response models (`SignupRequest` vs `UserResponse`) so passwords and hashes are never returned. Used `mode="before"` to strip/lowercase emails and trim group names before validation, and rejected whitespace-only passwords.
  - Hashed passwords with Argon2 (`pwdlib`) instead of storing plaintext or using two-way encryption, and verified with `verify()` (reads the stored salt and compares in constant time).
  - Learned that JWT payloads are Base64URL-encoded (readable by anyone), not encrypted, so only `sub`, `iat`, and `exp` belong in them. Always pin `algorithms=["HS256"]` and `options={"require": ["sub", "iat", "exp"]}` when decoding.
  - Returned the same generic `401` (`"Invalid email or password"`) for both unknown emails and wrong passwords to prevent user enumeration, used `HTTPBearer(auto_error=False)` for consistent `401` responses, and still queried `users` in `get_current_user` in case an account was deleted after token issue.
  - Used Psycopg 3 `%s` parameterized queries with tuples (like `(email,)`) to stop SQL injection, caught `UniqueViolation` instead of `SELECT`-before-`INSERT` to avoid race conditions (`409`), and used `RETURNING` to avoid extra queries.
  - Wrapped `INSERT INTO groups` and `INSERT INTO group_members` in one `with get_conn() as conn:` transaction so they succeed or roll back together. Always took `created_by` from `current_user["id"]` (never the request body), and used `JOIN group_members` in `GET /groups` so every member—not just the creator—sees their groups.
