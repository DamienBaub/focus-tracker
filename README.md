# Focus Tracker

A personal focus tracker app that.
Dashboard, focus timer, tasks, plan upload and a local AI assistant (in progress).

## What works so far

- The app starts and answers on `/health`
- API docs at `/docs`
- Settings live in `.env` (not in git)
- Data is stored outside the repo
- Database tables for plan, stages, milestones, focus sessions, tasks and wellbeing
- Plan format with checks (e.g. a stage can't end before it starts)
- Save, load and clear a plan (try it with `plan.example.json`)
- Streak and heatmap maths, with tests (`uv run pytest`)
- GitHub runs ruff and the tests on every push
- Dashboard data: journey day, heatmap, streaks, weekly stats and git commits
- Dark dashboard at http://127.0.0.1:8000 (cards show data; buttons come next)
- Add, edit, tick and delete today's tasks
- Log mood, energy, water and walk (click again to clear)
- Focus timer (25/5 or 50/10) that logs sessions, with undo
- AI assistant panel that chats with my local model (Qwen via llama.cpp), with online/offline badge
- Plan page: upload a plan (JSON, or Word/Markdown read by the local AI), check it before saving, then add, edit or delete stages and milestones
- Export the plan as JSON as a backup
- Each feature has its own page (Focus Timer, Learning Today, Plan, Wellbeing, AI Assistant); the Dashboard is the overview

## Run it

```bash
uv sync
cp .env.example .env
uv run uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000

## Build log

- **12 Dec 2026**: set up Fedora tools (uv, git, gh, VS Code)
- **13 Dec 2026**: skeleton, database, plan format, stats, tests, CI, dashboard, tasks, wellbeing, focus timer, local AI chat
- **14 Dec 2026**: Plan page (AI import, preview, edit, export), one page per feature
