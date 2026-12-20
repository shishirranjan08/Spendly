# Spec: Registration

## Overview
Let a visitor create a Spendly account. The `/register` page and its
form already exist, but the route only accepts GET, so submitting the
form returns a 405. This step makes `/register` accept the form's POST,
validates the input, stores the new user with a hashed password in the
`users` table, and sends them to the sign-in page. It is the first step
that writes user data, and it comes before login and logout (Step 3),
which will let these users sign in.

## Depends on
- Step 1 — Database setup (`users` table, `get_db()`, `init_db()`, `seed_db()`)

## Routes
- `GET /register` — show the empty registration form — public (exists; unchanged behaviour)
- `POST /register` — validate the form, create the user and redirect to
  `/login`, or re-render the form with an error — public (new method on the existing route)

## Database changes
No database changes. The `users` table in `database/db.py` already has
`name`, `email` (UNIQUE, NOT NULL) and `password_hash`.

New data-layer functions in `database/db.py`:
- `get_user_by_email(email)` — return the matching `users` row, or `None`
- `create_user(name, email, password)` — hash the password and insert the
  user; return the new user's id

## Templates
- **Create:** none
- **Modify:** `templates/register.html` — refill the `name` and `email`
  inputs with the submitted values when the form is re-rendered after an
  error (never refill the password)

## Files to change
- `app.py` — accept GET and POST on `/register`; add validation, the
  duplicate-email check and the redirect; import `request`, `redirect`
  and `url_for`
- `database/db.py` — add `get_user_by_email()` and `create_user()`
- `templates/register.html` — keep the submitted name and email after an error

## Files to create
- `.claude/specs/02-registration.md` (this spec)

## New dependencies
No new dependencies.

## Rules for implementation
- No SQLAlchemy or ORMs
- Parameterised queries only
- Passwords hashed with werkzeug, using
  `generate_password_hash(password, method="pbkdf2:sha256")`; the default
  scrypt crashes in this venv
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- Every connection from `get_db()` is closed (use `contextlib.closing`, as `db.py` does)
- Validate on the server even though the inputs have `required`:
  - strip whitespace from name and email; lowercase the email
  - name and email must not be empty
  - email must contain `@` with text before it and a `.` in the part after it
  - password must be at least 8 characters
- Report the first failing check as a single `error` string, which
  `register.html` already displays in `.auth-error`
- Duplicate email: check with `get_user_by_email()` first, and also catch
  `sqlite3.IntegrityError` from the insert; both show
  "An account with this email already exists."
- On success, `redirect(url_for("login"))`; do not log the user in or
  touch sessions (that is Step 3)
- Don't implement login, logout or any later-step routes

## Definition of done
- [ ] `GET /register` shows the form as before
- [ ] Submitting valid details redirects to `/login` (no 405)
- [ ] The new user appears in `users` with the email lowercased and a
      `password_hash` that starts with `pbkdf2:sha256` (not the plain password)
- [ ] Registering again with the same email, in any letter case, re-shows the
      form with "An account with this email already exists." and adds no row
- [ ] Registering as `demo@spendly.com` shows the same duplicate error
- [ ] A password shorter than 8 characters shows an error and creates no user
- [ ] A blank or whitespace-only name shows an error and creates no user
- [ ] An invalid email (e.g. `abc` or `abc@def`) shows an error and creates no user
- [ ] After an error the name and email fields keep their values and the
      password field is empty
- [ ] The app starts with `python3 app.py` with no errors
