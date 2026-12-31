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

# Contract CTR-01 v1 — INIT-HF-001

## summary

Contract CTR-01 v1 lets healthy-foods pay for a repeating plan through healthy-foods-api. Razorpay takes the payment. The plan stays unpaid when pay fails. This serves requirement REQ-06 and requirement REQ-07.

## operations

- `pay`: `POST /api/v1/plans/{plan_id}/pay`. The subscriber pays for the plan. The response says accepted or failed. A failed pay leaves the plan unpaid.

## fields

- `pay.plan_id`: string, required, request, example `plan-100`
- `pay.status`: string, required, response, example `accepted`, values `accepted`, `failed`, extensible
- `pay.code`: string, optional, response, example `payment_failed`
- `pay.message`: string, optional, response, example `Payment did not go through. The plan is unpaid.`

## errors

- `402 payment_failed`: Razorpay declined the pay. The plan stays unpaid. The screen shows the payment-failed message and lets the subscriber try again.
- `409 already_paid`: a second pay after success is refused. The screen shows the plan is already paid.
- `503 gateway_unavailable`: Razorpay is unavailable. The plan stays unpaid. The screen shows the payment-failed message.

## examples

- `POST /api/v1/plans/plan-100/pay` → `200 {"plan_id":"plan-100","status":"accepted"}`
- `POST /api/v1/plans/plan-100/pay` declined → `402 {"code":"payment_failed","message":"Payment did not go through. The plan is unpaid."}`
- `POST /api/v1/plans/plan-100/pay` after success → `409 {"code":"already_paid","message":"This plan is already paid."}`
- `POST /api/v1/plans/plan-100/pay` when Razorpay is down → `503 {"code":"gateway_unavailable","message":"Payment did not go through. The plan is unpaid."}`

## compatibility

First version of interface healthy-foods-api for contract CTR-01. Nothing earlier to break.

## callouts

None.

## manifest

```json
{
  "item": "INIT-HF-001",
  "contract": "CTR-01",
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
    {"name": "pay.plan_id", "type": "string", "required": true, "example": "plan-100", "in": "request"},
    {"name": "pay.status", "type": "string", "required": true, "example": "accepted", "values": ["accepted", "failed"], "extensible": true, "in": "response"},
    {"name": "pay.code", "type": "string", "required": false, "example": "payment_failed", "in": "response"},
    {"name": "pay.message", "type": "string", "required": false, "example": "Payment did not go through. The plan is unpaid.", "in": "response"}
  ],
  "errors": [
    "402 payment_failed: Razorpay declined the pay — show the payment-failed message and leave the plan unpaid",
    "409 already_paid: a second pay after success is refused — show that the plan is already paid",
    "503 gateway_unavailable: Razorpay is unavailable — show the payment-failed message and leave the plan unpaid"
  ],
  "examples": [
    "POST /api/v1/plans/plan-100/pay → 200 {\"plan_id\":\"plan-100\",\"status\":\"accepted\"}",
    "POST /api/v1/plans/plan-100/pay declined → 402 {\"code\":\"payment_failed\",\"message\":\"Payment did not go through. The plan is unpaid.\"}",
    "POST /api/v1/plans/plan-100/pay after success → 409 {\"code\":\"already_paid\",\"message\":\"This plan is already paid.\"}",
    "POST /api/v1/plans/plan-100/pay when Razorpay is down → 503 {\"code\":\"gateway_unavailable\",\"message\":\"Payment did not go through. The plan is unpaid.\"}"
  ],
  "spec": "contracts/INIT-HF-001-CTR-01/v1/openapi.yaml",
  "breaking": false,
  "review": {"cycle": 1, "status": "resolved", "entries": [{"q": "Q1", "from": "review contract-gaps confirm", "answer": "A — Confirm contract CTR-01 version 1 with no change."}], "comments": ["The gap sweep found nothing. The owner confirms the review."]},
  "handoff": {"stage": "write-contract", "outcome": "pass"}
}
```
