# Spec: Login and Logout

## Overview
Let registered users sign in and out. Step 2 made accounts and sent new
users to `/login`, but that page only accepts GET, so its form returns a
405, and `/logout` is still a placeholder string. This step checks the
email and password against the `users` table, keeps the user signed in with
Flask's signed-cookie `session`, shows a navbar that matches the sign-in
state, and clears the session on logout. Later steps (profile, expenses)
build on this session to know who the current user is.

## Depends on
- Step 1 — Database setup (`users` table, `get_db()`, demo user `demo@spendly.com` / `demo123`)
- Step 2 — Registration (`get_user_by_email()`, `create_user()`, pbkdf2:sha256 hashes)

## Routes
- `GET /login` — show the sign-in form; a signed-in user is redirected to `/profile` — public (exists)
- `POST /login` — check the credentials; on success start the session and
  redirect to `/profile`; on failure re-render the form with an error — public (new method)
- `GET /logout` — clear the session and redirect to `/` — public (replaces the
  placeholder; harmless when already signed out)
- `GET /register` and `POST /register` — unchanged, except a signed-in user is
  redirected to `/profile`

`/profile` stays the Step 4 placeholder; it is only the redirect target here.

## Database changes
No database changes. Login reads `users.id`, `users.name`, `users.email` and
`users.password_hash` through the existing `get_user_by_email()`.

## Templates
- **Create:** none
- **Modify:**
  - `templates/login.html` — refill the email input with the submitted value
    after a failed sign-in (never refill the password)
  - `templates/base.html` — navbar shows "Sign in" and "Get started" when signed
    out; when signed in shows the user's name and a "Sign out" link to `/logout`

## Files to change
- `app.py` — set `app.secret_key`; accept GET and POST on `/login`; implement
  `/logout`; redirect signed-in users away from `/login` and `/register`;
  import `session` from flask and `check_password_hash` from `werkzeug.security`
- `templates/login.html` — keep the submitted email
- `templates/base.html` — sign-in-aware navbar
- `static/css/style.css` — only if the signed-in user's name needs a style
  (e.g. `.nav-user`), using existing CSS variables

## Files to create
- `.claude/specs/03-login-and-logout.md` (this spec)

## New dependencies
No new dependencies. `session` comes with Flask and `check_password_hash`
with Werkzeug.

## Rules for implementation
- No SQLAlchemy or ORMs
- Parameterised queries only
- Passwords hashed with werkzeug; verify with `check_password_hash()`, never by
  comparing strings
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- `app.secret_key` comes from the `SECRET_KEY` environment variable, falling
  back to a clearly-named development value (e.g. `"dev-only-change-me"`)
- On `POST /login`, strip and lowercase the email exactly as registration does
- A wrong password and an unknown email give the same message,
  "Invalid email or password.", so it doesn't reveal which emails are registered
- Empty email or password shows "Please enter your email and password."
- On success, call `session.clear()` first, then store `user_id` and
  `user_name` in the session (never the password or its hash)
- `/logout` calls `session.clear()` and redirects to `url_for("landing")`
- Don't implement the profile page or any expense routes (Steps 4+)

## Definition of done
- [ ] `GET /login` shows the sign-in form; submitting it no longer gives a 405
- [ ] Signing in as `demo@spendly.com` / `demo123` redirects to `/profile`
- [ ] Signing in with `DEMO@Spendly.com ` (different case, trailing space) also works
- [ ] A wrong password shows "Invalid email or password." and keeps the email filled in
- [ ] An unregistered email shows the same "Invalid email or password." message
- [ ] An empty password (sent with curl, bypassing `required`) shows the empty-field error
- [ ] A user created through `/register` can then sign in with their password
- [ ] While signed in, every page's navbar shows the user's name and "Sign out",
      not "Sign in" / "Get started"
- [ ] While signed in, visiting `/login` or `/register` redirects to `/profile`
- [ ] Clicking "Sign out" redirects to `/`, the navbar shows "Sign in" and
      "Get started" again, and `/login` shows the form again
- [ ] Visiting `/logout` while signed out redirects to `/` without an error
- [ ] The session cookie does not contain the password or its hash
- [ ] The app starts with `python3 app.py` with no errors
