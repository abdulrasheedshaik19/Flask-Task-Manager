# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased] - feature/flask-enhancements-v1

Epic: EPMCDMETST-82425. This branch has not been merged to `main` yet; its build artefact is `dist/flask-task-manager-v1.zip`.

### Added

- Task `status` (`todo`, `in_progress`, `done`), `priority` (`low`, `medium`, `high`) and optional `due_date`, in the model, the forms, the add and edit pages and the task list (EPMCDMETST-82443, EPMCDMETST-82444).
- Search by title or description (`q`), status filter (`status`) and pagination (`page`, 5 tasks per page) on the task list. Query parameters are preserved when paging, and an empty-state message is shown when nothing matches (EPMCDMETST-82447, EPMCDMETST-82448).
- Length validation: title up to 100 characters, description up to 1000 characters (EPMCDMETST-82443).
- `init_db.py`: creates the tables if missing and is safe to run repeatedly (EPMCDMETST-82445).
- `migrate_db.py`: idempotent SQLite migration that backs up the database file, inspects columns with `PRAGMA table_info`, adds only the missing `status`, `priority` and `due_date` columns, keeps existing rows and prints what it did (EPMCDMETST-82445).
- Stable `data-testid` attributes on form fields, buttons, search, filter and pagination controls for UI tests (EPMCDMETST-82440, EPMCDMETST-82444, EPMCDMETST-82448).
- 16 Playwright end-to-end tests in `tests/e2e` and `requirements-test.txt`. The tests run against a temporary copy of the app with its own database (EPMCDMETST-82446).
- Test reports in `reports/` (`junit.xml`, `test-report.html`) and a build artefact in `dist/` (EPMCDMETST-82445).
- README sections for setup, configuration, database setup, run, build, test, features, routes, project tracking and test results, plus `docs/dev-handoff.md` and `docs/capstone-context.md`.

### Changed

- `SECRET_KEY` is read from the environment. If it is not set, a public dev-only fallback key is used and a warning is logged; this is unsafe for production (EPMCDMETST-82439).
- The delete route is `/delete/<int:task_id>`. The GET request shows a confirmation page and only a POST deletes the task (EPMCDMETST-82439, EPMCDMETST-82440).
- Adding or editing a task with a title that already exists now shows the message "Title already exists. Please choose another." and keeps the entered values, instead of failing with a server error (EPMCDMETST-82439).
- Editing or deleting an unknown task id redirects to the list with a "Task not found" message (EPMCDMETST-82439).
- `requirements.txt` now lists only valid packages, pinned to specific versions (EPMCDMETST-82439).

### Removed

- Tracked `__pycache__/*.pyc` files and `instance/data.db` are no longer in version control; `.gitignore` excludes them, along with `venv/`, `.env` and `.vscode/` (EPMCDMETST-82425, EPMCDMETST-82445).
