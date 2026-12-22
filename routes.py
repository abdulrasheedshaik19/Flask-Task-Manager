from app import app, db
from flask import render_template, redirect, url_for, flash, request
import forms
from models import Task, STATUS_CHOICES
from datetime import datetime, timezone
from sqlalchemy.exc import IntegrityError

DUPLICATE_TITLE_MESSAGE = 'Title already exists. Please choose another.'
PER_PAGE = 5
VALID_STATUSES = {value for value, _ in STATUS_CHOICES}


def _today():
    return datetime.now(timezone.utc).date()


@app.route('/')
@app.route('/index')
def index():
    q = request.args.get('q', '').strip()
    status = request.args.get('status', '').strip()
    page = request.args.get('page', 1, type=int)

    query = Task.query
    if q:
        query = query.filter(
            db.or_(
                Task.title.icontains(q, autoescape=True),
                Task.desc.icontains(q, autoescape=True),
            )
        )
    if status in VALID_STATUSES:
        query = query.filter(Task.status == status)
    else:
        status = ''

    pagination = query.order_by(Task.id).paginate(
        page=page, per_page=PER_PAGE, error_out=False
    )
    return render_template(
        'index.html',
        current_title='Custom Title',
        tasks=pagination.items,
        pagination=pagination,
        q=q,
        status=status,
        status_choices=STATUS_CHOICES,
    )

@app.route('/add',methods=['GET','POST'])
def add():
    form = forms.AddTaskForm()
    if form.validate_on_submit():
        t = Task(
            title=form.title.data,
            date=_today(),
            desc=form.desc.data,
            status=form.status.data,
            priority=form.priority.data,
            due_date=form.due_date.data,
        )
        db.session.add(t)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            flash(DUPLICATE_TITLE_MESSAGE)
            return render_template('add.html', form=form)
        flash('Task added to the database')
        return redirect(url_for('index'))
    return render_template('add.html',form=form)

@app.route('/edit/<int:task_id>',methods=['GET','POST'])
def edit(task_id):
    task = db.session.get(Task, task_id)
    if not task:
        flash('Task not found')
        return redirect(url_for('index'))

    form = forms.AddTaskForm(obj=task)
    if form.validate_on_submit():
        task.title = form.title.data
        task.desc = form.desc.data
        task.status = form.status.data
        task.priority = form.priority.data
        task.due_date = form.due_date.data
        task.date = _today()
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            flash(DUPLICATE_TITLE_MESSAGE)
            return render_template('edit.html', form=form, task_id=task_id)
        flash('Task has been edited')
        return redirect(url_for('index'))
    return render_template('edit.html',form=form, task_id=task_id)

@app.route('/delete/<int:task_id>',methods=['GET','POST'])
def delete(task_id):
    task = db.session.get(Task, task_id)
    if not task:
        flash('Task not found')
        return redirect(url_for('index'))

    form = forms.DeleteTaskForm()
    if request.method == 'POST' and form.validate_on_submit():
        db.session.delete(task)
        db.session.commit()
        flash('Task has been deleted')
        return redirect(url_for('index'))

    return render_template('delete.html',form=form, task_id=task_id, title=task.title)
