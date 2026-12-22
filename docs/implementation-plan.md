# Implementation Plan — EPMCDMETST Enhancements (Flask Task Manager)

## 1. Objective and scope
This document describes the implementation plan for the approved Jira work under Epic **EPMCDMETST-82425** for the repository **abdulrasheedshaik19/Flask-Task-Manager** (base branch: `main`).

**Primary goals**
- Harden configuration/security and resolve current functional bugs (delete routing, duplicate titles handling, dependency hygiene).
- Add task enhancements (status, priority, due date) and introduce **SQLite DB init + migration scripts** (`init_db.py`, `migrate_db.py`).
- Add search, filtering, and pagination on the task list.
- Add automated tests covering the above.

**Out of scope**
- Converting the project to an application factory pattern (not explicitly requested by the approved stories).
- Major UI redesign beyond what’s needed to support the new fields/features.
- Production deployment infrastructure (CI/CD, hosting) beyond local build/run guidance.

## 2. Jira keys (Epic, Stories, Sub-tasks)
Epic:
- **EPMCDMETST-82425** — Epic for Flask capstone enhancements (scope anchor for the below stories)

Stories and sub-tasks:
- **EPMCDMETST-82436** — Hardening and bug fixes (config, delete route, duplicate titles, requirements hygiene)
  - **EPMCDMETST-82439** — Backend hardening/bug fixes
  - **EPMCDMETST-82440** — Frontend updates for hardening/bug fixes
  - **EPMCDMETST-82441** — DB-related work for hardening/bug fixes
  - **EPMCDMETST-82442** — Tests for hardening/bug fixes

- **EPMCDMETST-82437** — Task status, priority and due date + DB init/migration scripts
  - **EPMCDMETST-82443** — Backend task field changes + behavior
  - **EPMCDMETST-82444** — Frontend changes for new task fields
  - **EPMCDMETST-82445** — DB changes + init/migration scripts
  - **EPMCDMETST-82446** — Tests for new task fields + migrations

- **EPMCDMETST-82438** — Search, filter and pagination on task list
  - **EPMCDMETST-82447** — Backend search/filter/pagination
  - **EPMCDMETST-82448** — Frontend controls for search/filter/pagination
  - **EPMCDMETST-82449** — DB considerations for search/filter/pagination
  - **EPMCDMETST-82450** — Tests for search/filter/pagination

Not in scope (identified but not acted on):
- **EPMCDMETST-82433** — “TEST - delete me” (left untouched)

## 3. Sequencing and dependencies
### Recommended delivery order
1. **Baseline hardening & bug fixes (EPMCDMETST-82436)**
   - Rationale: reduces risk and stabilizes the codebase before adding new fields/features.
   - Dependency: none.

2. **DB init + migrations + new task fields (EPMCDMETST-82437)**
   - Rationale: schema evolution and initialization must exist before adding UI and business logic that depends on new columns.
   - Dependency: should follow hardening to avoid compounding issues (e.g., config/requirements problems).

3. **Search/filter/pagination (EPMCDMETST-82438)**
   - Rationale: depends on stable schema and predictable listing endpoint.
   - Dependency: should follow EPMCDMETST-82437 if filters include new attributes (status/priority/due date).

### Cross-cutting dependencies
- **Tests (EPMCDMETST-82442 / 82446 / 82450)** should be authored alongside each story and expanded as features land.
- **DB scripts** (`init_db.py`, `migrate_db.py`) must be defined before any changes that require schema upgrades.

## 4. Files to create or change (path and reason)
> Note: File list will be validated against the actual repository structure during implementation. This plan only names files once confirmed by repository inspection during the development phase.

### Documentation
- `docs/implementation-plan.md`
  - This plan.

### Configuration / app entry
- `app.py` (or equivalent application entrypoint)
  - Replace hardcoded `SECRET_KEY` with environment-sourced configuration.
  - Ensure DB URI/config is environment-configurable.

### Backend routes / controllers
- `routes.py`
  - Fix delete route path (remove `=` typo) and adjust HTTP method semantics (POST-only delete; GET confirm page if needed).
  - Add search/filter/pagination query parameters on list route.
  - Add handling for duplicate titles (catch `IntegrityError` and provide user-friendly feedback).
  - Ensure date/datetime consistency for created/updated timestamps and due date.

