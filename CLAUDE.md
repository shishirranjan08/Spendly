# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

Spendly is a personal expense tracker (amounts in ₹) built with Flask, server-rendered Jinja templates, SQLite and vanilla JS. It is a step-by-step course project: much of it is deliberately stubbed, with comments such as "Students will write this file in Step 1". Don't implement later steps unless asked.

## Commands

```bash
source venv/bin/activate            # Python 3.9
pip install -r requirements.txt
python3 app.py                      # dev server with auto-reload on http://127.0.0.1:5001
python -m pytest                    # run from the repo root so `app` is importable
python -m pytest tests/test_x.py::test_name   # single test
```

There are no tests yet (pytest and pytest-flask are installed), and no linter or build step is configured.

## Current state

- All routes live in `app.py`, which creates a module-level `app` (no app factory or blueprints).
- `/logout`, `/profile` and `/expenses/...` return placeholder strings naming the step that will implement them.
- `/login` and `/register` only accept GET, but their templates already POST to those URLs (currently a 405) and display an `error` variable if the route passes one.
- `database/db.py` is the data layer, using plain `sqlite3` (no ORM, parameterized queries only). `get_db()` returns a new connection with `sqlite3.Row` rows and foreign keys enabled; the caller closes it. `CATEGORIES` is the fixed list of expense categories.
- Importing `app` runs `init_db()` and `seed_db()`, which create `expense_tracker.db` in the project root (gitignored) and add a demo user (`demo@spendly.com` / `demo123`) if there are no users. Tables are only created if missing, so after a schema change delete the file and restart.
- Hash passwords with `generate_password_hash(..., method="pbkdf2:sha256")`. Werkzeug's default, scrypt, crashes in this venv because its Python lacks `hashlib.scrypt`.
- Feature specs are in `.claude/specs/`.

## Frontend

- Every page extends `templates/base.html`, which holds the navbar and footer and provides the blocks `title`, `head`, `content` and `scripts`. Footer changes go there, not in `landing.html`.
- `static/css/style.css` is global: design tokens (CSS variables in `:root`), a reset that zeroes all margins and padding, and shared components. Page-specific CSS and JS get their own file, loaded through the `head` and `scripts` blocks, as `landing.css` and `landing.js` do.
- The old `.hero*` and `.mock-*` rules in `style.css` are unused; the live hero uses `.landing-hero*` and `.preview*` in `landing.css`.
- `terms.html` and `privacy.html` share the `.legal` styles in `style.css`.
- The landing page video modal creates its YouTube iframe from a `<template>` on open and removes it on close, which is what stops playback. The video ID is a placeholder, as is the contact email in `privacy.html`.
- Use vanilla JS only, with no frontend libraries or frameworks.
