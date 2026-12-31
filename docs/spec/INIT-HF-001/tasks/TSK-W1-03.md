---
contract-version: 3
skill: build-task
skill-version: 3.0.0-rc.9.2
kind: initiative
repo: nirman-box/healthy-foods-api
role: software-engineer
lane: build
act: code
actor: cursor-agent
actor-type: agent
on-behalf-of: Cursor Agent
contributors: none
model: grok-4.7
---

# Task TSK-W1-03 — INIT-HF-001

## built

This task built the plan payment route for requirement REQ-06, requirement REQ-07, requirement REQ-21, requirement REQ-29, and requirement REQ-48. A failed pay leaves the plan unpaid. Razorpay is called when keys are set.

## cases

Each covering case has a test in `tests/unit/api/test_payments_tsk_w1_03.py`. The tests failed before the route existed.

## deviations

Task-scope: mount the payment router. Files: `src/api/v1/__init__.py`.

## manifest

```json
{
  "task": "TSK-W1-03",
  "wave": 1,
  "flow": "feature",
  "branch": "initiative/INIT-HF-001-TSK-W1-03",
  "base": "feature/INIT-HF-001",
  "cases": [
    {"case": "TCS-006", "test": "tests/unit/api/test_payments_tsk_w1_03.py::test_tcs_006_pay_accepted"},
    {"case": "TCS-007", "test": "tests/unit/api/test_payments_tsk_w1_03.py::test_tcs_007_failed_pay_leaves_plan_unpaid"},
    {"case": "TCS-021", "test": "tests/unit/api/test_payments_tsk_w1_03.py::test_tcs_021_held_pay"},
    {"case": "TCS-029", "test": "tests/unit/api/test_payments_tsk_w1_03.py::test_tcs_029_other_actor_cannot_pay"},
    {"case": "TCS-048", "test": "tests/unit/api/test_payments_tsk_w1_03.py::test_tcs_048_gateway_success_plan_unpaid"}
  ],
  "files": [
    "src/api/v1/payments.py",
    "src/api/v1/__init__.py",
    "tests/unit/api/test_payments_tsk_w1_03.py"
  ],
  "commits": ["956bbf05727e4a290dcc88923404bb9d80dd1e57"],
  "deviations": [
    {
      "q": "Q1",
      "kind": "task-scope",
      "decision": "mount the payment router",
      "answered_by": "owner",
      "files": ["src/api/v1/__init__.py"]
    }
  ],
  "read": [
    "docs/spec/INIT-HF-001/manifest.yaml",
    "docs/spec/INIT-HF-001/test-cases.md",
    "src/app.py",
    "contracts/INIT-HF-001-CTR-01/v1/contract.md"
  ],
  "handoff": {
    "stage": "build-task",
    "outcome": "pass",
    "forge": {
      "title": "TSK-W1-03 payment route: INIT-HF-001",
      "head_ref": "initiative/INIT-HF-001-TSK-W1-03",
      "base_ref": "feature/INIT-HF-001",
      "body-from": "docs/spec/INIT-HF-001/tasks/TSK-W1-03.md",
      "includable": [
        "docs/spec/INIT-HF-001/tasks/TSK-W1-03.md",
        "src/api/v1/payments.py",
        "src/api/v1/__init__.py",
        "tests/unit/api/test_payments_tsk_w1_03.py"
      ]
    }
  },
  "sources": [
    {
      "artifact": "work-manifest",
      "repo": "nirman-box/healthy-foods-api",
      "path": "docs/spec/INIT-HF-001/manifest.yaml",
      "commit": "73b3e120e2c2f74f80e490d3c14c7154d435e349",
      "status": "signed"
    },
    {
      "artifact": "test-cases",
      "repo": "nirman-box/healthy-foods-api",
      "path": "docs/spec/INIT-HF-001/test-cases.md",
      "commit": "73b3e120e2c2f74f80e490d3c14c7154d435e349",
      "status": "signed"
    }
  ],
  "callouts": []
}
```
