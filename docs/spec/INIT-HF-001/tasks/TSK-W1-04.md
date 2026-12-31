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

# Task TSK-W1-04 — INIT-HF-001

## built

This task built admin routes for orders, counts, meals, users, the cancel timeline, payments, and sliced metrics. Admin can create and remove a meal and confirm a transfer. Records are kept.

## cases

Each covering case has a test in `tests/unit/api/test_admin_tsk_w1_04.py`. The tests failed before the routes existed.

## deviations

Task-scope: mount the admin router. Files: `src/api/v1/__init__.py`.

## manifest

```json
{
  "task": "TSK-W1-04",
  "wave": 1,
  "flow": "feature",
  "branch": "initiative/INIT-HF-001-TSK-W1-04",
  "base": "feature/INIT-HF-001",
  "cases": [
    {"case": "TCS-011", "test": "tests/unit/api/test_admin_tsk_w1_04.py::test_tcs_011_admin_reads_orders"},
    {"case": "TCS-012", "test": "tests/unit/api/test_admin_tsk_w1_04.py::test_tcs_012_counts_keep_records"},
    {"case": "TCS-016", "test": "tests/unit/api/test_admin_tsk_w1_04.py::test_tcs_016_admin_sees_no_orders"},
    {"case": "TCS-026", "test": "tests/unit/api/test_admin_tsk_w1_04.py::test_tcs_026_failed_admin_read"},
    {"case": "TCS-027", "test": "tests/unit/api/test_admin_tsk_w1_04.py::test_tcs_027_held_admin_read"},
    {"case": "TCS-032", "test": "tests/unit/api/test_admin_tsk_w1_04.py::test_tcs_032_non_admin_cannot_read_orders"},
    {"case": "TCS-036", "test": "tests/unit/api/test_admin_tsk_w1_04.py::test_tcs_036_first_signup_is_admin"},
    {"case": "TCS-040", "test": "tests/unit/api/test_admin_tsk_w1_04.py::test_tcs_040_admin_sets_cancel_timeline"},
    {"case": "TCS-041", "test": "tests/unit/api/test_admin_tsk_w1_04.py::test_tcs_041_admin_reads_payment_tagged_to_user"},
    {"case": "TCS-042", "test": "tests/unit/api/test_admin_tsk_w1_04.py::test_tcs_042_sliced_metrics_keep_records"},
    {"case": "TCS-051", "test": "tests/unit/api/test_admin_tsk_w1_04.py::test_tcs_051_missing_counts_are_named"},
    {"case": "TCS-052", "test": "tests/unit/api/test_admin_tsk_w1_04.py::test_tcs_052_admin_creates_meal"},
    {"case": "TCS-053", "test": "tests/unit/api/test_admin_tsk_w1_04.py::test_tcs_053_admin_removes_meal"},
    {"case": "TCS-054", "test": "tests/unit/api/test_admin_tsk_w1_04.py::test_tcs_054_admin_confirms_transfer"},
    {"case": "TCS-055", "test": "tests/unit/api/test_admin_tsk_w1_04.py::test_tcs_055_non_admin_cannot_create_meal"},
    {"case": "TCS-056", "test": "tests/unit/api/test_admin_tsk_w1_04.py::test_tcs_056_admin_sees_no_meals"},
    {"case": "TCS-057", "test": "tests/unit/api/test_admin_tsk_w1_04.py::test_tcs_057_failed_meal_create_keeps_list"},
    {"case": "TCS-058", "test": "tests/unit/api/test_admin_tsk_w1_04.py::test_tcs_058_held_meal_create"}
  ],
  "files": [
    "src/api/v1/admin.py",
    "src/api/v1/__init__.py",
    "tests/unit/api/test_admin_tsk_w1_04.py"
  ],
  "commits": ["1338647010495d3d65788748f6eea776462c93ad", "d48e7c0733d48514392d754ce30ea113efdb7b0d"],
  "deviations": [
    {
      "q": "Q1",
      "kind": "task-scope",
      "decision": "mount the admin router",
      "answered_by": "owner",
      "files": ["src/api/v1/__init__.py"]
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
      "title": "TSK-W1-04 admin routes: INIT-HF-001",
      "head_ref": "initiative/INIT-HF-001-TSK-W1-04",
      "base_ref": "feature/INIT-HF-001",
      "body-from": "docs/spec/INIT-HF-001/tasks/TSK-W1-04.md",
      "includable": [
        "docs/spec/INIT-HF-001/tasks/TSK-W1-04.md",
        "src/api/v1/admin.py",
        "src/api/v1/__init__.py",
        "tests/unit/api/test_admin_tsk_w1_04.py"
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
