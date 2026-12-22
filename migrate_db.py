"""Idempotent SQLite migration: add status, priority and due_date to the task table.

Backs up the database file first, inspects columns with PRAGMA table_info and only
adds columns that are missing. Existing rows are preserved and given defaults.
"""
import os
import shutil
import sys
from datetime import datetime

from sqlalchemy import text

from app import app, db
from models import Task

TABLE = Task.__tablename__

# column name -> (ALTER TABLE column definition, default value for existing rows or None)
NEW_COLUMNS = {
    'status': ("status VARCHAR(20) NOT NULL DEFAULT 'todo'", 'todo'),
    'priority': ("priority VARCHAR(10) NOT NULL DEFAULT 'medium'", 'medium'),
    'due_date': ('due_date DATE', None),
}


def get_columns(conn):
    return {row[1] for row in conn.execute(text(f'PRAGMA table_info({TABLE})'))}


def main():
    with app.app_context():
        url = db.engine.url
        if url.get_backend_name() != 'sqlite':
            print(f'ERROR: migrate_db.py only supports SQLite (found {url.get_backend_name()}).')
            return 1

        db_path = url.database
        if not db_path or db_path == ':memory:' or not os.path.isfile(db_path):
            print(f'No database file found at {db_path!r}. Run "python init_db.py" for a new install.')
            return 1
        print(f'Database file: {db_path}')

        backup_path = f'{db_path}.{datetime.now().strftime("%Y%m%d%H%M%S")}.bak'
        shutil.copy2(db_path, backup_path)
        print(f'Backup created: {backup_path}')

        with db.engine.begin() as conn:
            existing = get_columns(conn)
            if not existing:
                print(f'Table "{TABLE}" does not exist. Run "python init_db.py" for a new install.')
                return 1
            print(f'Existing columns in "{TABLE}": {", ".join(sorted(existing))}')

            for name, (definition, default) in NEW_COLUMNS.items():
                if name in existing:
                    print(f'  [skip] column "{name}" already exists')
                    continue
                conn.execute(text(f'ALTER TABLE {TABLE} ADD COLUMN {definition}'))
                if default is None:
                    print(f'  [added] column "{name}" (nullable, no default)')
                else:
                    print(f'  [added] column "{name}" (existing rows defaulted to {default!r})')

            for name, (_, default) in NEW_COLUMNS.items():
                if default is None:
                    continue
                result = conn.execute(
                    text(f"UPDATE {TABLE} SET {name} = :v WHERE {name} IS NULL OR {name} = ''"),
                    {'v': default},
                )
                if result.rowcount:
                    print(f'  [defaults] set {name}={default!r} on {result.rowcount} row(s)')

        print('Migration complete.')
        return 0


if __name__ == '__main__':
    sys.exit(main())
