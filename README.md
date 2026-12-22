# Task Manager Using Flask
# Project README

This project consists of a simple task manager web application developed using Flask, a micro web framework for Python. The application allows users to manage tasks, including adding, editing, and deleting tasks. It utilizes SQLAlchemy as an Object-Relational Mapping (ORM) tool to interact with a SQLite database.

## Project Structure

The project includes several files and directories:

### app.py

This is the main Python script that initializes the Flask application. It configures the secret key and database URI, sets up the SQLAlchemy database, and imports the routes from the `routes.py` file. When this script is executed directly, the app runs with debug mode off on `0.0.0.0:5000`. `SECRET_KEY` is read from the environment (see [Configuration](#configuration)).

### forms.py

This file defines Flask-WTF forms used in the application for user input. It includes forms for adding and editing tasks. These forms handle data validation and submission.

### models.py

The `models.py` file defines the database model used in the application. It includes a `Task` class with the attributes `id`, `title` (unique, max 100 characters), `date`, `desc` (max 1000 characters), `status` (`todo`, `in_progress` or `done`), `priority` (`low`, `medium` or `high`) and an optional `due_date`. This class is used for creating and querying the database.

### routes.py

In `routes.py`, you'll find the routes and views for the Flask application. It defines routes for displaying the task list, adding tasks, editing tasks, and deleting tasks. Views are implemented using Flask's render_template function.

### Templates (HTML files)

Several HTML templates are used to render the web pages. They include:

- **base.html:** The base template for all pages. It includes navigation links and handles message flashing.
- **add.html:** The template for adding a new task.
- **delete.html:** The template for confirming task deletion.
- **edit.html:** The template for editing an existing task.
- **index.html:** The main page displaying the list of tasks.

### init_db.py and migrate_db.py

`init_db.py` creates the tables if they are missing and is safe to run repeatedly. `migrate_db.py` upgrades an existing SQLite database in place (see [Database setup](#database-setup)).

## Features

- Add, edit and delete tasks, each with a title, description, status, priority and optional due date.
- Search tasks by title or description, filter by status, and page through the list (5 tasks per page). Search and filter parameters are kept when moving between pages. An empty-state message is shown when nothing matches.
- Duplicate titles are rejected with a flash message instead of an error page.
- Deleting is a two-step action: the confirmation page is a GET and only a POST deletes the task.
- Forms are protected with CSRF tokens.

## Routes

| Route | Methods | Behaviour |
|---|---|---|
| `/` and `/index` | GET | Task list. Query parameters: `q` (search), `status` (`todo`, `in_progress`, `done`; other values are ignored) and `page`. |
| `/add` | GET, POST | Add form. Required: `title`, `desc`. Optional: `status`, `priority`, `due_date` (`YYYY-MM-DD`). |
| `/edit/<int:task_id>` | GET, POST | Edit form pre-filled from the task. An unknown id redirects to the list with "Task not found". The task's `date` is set to the day of the edit. |
| `/delete/<int:task_id>` | GET, POST | GET shows the confirmation page, POST deletes. An unknown id redirects to the list with "Task not found". |

## Usage

To run the project:

1. Ensure you have Python and the required libraries installed.
2. Open your command-line interface.
3. Navigate to the project directory.
4. Execute `python app.py`.
5. Open a web browser and access the application at `http://127.0.0.1:5000/`.

## Dependencies

- Flask: A micro web framework for Python.
- Flask-WTF: An integration of the WTForms library for Flask.
- SQLAlchemy: A SQL toolkit and Object-Relational Mapping (ORM) library.

## Setup

Create and activate a virtual environment, then install the dependencies.

Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

macOS / Linux:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Configuration

The app reads `SECRET_KEY` from the environment. If it is not set, a **DEV-ONLY fallback key** is used and a warning is logged. That fallback is public and **unsafe for production**; always set your own key outside local development.

Windows (PowerShell):

```powershell
$env:SECRET_KEY = "change-me-to-a-long-random-string"
```

macOS / Linux:

```bash
export SECRET_KEY="change-me-to-a-long-random-string"
```

## Database setup

The SQLite database file is created under `instance/` (for example `instance/data.db`). The scripts below derive the path from the app configuration.

- **New install:** create the tables (safe to run repeatedly):

  ```powershell
  python init_db.py
  ```

- **Existing database** (created before the status, priority and due date fields): add the missing columns:

  ```powershell
  python migrate_db.py
  ```

  `migrate_db.py` is idempotent. It first copies the database file to a timestamped `.bak` file next to it, checks the columns with `PRAGMA table_info`, adds only the missing `status`, `priority` and `due_date` columns, keeps existing rows (defaults: `status='todo'`, `priority='medium'`, no due date) and prints what it did.

## Run

```powershell
python app.py
```

The app is served at http://localhost:5000.

The task list supports search (`q`), status filter (`status`) and pagination (`page`), for example `http://localhost:5000/?q=report&status=todo&page=2`.

## Build

There is no compile step; this is a plain Python/Flask application. The release artefact is a zip of the app source, templates, requirements, DB scripts and this README, written to `dist/flask-task-manager-v1.zip`.

## Test

Install the test tools, then run pytest. The browser tests use Playwright. They start their own throwaway copy of the app on a free port with a temporary SQLite file, so they do not touch your `instance/data.db` and the dev server does not need to be running.

```powershell
pip install -r requirements.txt -r requirements-test.txt
playwright install chromium
pytest tests/e2e --html=reports/test-report.html --self-contained-html --junitxml=reports/junit.xml
```

If the Chromium download is blocked on your network, use an installed browser instead, for example `pytest tests/e2e --browser-channel msedge`.

UI elements expose stable `data-testid` attributes for Playwright, for example `add-task-submit`, `edit-task-submit`, `delete-task-confirm`, `search-submit`, `task-search-input`, `status-filter-select`, `pagination-next`, `pagination-prev` and `pagination-page-<n>`.

## Architecture

- [Architecture](https://epam-team-iww3jyyl.atlassian.net/wiki/spaces/FlaskTaskM/pages/7274497/Flask+Task+Manager+-+Architecture)
- [High Level Design](https://epam-team-iww3jyyl.atlassian.net/wiki/spaces/FlaskTaskM/pages/7241731/Flask+Task+Manager+-+High+Level+Design)
- [Low Level Design](https://epam-team-iww3jyyl.atlassian.net/wiki/spaces/FlaskTaskM/pages/7307265/Flask+Task+Manager+-+Low+Level+Design)
- [Wireframes](https://epam-team-iww3jyyl.atlassian.net/wiki/spaces/FlaskTaskM/pages/7241730/Flask+Task+Manager+-+Wireframes)

All pages are in the Confluence space `FlaskTaskM`.

## Project tracking

- Jira project: `EPMCDMETST` (label `flask-capstone`).
- Epic: `EPMCDMETST-82425` (Flask Task Manager enhancements).

| Story | Summary | Sub-tasks (Backend, Frontend, DB, Tests) |
|---|---|---|
| `EPMCDMETST-82436` | Hardening and bug fixes (config, delete route, duplicate titles, requirements hygiene) | `82439`, `82440`, `82441`, `82442` |
| `EPMCDMETST-82437` | Task status, priority and due date + DB init/migration scripts | `82443`, `82444`, `82445`, `82446` |
| `EPMCDMETST-82438` | Search, filter and pagination on task list | `82447`, `82448`, `82449`, `82450` |

`EPMCDMETST-82433` ("TEST - delete me") is unrelated and out of scope.

- Branch: `feature/flask-enhancements-v1`.
- Pull request: none opened yet. Branch comparison with `main`: https://github.com/abdulrasheedshaik19/Flask-Task-Manager/compare/main...feature/flask-enhancements-v1
- Issue key table and run notes: [docs/capstone-context.md](docs/capstone-context.md). Implementation guide: [docs/dev-handoff.md](docs/dev-handoff.md).

## Test results

Latest recorded run: 16 Playwright tests, 16 passed, 0 failed (run against Microsoft Edge with `--browser-channel msedge` because the Chromium download was blocked). The report files label the engine as `chromium`.

- [reports/junit.xml](https://github.com/abdulrasheedshaik19/Flask-Task-Manager/blob/feature/flask-enhancements-v1/reports/junit.xml)
- [reports/test-report.html](https://github.com/abdulrasheedshaik19/Flask-Task-Manager/blob/feature/flask-enhancements-v1/reports/test-report.html)
- Build artefact: [dist/flask-task-manager-v1.zip](https://github.com/abdulrasheedshaik19/Flask-Task-Manager/blob/feature/flask-enhancements-v1/dist/flask-task-manager-v1.zip)

Not covered by automated tests: the `SECRET_KEY` fallback, a CSRF negative case, `init_db.py` rerun safety, and `migrate_db.py` adding columns to an old-schema database.
