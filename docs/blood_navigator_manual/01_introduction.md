# Introduction

**Blood Navigator** (`hnav`) is the native GPU desktop workspace for Hero OS. Written in Blood and rendered directly with BloodHeroUI on the GPU, it brings your Hero apps, Books, Markdown notes, Files, safe Browser, System Explorer, and Ask AI assistant into one fast window — with zero embedded webviews or untrusted browser JavaScript.

> **Part of Hero OS.** [Hero OS](https://bloodos.twin.tf/hero-os/) is all our apps together: one place to work for people and agents, on a machine that is yours. `hnav` is one of them. It is the window on all the others.

## What Blood Navigator Does

Blood Navigator replaces scattered browser tabs and terminal launchers with a unified desktop shell that adapts to both local machines and remote Heroes:

| Capability | What You Can Do |
|---|---|
| **Desktop & App Launcher** | View live KPI summaries for active services, local books, and open tabs; launch standalone Blood apps (`blood_office`, `blood_business`, `blood_planner`) or open pinned `.hflow` workspaces in one click. |
| **Happs & Marketplace** | Discover and open native UI apps (`happs2`) directly out of running Hero services — no Git checkout or build step required. |
| **Ask AI & Voice** | Chat or speak with an AI assistant (OpenRouter or local OpenAI-compatible server) that calls Blood OS tools directly, renders rich Markdown replies, and asks for confirmation before destructive actions. |
| **Books & Markdown Studio** | Read every manual and ebook on your Hero with search, reading progress, and bookmarks, or write documents in a split-pane live native Markdown editor. |
| **Hero Browser & Files** | Browse `hero://` pages and cleaned HTML/Markdown without client JavaScript, and manage local files with direct handoff to Blood Office, Books, and Markdown Studio. |
| **Multi-Hero Control** | Pair with remote Heroes using one-time `hero://pair/v1/…` links and switch which Hero your Marketplace and apps talk to from the top bar. |
| **Folder Mode** | Point `hnav` at any local directory (`hnav .`) to immediately open its happs, `.hflow` screens, and `hero_reflex` flows without registering or building anything first. |

## Dark and Light Native GPU Themes

Blood Navigator renders every surface, chart, icon, and typography scale natively on the GPU. You can switch between **Dark** and **Light** appearance instantly from the bottom of the navigation rail, the Command Palette, or Settings, and pair either mode with six live accent colors (defaulting to BloodRed `#DC2626`).

The choice counts for **all Blood windows on your computer**: switch it in one, and every open window follows within a second. See *One Setting for Light and Dark* in the chapter about Settings.

<!-- mdbooklet:image width="100%" align="center" caption="Blood Navigator Desktop in Dark mode showing the navigation rail, live KPI cards, native Blood app launchers, and pinned .hflow workspaces." -->
![Blood Navigator Desktop in Dark mode](img/desktop_dark.png)

<!-- mdbooklet:image width="100%" align="center" caption="Blood Navigator Desktop in Light mode with crisp light surfaces, BloodRed accent highlights, and the floating Ask AI bubble in the bottom-right corner." -->
![Blood Navigator Desktop in Light mode](img/desktop_light.png)

## Desktop App vs. Browser Edition

Blood Navigator ships from the same Blood codebase in two forms:

| Feature | Native App (`hnav`) | Browser Edition (`/local/blood_navigator/ui/`) |
|---|---|---|
| **Runtime** | Native GPU binary installed in `~/hero/bin/hnav` | WebAssembly bundle (`make install-web`) served by `hero_router` |
| **Desktop, Marketplace, Heroes, UI Studio, System, Settings** | Full support | Full support |
| **In-Window App Tabs & Pop-Out** | Tabs inside `hnav` or standalone native windows | Tabs in the page or single-app URL (`?app=hero_proc/proc`) |
| **Ask AI** | OpenRouter or local OpenAI-compatible server + Voice (STT/TTS) | Uses `hero_router` `aimodels` roles (keys stay on the router; no voice) |
| **Files, Markdown Studio, Hero Browser** | Full local filesystem & native reader access | Desktop-only (not available inside browser sandbox) |
| **Books** | Native `docs_view` reader built into `hnav` | Opens the `blood_doc_generator` Books happ |
| **Folder Mode (`hnav .`) & Local App Launch** | Full support | Desktop-only |

<!-- mdbooklet:page-break -->
