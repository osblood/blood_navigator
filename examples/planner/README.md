# Blood Planner — Pure `.hflow` Port (`examples/planner/`)

This example ports the full [`blood_planner`](https://forge.ourworld.tf/blood_code/blood_planner) desktop UI into **pure declarative `.hflow` views** running natively on `blood_navigator`'s `hflow_ui` engine + **BloodHeroUI**.

## Views

| File | Mirrors `blood_planner/desktop/` |
|---|---|
| `planner.hflow` | Unified multi-page Blood Planner workspace (Today, Projects, To-dos, Board, Plan & SWOT, People & Money) |
| `today.hflow` | Today triage: overdue, at-risk, waiting items, and personal to-do list |
| `board.hflow` | Project Overview & Kanban Board with live card filters and sprint progress |
| `swot.hflow` | Milestones, Gantt timeline, 4-quadrant SWOT, and Risk Heatmap |
| `finance.hflow` | People capacity & Money (budgets, costs, revenue bar/line/donut charts) |

## Performance & Architecture

Every `.hflow` view is parsed once into a compact Blood AST (`hflow_ui.parse`), initialized into `hflow_ui.Runtime`, and rendered directly to native GPU BloodHeroUI calls — zero HTML, zero CSS DOM, zero JavaScript interpreter.

See `hflow_ui/hflow_ui_tests.blood` (`planner_hflow_benchmark`) for measured parse, init, and frame redraw timings.
