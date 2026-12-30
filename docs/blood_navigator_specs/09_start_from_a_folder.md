# Start from a Folder

`hnav FOLDER` opens a folder as it is on disk. It finds the happs, flows and screens in it and lists them in a fixed order. You press one to start it. Nothing is registered, imported or built first, and a change on disk shows within seconds.

```bash
hnav .                                # this folder
hnav ~/hero/code/hero_demos/flows     # a folder with flows
hnav flows/setup/2_make.hflow         # one flow, in its folder
hnav examples/folder                  # the example in this repo
```

## What opens

`hnav` looks in this order, and takes the first that fits:

| The path is | What opens |
|---|---|
| a folder with `happ.otoml` | that happ, at once |
| a file that starts with `flow` | its folder, with this flow picked |
| a file that starts with `view` | that screen |
| a folder with `booklet.toml` or `.collection_docs` | the book, in *Books* |
| a folder with happs, flows or screens in it, at most 7 folders deep | the list. When there is only one thing, it is picked |
| anything else | *Books*, as before |

`--app FOLDER` does the same. `--books FOLDER` always opens a book. `--light` gives the light theme.

## How to lay out a folder

**One rule decides where something goes: what belongs to one service lives in that service, and all else in `flows/` of its repo.**

```text
<repo>/
├── services/<service>/              what belongs to a service; it is packed in its program
│   ├── happs2/<happ>/               a happ for hnav: happ.otoml, views/, widgets/
│   └── flows/<flow>/                one flow in each folder
│       ├── <flow>.hflow             the folder, the file and the `flow` line have the same name
│       └── flow.otoml
├── flows/                           what works with more than one service: setup, demos, upkeep
│   └── <task>/                      one folder for each task
│       ├── README.md                its first `# Title` is the name in the list
│       ├── inputs.toml              values for the inputs
│       ├── 01_check.hflow           the steps of the task, by number
│       ├── 02_create.hflow
│       ├── 90_remove.hflow          from 90 on: tidies up, also after a failure
│       └── helpers/                 flows that the others call
│           └── wait_ready.hflow
└── hflow_tests/                     the same form, for tests
    ├── .collection_hflow_tests      `lab test --hflow` finds the folder by this file
    ├── shared_wait.hflow            no number: a helper for all below
    └── <scenario>/                  1_start.hflow … 90_remove.hflow
```

This is the form that services and `lab test --hflow` have already. A folder that works there works here, without a change.

### Which one do I need?

| You have | Put it in |
|---|---|
| a screen for people | `services/<service>/happs2/<happ>/` |
| one operation of one service, such as *stop a container* | `services/<service>/flows/<flow>/` |
| several steps that belong together | `flows/<task>/`, with numbers |
| a check that has to pass | `hflow_tests/<scenario>/`, with numbers |
| a flow that only other flows call | `helpers/` in the folder of those flows |

### Tips

- **One folder is one task.** When some of its flows are never run together with the others, make it two folders.
- **Leave room between the numbers:** `10_`, `20_`, `30_`. A step in between then needs no new names for the rest. Keep 90 and up for tidying up.
- **Do not number what has no order.** Three separate tools in one folder have plain names.
- **Give a flow the name of its folder and task**, such as `setup_mail_create`, not `create`. A name is looked up in the whole folder that was opened.
- **Hide work in progress with a `_` in front**, of a file or of a folder: `_30_new.hflow`, `_old/`. It is not listed, run, checked or called by other flows.

## The order

Folders and files are sorted by the same rule:

1. Names with a number and `_` in front go first, by the *value* of the number: `2_` is before `10_`.
2. Then all other names, by the alphabet.
3. Helpers are last, folded.

| Passed over | Why |
|---|---|
| files and folders with a name that starts with `.` or `_`, and all in them, at every depth; `target` and `node_modules` | not meant to be started. A folder that you name yourself is opened: `hnav _old` |
| `happs/` beside a `happs2/` | those are for the Navigator in Rust |
| what is inside a happ | it is part of the happ |
| more than 2000 things | the list says so |

A flow is a **helper** when it is in `helpers/`, when it is in a folder with numbered flows and has no number, when it is in a folder below such a folder, or when it has no number and is directly beside `.collection_hflow_tests`. You can still pick a helper and run it alone.

## Run a flow

Pick a flow. `hnav` lets hero_reflex check it, and shows:

- **ready**, or what is wrong, with the file and line. A flow that is not ready cannot be run.
- **only reads**, **changes data**, or **may change data**. The last is for a flow that calls other flows: the check does not tell what those do.
- its inputs, each with its type and its comment.

*Run* starts it. The steps, the result and the reason of a failure show below it. *Stop* cancels it.

**Values** are taken from the first place that has one:

1. what you type. It is kept while the window is open, and never written to disk;
2. `inputs.toml` in the folder of the flow, then in the folders above it, up to the one you opened;
3. the default in the flow.

An emptied field means the default of the flow. An `inputs.toml` can have more values than a flow takes: each flow gets only its own.

### Flows that call flows

A flow that calls another takes it from the folder. Of two with the same name the nearest is taken. What is not in the folder is looked for among the flows that hero_reflex has stored.

**Nothing is stored in hero_reflex.** The flow and its helpers are sent as one text, so that opening a folder never replaces a stored flow with the same name. The runs do stay in hero_reflex, with a label such as `hnav flows/setup/01_check.hflow`.

These are seen too, although they are outside of what you opened: the shared flows of the collection when you open one scenario, and the other flows of the service when you open one flow.

## Run all in order

A folder with two or more numbered flows has the button *Run all in order*. It first shows the list, and asks.

- Each flow starts when the one before it has succeeded.
- After a failure or *Stop the series*, the flows below 90 are skipped. Those from 90 on still run.
- Values come from `inputs.toml` and the defaults, not from what is typed.
- A flow does not hand its result to the next one. What they share is in `inputs.toml`, or in the services.
- **When you shut the window, no further flow starts**, also none from 90 on. The flow that runs at that moment goes on in hero_reflex.

For a series that has to end without a window, use `lab test --hflow`.

## Check without a window

```bash
hnav --check .                 # every happ, flow and screen below this folder
hnav --check a/happs2/x flows  # more than one
```

It says `file:line what` for each fault, and `ok:` for what is good. The exit code is 1 when something is wrong. Nothing is run. Happs and screens need no service. Flows need hero_router and hero_reflex, and also the services that they call: a method of a service that does not run is reported as missing.

## When it does not work

| You see | Why |
|---|---|
| *Books* opens, not the list | nothing to start was found, or the folder has a `booklet.toml` or `.collection_docs` |
| `no method '…' in the catalog` | that service does not run on this Hero, or has no such method |
| `no node '…' in the catalog` | the flow works on another Hero, which is not known here |
| *hero_reflex cannot check this flow* | hero_reflex or hero_router does not run |
| a flow is under *helpers*, and you want it in the order | give it a number |
| a button in a screen (`view`) only shows a message for its `rpc` | these screens do not call services yet. Write a happ for that |

## How it is made

| File | Does |
|---|---|
| `app/folder.blood` | what is in a folder, in which order; the text with its helpers; inputs |
| `app/folder_run.blood` | check, run, the order, `--check` |
| `app/folder_screen.blood` | the screen, written in hview and run by `happ` as every other |
| `app/happ_window.blood` | which window a path gets; the calls beside the window |

The screen asks for what is on disk as `here.folder.list`, `look`, `run`, `run_all`, `progress` and `stop`. The window answers those itself. Only this screen can use them: a happ that you open from the list gets a window of its own, without them. A path outside of the folder is refused.
