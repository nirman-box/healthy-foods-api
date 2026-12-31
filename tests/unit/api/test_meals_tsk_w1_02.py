"""Acceptance cases for TSK-W1-02."""

from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient

from src.api.v1 import meals, plans


def _signup(client: TestClient, email: str, role: str) -> dict:
    response = client.post(
        "/api/v1/auth/signup",
        json={"email": email, "password": "secret", "role": role},
    )
    assert response.status_code == 200
    return response.json()


def _auth(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _slot(hours: int) -> str:
    return (datetime.now(timezone.utc) + timedelta(hours=hours)).isoformat()


def _actors(client: TestClient, tag: str) -> dict[str, dict]:
    plans.USERS.clear()
    plans.PLANS.clear()
    plans.MEALS.clear()
    plans.CATALOG.clear()
    meals.DROP_OFFS.clear()
    meals.SETTINGS["cancel_hours"] = 24
    admin = _signup(client, f"admin-{tag}@example.com", "admin")
    subscriber = _signup(client, f"sub-{tag}@example.com", "subscriber")
    kitchen = _signup(client, f"kitchen-{tag}@example.com", "kitchen")
    delivery = _signup(client, f"delivery-{tag}@example.com", "delivery")
    return {"admin": admin, "subscriber": subscriber, "kitchen": kitchen, "delivery": delivery}


def _catalog(client: TestClient, admin: dict, slot: str) -> str:
    created = client.post(
        "/api/v1/catalog",
        json={"name": "millet bowl", "slot": slot},
        headers=_auth(admin["token"]),
    )
    assert created.status_code == 200
    return created.json()["catalog_id"]


def _book(client: TestClient, actors: dict, hours: int = 48) -> dict:
    slot = _slot(hours)
    catalog_id = _catalog(client, actors["admin"], slot)
    booked = client.post(
        "/api/v1/meals",
        json={"catalog_id": catalog_id, "slot": slot},
        headers=_auth(actors["subscriber"]["token"]),
    )
    assert booked.status_code == 200
    return booked.json()


def test_tcs_003_book_meal(client: TestClient) -> None:
    actors = _actors(client, "003")
    booked = _book(client, actors)
    assert booked["status"] == "booked"
    assert booked["name"] == "millet bowl"
    listed = client.get("/api/v1/meals", headers=_auth(actors["subscriber"]["token"]))
    assert listed.json()["meals"][0]["status"] == "booked"


def test_tcs_004_cancel_inside_timeline(client: TestClient) -> None:
    actors = _actors(client, "004")
    booked = _book(client, actors, hours=48)
    cancelled = client.post(
        f"/api/v1/meals/{booked['meal_id']}/cancel",
        headers=_auth(actors["subscriber"]["token"]),
    )
    assert cancelled.status_code == 200
    assert cancelled.json()["status"] == "cancelled"


def test_tcs_005_cancel_after_timeline(client: TestClient) -> None:
    actors = _actors(client, "005")
    booked = _book(client, actors, hours=2)
    refused = client.post(
        f"/api/v1/meals/{booked['meal_id']}/cancel",
        headers=_auth(actors["subscriber"]["token"]),
    )
    assert refused.status_code == 409
    assert "no longer be cancelled" in refused.json()["detail"]
    listed = client.get("/api/v1/meals", headers=_auth(actors["subscriber"]["token"]))
    assert listed.json()["meals"][0]["status"] == "booked"


def test_tcs_008_kitchen_marks_ready(client: TestClient) -> None:
    actors = _actors(client, "008")
    booked = _book(client, actors)
    marked = client.post(
        f"/api/v1/meals/{booked['meal_id']}/ready",
        headers=_auth(actors["kitchen"]["token"]),
    )
    assert marked.status_code == 200
    assert marked.json()["status"] == "ready"
    listed = client.get("/api/v1/meals", headers=_auth(actors["kitchen"]["token"]))
    assert listed.json()["meals"][0]["status"] == "ready"
    assert listed.json()["message"] is None


def test_tcs_009_delivery_marks_delivered(client: TestClient) -> None:
    actors = _actors(client, "009")
    booked = _book(client, actors)
    client.post(
        f"/api/v1/meals/{booked['meal_id']}/ready", headers=_auth(actors["kitchen"]["token"])
    )
    delivered = client.post(
        f"/api/v1/meals/{booked['meal_id']}/deliver",
        headers=_auth(actors["delivery"]["token"]),
    )
    assert delivered.status_code == 200
    assert delivered.json()["status"] == "delivered"
    listed = client.get("/api/v1/meals", headers=_auth(actors["delivery"]["token"]))
    assert listed.json()["meals"][0]["status"] == "delivered"


def test_tcs_010_missed_ready_meal(client: TestClient) -> None:
    actors = _actors(client, "010")
    booked = _book(client, actors, hours=-1)
    client.post(
        f"/api/v1/meals/{booked['meal_id']}/ready", headers=_auth(actors["kitchen"]["token"])
    )
    listed = client.get("/api/v1/meals", headers=_auth(actors["subscriber"]["token"]))
    row = listed.json()["meals"][0]
    assert row["status"] == "ready"
    assert row["missed"] is True


def test_tcs_014_kitchen_sees_no_booked_meal(client: TestClient) -> None:
    actors = _actors(client, "014")
    listed = client.get("/api/v1/meals", headers=_auth(actors["kitchen"]["token"]))
    assert listed.json()["meals"] == []
    assert "no booked meal" in listed.json()["message"]


def test_tcs_015_delivery_sees_no_ready_meal(client: TestClient) -> None:
    actors = _actors(client, "015")
    listed = client.get("/api/v1/meals", headers=_auth(actors["delivery"]["token"]))
    assert listed.json()["meals"] == []
    assert "no ready meal" in listed.json()["message"]


def test_tcs_019_failed_book_keeps_state(client: TestClient) -> None:
    actors = _actors(client, "019")
    slot = _slot(48)
    catalog_id = _catalog(client, actors["admin"], slot)
    failed = client.post(
        "/api/v1/meals",
        json={"catalog_id": catalog_id, "slot": slot},
        headers={**_auth(actors["subscriber"]["token"]), "x-fail-save": "1"},
    )
    assert failed.status_code == 503
    listed = client.get("/api/v1/meals", headers=_auth(actors["subscriber"]["token"]))
    assert listed.json()["meals"] == []


def test_tcs_020_held_book(client: TestClient) -> None:
    actors = _actors(client, "020")
    slot = _slot(48)
    catalog_id = _catalog(client, actors["admin"], slot)
    held = client.post(
        "/api/v1/meals",
        json={"catalog_id": catalog_id, "slot": slot},
        headers={**_auth(actors["subscriber"]["token"]), "x-hold-seconds": "61"},
    )
    assert held.status_code == 504


def test_tcs_022_failed_kitchen_mark(client: TestClient) -> None:
    actors = _actors(client, "022")
    booked = _book(client, actors)
    failed = client.post(
        f"/api/v1/meals/{booked['meal_id']}/ready",
        headers={**_auth(actors["kitchen"]["token"]), "x-fail-save": "1"},
    )
    assert failed.status_code == 503
    listed = client.get("/api/v1/meals", headers=_auth(actors["subscriber"]["token"]))
    assert listed.json()["meals"][0]["status"] == "booked"


def test_tcs_023_held_kitchen_mark(client: TestClient) -> None:
    actors = _actors(client, "023")
    booked = _book(client, actors)
    held = client.post(
        f"/api/v1/meals/{booked['meal_id']}/ready",
        headers={**_auth(actors["kitchen"]["token"]), "x-hold-seconds": "61"},
    )
    assert held.status_code == 504


def test_tcs_024_failed_delivery_mark(client: TestClient) -> None:
    actors = _actors(client, "024")
    booked = _book(client, actors)
    client.post(
        f"/api/v1/meals/{booked['meal_id']}/ready", headers=_auth(actors["kitchen"]["token"])
    )
    failed = client.post(
        f"/api/v1/meals/{booked['meal_id']}/deliver",
        headers={**_auth(actors["delivery"]["token"]), "x-fail-save": "1"},
    )
    assert failed.status_code == 503
    listed = client.get("/api/v1/meals", headers=_auth(actors["subscriber"]["token"]))
    assert listed.json()["meals"][0]["status"] == "ready"


def test_tcs_025_held_delivery_mark(client: TestClient) -> None:
    actors = _actors(client, "025")
    booked = _book(client, actors)
    client.post(
        f"/api/v1/meals/{booked['meal_id']}/ready", headers=_auth(actors["kitchen"]["token"])
    )
    held = client.post(
        f"/api/v1/meals/{booked['meal_id']}/deliver",
        headers={**_auth(actors["delivery"]["token"]), "x-hold-seconds": "61"},
    )
    assert held.status_code == 504


def test_tcs_028_other_actor_cannot_book(client: TestClient) -> None:
    actors = _actors(client, "028")
    slot = _slot(48)
    catalog_id = _catalog(client, actors["admin"], slot)
    refused = client.post(
        "/api/v1/meals",
        json={"catalog_id": catalog_id, "slot": slot},
        headers=_auth(actors["kitchen"]["token"]),
    )
    assert refused.status_code == 403


def test_tcs_030_non_kitchen_cannot_mark_ready(client: TestClient) -> None:
    actors = _actors(client, "030")
    booked = _book(client, actors)
    refused = client.post(
        f"/api/v1/meals/{booked['meal_id']}/ready",
        headers=_auth(actors["subscriber"]["token"]),
    )
    assert refused.status_code == 403


def test_tcs_031_non_delivery_cannot_mark_delivered(client: TestClient) -> None:
    actors = _actors(client, "031")
    booked = _book(client, actors)
    client.post(
        f"/api/v1/meals/{booked['meal_id']}/ready", headers=_auth(actors["kitchen"]["token"])
    )
    refused = client.post(
        f"/api/v1/meals/{booked['meal_id']}/deliver",
        headers=_auth(actors["subscriber"]["token"]),
    )
    assert refused.status_code == 403


def test_tcs_033_kitchen_marks_cancelled(client: TestClient) -> None:
    actors = _actors(client, "033")
    booked = _book(client, actors)
    cancelled = client.post(
        f"/api/v1/meals/{booked['meal_id']}/kitchen-cancel",
        headers=_auth(actors["kitchen"]["token"]),
    )
    assert cancelled.status_code == 200
    assert cancelled.json()["status"] == "cancelled"


def test_tcs_035_kitchen_signs_in(client: TestClient) -> None:
    actors = _actors(client, "035")
    signed = client.post(
        "/api/v1/auth/login",
        json={"email": "kitchen-035@example.com", "password": "secret"},
    )
    assert signed.status_code == 200
    assert signed.json()["role"] == "kitchen"
    assert actors["kitchen"]["role"] == "kitchen"


def test_tcs_037_drop_off_visible_to_delivery(client: TestClient) -> None:
    actors = _actors(client, "037")
    saved = client.post(
        "/api/v1/drop-off",
        json={"address": "12 Lake Road", "pin": "12.97,77.59"},
        headers=_auth(actors["subscriber"]["token"]),
    )
    assert saved.status_code == 200
    seen = client.get(
        f"/api/v1/drop-off/{actors['subscriber']['id']}",
        headers=_auth(actors["delivery"]["token"]),
    )
    assert seen.status_code == 200
    assert seen.json()["address"] == "12 Lake Road"
    assert seen.json()["pin"] == "12.97,77.59"


def test_tcs_038_kitchen_reads_meal_and_slot(client: TestClient) -> None:
    actors = _actors(client, "038")
    booked = _book(client, actors)
    listed = client.get("/api/v1/meals", headers=_auth(actors["kitchen"]["token"]))
    row = listed.json()["meals"][0]
    assert row["name"] == "millet bowl"
    assert row["slot"] == booked["slot"]


def test_tcs_039_subscriber_reads_lifecycle(client: TestClient) -> None:
    actors = _actors(client, "039")
    booked = _book(client, actors)
    client.post(
        f"/api/v1/meals/{booked['meal_id']}/ready", headers=_auth(actors["kitchen"]["token"])
    )
    listed = client.get("/api/v1/meals", headers=_auth(actors["subscriber"]["token"]))
    assert listed.json()["meals"][0]["status"] == "ready"


def test_tcs_047_cancel_holds_count(client: TestClient) -> None:
    actors = _actors(client, "047")
    booked = _book(client, actors)
    cancelled = client.post(
        f"/api/v1/meals/{booked['meal_id']}/cancel",
        headers={**_auth(actors["subscriber"]["token"]), "x-hold-count": "1"},
    )
    assert cancelled.json()["status"] == "cancelled"
    assert cancelled.json()["counts_pending"] is True


def test_tcs_049_ready_holds_delivery_list(client: TestClient) -> None:
    actors = _actors(client, "049")
    booked = _book(client, actors)
    client.post(
        f"/api/v1/meals/{booked['meal_id']}/ready",
        headers={**_auth(actors["kitchen"]["token"]), "x-hold-delivery-list": "1"},
    )
    listed = client.get("/api/v1/meals", headers=_auth(actors["delivery"]["token"]))
    assert listed.json()["meals"] == []
    assert "no ready meal" in listed.json()["message"]


def test_tcs_050_handover_without_delivered_mark(client: TestClient) -> None:
    actors = _actors(client, "050")
    booked = _book(client, actors)
    client.post(
        f"/api/v1/meals/{booked['meal_id']}/ready", headers=_auth(actors["kitchen"]["token"])
    )
    handed = client.post(
        f"/api/v1/meals/{booked['meal_id']}/deliver",
        headers={**_auth(actors["delivery"]["token"]), "x-record-delivered": "0"},
    )
    assert handed.json()["status"] == "ready"
    listed = client.get("/api/v1/meals", headers=_auth(actors["subscriber"]["token"]))
    assert listed.json()["meals"][0]["missed"] is True


def test_issue_31_duplicate_catalog_and_booking(client: TestClient) -> None:
    actors = _actors(client, "031")
    slot = _slot(48)
    first = client.post(
        "/api/v1/admin/meals",
        json={"name": "quinoa salad", "slot": slot},
        headers=_auth(actors["admin"]["token"]),
    )
    assert first.status_code == 200
    again = client.post(
        "/api/v1/admin/meals",
        json={"name": "Quinoa Salad", "slot": slot},
        headers=_auth(actors["admin"]["token"]),
    )
    assert again.status_code == 409
    # A leftover duplicate row from an earlier create must not render twice.
    plans.CATALOG["dup"] = {
        "catalog_id": "dup",
        "name": "quinoa salad",
        "slot": slot,
        "removed": False,
    }
    listed = client.get("/api/v1/catalog", headers=_auth(actors["subscriber"]["token"]))
    names = [item["name"] for item in listed.json()["meals"]]
    assert names.count("quinoa salad") == 1
    booked = client.post(
        "/api/v1/meals",
        json={"catalog_id": first.json()["catalog_id"], "slot": slot},
        headers=_auth(actors["subscriber"]["token"]),
    )
    assert booked.status_code == 200
    repeat = client.post(
        "/api/v1/meals",
        json={"catalog_id": first.json()["catalog_id"], "slot": slot},
        headers=_auth(actors["subscriber"]["token"]),
    )
    assert repeat.status_code == 200
    assert repeat.json()["meal_id"] == booked.json()["meal_id"]
    kitchen = client.get("/api/v1/meals", headers=_auth(actors["kitchen"]["token"]))
    assert len(kitchen.json()["meals"]) == 1
