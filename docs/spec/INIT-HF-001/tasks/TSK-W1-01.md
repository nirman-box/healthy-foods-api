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

# Task TSK-W1-01 — INIT-HF-001

## built

This task built sign-in and plan routes for requirement REQ-01, requirement REQ-02, requirement REQ-34, and requirement REQ-44. A subscriber can sign up, sign in, start a plan, pause it, and set a diet profile.

## cases

Each covering case has a test in `tests/unit/api/test_plans_tsk_w1_01.py`. The tests failed before the routes existed.

## deviations

Task-scope: mount the plan router and open the sign-in paths. Files: `src/api/v1/__init__.py`, `src/app.py`.

## manifest

```json
{
  "task": "TSK-W1-01",
  "wave": 1,
  "flow": "feature",
  "branch": "initiative/INIT-HF-001-TSK-W1-01",
  "base": "feature/INIT-HF-001",
  "cases": [
    {
      "case": "TCS-001",
      "test": "tests/unit/api/test_plans_tsk_w1_01.py::test_tcs_001_start_plan"
    },
    {
      "case": "TCS-002",
      "test": "tests/unit/api/test_plans_tsk_w1_01.py::test_tcs_002_pause_plan"
    },
    {
      "case": "TCS-013",
      "test": "tests/unit/api/test_plans_tsk_w1_01.py::test_tcs_013_plan_read"
    },
    {
      "case": "TCS-017",
      "test": "tests/unit/api/test_plans_tsk_w1_01.py::test_tcs_017_plan_change_requires_sign_in"
    },
    {
      "case": "TCS-018",
      "test": "tests/unit/api/test_plans_tsk_w1_01.py::test_tcs_018_plan_save"
    },
    {
      "case": "TCS-034",
      "test": "tests/unit/api/test_plans_tsk_w1_01.py::test_tcs_034_signup_and_signin"
    },
    {
      "case": "TCS-043",
      "test": "tests/unit/api/test_plans_tsk_w1_01.py::test_tcs_043_plan_visible"
    },
    {
      "case": "TCS-044",
      "test": "tests/unit/api/test_plans_tsk_w1_01.py::test_tcs_044_diet_profile"
    },
    {
      "case": "TCS-045",
      "test": "tests/unit/api/test_plans_tsk_w1_01.py::test_tcs_045_plan_after_pause"
    },
    {
      "case": "TCS-046",
      "test": "tests/unit/api/test_plans_tsk_w1_01.py::test_tcs_046_failed_signin"
    }
  ],
  "files": [
    "src/api/v1/plans.py",
    "src/api/v1/__init__.py",
    "src/app.py",
    "tests/unit/api/test_plans_tsk_w1_01.py"
  ],
  "commits": [
    "684c42d42e9e1b50c3fb617e8ae67af4971b00ac"
  ],
  "deviations": [
    {
      "q": "Q1",
      "kind": "task-scope",
      "decision": "mount the plan router and open the sign-in paths",
      "answered_by": "owner",
      "files": [
        "src/api/v1/__init__.py",
        "src/app.py"
      ]
    }
  ],
  "read": [
    "docs/spec/INIT-HF-001/manifest.yaml",
    "docs/spec/INIT-HF-001/test-cases.md",
    "src/app.py"
  ],
  "handoff": {
    "stage": "build-task",
    "outcome": "pass",
    "forge": {
      "title": "TSK-W1-01 plan routes: INIT-HF-001",
      "head_ref": "initiative/INIT-HF-001-TSK-W1-01",
      "base_ref": "feature/INIT-HF-001",
      "body-from": "docs/spec/INIT-HF-001/tasks/TSK-W1-01.md",
      "includable": [
        "docs/spec/INIT-HF-001/tasks/TSK-W1-01.md",
        "src/api/v1/plans.py",
        "src/api/v1/__init__.py",
        "src/app.py",
        "tests/unit/api/test_plans_tsk_w1_01.py"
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
