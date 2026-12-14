# Focus Tracker

A personal focus tracker app that runs on my own PC.
Dashboard, focus timer, tasks, plan upload and a local AI assistant.

## What works so far

- Each feature has its own page (Focus Timer, Learning Today, Plan, Wellbeing, AI Assistant); the Dashboard is the overview
- Dashboard: journey day, heatmap, streaks, weekly stats and git commits
- Add, edit, tick and delete today's tasks
- Log mood, energy, water and walk (click again to clear)
- Focus timer (25/5 or 50/10) that logs sessions, with undo
- AI assistant that chats with my local model (Qwen via llama.cpp), with online/offline badge
- Plan page: upload a plan (JSON, or Word/Markdown read by the local AI), check it before saving, then add, edit or delete stages and milestones
- Export the plan as JSON as a backup
- Settings live in `.env` (not in git); data is stored outside the repo
- Tests (`uv run pytest`); GitHub runs ruff and the tests on every push

## Run it

```bash
uv sync
cp .env.example .env
uv run uvicorn app.main:app --reload --port 8001
```

Open http://127.0.0.1:8001

- Port 8001 is for development, so it doesn't clash with the auto-start service on 8000
- API docs: http://127.0.0.1:8001/docs, health check: `/health`
- Sample plan to try the Plan page: `plan.example.json`

## Start automatically (optional)

Create `~/.config/systemd/user/focus-tracker.service`. Change the paths if your project or `uv` live somewhere else (`which uv`):

```ini
[Unit]
Description=AI Engineer Focus Tracker

[Service]
WorkingDirectory=%h/Projects/focus-tracker
ExecStart=%h/.local/bin/uv run uvicorn app.main:app --host 127.0.0.1 --port 8000
Restart=on-failure

[Install]
WantedBy=default.target
```

Then:

```bash
systemctl --user daemon-reload
systemctl --user enable --now focus-tracker   # turn on, starts on login
systemctl --user restart focus-tracker        # after code changes
systemctl --user stop focus-tracker           # stop
journalctl --user -u focus-tracker -f         # see logs
```

Open http://127.0.0.1:8000

## Build log

- **12 Dec 2026**: set up Fedora tools (uv, git, gh, VS Code)
- **13 Dec 2026**: skeleton, database, plan format, stats, tests, CI, dashboard, tasks, wellbeing, focus timer, local AI chat
- **14 Dec 2026**: Plan page (AI import, preview, edit, export), one page per feature, auto-start on login