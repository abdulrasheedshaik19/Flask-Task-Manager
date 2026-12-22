# Dev handoff — Flask Task Manager enhancements (v1)

Branch: `feature/flask-enhancements-v1` (from `main`)

This handoff is for implementation via Claude Code CLI (codemie-claude). **Do not treat this document as code changes; it’s an implementation guide.**

---

## A) Jira scope, acceptance criteria, and Confluence design links

### Epic (context)
- **EPMCDMETST-82425** — Epic (label: `flask-capstone`)
  - Confluence links are posted on the Epic (comment **16231330**).

### Story 1 — Hardening and bug fixes
- **EPMCDMETST-82436** — Hardening and bug fixes (config, delete route, duplicate titles, requirements hygiene)
  - **Backend:** EPMCDMETST-82439
  - **Frontend:** EPMCDMETST-82440
  - **DB:** EPMCDMETST-82441
  - **Tests:** EPMCDMETST-82442

**Acceptance criteria (EPMCDMETST-82436):**
1. `SECRET_KEY` is sourced from environment (and/or `.env` if used). Include a **clearly marked dev-only fallback** that is unsafe for production.
2. Delete route is corrected to **`/delete/<int:task_id>`** and deletion is not performed via GET. (Confirm page may be GET; actual delete must be POST.)
3. Duplicate title attempts do not 500: catch DB uniqueness errors and show a user-friendly **flash message**.
4. `requirements.txt` is cleaned: remove non-packages (e.g., `datetime`, `wtforms.validators`) and ensure dependencies are valid and reasonably pinned.
5. Forms/templates that submit data use proper `<form method="POST"> ... {{ form.csrf_token }} ... </form>` structure.

### Story 2 — Task status, priority, due date + DB init/migrations
- **EPMCDMETST-82437** — Task status, priority and due date + DB init/migration scripts
  - **Backend:** EPMCDMETST-82443
  - **Frontend:** EPMCDMETST-82444
  - **DB:** EPMCDMETST-82445
  - **Tests:** EPMCDMETST-82446

**Acceptance criteria (EPMCDMETST-82437):**
1. `Task` includes new fields: **status**, **priority**, **due_date** (with sensible defaults for existing rows).
2. Date handling is consistent (align model types and values written/read).
3. Add/edit forms include fields for status/priority/due_date and persist correctly.
4. Provide `init_db.py` (safe to run repeatedly) to create tables if missing.
5. Provide `migrate_db.py` (idempotent for SQLite) that backs up the DB file first, checks columns via `PRAGMA table_info`, adds missing columns with `ALTER TABLE`, preserves existing rows and prints actions.

### Story 3 — Search, filter and pagination
- **EPMCDMETST-82438** — Search, filter and pagination on task list
  - **Backend:** EPMCDMETST-82447
  - **Frontend:** EPMCDMETST-82448
  - **DB:** EPMCDMETST-82449
  - **Tests:** EPMCDMETST-82450

**Acceptance criteria (EPMCDMETST-82438):**
1. Index/list page supports:
   - Search by title/description (query param e.g. `q`).
   - Status filter (query param e.g. `status`).
   - Pagination (query param e.g. `page`, page size per design proposal).
2. UI exposes search input, status filter dropdown, and pagination controls.
3. Query params are preserved when paging.

### Explicitly out of scope
- **EPMCDMETST-82433** — “TEST - delete me” must remain untouched.

### Confluence design links (reviewed by human)
- Architecture: https://epam-team-iww3jyyl.atlassian.net/wiki/spaces/FlaskTaskM/pages/7274497/Flask+Task+Manager+-+Architecture
- High Level Design: https://epam-team-iww3jyyl.atlassian.net/wiki/spaces/FlaskTaskM/pages/7241731/Flask+Task+Manager+-+High+Level+Design
- Low Level Design: https://epam-team-iww3jyyl.atlassian.net/wiki/spaces/FlaskTaskM/pages/7307265/Flask+Task+Manager+-+Low+Level+Design
- Wireframes: https://epam-team-iww3jyyl.atlassian.net/wiki/spaces/FlaskTaskM/pages/7241730/Flask+Task+Manager+-+Wireframes

---

## B) Commit convention

- **One small commit per change** (keep commits focused).
- Commit message format: **`<JIRA-KEY>: <imperative summary>`**
  - Examples:
    - `EPMCDMETST-82439: load SECRET_KEY from environment`
    - `EPMCDMETST-82440: update delete confirmation template`
    - `EPMCDMETST-82441: add init_db.py and migrate_db.py`

---

## C) Application changes (implementation checklist)

### Configuration hardening
- Load `SECRET_KEY` from environment variable.
  - Provide a **DEV-ONLY fallback** (clearly labeled in code comments/logging) to keep local runs simple.
  - Do **not** hardcode a production secret in source.