### Models
- `models.py`
  - Add new fields: `status`, `priority`, `due_date` (and/or `created_at` / `updated_at` if needed for correctness).
  - Align date column type usage (avoid assigning `datetime` to `db.Date` columns; use `DateTime` or `.date()` consistently).
  - Consider removing `unique=True` on title or keep it with proper validation/error handling (decision captured in Risks below).

### Forms
- `forms.py`
  - Add WTForms fields for status/priority/due date.
  - Add max-length validators aligned with DB constraints (title 100, description 1000) to prevent commit-time failures.

### Templates
- `templates/base.html`
  - Ensure flash messages and navigation support new flows.
- `templates/index.html`
  - Add search/filter inputs, pagination controls, and empty-state messaging.
  - Display status/priority/due date.
- `templates/add.html`, `templates/edit.html`
  - Add fields for status/priority/due date.
  - Add consistent cancel/back affordance.
- `templates/delete.html` (or a confirm template)
  - Ensure delete confirmation uses POST submit to a POST-only delete endpoint.

### Dependency hygiene
- `requirements.txt`
  - Remove invalid entries (e.g., standard library modules) and pin/normalize dependencies for reproducibility.

### DB init/migration scripts (new)
- `init_db.py`
  - Script to create the SQLite DB and initial schema for a fresh environment.
- `migrate_db.py`
  - Script to migrate an existing SQLite DB between schema versions (simple, explicit migrations).
  - Maintain a minimal schema version table (e.g., `schema_version`) to track applied migrations.

### Tests (new or existing test folders)
- `tests/` (exact structure to be confirmed)
  - Backend tests for routes, forms validation, duplicate-title behavior.
- `tests/e2e/` (Playwright)
  - E2E scenarios for add/edit/delete, search/filter/pagination.
- `features/` (Gherkin)
  - Living documentation of acceptance criteria.

## 5. Database changes (schema or migration approach for SQLite)
### Target schema updates
Add/adjust columns on the `Task` table:
- `status`: enum-like string (e.g., `"todo" | "in_progress" | "done"`) or small integer mapped to labels.
- `priority`: enum-like string/int (e.g., `low/medium/high`) with default.
- `due_date`: nullable date (`DATE`) or datetime (`DATETIME`) depending on UI requirement.

Correctness fix:
- Ensure existing date fields are consistent. If a field stores creation timestamp, use `DateTime` with UTC.

### SQLite migration strategy (no Alembic assumed)
Because SQLite is used and migrations tooling may not exist, implement lightweight script-based migrations.

**`init_db.py`**
- Creates the DB file (if not present), creates tables.
- Can be safely re-run (no destructive behavior): checks for table existence.

**`migrate_db.py`**
- Maintains a `schema_version` table with one row storing an integer version.
- Applies migrations incrementally, e.g.:
  - v1: baseline (existing schema)
  - v2: add `status`, `priority`, `due_date`
  - v3: optional indexes for search/filter
- For SQLite, use `ALTER TABLE ... ADD COLUMN` where possible.
- For changes that SQLite can’t do directly (e.g., changing column types, adding constraints), use the “copy table” strategy:
  1. Create `task_new` with desired schema
  2. Copy data from `task` to `task_new` with transforms
  3. Drop old table
  4. Rename `task_new` to `task`

### Data backfill defaults
- `status` default: `todo`
- `priority` default: `medium`
- `due_date` default: `NULL`

## 6. API and route changes
> Names below reflect intended behavior; exact function names will match the repository.

### Hardening/bug-fix changes (EPMCDMETST-82436)
- **Delete route**
  - Current: nonstandard path and GET-enabled destructive flow.
  - Planned:
    - `GET /tasks/<id>/delete` → render confirmation page (non-destructive)
    - `POST /tasks/<id>/delete` → perform deletion and redirect
  - Alternatively, a single `POST /tasks/<id>/delete` with confirmation handled client-side.

