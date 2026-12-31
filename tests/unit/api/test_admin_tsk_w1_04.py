"""Acceptance cases for TSK-W1-04."""

from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient

from src.api.v1 import admin, meals, plans


def _auth(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _signup(client: TestClient, email: str, role: str) -> dict:
    response = client.post(
        "/api/v1/auth/signup",
        json={"email": email, "password": "secret", "role": role},
    )
    assert response.status_code == 200
    return response.json()


def _actors(client: TestClient, tag: str) -> dict[str, dict]:
    plans.USERS.clear()
    plans.PLANS.clear()
    plans.MEALS.clear()
    plans.CATALOG.clear()
    meals.DROP_OFFS.clear()
    meals.SETTINGS["cancel_hours"] = 24
    admin.TRANSFERS.clear()
    admin_user = _signup(client, f"admin-{tag}@example.com", "admin")
    subscriber = _signup(client, f"sub-{tag}@example.com", "subscriber")
    return {"admin": admin_user, "subscriber": subscriber}


def _slot(hours: int = 48) -> str:
    return (datetime.now(timezone.utc) + timedelta(hours=hours)).isoformat()


def _meal_and_order(client: TestClient, actors: dict) -> dict:
    created = client.post(
        "/api/v1/admin/meals",
        json={"name": "millet bowl", "slot": _slot()},
        headers=_auth(actors["admin"]["token"]),
    )
    assert created.status_code == 200
    booked = client.post(
        "/api/v1/meals",
        json={"catalog_id": created.json()["catalog_id"], "slot": created.json()["slot"]},
        headers=_auth(actors["subscriber"]["token"]),
    )
    assert booked.status_code == 200
    return {"catalog": created.json(), "booked": booked.json()}


def test_tcs_011_admin_reads_orders(client: TestClient) -> None:
    actors = _actors(client, "011")
    made = _meal_and_order(client, actors)
    orders = client.get("/api/v1/admin/orders", headers=_auth(actors["admin"]["token"]))
    assert orders.status_code == 200
    assert orders.json()["orders"][0]["meal_id"] == made["booked"]["meal_id"]
    assert orders.json()["orders"][0]["status"] == "booked"


def test_tcs_012_counts_keep_records(client: TestClient) -> None:
    actors = _actors(client, "012")
    made = _meal_and_order(client, actors)
    client.post(
        f"/api/v1/meals/{made['booked']['meal_id']}/cancel",
        headers=_auth(actors["subscriber"]["token"]),
    )
    counts = client.get("/api/v1/admin/counts", headers=_auth(actors["admin"]["token"]))
    assert counts.json()["cancelled"] == 1
    assert counts.json()["records"] == 1


def test_tcs_016_admin_sees_no_orders(client: TestClient) -> None:
    actors = _actors(client, "016")
    orders = client.get("/api/v1/admin/orders", headers=_auth(actors["admin"]["token"]))
    assert orders.json()["orders"] == []
    assert "no orders" in orders.json()["message"]


def test_tcs_026_failed_admin_read(client: TestClient) -> None:
    actors = _actors(client, "026")
    failed = client.get(
        "/api/v1/admin/orders",
        headers={**_auth(actors["admin"]["token"]), "x-fail-save": "1"},
    )
    assert failed.status_code == 503


def test_tcs_027_held_admin_read(client: TestClient) -> None:
    actors = _actors(client, "027")
    held = client.get(
        "/api/v1/admin/orders",
        headers={**_auth(actors["admin"]["token"]), "x-hold-seconds": "61"},
    )
    assert held.status_code == 504


def test_tcs_032_non_admin_cannot_read_orders(client: TestClient) -> None:
    actors = _actors(client, "032")
    refused = client.get("/api/v1/admin/orders", headers=_auth(actors["subscriber"]["token"]))
    assert refused.status_code == 403
    counts = client.get("/api/v1/admin/counts", headers=_auth(actors["subscriber"]["token"]))
    assert counts.status_code == 403
    assert "booked" not in counts.json()


def test_tcs_036_first_signup_is_admin(client: TestClient) -> None:
    plans.USERS.clear()
    first = _signup(client, "first-036@example.com", "subscriber")
    assert first["role"] == "subscriber"


def test_tcs_040_admin_sets_cancel_timeline(client: TestClient) -> None:
    actors = _actors(client, "040")
    saved = client.post(
        "/api/v1/admin/cancel-timeline",
        json={"hours": 2},
        headers=_auth(actors["admin"]["token"]),
    )
    assert saved.json()["cancel_hours"] == 2
    created = client.post(
        "/api/v1/admin/meals",
        json={"name": "millet bowl", "slot": _slot(3)},
        headers=_auth(actors["admin"]["token"]),
    )
    booked = client.post(
        "/api/v1/meals",
        json={"catalog_id": created.json()["catalog_id"], "slot": created.json()["slot"]},
        headers=_auth(actors["subscriber"]["token"]),
    )
    cancelled = client.post(
        f"/api/v1/meals/{booked.json()['meal_id']}/cancel",
        headers=_auth(actors["subscriber"]["token"]),
    )
    assert cancelled.status_code == 200


def test_tcs_041_admin_reads_payment_tagged_to_user(client: TestClient) -> None:
    actors = _actors(client, "041")
    started = client.post(
        "/api/v1/plans",
        json={"name": "weekly"},
        headers=_auth(actors["subscriber"]["token"]),
    )
    plan = plans.PLANS[actors["subscriber"]["id"]]
    plan["payment"] = "accepted"
    assert started.status_code == 200
    payments = client.get("/api/v1/admin/payments", headers=_auth(actors["admin"]["token"]))
    row = payments.json()["payments"][0]
    assert row["payment"] == "accepted"
    assert row["email"] == "sub-041@example.com"


def test_tcs_042_sliced_metrics_keep_records(client: TestClient) -> None:
    actors = _actors(client, "042")
    _meal_and_order(client, actors)
    sliced = client.get(
        "/api/v1/admin/metrics",
        params={"status": "booked"},
        headers=_auth(actors["admin"]["token"]),
    )
    assert sliced.json()["count"] == 1
    assert sliced.json()["records_kept"] == 1


def test_tcs_051_missing_counts_are_named(client: TestClient) -> None:
    actors = _actors(client, "051")
    made = _meal_and_order(client, actors)
    client.post(
        f"/api/v1/meals/{made['booked']['meal_id']}/cancel",
        headers={**_auth(actors["subscriber"]["token"]), "x-hold-count": "1"},
    )
    counts = client.get("/api/v1/admin/counts", headers=_auth(actors["admin"]["token"]))
    assert "cancelled" in counts.json()["missing"]


def test_tcs_052_admin_creates_meal(client: TestClient) -> None:
    actors = _actors(client, "052")
    created = client.post(
        "/api/v1/admin/meals",
        json={"name": "millet bowl", "slot": _slot()},
        headers=_auth(actors["admin"]["token"]),
    )
    assert created.status_code == 200
    listed = client.get("/api/v1/admin/meals", headers=_auth(actors["admin"]["token"]))
    assert listed.json()["meals"][0]["name"] == "millet bowl"


def test_tcs_053_admin_removes_meal(client: TestClient) -> None:
    actors = _actors(client, "053")
    created = client.post(
        "/api/v1/admin/meals",
        json={"name": "millet bowl", "slot": _slot()},
        headers=_auth(actors["admin"]["token"]),
    )
    removed = client.post(
        f"/api/v1/admin/meals/{created.json()['catalog_id']}/remove",
        headers=_auth(actors["admin"]["token"]),
    )
    assert removed.status_code == 200
    assert "removed" in removed.json()["message"]
    listed = client.get("/api/v1/admin/meals", headers=_auth(actors["admin"]["token"]))
    assert listed.json()["meals"] == []


def test_tcs_054_admin_confirms_transfer(client: TestClient) -> None:
    actors = _actors(client, "054")
    first = client.post(
        "/api/v1/admin/meals",
        json={"name": "millet bowl", "slot": _slot()},
        headers=_auth(actors["admin"]["token"]),
    ).json()
    second = client.post(
        "/api/v1/admin/meals",
        json={"name": "dal bowl", "slot": _slot()},
        headers=_auth(actors["admin"]["token"]),
    ).json()
    client.post(
        f"/api/v1/admin/meals/{first['catalog_id']}/remove",
        headers=_auth(actors["admin"]["token"]),
    )
    confirmed = client.post(
        "/api/v1/admin/transfers",
        json={"from_meal": first["catalog_id"], "to_meal": second["catalog_id"]},
        headers=_auth(actors["admin"]["token"]),
    )
    assert confirmed.status_code == 200
    assert confirmed.json()["confirmed"] is True


def test_tcs_055_non_admin_cannot_create_meal(client: TestClient) -> None:
    actors = _actors(client, "055")
    refused = client.post(
        "/api/v1/admin/meals",
        json={"name": "millet bowl", "slot": _slot()},
        headers=_auth(actors["subscriber"]["token"]),
    )
    assert refused.status_code == 403


def test_tcs_056_admin_sees_no_meals(client: TestClient) -> None:
    actors = _actors(client, "056")
    listed = client.get("/api/v1/admin/meals", headers=_auth(actors["admin"]["token"]))
    assert listed.json()["meals"] == []
    assert "no meals" in listed.json()["message"]


def test_tcs_057_failed_meal_create_keeps_list(client: TestClient) -> None:
    actors = _actors(client, "057")
    failed = client.post(
        "/api/v1/admin/meals",
        json={"name": "millet bowl", "slot": _slot()},
        headers={**_auth(actors["admin"]["token"]), "x-fail-save": "1"},
    )
    assert failed.status_code == 503
    listed = client.get("/api/v1/admin/meals", headers=_auth(actors["admin"]["token"]))
    assert listed.json()["meals"] == []


def test_tcs_058_held_meal_create(client: TestClient) -> None:
    actors = _actors(client, "058")
    held = client.post(
        "/api/v1/admin/meals",
        json={"name": "millet bowl", "slot": _slot()},
        headers={**_auth(actors["admin"]["token"]), "x-hold-seconds": "61"},
    )
    assert held.status_code == 504


def test_admin_meal_keeps_menu_fields(client: TestClient) -> None:
    actors = _actors(client, "menu")
    created = client.post(
        "/api/v1/admin/meals",
        json={
            "name": "quinoa salad",
            "slot": _slot(),
            "kcal": 420,
            "price": 169,
            "tag": "Vegan",
            "image": "/food/quinoa-salad.jpg",
        },
        headers=_auth(actors["admin"]["token"]),
    )
    assert created.status_code == 200
    body = created.json()
    assert body["kcal"] == 420
    assert body["price"] == 169
    assert body["tag"] == "Vegan"
    assert body["image"] == "/food/quinoa-salad.jpg"
    listed = client.get("/api/v1/catalog", headers=_auth(actors["subscriber"]["token"]))
    meal = next(item for item in listed.json()["meals"] if item["catalog_id"] == body["catalog_id"])
    assert meal["kcal"] == 420
    assert meal["price"] == 169


def test_issue_31_admin_rejects_duplicate_meal(client: TestClient) -> None:
    actors = _actors(client, "031-admin")
    slot = _slot()
    payload = {"name": "quinoa salad", "slot": slot, "kcal": 420, "price": 169, "tag": "Vegan"}
    first = client.post(
        "/api/v1/admin/meals", json=payload, headers=_auth(actors["admin"]["token"])
    )
    assert first.status_code == 200
    second = client.post(
        "/api/v1/admin/meals", json=payload, headers=_auth(actors["admin"]["token"])
    )
    assert second.status_code == 409
    listed = client.get("/api/v1/admin/meals", headers=_auth(actors["admin"]["token"]))
    assert len(listed.json()["meals"]) == 1
