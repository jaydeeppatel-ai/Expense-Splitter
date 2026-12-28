import logging

import psycopg
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from db import get_conn
from schemas import (
    GroupCreateRequest,
    GroupMemberAddRequest,
    GroupMemberResponse,
    GroupResponse,
    LoginRequest,
    SignupRequest,
    TokenResponse,
    UserResponse,
)
from security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)

logger = logging.getLogger(__name__)
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)
bearer_scheme = HTTPBearer(auto_error=False)


# ---------- Auth helpers ----------
def unauthorized(detail: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
):
    if credentials is None:
        raise unauthorized("Not authenticated")

    try:
        user_id = decode_access_token(credentials.credentials)
    except ValueError:
        raise unauthorized("Invalid or expired token")

    with get_conn() as conn:
        user = conn.execute(
            "SELECT id, name, email, created_at FROM users WHERE id = %s",
            (user_id,),
        ).fetchone()

    if user is None:
        raise unauthorized("Invalid or expired token")

    return user


# ---------- Health ----------
@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/health/db")
def health_db():
    try:
        with get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
        return {"status": "ok", "db": "connected"}
    except Exception:
        logger.exception("Database health check failed")
        raise HTTPException(status_code=500, detail="Database connection failed")


# ---------- Auth ----------
@app.post(
    "/auth/signup",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def signup(payload: SignupRequest):
    password_hash = hash_password(payload.password)

    try:
        with get_conn() as conn:
            row = conn.execute(
                """
                INSERT INTO users (name, email, password_hash)
                VALUES (%s, %s, %s)
                RETURNING id, name, email, created_at
                """,
                (payload.name, payload.email, password_hash),
            ).fetchone()
    except psycopg.errors.UniqueViolation:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists",
        )

    return row


@app.post("/auth/login", response_model=TokenResponse)
def login(payload: LoginRequest):
    with get_conn() as conn:
        user = conn.execute(
            "SELECT id, password_hash FROM users WHERE email = %s",
            (payload.email,),
        ).fetchone()

    # Same message for "no such email" and "wrong password"
    if user is None or not verify_password(payload.password, user["password_hash"]):
        raise unauthorized("Invalid email or password")

    return {"access_token": create_access_token(user["id"]), "token_type": "bearer"}


@app.get("/auth/me", response_model=UserResponse)
def me(current_user: dict = Depends(get_current_user)):
    return current_user


# ---------- Groups ----------
def require_group_member(
    conn: psycopg.Connection,
    group_id: int,
    user_id: int,
) -> None:
    """Ensure user_id belongs to group_id; raise 404 to avoid leaking group IDs."""
    membership = conn.execute(
        """
        SELECT 1
        FROM group_members
        WHERE group_id = %s AND user_id = %s
        """,
        (group_id, user_id),
    ).fetchone()
    if membership is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Group not found",
        )


@app.post(
    "/groups",
    response_model=GroupResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_group(
    payload: GroupCreateRequest,
    current_user: dict = Depends(get_current_user),
):
    with get_conn() as conn:  # one transaction: commit on success, rollback on error
        group = conn.execute(
            """
            INSERT INTO groups (name, created_by)
            VALUES (%s, %s)
            RETURNING id, name, created_by, created_at
            """,
            (payload.name, current_user["id"]),  # created_by comes ONLY from the token
        ).fetchone()

        conn.execute(
            "INSERT INTO group_members (group_id, user_id) VALUES (%s, %s)",
            (group["id"], current_user["id"]),
        )
    return group


@app.get("/groups", response_model=list[GroupResponse])
def list_groups(current_user: dict = Depends(get_current_user)):
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT g.id, g.name, g.created_by, g.created_at
            FROM groups g
            JOIN group_members gm ON gm.group_id = g.id
            WHERE gm.user_id = %s
            ORDER BY g.created_at DESC, g.id DESC
            """,
            (current_user["id"],),
        ).fetchall()
    return rows


@app.get(
    "/groups/{group_id}/members",
    response_model=list[GroupMemberResponse],
)
def list_group_members(
    group_id: int,
    current_user: dict = Depends(get_current_user),
):
    with get_conn() as conn:
        require_group_member(conn, group_id, current_user["id"])
        rows = conn.execute(
            """
            SELECT u.id, u.name, u.email, gm.joined_at
            FROM group_members gm
            JOIN users u ON u.id = gm.user_id
            WHERE gm.group_id = %s
            ORDER BY gm.joined_at ASC, u.id ASC
            """,
            (group_id,),
        ).fetchall()
    return rows


@app.post(
    "/groups/{group_id}/members",
    response_model=GroupMemberResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_group_member(
    group_id: int,
    payload: GroupMemberAddRequest,
    current_user: dict = Depends(get_current_user),
):
    try:
        with get_conn() as conn:
            require_group_member(conn, group_id, current_user["id"])

            target_user = conn.execute(
                "SELECT id, name, email FROM users WHERE email = %s",
                (payload.email,),
            ).fetchone()
            if target_user is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="No user found with this email",
                )

            membership = conn.execute(
                """
                INSERT INTO group_members (group_id, user_id)
                VALUES (%s, %s)
                RETURNING joined_at
                """,
                (group_id, target_user["id"]),
            ).fetchone()
    except psycopg.errors.UniqueViolation:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User is already a member of this group",
        )

    return {
        "id": target_user["id"],
        "name": target_user["name"],
        "email": target_user["email"],
        "joined_at": membership["joined_at"],
    }
