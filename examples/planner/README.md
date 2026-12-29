# Planner

The planner as a happ: the same screens as the native `blood_planner`, written in hview, on the live service.

```bash
hnav --app ~/hero/code/blood_navigator/examples/planner
```

| File | What is in it |
|---|---|
| `views/main.hview` | The window: which page shows, the shortcuts and the search |
| `widgets/data.hview` | What is asked of the service, and how it is sorted and counted |
| `widgets/sidebar.hview` | Pages and projects on the left |
| `widgets/pages.hview` | Today, Projects, To-dos |
| `widgets/project.hview` | The head and tabs of one project, its overview and its people |
| `widgets/board.hview` | The board, with cards that are dragged |
| `widgets/plan.hview` | Milestones, SWOT and risks |
| `widgets/money.hview` | Budget, costs and revenue |
| `widgets/editor.hview` | The panel in which a card is written |
| `widgets/parts.hview` | Small pieces that all of them use |

`python3 examples/test/planner_test.py` does with it what the test of the native planner does.

The `.hflow` files are older samples of `hflow_ui`, another language, with fixed data. They are not the planner; the
test `hflow_ui/planner_bench_tests.blood` measures with them.
