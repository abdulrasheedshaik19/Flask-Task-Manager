# Task Manager Using Flask
# Project README

This project consists of a simple task manager web application developed using Flask, a micro web framework for Python. The application allows users to manage tasks, including adding, editing, and deleting tasks. It utilizes SQLAlchemy as an Object-Relational Mapping (ORM) tool to interact with a SQLite database.

## Project Structure

The project includes several files and directories:

### app.py

This is the main Python script that initializes the Flask application. It configures the secret key and database URI, sets up the SQLAlchemy database, and imports the routes from the `routes.py` file. The Flask app is run with debugging enabled when this script is executed.

### forms.py

This file defines Flask-WTF forms used in the application for user input. It includes forms for adding and editing tasks. These forms handle data validation and submission.

### models.py

The `models.py` file defines the database model used in the application. It includes a `Task` class with attributes such as `id`, `title`, `date`, and `desc` to represent tasks. This class is used for creating and querying the database.

### routes.py

In `routes.py`, you'll find the routes and views for the Flask application. It defines routes for displaying the task list, adding tasks, editing tasks, and deleting tasks. Views are implemented using Flask's render_template function.

### Templates (HTML files)

Several HTML templates are used to render the web pages. They include:

- **base.html:** The base template for all pages. It includes navigation links and handles message flashing.
- **add.html:** The template for adding a new task.
- **delete.html:** The template for confirming task deletion.
- **edit.html:** The template for editing an existing task.
- **index.html:** The main page displaying the list of tasks.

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
