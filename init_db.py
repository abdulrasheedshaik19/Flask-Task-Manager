"""Create database tables if they are missing. Safe to run repeatedly."""
from app import app, db
import models  # noqa: F401  (registers the Task model with SQLAlchemy)


def main():
    with app.app_context():
        db.create_all()
        print(f'DB initialized / tables ensured: {db.engine.url.database}')
        print('Tables: ' + ', '.join(sorted(db.metadata.tables)))


if __name__ == '__main__':
    main()
