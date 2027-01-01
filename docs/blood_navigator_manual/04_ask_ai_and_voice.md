# Ask AI, Voice, and Settings

Blood Navigator integrates an AI assistant directly into the desktop shell so you can query live Hero services, open apps, edit Office documents, and converse by voice — while keeping full control over your AI provider, model, and visual theme.

## Full-Screen Ask AI vs. Docked Drawer

You can use **Ask AI** in two interchangeable layouts that share the same conversation history:

- **Full-Screen Ask AI**: Click **Ask AI** in the left navigation rail for wide, readable multi-turn transcripts, code snippets, and tool-call inspection.
- **Docked Right-Side Drawer**: Click the bottom-right Ask AI bubble or press `Ctrl+/` (`Cmd+/`) from any other screen or app tab. The drawer stays aware of your active context (for example, the open Blood Office document, active Files directory, or open happ tab) and refreshes Blood Office automatically after an AI edit.

<!-- mdbooklet:image width="100%" align="center" caption="Full-screen Ask AI showing a completed Blood Business tool call (business_deal_list) and a Markdown response with formatted code block." -->
![Full-screen Ask AI with tool call and Markdown reply](img/ask_ai_markdown_light.png)

### Tool Execution and Safety Confirmations

When you ask Navigator to inspect or change Hero data (Business, Planner, Foundry, Communicator, Office, or opening apps), Ask AI runs structured tool calls through the local `ToolBridge`:

- Every tool call renders an inline status card showing the tool name, compact JSON arguments, status badge (**Done**, **Running**, **Needs confirm**, **Offline**, **Cancelled**, or **Error**), and result summary.
- **Destructive Action Guard**: Any action that deletes, sends or publishes something waits for your **Approve** or **Cancel**, in the desktop app and in the browser edition. An action that adds or changes something, such as an edit in a document, runs at once.

## Voice Input, Read Aloud, and Talk Mode

On the native desktop binary (`hnav`), Ask AI supports hands-free voice workflows directly from the composer bar:

- **Microphone Button (`Alt+V` / `Option+V`)**: Records speech, transcribes it into your prompt, and sends it to the assistant.
- **Read aloud**: Automatically speaks each assistant reply using text-to-speech.
- **Talk Mode**: Chains listening, transcribing, tool execution, and speaking into a continuous back-and-forth voice loop until you stop or close the drawer.
- **Cloud or Offline Voice**: Settings lets you pick `Auto`, cloud voice, or fully offline local voice (**tinyasr** for STT and **Phonon 31M** for TTS, downloadable in one click from Settings, ~105 MB).

<!-- mdbooklet:image width="100%" align="center" caption="Ask AI in Dark mode with Read aloud and Talk Mode enabled, listening to the microphone with Local voice active." -->
![Ask AI Voice and Talk Mode in Dark mode](img/ask_ai_voice_talk_dark.png)

## Settings and Customization

Open **Settings** from the navigation rail to customize appearance, window behavior, AI providers, and voice engines.

<!-- mdbooklet:image width="100%" align="center" caption="Settings screen in Light mode showing Appearance & Layout toggles, Accent Color swatches, and OpenRouter AI Provider configuration." -->
![Settings screen showing appearance, accent colors, and OpenRouter](img/settings_connected_light.png)

### Appearance, Layout, and Tabs

| Setting | Effect |
|---|---|
| **Dark mode** | Switches between Dark and Light, here and in all other Blood windows. See below. |
| **BloodRed accent** | Toggles between the signature BloodRed (`#DC2626`) and Default Blue (`#2563EB`) presets. |
| **Accent Color swatches** | Picks from six live accents (BloodRed, Blue, Emerald, Amber, Violet, Cyan) propagated to buttons, active rail items, and spawned child apps. |
| **Compact navigation rail** | Collapses the sidebar to icon-only width for smaller screens. |
| **Open apps in tabs** | Opens happs, `.hflow` views, and Blood Office inside in-window tabs instead of separate OS windows. |
| **Enable toast notifications** | Turns top-right status toasts on or off. |
| **Show Welcome on startup** | Controls whether the first-run Welcome dialog appears at launch. |

### One Setting for Light and Dark

All Blood windows share one choice of light or dark. Change it in any of them, and every open window follows within a second. What you open later starts that way too.

| Window | Where the switch is |
|---|---|
| Blood Navigator | Bottom of the navigation rail, Command Palette, or **Settings** |
| A happ in a window of its own | Sun or moon at the right of the bar on top |
| Business, Planner, Whiteboard, Mail, Calendar, Contacts | **Light** / **Dark** at the bottom left |
| Chat, Code, Foundry, Lab, Books, Voice, CAD, Film, Photo, Vector, Music, Video Director | Sun or moon, or **Light** / **Dark**, in the window itself |
| Office | **Light** / **Dark** on the start page and beside a PDF; **File**, **Light or dark** in a document |
| Freeflow | No switch of its own: it follows the others |

The choice is kept in one file, `~/.config/hero-blood/theme.env`:

```bash
THEME_DARK=true
THEME_ACCENT=#DC2626
```

- Without this file, windows are dark.
- You can change the file by hand or from a script. Open windows follow.
- `--light` or `--dark` on the command line is for that one window. It stays as you asked until you use the switch in it, which then counts for all windows again.
- The accent color is used by Blood Navigator and the happs it opens. Other windows keep their own colors.
- In Office the frame goes dark. Pages, cells and slides stay as they will be printed.
- `HERO_THEME_ENV` names another file, for example for a test.

Programs that are not Blood windows, such as web pages and the browser edition of Navigator, do not read this file.

### AI Provider Configuration

1. **OpenRouter (Default)**: Enter your `sk-or-...` API key, choose a preset model (default **Qwen 4** / `qwen/qwen4-35b-a3b`) or enter a custom OpenRouter model slug, then click **Save OpenRouter settings** and **Test connection**.
2. **Local / Custom Endpoint (OpenAI-compatible)**: Switch to the second tab to connect to Ollama (`http://localhost:11434/v1`), `llama.cpp`, vLLM, or LM Studio with any model ID (recommended minimum: a 30B+ tool-calling model such as Qwen 4 35B) and an optional API key.
3. **Browser Edition Roles**: When running inside a web browser, API keys stay on `hero_router`; Settings displays the router's configured `aimodels` roles (`pro`, `haiku`, `expert`, etc.) as one-click buttons.

<!-- mdbooklet:avoid-break-start -->

### Local Configuration Files

All desktop preferences are stored under `~/.config/hero-blood/` as human-readable `.env` files (written atomically; symlinks refused for safety):

| File (in `~/.config/hero-blood/`) | Env Override | Contents |
|---|---|---|
| `theme.env` | `HERO_THEME_ENV` | Light or dark for all Blood windows: `THEME_DARK` (`true`/`false`). Accent of Navigator and happs: `THEME_ACCENT` (`#RRGGBB`) |
| `navigator.env` | `HERO_NAVIGATOR_ENV` | `OPEN_APPS_IN_TABS` (`true`/`false`) |
| `welcome.env` | `HERO_WELCOME_ENV` | `SHOW_WELCOME` (`true`/`false`) |
| `openrouter.env` | — | AI provider, base URL, model ID, API key (`chmod 600`), STT/TTS engines |
| `hero` | — | Last selected Hero name (`local` or a paired remote Hero) |

<!-- mdbooklet:avoid-break-end -->

<!-- mdbooklet:page-break -->
