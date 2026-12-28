from datetime import datetime, timezone

import psycopg
import pytest
from fastapi.testclient import TestClient

import main

NOW = datetime(2026, 12, 26, 12, 0, tzinfo=timezone.utc)
ALICE = {"id": 1, "name": "Alice", "email": "alice@iitr.ac.in", "created_at": NOW}


class FakeResult:
    def __init__(self, row=None, rows=None):
        self._row = row
        self._rows = rows if rows is not None else []

    def fetchone(self):
        return self._row

    def fetchall(self):
        return self._rows


class FakeConn:
    """Minimal context-manager fake for psycopg.Connection.execute()."""

    def __init__(self, steps):
        self._steps = list(steps)
        self.calls: list[tuple[str, tuple]] = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, query, params=()):
        self.calls.append((query, params))
        step = self._steps.pop(0)
        if isinstance(step, Exception):
            raise step
        return step


@pytest.fixture
def client():
    main.app.dependency_overrides[main.get_current_user] = lambda: ALICE
    try:
        yield TestClient(main.app)
    finally:
        main.app.dependency_overrides.clear()


@pytest.fixture
def unauth_client():
    main.app.dependency_overrides.clear()
    return TestClient(main.app)


class TestListGroupMembers:
    def test_returns_ordered_members_without_password_hash(self, client, monkeypatch):
        conn = FakeConn(
            [
                FakeResult(row={"?column?": 1}),
                FakeResult(
                    rows=[
                        {
                            "id": 1,
                            "name": "Alice",
                            "email": "alice@iitr.ac.in",
                            "joined_at": NOW,
                            "password_hash": "should-never-leak",
                        },
                        {
                            "id": 2,
                            "name": "Bob",
                            "email": "bob@iitr.ac.in",
                            "joined_at": NOW,
                        },
                    ]
                ),
            ]
        )
        monkeypatch.setattr(main, "get_conn", lambda: conn)

        res = client.get("/groups/10/members")
        assert res.status_code == 200
        body = res.json()
        assert [m["id"] for m in body] == [1, 2]
        assert all("password_hash" not in m for m in body)
        assert conn.calls[0][1] == (10, 1)
        assert conn.calls[1][1] == (10,)

    def test_returns_404_when_caller_not_in_group(self, client, monkeypatch):
        conn = FakeConn([FakeResult(row=None)])
        monkeypatch.setattr(main, "get_conn", lambda: conn)

        res = client.get("/groups/99/members")
        assert res.status_code == 404
        assert res.json()["detail"] == "Group not found"
        assert len(conn.calls) == 1

    def test_requires_auth(self, unauth_client):
        res = unauth_client.get("/groups/10/members")
        assert res.status_code == 401


class TestAddGroupMember:
    def test_normalizes_email_and_returns_201(self, client, monkeypatch):
        conn = FakeConn(
            [
                FakeResult(row={"?column?": 1}),
                FakeResult(row={"id": 2, "name": "Bob", "email": "bob@iitr.ac.in"}),
                FakeResult(row={"joined_at": NOW}),
            ]
        )
        monkeypatch.setattr(main, "get_conn", lambda: conn)

        res = client.post(
            "/groups/10/members",
            json={"email": "  Bob@IITR.ac.in  "},
        )
        assert res.status_code == 201
        body = res.json()
        assert body["id"] == 2
        assert body["name"] == "Bob"
        assert body["email"] == "bob@iitr.ac.in"
        assert "joined_at" in body
        assert conn.calls[1][1] == ("bob@iitr.ac.in",)
        assert conn.calls[2][1] == (10, 2)

    def test_returns_404_when_caller_not_in_group_before_email_lookup(
        self, client, monkeypatch
    ):
        conn = FakeConn([FakeResult(row=None)])
        monkeypatch.setattr(main, "get_conn", lambda: conn)

        res = client.post(
            "/groups/99/members",
            json={"email": "bob@iitr.ac.in"},
        )
        assert res.status_code == 404
        assert res.json()["detail"] == "Group not found"
        # Ensures outsiders cannot probe which emails exist.
        assert len(conn.calls) == 1

    def test_returns_404_when_target_email_not_found(self, client, monkeypatch):
        conn = FakeConn(
            [
                FakeResult(row={"?column?": 1}),
                FakeResult(row=None),
            ]
        )
        monkeypatch.setattr(main, "get_conn", lambda: conn)

        res = client.post(
            "/groups/10/members",
            json={"email": "missing@iitr.ac.in"},
        )
        assert res.status_code == 404
        assert res.json()["detail"] == "No user found with this email"
        assert len(conn.calls) == 2

    def test_returns_409_when_user_already_member(self, client, monkeypatch):
        conn = FakeConn(
            [
                FakeResult(row={"?column?": 1}),
                FakeResult(row={"id": 2, "name": "Bob", "email": "bob@iitr.ac.in"}),
                psycopg.errors.UniqueViolation("duplicate key"),
            ]
        )
        monkeypatch.setattr(main, "get_conn", lambda: conn)

        res = client.post(
            "/groups/10/members",
            json={"email": "bob@iitr.ac.in"},
        )
        assert res.status_code == 409
        assert res.json()["detail"] == "User is already a member of this group"

    def test_rejects_invalid_email(self, client):
        res = client.post("/groups/10/members", json={"email": "not-an-email"})
        assert res.status_code == 422

    def test_requires_auth(self, unauth_client):
        res = unauth_client.post(
            "/groups/10/members",
            json={"email": "bob@iitr.ac.in"},
        )
        assert res.status_code == 401
