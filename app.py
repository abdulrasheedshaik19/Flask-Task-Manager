import os
import logging

from flask import Flask
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# DEV-ONLY fallback: this key is public and UNSAFE for production.
# Always set the SECRET_KEY environment variable outside local development.
_DEV_SECRET_KEY = 'dev-only-insecure-secret-key-do-not-use-in-production'

_secret_key = os.environ.get('SECRET_KEY')
if not _secret_key:
    _secret_key = _DEV_SECRET_KEY
    logging.getLogger(__name__).warning(
        'SECRET_KEY environment variable not set; using the DEV-ONLY fallback key. '
        'This is unsafe for production.'
    )

app.config['SECRET_KEY'] = _secret_key
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///data.db'

db = SQLAlchemy(app)

from routes import *

if __name__ == '__main__':
    app.run(debug=False, host='0.0.0.0', port=5000)
