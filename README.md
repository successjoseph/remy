# remy

![Language](https://img.shields.io/badge/language-Python-blue)

## About

remy is a tiny always-on-top desktop "task bubble" widget for Windows/Linux/macOS desktops, built with Tkinter and CustomTkinter. It shows a small draggable, borderless window displaying your current highest-priority task; clicking it opens a manager popup where you can mark the task Done, mark it "Temp Done" (deferred until the next day), or add a new task with a priority code (e.g. `h1` = high priority tier 1, `m3` = medium tier 3, `l5` = low tier 5, the default). Tasks persist to local JSON files, and a "daily rollover" check on startup moves yesterday's temporarily-deferred tasks back into the main queue so nothing gets silently lost. This is a small personal productivity utility rather than a packaged application — a single script, no installer, no tests.

## Table of Contents

- [About](#about)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Testing](#testing)
- [Author and License](#author-and-license)

## Prerequisites

- Python 3 with Tkinter (bundled with most standard Python installs)
- `customtkinter` (not in a `requirements.txt` — this repo has none, so it must be installed manually)

## Installation

```bash
git clone https://github.com/successjoseph/remy.git
cd remy
pip install customtkinter
```

## Configuration

There is no `.env` or config file. All state lives in three JSON files created automatically in the working directory on first run (all excluded from git via `.gitignore`'s `**.json` pattern):
- `tasks.json` — the active task queue, an array of `{"task": ..., "priority": ...}` objects, kept sorted by priority
- `tempDone.json` — `{"date": "YYYY-MM-DD", "tasks": [...]}`, holding tasks deferred for "today" that roll back into `tasks.json` once the date changes
- `done.json` — an array of completed tasks (append-only log, never read back by the app)

## Usage

```bash
python remy.py
```

This opens a small always-on-top bubble showing your current task (or "All clear! Take a breather." when the queue is empty). Drag it anywhere on screen by its title bar area. Click the bubble to open the "REMY Manager" popup, where you can:
- Mark the current task **Done** (moves it to `done.json`)
- Mark it **Temp Done** (defers it to `tempDone.json` until the next calendar day, when it's automatically re-queued)
- **Add** a new task with a name and an optional priority code (`h`/`m`/`l` followed by a digit 1–9; defaults to `l5` if left blank)

The bubble polls the JSON files and refreshes its displayed task every second, so external edits to `tasks.json` are picked up automatically.

## Testing

No automated tests are currently included.

## Author and License

**Author:** [successjoseph](https://github.com/successjoseph)

**License:** MIT License (see `LICENSE`), Copyright (c) 2026 successjoseph.
