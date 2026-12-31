"""Acceptance cases for TSK-W1-03."""

from fastapi.testclient import TestClient

from src.api.v1 import payments, plans


def _actors(client: TestClient, tag: str) -> tuple[dict, dict]:
    plans.USERS.clear()
    plans.PLANS.clear()
    payments.GATEWAY["mode"] = "accept"
    admin = client.post(
        "/api/v1/auth/signup",
        json={"email": f"admin-{tag}@example.com", "password": "secret", "role": "admin"},
    ).json()
    subscriber = client.post(
        "/api/v1/auth/signup",
        json={"email": f"sub-{tag}@example.com", "password": "secret", "role": "subscriber"},
    ).json()
    return admin, subscriber


def _auth(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _plan(client: TestClient, subscriber: dict) -> str:
    started = client.post(
        "/api/v1/plans",
        json={"name": "weekly"},
        headers=_auth(subscriber["token"]),
    )
    assert started.status_code == 200
    return started.json()["id"]


def test_tcs_006_pay_accepted(client: TestClient) -> None:
    _, subscriber = _actors(client, "006")
    plan_id = _plan(client, subscriber)
    paid = client.post(f"/api/v1/plans/{plan_id}/pay", headers=_auth(subscriber["token"]))
    assert paid.status_code == 200
    assert paid.json()["status"] == "accepted"
    read = client.get("/api/v1/plans/current", headers=_auth(subscriber["token"]))
    assert read.json()["payment"] == "accepted"


def test_tcs_007_failed_pay_leaves_plan_unpaid(client: TestClient) -> None:
    _, subscriber = _actors(client, "007")
    plan_id = _plan(client, subscriber)
    failed = client.post(
        f"/api/v1/plans/{plan_id}/pay",
        json={"outcome": "failed"},
        headers=_auth(subscriber["token"]),
    )
    assert failed.status_code == 402
    read = client.get("/api/v1/plans/current", headers=_auth(subscriber["token"]))
    assert read.json()["payment"] == "unpaid"


def test_tcs_021_held_pay(client: TestClient) -> None:
    _, subscriber = _actors(client, "021")
    plan_id = _plan(client, subscriber)
    held = client.post(
        f"/api/v1/plans/{plan_id}/pay",
        headers={**_auth(subscriber["token"]), "x-hold-seconds": "301"},
    )
    assert held.status_code == 504
    read = client.get("/api/v1/plans/current", headers=_auth(subscriber["token"]))
    assert read.json()["payment"] == "unpaid"


def test_tcs_029_other_actor_cannot_pay(client: TestClient) -> None:
    admin, subscriber = _actors(client, "029")
    plan_id = _plan(client, subscriber)
    refused = client.post(f"/api/v1/plans/{plan_id}/pay", headers=_auth(admin["token"]))
    assert refused.status_code == 403


def test_tcs_048_gateway_success_plan_unpaid(client: TestClient) -> None:
    _, subscriber = _actors(client, "048")
    plan_id = _plan(client, subscriber)
    mismatch = client.post(
        f"/api/v1/plans/{plan_id}/pay",
        headers={**_auth(subscriber["token"]), "x-plan-mark": "fail"},
    )
    assert mismatch.status_code == 402
    read = client.get("/api/v1/plans/current", headers=_auth(subscriber["token"]))
    assert read.json()["payment"] == "unpaid"
    assert read.json()["payment_mismatch"] is True
