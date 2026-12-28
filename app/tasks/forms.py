from flask_wtf import FlaskForm
from wtforms import DateField, SelectField, StringField, TextAreaField
from wtforms.validators import DataRequired, Length, Optional

from app.clients.forms import clean_text

PRIORITIES = {"normal": "Normal", "high": "Alta", "urgent": "Urgente", "low": "Baja"}


class TaskForm(FlaskForm):
    title = StringField("Tarea", filters=[clean_text], validators=[
        DataRequired(message="Escribe qué hay que hacer."),
        Length(max=200, message="Máximo 200 caracteres.")])
    case_id = SelectField("Expediente", coerce=int, validators=[
        DataRequired(message="Selecciona un expediente.")])
    priority = SelectField("Prioridad", choices=list(PRIORITIES.items()), default="normal")
    due_date = DateField("Fecha límite", validators=[
        DataRequired(message="Indica una fecha válida.")])
    notes = TextAreaField("Notas", filters=[clean_text], validators=[
        Optional(), Length(max=2000, message="Máximo 2000 caracteres.")])
