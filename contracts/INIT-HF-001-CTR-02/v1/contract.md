---
contract-version: 3
skill: write-contract
skill-version: 3.0.0-rc.9.2
kind: initiative
repo: nirman-box/healthy-foods-api
role: tech-lead
lane: contract
act: author
actor: cursor-agent
actor-type: agent
on-behalf-of: Cursor Agent
contributors: none
model: grok-4.7
---

# Contract CTR-02 v1 — INIT-HF-001

## summary

Contract CTR-02 v1 lets healthy-foods book, ready, deliver, and cancel a meal, and read the meal booking record. Records are not deleted. This serves requirement REQ-03, requirement REQ-08, requirement REQ-09, and requirement REQ-12.

## operations

- `book`: `POST /api/v1/meals`. The subscriber books a meal. The response status is booked.
- `list`: `GET /api/v1/meals`. The screens read meal states from the booking record.
- `ready`: `POST /api/v1/meals/{meal_id}/ready`. Kitchen marks a booked meal ready.
- `deliver`: `POST /api/v1/meals/{meal_id}/deliver`. The delivery person marks a ready meal delivered.
- `cancel`: `POST /api/v1/meals/{meal_id}/cancel`. The subscriber cancels before the cancel timeline.

## fields

- `book.meal_id`: string, required, response, example `meal-7`
- `book.status`: string, required, response, example `booked`, values `booked`, `ready`, `cancelled`, `delivered`, extensible
- `list.meals`: array, required, response, example `[{"meal_id":"meal-7","status":"booked"}]`
- `ready.meal_id`: string, required, request, example `meal-7`
- `ready.status`: string, required, response, example `ready`
- `deliver.meal_id`: string, required, request, example `meal-7`
- `deliver.status`: string, required, response, example `delivered`
- `cancel.meal_id`: string, required, request, example `meal-7`
- `cancel.status`: string, required, response, example `cancelled`

## errors

- `409 not_booked`: kitchen marks a meal that is not booked. The screen shows there is no booked meal to mark.
- `409 not_ready`: delivery marks a meal that is not ready. The screen shows there is no ready meal to deliver.
- `409 cancel_closed`: cancel after the timeline. The meal stays in its current state.

## examples

- `POST /api/v1/meals` → `200 {"meal_id":"meal-7","status":"booked"}`
- `GET /api/v1/meals` → `200 {"meals":[{"meal_id":"meal-7","status":"booked"}]}`
- `POST /api/v1/meals/meal-7/ready` → `200 {"meal_id":"meal-7","status":"ready"}`
- `POST /api/v1/meals/meal-7/ready` when not booked → `409 {"code":"not_booked","message":"There is no booked meal to mark."}`
- `POST /api/v1/meals/meal-7/deliver` → `200 {"meal_id":"meal-7","status":"delivered"}`
- `POST /api/v1/meals/meal-7/deliver` when not ready → `409 {"code":"not_ready","message":"There is no ready meal to deliver."}`
- `POST /api/v1/meals/meal-7/cancel` → `200 {"meal_id":"meal-7","status":"cancelled"}`
- `POST /api/v1/meals/meal-7/cancel` after the timeline → `409 {"code":"cancel_closed","message":"This meal can no longer be cancelled."}`

## compatibility

First version of interface healthy-foods-api for contract CTR-02. Nothing earlier to break.

## callouts

None.

## manifest

```json
{
  "item": "INIT-HF-001",
  "contract": "CTR-02",
  "api": "healthy-foods-api",
  "version": 1,
  "type": "api",
  "provider": "healthy-foods-api",
  "consumers": ["healthy-foods"],
  "sources": [
    {"artifact": "solution", "repo": "nirman-box/healthy-foods-design", "path": "docs/solution/INIT-HF-001.md", "commit": "6f50e1d520055bddbfca6e439ce2aff39abe99e7", "status": "signed"},
    {"artifact": "prd", "repo": "nirman-box/healthy-foods-meta", "path": "docs/prd/INIT-HF-001.md", "commit": "654e750b4f647ac1db49db26d15a1378a28f16ec", "status": "signed"}
  ],
  "callouts": [],
  "read": [
    "../healthy-foods-design/docs/solution/INIT-HF-001.md",
    "../healthy-foods-meta/docs/prd/INIT-HF-001.md",
    "../healthy-foods/app/api/healthy-foods-api/status/route.ts",
    "src/app.py"
  ],
  "code_access": ["workspace"],
  "fields": [
    {"name": "book.meal_id", "type": "string", "required": true, "example": "meal-7", "in": "response"},
    {"name": "book.status", "type": "string", "required": true, "example": "booked", "values": ["booked", "ready", "cancelled", "delivered"], "extensible": true, "in": "response"},
    {"name": "list.meals", "type": "array", "required": true, "example": [{"meal_id": "meal-7", "status": "booked"}], "in": "response"},
    {"name": "ready.meal_id", "type": "string", "required": true, "example": "meal-7", "in": "request"},
    {"name": "ready.status", "type": "string", "required": true, "example": "ready", "in": "response"},
    {"name": "deliver.meal_id", "type": "string", "required": true, "example": "meal-7", "in": "request"},
    {"name": "deliver.status", "type": "string", "required": true, "example": "delivered", "in": "response"},
    {"name": "cancel.meal_id", "type": "string", "required": true, "example": "meal-7", "in": "request"},
    {"name": "cancel.status", "type": "string", "required": true, "example": "cancelled", "in": "response"}
  ],
  "errors": [
    "409 not_booked: kitchen marks a meal that is not booked — show there is no booked meal to mark",
    "409 not_ready: delivery marks a meal that is not ready — show there is no ready meal to deliver",
    "409 cancel_closed: cancel after the timeline — leave the meal in its current state"
  ],
  "examples": [
    "POST /api/v1/meals → 200 {\"meal_id\":\"meal-7\",\"status\":\"booked\"}",
    "GET /api/v1/meals → 200 {\"meals\":[{\"meal_id\":\"meal-7\",\"status\":\"booked\"}]}",
    "POST /api/v1/meals/meal-7/ready → 200 {\"meal_id\":\"meal-7\",\"status\":\"ready\"}",
    "POST /api/v1/meals/meal-7/ready when not booked → 409 {\"code\":\"not_booked\",\"message\":\"There is no booked meal to mark.\"}",
    "POST /api/v1/meals/meal-7/deliver → 200 {\"meal_id\":\"meal-7\",\"status\":\"delivered\"}",
    "POST /api/v1/meals/meal-7/deliver when not ready → 409 {\"code\":\"not_ready\",\"message\":\"There is no ready meal to deliver.\"}",
    "POST /api/v1/meals/meal-7/cancel → 200 {\"meal_id\":\"meal-7\",\"status\":\"cancelled\"}",
    "POST /api/v1/meals/meal-7/cancel after the timeline → 409 {\"code\":\"cancel_closed\",\"message\":\"This meal can no longer be cancelled.\"}"
  ],
  "spec": "contracts/INIT-HF-001-CTR-02/v1/openapi.yaml",
  "breaking": false,
  "review": {"cycle": 1, "status": "resolved", "entries": [{"q": "Q1", "from": "review contract-gaps confirm", "answer": "A — Confirm contract CTR-02 version 1 with no change."}], "comments": ["The gap sweep found nothing. The owner confirms the review."]},
  "handoff": {"stage": "write-contract", "outcome": "pass"}
}
```
