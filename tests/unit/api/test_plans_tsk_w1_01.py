"""Acceptance cases for TSK-W1-01."""

from fastapi.testclient import TestClient


def _signup(client: TestClient, email: str = "sub@example.com") -> str:
    response = client.post(
        "/api/v1/auth/signup",
        json={"email": email, "password": "secret", "role": "subscriber"},
    )
    assert response.status_code == 200
    return response.json()["token"]


def _auth(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_tcs_001_start_plan(client: TestClient) -> None:
    token = _signup(client, "tcs001@example.com")
    started = client.post("/api/v1/plans", json={"name": "weekly"}, headers=_auth(token))
    assert started.status_code == 200
    read = client.get("/api/v1/plans/current", headers=_auth(token))
    assert read.status_code == 200
    assert read.json()["status"] == "active"


def test_tcs_002_pause_plan(client: TestClient) -> None:
    token = _signup(client, "tcs002@example.com")
    client.post("/api/v1/plans", json={"name": "weekly"}, headers=_auth(token))
    paused = client.post("/api/v1/plans/current/pause", headers=_auth(token))
    assert paused.status_code == 200
    assert paused.json()["status"] == "paused"
    resumed = client.post("/api/v1/plans/current/resume", headers=_auth(token))
    assert resumed.status_code == 200
    assert resumed.json()["status"] == "active"


def test_tcs_013_plan_read(client: TestClient) -> None:
    token = _signup(client, "tcs013@example.com")
    client.post("/api/v1/plans", json={"name": "weekly"}, headers=_auth(token))
    read = client.get("/api/v1/plans/current", headers=_auth(token))
    assert read.status_code == 200
    assert read.json()["name"] == "weekly"


def test_tcs_017_plan_change_requires_sign_in(client: TestClient) -> None:
    refused = client.post("/api/v1/plans", json={"name": "weekly"})
    assert refused.status_code == 401


def test_tcs_018_plan_save(client: TestClient) -> None:
    token = _signup(client, "tcs018@example.com")
    started = client.post("/api/v1/plans", json={"name": "weekly"}, headers=_auth(token))
    assert started.status_code == 200


def test_tcs_034_signup_and_signin(client: TestClient) -> None:
    created = client.post(
        "/api/v1/auth/signup",
        json={"email": "tcs034@example.com", "password": "secret", "role": "subscriber"},
    )
    assert created.status_code == 200
    signed = client.post(
        "/api/v1/auth/login",
        json={"email": "tcs034@example.com", "password": "secret"},
    )
    assert signed.status_code == 200
    assert signed.json()["token"]


def test_tcs_043_skip_week(client: TestClient) -> None:
    token = _signup(client, "tcs043@example.com")
    client.post("/api/v1/plans", json={"name": "weekly"}, headers=_auth(token))
    skipped = client.post(
        "/api/v1/plans/current/skip",
        json={"week": "2026-W01"},
        headers=_auth(token),
    )
    assert skipped.status_code == 200
    assert skipped.json()["skipped_week"] == "2026-W01"
    read = client.get("/api/v1/plans/current", headers=_auth(token))
    assert read.status_code == 200
    assert read.json()["skipped_week"] == "2026-W01"


def test_tcs_044_diet_profile(client: TestClient) -> None:
    token = _signup(client, "tcs044@example.com")
    client.post("/api/v1/plans", json={"name": "weekly"}, headers=_auth(token))
    saved = client.post(
        "/api/v1/plans/current/diet",
        json={"diet": "vegetarian"},
        headers=_auth(token),
    )
    assert saved.status_code == 200
    assert saved.json()["diet"] == "vegetarian"


def test_tcs_045_plan_after_pause(client: TestClient) -> None:
    token = _signup(client, "tcs045@example.com")
    client.post("/api/v1/plans", json={"name": "weekly"}, headers=_auth(token))
    client.post("/api/v1/plans/current/pause", headers=_auth(token))
    read = client.get("/api/v1/plans/current", headers=_auth(token))
    assert read.json()["status"] == "paused"


def test_tcs_046_failed_signin(client: TestClient) -> None:
    failed = client.post(
        "/api/v1/auth/login",
        json={"email": "missing@example.com", "password": "nope"},
    )
    assert failed.status_code == 401
