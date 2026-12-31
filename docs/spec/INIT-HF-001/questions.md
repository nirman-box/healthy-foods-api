---
contract-version: "3"
skill: write-spec
skill-version: 3.0.0-rc.9.2
kind: initiative
repo: nirman-box/healthy-foods-api
role: tech-lead
lane: spec
act: author
actor: cursor-agent
actor-type: agent
model: grok-4.7
on-behalf-of: Cursor Agent
---

# Questions — INIT-HF-001

## Q1 — How contract CTR-01 is provided · round 1, 1 of 3

- question: How does healthy-foods-api provide contract CTR-01 version 1?
- scenario: Contract CTR-01 says healthy-foods-api records payment accepted or failed for a repeating plan. Razorpay takes the payment. A failed pay leaves the plan unpaid. The spec cannot pick the interface without the owner.
- example: spec-only: provide POST /api/v1/plans/{plan_id}/pay and store accepted or failed on the plan.
- recommendation: A — Requirement REQ-06 needs payment accepted, and requirement REQ-07 needs a failed pay to leave the plan unpaid. Storing the result on the plan lets the screen read that state. B cannot show the unpaid plan.
- rests-on: contract CTR-01 promises pay accepted or failed [observed: contracts/INIT-HF-001-CTR-01/v1/contract.md]; the API has no pay route yet [observed: src/app.py]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | spec-only: provide `POST /api/v1/plans/{plan_id}/pay` and store accepted or failed on the plan | the pay screen reads one result; a failed pay leaves the plan unpaid | the route is new |
| **B** | spec-only: provide the same pay route and keep no payment result on the plan | fewer stored fields | requirement REQ-07 cannot show the plan stayed unpaid |

- raiser: tech-lead
- blocks: true
- kind: interface
- answer: A — spec-only: provide POST /api/v1/plans/{plan_id}/pay and store accepted or failed on the plan
- answered-by: owner
- round: 1
- applies-to: 1
- targets: ASM-01

## Q2 — How contract CTR-02 is provided · round 1, 2 of 3

- question: How does healthy-foods-api provide contract CTR-02 version 1?
- scenario: Contract CTR-02 says healthy-foods-api records booked, ready, cancelled, and delivered, and records are not deleted. The spec cannot pick the interface without the owner.
- example: spec-only: provide book, list, ready, deliver, and cancel routes, and keep every meal booking record.
- recommendation: A — Requirement REQ-12 keeps booked, cancelled, and delivered counts in the meal booking record and does not delete records. A keeps those rows. B deletes them.
- rests-on: contract CTR-02 promises booked, ready, cancelled, and delivered [observed: contracts/INIT-HF-001-CTR-02/v1/contract.md]; the API has no meal routes yet [observed: src/api/v1/__init__.py]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | spec-only: provide book, list, ready, deliver, and cancel routes, and keep every meal booking record | every screen reads the same states; records are not deleted | the routes are new |
| **B** | spec-only: provide the meal routes and delete a cancelled record | fewer stored rows | requirement REQ-12 says records are not deleted |

- raiser: tech-lead
- blocks: true
- kind: interface
- answer: A — spec-only: provide book, list, ready, deliver, and cancel routes, and keep every meal booking record
- answered-by: owner
- round: 1
- applies-to: 1
- targets: ASM-01

## Q3 — Where plan and meal records are stored · round 1, 3 of 3

- question: Where does healthy-foods-api store plans, payments, and meal booking records?
- scenario: The signed solution says healthy-foods-api owns the plan and the meal booking record for requirement REQ-12. The API already wires Postgres in `src/api/health/health_router.py`. The spec cannot pick the store without the owner.
- example: spec-only: store plans, payments, and meal booking records for requirement REQ-12 in Postgres, and do not delete meal booking records.
- recommendation: A — Requirement REQ-12 needs counts that remain. Postgres is already a service of this API. Memory loses the records on restart.
- rests-on: the API already wires a Postgres service [observed: src/api/health/health_router.py]; requirement REQ-12 says records are not deleted [observed: docs/prd/INIT-HF-001.md]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | spec-only: store plans, payments, and meal booking records in Postgres, and do not delete meal booking records | one store the API already runs; counts stay | a migration is needed |
| **B** | spec-only: store the records in memory for this release | no migration | a restart loses requirement REQ-12 counts |

- raiser: tech-lead
- blocks: true
- kind: data-model
- answer: A — spec-only: store plans, payments, and meal booking records in Postgres, and do not delete meal booking records
- answered-by: owner
- round: 1
- applies-to: 1
- targets: ASM-01
