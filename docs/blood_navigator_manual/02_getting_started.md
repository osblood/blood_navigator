# Getting Started

You can install and launch Blood Navigator in under two minutes, configure Ask AI from the first-run Welcome dialog, and walk through every core workflow in five minutes.

## Installing and Launching `hnav`

If `hnav` is not yet in your `~/hero/bin` directory, build and install it from the `blood_navigator` repository:

```bash
cd ~/hero/code/blood_navigator
make install     # builds target/hnav and installs ~/hero/bin/hnav
hnav             # launches Blood Navigator
```

To build and publish the browser WebAssembly edition so `hero_router` serves it at `/local/blood_navigator/ui/`:

```bash
make install-web
```

> **Tip:** Blood Navigator automatically discovers `hero_router` and `hero_proc` over local Unix sockets (`$PATH_SOCKETS/local/`). If they do not answer, it gets `hproc` and `hrouter` from the build master and starts them, and the top bar says **Setting up…** meanwhile. Nothing else has to be installed first. Without a network it starts in **Standalone Mode**, and you can still read Books, edit Markdown, browse Files, and run local `.hflow` apps.

## First-Run Welcome Setup

On first launch, Blood Navigator opens the **Welcome to Blood OS** dialog so you can connect an AI provider right away — or skip it and configure AI later in **Settings**.

<!-- mdbooklet:image width="100%" align="center" caption="The first-run Welcome to Blood OS modal for configuring an OpenRouter API key or switching directly to a local AI endpoint." -->
![Welcome to Blood OS startup popup](img/welcome_light.png)

From this dialog you can:

1. **Use OpenRouter (Default)**: Paste an OpenRouter API key (`sk-or-...`) and click **Save & Start**. Navigator defaults to **Qwen 4** (`qwen/qwen4-35b-a3b`) and stores credentials locally in `~/.config/hero-blood/openrouter.env` with `chmod 600`.
2. **Switch to Local AI**: Click **Switch to Local AI** to jump directly to Settings and point Navigator at Ollama, `llama.cpp`, vLLM, LM Studio, or any OpenAI-compatible server on your LAN.
3. **Skip for Now**: Click **Skip for now** (or uncheck **Show on startup**) to go straight to the Desktop. You can reopen this dialog anytime from **Settings → Open Welcome popup**, or suppress it from the CLI with `hnav --no-welcome`.

## 5-Minute Walkthrough

Follow these five steps to experience the core Blood Navigator workflow from start to finish.

### Step 1: Check Your Hero Status on Desktop

When **Desktop** opens, glance at the top bar and hero banner:

- The top-right Hero button shows **This Hero (local)** (or the remote Hero you last selected) alongside the **Router Connected** or **Standalone Mode** status badge.
- Three KPI cards summarize **Active Services**, **Books on this Hero**, and **Apps in Tabs** with live sparklines.

### Step 2: Jump Anywhere with the Command Palette

Press `Ctrl+K` (Linux) or `Cmd+K` (macOS) — or click **Commands** in the top bar or navigation rail — to open the Command Palette. Type `books`, `market`, `theme`, or `ai` and press `Enter` to jump instantly without reaching for the mouse.

### Step 3: Launch an App or Happ in a Tab

Under **Launch Native Blood Apps** or **Pinned h-Apps & Workspaces**, click any tile such as **Blood Business**, **System Metrics**, or **Open Blood Office (Doc)**:

- With **Open apps in tabs** enabled (the default), the app opens in a browser-style tab along the top bar (`Desktop`, `Blood Business`, `System Metrics`) so you can switch tabs with `Ctrl+Tab` and keep your Ask AI conversation attached. Blood Office always opens in its own window.
- Click the **Pop out** icon on any tab to detach it into its own standalone native window.

### Step 4: Summon the Docked Ask AI Drawer

From Desktop or inside any open app tab, click the red **Ask AI** floating button in the bottom-right corner — or press `Ctrl+/` (`Cmd+/` on macOS). The right-side drawer slides open while keeping your active workspace visible and aware of what you are looking at.

<!-- mdbooklet:image width="100%" align="center" caption="Blood Navigator Desktop with the docked Ask AI right-side drawer open, showing a live Business tool call and structured Markdown response." -->
![Desktop with docked Ask AI drawer](img/desktop_drawer_light.png)

Ask a question such as *"List Business deals for Acme Corp"* or *"List my Planner projects"*. Navigator shows each tool call badge (`Done`, `Running`, or `Needs confirm`) above the formatted answer.

### Step 5: Open a Local Project Folder Directly

From any terminal, pass a directory path to `hnav` to inspect and run its happs, `.hflow` screens, and `hero_reflex` flows without registering or building anything:

```bash
hnav ~/hero/code/blood_navigator/examples/folder
```

Navigator scans the folder, lists every happ, flow, and screen in deterministic order, checks flows with `hero_reflex`, and lets you run single flows or an entire numbered sequence right from the window.

<!-- mdbooklet:page-break -->