### Duplicate title handling
- `Task.title` is currently unique; on create/update:
  - Catch `IntegrityError` on commit.
  - Rollback session.
  - Flash a helpful message (e.g., “Title already exists. Please choose another.”).
  - Re-render form with user input preserved.

### Delete route correction and safety
- Fix route path to: **`/delete/<int:task_id>`**.
- Ensure deletion happens only on POST.
  - Recommended pattern:
    - `GET /delete/<id>` renders confirm page.
    - `POST /delete/<id>` performs deletion.
- Update any `url_for` usages and templates accordingly.

### Requirements hygiene
- Clean `requirements.txt`:
  - Remove invalid entries (`datetime`, `wtforms.validators`).
  - Ensure Flask / Flask-SQLAlchemy / Flask-WTF / WTForms (etc.) are present.
  - Prefer pinning to compatible versions for reproducibility.

### New Task fields
- Add fields to Task model:
  - `status` (e.g., `"todo" | "in_progress" | "done"` — confirm per design proposal)
  - `priority` (e.g., `"low" | "medium" | "high"`)
  - `due_date` (date or datetime; ensure consistency)
- Add defaults for existing tasks during migration.

### Consistent date handling
- Align model column types to what is stored.
  - If using `datetime.utcnow()`, model should use `DateTime`.
  - If using `Date`, store `.date()`.
- Ensure templates display dates consistently.

### Search, status filter, pagination in `index()`
- Implement search (`q`), status filter (`status`), and pagination (`page`).
- Keep query params intact across pagination links.

### Forms and templates updates
- Update WTForms to include new fields and validations.
- **Verify every template that submits data** wraps fields in:
  - `<form method="POST">`
  - includes CSRF token (e.g., `{{ form.csrf_token }}`)
  - has a submit button
- Add empty-state message on index if no tasks match.

---

## D) Test hooks (Playwright stability)

Add **stable selectors** to UI elements:
- For each form field: add `id=` and/or `data-testid=`
- For primary buttons: `data-testid` such as:
  - `add-task-submit`, `edit-task-submit`, `delete-task-confirm`, `search-submit`
- For search box and filters:
  - `task-search-input`, `status-filter-select`
- For pagination controls:
  - `pagination-next`, `pagination-prev`, `pagination-page-<n>`

Prefer `data-testid` over relying on label text.

---

## E) `init_db.py` (repo root)

Deliver `init_db.py` that:
- Uses Flask application context.
- Creates tables if missing (`db.create_all()`), safe to run multiple times.
- Prints what it did (e.g., “DB initialized / tables ensured”).
- Does not assume a fixed DB path; relies on app config.

---

## F) `migrate_db.py` (repo root) — idempotent SQLite migration

Deliver `migrate_db.py` that:
1. Determines database file path from SQLAlchemy engine/app config (**never hard-code**).
   - Note: Flask-SQLAlchemy 3.x puts relative SQLite files under `instance/` by default.
2. Backs up the SQLite DB file first (copy with timestamp suffix).
3. Uses `PRAGMA table_info(<table>)` to inspect columns.
4. Adds missing columns **only when absent**:
   - `status`
   - `priority`
   - `due_date`
   Use `ALTER TABLE ... ADD COLUMN ...`.
5. Sets sensible defaults for existing rows.
6. Prints a clear report of actions (what existed, what was added, what defaults applied).
7. Safe to run repeatedly (idempotent).

If SQLite limitations prevent certain changes (e.g., constraints/type changes), use copy-table migration approach only if necessary; keep scope aligned with story.

---

## G) `README.md` updates

Create or update `README.md` (preserve existing content) to include:
- **Setup** (venv, install)
- **Database setup**
  - New install: run `python init_db.py`
  - Existing DB: run `python migrate_db.py`
  - Windows PowerShell examples for environment variables
- **Run**: app runs via `python app.py` on http://localhost:5000
- **Build** (if applicable)
- **Test** (pytest + Playwright)
- **Architecture**: link to Confluence pages

---

## H) Runtime requirement

- Application must run locally at **http://localhost:5000** using:
  - `python app.py`

---

## Files likely to change (non-exhaustive)

- `app.py` (config hardening, app init)
- `routes.py` (delete route, index search/filter/pagination, duplicate handling)
- `models.py` (new fields, date type alignment)
- `forms.py` (new fields, validators, length constraints)
- `templates/*.html` (form tags/CSRF, new fields, search/filter/pagination UI, testids)
- `requirements.txt`
- `README.md`
- New: `init_db.py`, `migrate_db.py`

---

## DB script needs (summary)

- **init_db.py**: create tables if missing; repeatable.
- **migrate_db.py**: SQLite idempotent migration; backup first; `PRAGMA table_info`; `ALTER TABLE ADD COLUMN` only when missing; defaults; prints actions; DB path derived from SQLAlchemy/app config.
