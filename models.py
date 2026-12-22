from app import app, db

STATUS_CHOICES = [
    ('todo', 'To do'),
    ('in_progress', 'In progress'),
    ('done', 'Done'),
]
PRIORITY_CHOICES = [
    ('low', 'Low'),
    ('medium', 'Medium'),
    ('high', 'High'),
]


class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), unique=True, nullable=False)
    date = db.Column(db.Date, nullable=False)
    desc = db.Column(db.String(1000), nullable=False)
    status = db.Column(db.String(20), nullable=False, default='todo', server_default='todo')
    priority = db.Column(db.String(10), nullable=False, default='medium', server_default='medium')
    due_date = db.Column(db.Date, nullable=True)

    def __repr__(self):
        return f'{self.title} created on {self.date} with description {self.desc}'
