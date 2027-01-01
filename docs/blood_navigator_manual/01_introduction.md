# Introduction

**Blood Navigator is the window on your Hero: all its apps, your files, your books and an assistant, in one place.** Your Hero is the computer that runs your services and keeps your data. The program is called `hnav`.

> **Part of Hero OS.** [Hero OS](https://bloodos.twin.tf/hero-os/) is all our apps together: one place to work for people and agents, on a machine that is yours. `hnav` is one of them. It is the window on all the others.

## Why we made it

A Hero runs many services: a planner, the books of your company, jobs, logs. Without one window you open a browser tab for this one, a terminal for that one, and you look for the address of a third. On Monday morning that is ten things to open before you begin.

The screens are a problem too. An app store gives you one version of an app, and the service on your machine can be another. We wanted the screens to come from the service itself, so that they always fit.

## What it does

| You can | How |
|---|---|
| see what runs, and open it | **Desktop** and **Marketplace**. Apps open in tabs, or in a window of their own |
| ask in words, or by voice | **Ask AI** calls the services for you, and you see each call |
| read | **Books** has the manuals that are on your Hero, with search and bookmarks |
| write | **Markdown**: the text on the left, the page on the right |
| find your files | **Files** opens each one in the app that fits |
| work on another Hero | **Heroes**: use a link that somebody gave you, and choose that Hero in the top bar |
| open a folder | `hnav .` shows the screens and flows that are in it. You register nothing. A flow is a list of steps that your Hero runs |

<!-- mdbooklet:image width="100%" align="center" caption="Blood Navigator Desktop in Dark mode showing the navigation rail, live KPI cards, native Blood app launchers, and pinned .hflow workspaces." -->
![Blood Navigator Desktop in Dark mode](img/desktop_dark.png)

It is dark or light, as you like. The choice counts for all Blood windows on your computer.

<!-- mdbooklet:image width="100%" align="center" caption="Blood Navigator Desktop in Light mode with crisp light surfaces, BloodRed accent highlights, and the floating Ask AI bubble in the bottom-right corner." -->
![Blood Navigator Desktop in Light mode](img/desktop_light.png)

## How it fits together

<!-- mdbooklet:image width="100%" align="center" caption="The Navigator asks your router, and each service brings its own screens" -->
![The Navigator, the router, the services of your Hero, another Hero and the AI model](svg/parts.svg)

1. You use one window. It draws every button and chart itself, on the graphics card.
2. It asks `hero_router`, the program that knows which services run on your Hero. When the router is missing or stopped, the Navigator gets it and starts it.
3. Each service carries its screens inside its own program. Such a set of screens is called a **happ**. The Navigator takes the happ from the service that runs, and draws it.
4. The data stays with the service. The Navigator itself keeps only your choices, in `~/.config/hero-blood`.
5. For another Hero it is the same, through the same router, when they let you in.

There is also an edition that runs in a browser. What it can and cannot do is in [Architecture](05_architecture.md).

## What makes it different

- **Screens come from the service.** You install a service, and its screens are there. You update it, and they are new too. Nothing has to be published in a store.
- **No web page inside.** The apps are drawn with native parts. No script of a website runs in the window.
- **The assistant works with the same services as you.** You see each tool that it used and what came back. It waits for your yes before it deletes or sends something. What it adds or changes, it does at once.
- **You bring the model.** Use a key of your own for OpenRouter, or a model on your own machine. The key is in a file that only you can read. With OpenRouter your question leaves your computer, together with what the tools found.
- **One window for several Heroes.** The bar at the top always says which one you are looking at.

Others do other things better. A web browser opens every website, and this does not. For long work in a Word or Excel file, use [Blood Office](https://bloodos.twin.tf/apps/hoffice/): the tab here is for quick work.

## How far it is

- **It works** on Linux and on a Mac, and it is still being built.
- **Without a network, or without a Hero,** you can still read books, write Markdown, and use your files.
- **No web browser.** There was one in an earlier version. It is out for now.
- **Office needs its own service.** The Office tab works when `blood_office` runs.
- **Less in the browser edition:** no voice, no files, no Markdown, and it cannot start other programs.

## Where to go

| You want to | Read |
|---|---|
| install it, and see it all in five minutes | [Getting Started](02_getting_started.md) |
| know each screen and the keys | [Workspaces, Views, and Shortcuts](03_workspaces_and_navigation.md) |
| set up the assistant and the voice, or change how it looks | [Ask AI, Voice, and Settings](04_ask_ai_and_voice.md) |
| know how it is made, and what the browser edition can do | [Architecture](05_architecture.md) |
| start it from a terminal, or link two Heroes | [CLI and Command Reference](06_cli_and_flags.md) |

<!-- mdbooklet:page-break -->
