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

This follow-up finishes requirement REQ-43 on the plan routes. A signed-in subscriber can skip a week, and the plan stores and returns that skipped week. Sign-in, start, pause, and diet profile from the first pass stay in place.

## cases

Each covering case has a test in `tests/unit/api/test_plans_tsk_w1_01.py`. TCS-043 failed with 404 before the skip route existed. The other cases already passed on the feature branch.

## deviations

None for this follow-up. The first pass recorded a task-scope deviation to mount the plan router and open the sign-in paths.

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
      "test": "tests/unit/api/test_plans_tsk_w1_01.py::test_tcs_001_start_plan",
      "failed-first": false,
      "why": "The first pass already starts a plan and reads it back."
    },
    {
      "case": "TCS-002",
      "test": "tests/unit/api/test_plans_tsk_w1_01.py::test_tcs_002_pause_plan",
      "failed-first": false,
      "why": "The first pass already pauses a plan."
    },
    {
      "case": "TCS-013",
      "test": "tests/unit/api/test_plans_tsk_w1_01.py::test_tcs_013_plan_read",
      "failed-first": false,
      "why": "The first pass already reads the current plan."
    },
    {
      "case": "TCS-017",
      "test": "tests/unit/api/test_plans_tsk_w1_01.py::test_tcs_017_plan_change_requires_sign_in",
      "failed-first": false,
      "why": "The first pass already refuses a plan change without sign-in."
    },
    {
      "case": "TCS-018",
      "test": "tests/unit/api/test_plans_tsk_w1_01.py::test_tcs_018_plan_save",
      "failed-first": false,
      "why": "The first pass already saves a started plan."
    },
    {
      "case": "TCS-034",
      "test": "tests/unit/api/test_plans_tsk_w1_01.py::test_tcs_034_signup_and_signin",
      "failed-first": false,
      "why": "The first pass already signs up and signs in."
    },
    {
      "case": "TCS-043",
      "test": "tests/unit/api/test_plans_tsk_w1_01.py::test_tcs_043_skip_week"
    },
    {
      "case": "TCS-044",
      "test": "tests/unit/api/test_plans_tsk_w1_01.py::test_tcs_044_diet_profile",
      "failed-first": false,
      "why": "The first pass already saves a diet profile."
    },
    {
      "case": "TCS-045",
      "test": "tests/unit/api/test_plans_tsk_w1_01.py::test_tcs_045_plan_after_pause",
      "failed-first": false,
      "why": "The first pass already reads a paused plan."
    },
    {
      "case": "TCS-046",
      "test": "tests/unit/api/test_plans_tsk_w1_01.py::test_tcs_046_failed_signin",
      "failed-first": false,
      "why": "The first pass already refuses a failed sign-in."
    }
  ],
  "files": [
    "src/api/v1/plans.py",
    "tests/unit/api/test_plans_tsk_w1_01.py",
    "docs/spec/INIT-HF-001/tasks/TSK-W1-01.md"
  ],
  "commits": [
    "c68fd8db239876b74364bdff3d4287ea91a6b32a"
  ],
  "deviations": [],
  "read": [
    "docs/spec/INIT-HF-001/manifest.yaml",
    "docs/spec/INIT-HF-001/test-cases.md",
    "src/api/v1/plans.py"
  ],
  "handoff": {
    "stage": "build-task",
    "outcome": "pass",
    "forge": {
      "title": "TSK-W1-01 skip week route: INIT-HF-001",
      "head_ref": "initiative/INIT-HF-001-TSK-W1-01",
      "base_ref": "feature/INIT-HF-001",
      "body-from": "docs/spec/INIT-HF-001/tasks/TSK-W1-01.md",
      "includable": [
        "docs/spec/INIT-HF-001/tasks/TSK-W1-01.md",
        "src/api/v1/plans.py",
        "tests/unit/api/test_plans_tsk_w1_01.py"
      ]
    }
  },
  "sources": [
    {
      "artifact": "work-manifest",
      "repo": "nirman-box/healthy-foods-api",
      "path": "docs/spec/INIT-HF-001/manifest.yaml",
      "commit": "4f1d38095a5e4a14b4e1f5ce274962dbe8874464",
      "status": "signed"
    },
    {
      "artifact": "test-cases",
      "repo": "nirman-box/healthy-foods-api",
      "path": "docs/spec/INIT-HF-001/test-cases.md",
      "commit": "4f1d38095a5e4a14b4e1f5ce274962dbe8874464",
      "status": "signed"
    }
  ],
  "callouts": [
    "Tier 0 defect against REQ-43: authenticated POST /api/v1/plans/current/skip returned 404 because the route was missing. Issue healthy-foods-api#13."
  ]
}
```