- **Duplicate titles**
  - On create/edit: validate uniqueness at form level where possible.
  - On commit: catch `IntegrityError` and show friendly flash message; do not 500.

### New fields (EPMCDMETST-82437)
- Create/edit endpoints accept and persist: `status`, `priority`, `due_date`.
- List endpoint displays and can sort/filter by these fields (at minimum display; filtering/pagination in EPMCDMETST-82438).

### Search/filter/pagination (EPMCDMETST-82438)
- `GET /` or `GET /tasks` accepts query params:
  - `q` (text search across title/description)
  - `status` (optional)
  - `priority` (optional)
  - `due_before` / `due_after` (optional)
  - `page` (1-based)
  - `page_size` (bounded; defaults to a sane value like 10)
- Server-side pagination via SQLAlchemy `limit/offset`.

## 7. Risks and mitigations
- **SQLite migration limitations**
  - Risk: altering column types/constraints is non-trivial.
  - Mitigation: keep migrations additive where possible; use copy-table migration when necessary; back up DB before migration.

- **Title uniqueness behavior**
  - Risk: Removing uniqueness changes product behavior; keeping it without validation causes 500s.
  - Mitigation: keep uniqueness (if desired) but add form-level validation + `IntegrityError` handling; document decision.

- **Breaking routes / bookmarks due to delete path change**
  - Risk: existing links break.
  - Mitigation: temporarily support legacy route with redirect to the new path (if acceptable), or document as breaking change.

- **Environment configuration on Windows**
  - Risk: users struggle to set env vars.
  - Mitigation: document `set` (cmd) and `$env:` (PowerShell) commands; optionally support `.env` file via `python-dotenv` (if approved).

- **Search performance**
  - Risk: LIKE queries on large datasets slow.
  - Mitigation: add indexes where appropriate; keep pagination default small.

## 8. Test approach (Gherkin features, Playwright E2E, backend tests)
### Gherkin (acceptance-level)
Create `features/*.feature` covering:
- Add task with required fields
- Edit task including status/priority/due date
- Delete task requires confirmation and uses POST
- Duplicate title shows validation error
- Search returns matching tasks
- Filter by status/priority
- Pagination navigates between pages

### Backend tests (pytest)
- Route tests:
  - GET list with query params returns 200 and correct subset
  - POST create/edit handles validation errors and does not crash
  - POST delete deletes and redirects
- Validation tests:
  - Max length constraints enforced
  - Duplicate title produces friendly error
- DB script tests (lightweight):
  - `init_db.py` creates schema successfully in temp directory
  - `migrate_db.py` upgrades schema_version and adds columns

### Playwright E2E
- Add → list shows task
- Edit → list updates
- Delete confirmation flow
- Search/filter controls update list
- Pagination UI works

## 9. Build and local deployment approach (Windows)
### Prerequisites
- Windows 10/11
- Python 3.10+ (align with repo’s README if specified)

### Setup (example commands)
1. Create and activate virtual environment:
   - PowerShell:
     - `python -m venv .venv`
     - `.\.venv\Scripts\Activate.ps1`
   - cmd:
     - `python -m venv .venv`
     - `.venv\Scripts\activate.bat`
2. Install dependencies:
   - `pip install -r requirements.txt`
3. Configure environment:
   - PowerShell example:
     - `$env:FLASK_APP = "app.py"`
     - `$env:FLASK_ENV = "development"`
     - `$env:SECRET_KEY = "<your-secret>"`
     - `$env:DATABASE_URL = "sqlite:///tasks.db"` (or repo-specific config key)
4. Initialize DB:
   - `python init_db.py`
   - For upgrades: `python migrate_db.py`
5. Run the app:
   - `python app.py` or `flask run` (depending on repo entrypoint)

## 10. Rollout and rollback
### Rollout
1. Merge changes to `main`.
2. For existing environments:
   - Back up `tasks.db`.
   - Run `python migrate_db.py`.
3. Restart application.

### Rollback
- Application code rollback: revert to previous commit/tag.
- Database rollback:
  - Restore DB from backup taken prior to migration.
  - If no backup exists, rollback is not guaranteed (explicitly documented).
