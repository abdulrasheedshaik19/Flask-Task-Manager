from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, SelectField, DateField
from wtforms.validators import DataRequired, Length, Optional

from models import STATUS_CHOICES, PRIORITY_CHOICES


class AddTaskForm(FlaskForm):
    title = StringField('Task Name', validators=[DataRequired(), Length(max=100)])
    desc = StringField('Task desc', validators=[DataRequired(), Length(max=1000)])
    status = SelectField('Status', choices=STATUS_CHOICES, default='todo')
    priority = SelectField('Priority', choices=PRIORITY_CHOICES, default='medium')
    due_date = DateField('Due date', validators=[Optional()], format='%Y-%m-%d')
    submit = SubmitField('Submit')


class DeleteTaskForm(FlaskForm):
    submit = SubmitField('Delete Task')
