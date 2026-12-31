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

# Task TSK-W1-02 — INIT-HF-001

## built

This task built meal booking, kitchen, and delivery routes for the meal requirements on TSK-W1-02. A subscriber can book and cancel, kitchen can mark ready or cancelled, and delivery can mark delivered. Records stay on the meal list.

## cases

Each covering case has a test in `tests/unit/api/test_meals_tsk_w1_02.py`. The tests failed before the routes existed.

## deviations

Task-scope: mount the meal router. Files: `src/api/v1/__init__.py`.

## manifest

```json
{
  "task": "TSK-W1-02",
  "wave": 1,
  "flow": "feature",
  "branch": "initiative/INIT-HF-001-TSK-W1-02",
  "base": "feature/INIT-HF-001",
  "cases": [
    {"case": "TCS-003", "test": "tests/unit/api/test_meals_tsk_w1_02.py::test_tcs_003_book_meal"},
    {"case": "TCS-004", "test": "tests/unit/api/test_meals_tsk_w1_02.py::test_tcs_004_cancel_inside_timeline"},
    {"case": "TCS-005", "test": "tests/unit/api/test_meals_tsk_w1_02.py::test_tcs_005_cancel_after_timeline"},
    {"case": "TCS-008", "test": "tests/unit/api/test_meals_tsk_w1_02.py::test_tcs_008_kitchen_marks_ready"},
    {"case": "TCS-009", "test": "tests/unit/api/test_meals_tsk_w1_02.py::test_tcs_009_delivery_marks_delivered"},
    {"case": "TCS-010", "test": "tests/unit/api/test_meals_tsk_w1_02.py::test_tcs_010_missed_ready_meal"},
    {"case": "TCS-014", "test": "tests/unit/api/test_meals_tsk_w1_02.py::test_tcs_014_kitchen_sees_no_booked_meal"},
    {"case": "TCS-015", "test": "tests/unit/api/test_meals_tsk_w1_02.py::test_tcs_015_delivery_sees_no_ready_meal"},
    {"case": "TCS-019", "test": "tests/unit/api/test_meals_tsk_w1_02.py::test_tcs_019_failed_book_keeps_state"},
    {"case": "TCS-020", "test": "tests/unit/api/test_meals_tsk_w1_02.py::test_tcs_020_held_book"},
    {"case": "TCS-022", "test": "tests/unit/api/test_meals_tsk_w1_02.py::test_tcs_022_failed_kitchen_mark"},
    {"case": "TCS-023", "test": "tests/unit/api/test_meals_tsk_w1_02.py::test_tcs_023_held_kitchen_mark"},
    {"case": "TCS-024", "test": "tests/unit/api/test_meals_tsk_w1_02.py::test_tcs_024_failed_delivery_mark"},
    {"case": "TCS-025", "test": "tests/unit/api/test_meals_tsk_w1_02.py::test_tcs_025_held_delivery_mark"},
    {"case": "TCS-028", "test": "tests/unit/api/test_meals_tsk_w1_02.py::test_tcs_028_other_actor_cannot_book"},
    {"case": "TCS-030", "test": "tests/unit/api/test_meals_tsk_w1_02.py::test_tcs_030_non_kitchen_cannot_mark_ready"},
    {"case": "TCS-031", "test": "tests/unit/api/test_meals_tsk_w1_02.py::test_tcs_031_non_delivery_cannot_mark_delivered"},
    {"case": "TCS-033", "test": "tests/unit/api/test_meals_tsk_w1_02.py::test_tcs_033_kitchen_marks_cancelled"},
    {"case": "TCS-035", "test": "tests/unit/api/test_meals_tsk_w1_02.py::test_tcs_035_kitchen_signs_in"},
    {"case": "TCS-037", "test": "tests/unit/api/test_meals_tsk_w1_02.py::test_tcs_037_drop_off_visible_to_delivery"},
    {"case": "TCS-038", "test": "tests/unit/api/test_meals_tsk_w1_02.py::test_tcs_038_kitchen_reads_meal_and_slot"},
    {"case": "TCS-039", "test": "tests/unit/api/test_meals_tsk_w1_02.py::test_tcs_039_subscriber_reads_lifecycle"},
    {"case": "TCS-047", "test": "tests/unit/api/test_meals_tsk_w1_02.py::test_tcs_047_cancel_holds_count"},
    {"case": "TCS-049", "test": "tests/unit/api/test_meals_tsk_w1_02.py::test_tcs_049_ready_holds_delivery_list"},
    {"case": "TCS-050", "test": "tests/unit/api/test_meals_tsk_w1_02.py::test_tcs_050_handover_without_delivered_mark"}
  ],
  "files": [
    "src/api/v1/meals.py",
    "src/api/v1/__init__.py",
    "tests/unit/api/test_meals_tsk_w1_02.py"
  ],
  "commits": ["9ebac9f5ea0d46e5e7cd24956dc9c1d1e1baa86e"],
  "deviations": [
    {
      "q": "Q1",
      "kind": "task-scope",
      "decision": "mount the meal router",
      "answered_by": "owner",
      "files": ["src/api/v1/__init__.py"]
    }
  ],
  "read": [
    "docs/spec/INIT-HF-001/manifest.yaml",
    "docs/spec/INIT-HF-001/test-cases.md",
    "src/app.py",
    "contracts/INIT-HF-001-CTR-02/v1/contract.md"
  ],
  "handoff": {
    "stage": "build-task",
    "outcome": "pass",
    "forge": {
      "title": "TSK-W1-02 meal routes: INIT-HF-001",
      "head_ref": "initiative/INIT-HF-001-TSK-W1-02",
      "base_ref": "feature/INIT-HF-001",
      "body-from": "docs/spec/INIT-HF-001/tasks/TSK-W1-02.md",
      "includable": [
        "docs/spec/INIT-HF-001/tasks/TSK-W1-02.md",
        "src/api/v1/meals.py",
        "src/api/v1/__init__.py",
        "tests/unit/api/test_meals_tsk_w1_02.py"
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
