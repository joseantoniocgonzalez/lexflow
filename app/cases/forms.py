from datetime import date

from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, TextAreaField, DateField
from wtforms.validators import (
    DataRequired, Optional, Length, ValidationError
)

from app.extensions import db
from app.models import Client
from app.clients.forms import clean_text


class CaseForm(FlaskForm):

    client_id = SelectField(
        "Cliente",
        coerce=int,
        validators=[DataRequired(message="Selecciona un cliente.")]
    )

    title = StringField(
        "Asunto",
        filters=[clean_text],
        validators=[
            DataRequired(message="Introduce el asunto del expediente."),
            Length(max=200)
        ]
    )

    description = TextAreaField(
        "Descripción",
        filters=[clean_text],
        validators=[Optional(), Length(max=10000)]
    )

    jurisdiction = SelectField(
        "Jurisdicción o área jurídica",
        choices=[
            ("", "Seleccionar área jurídica"),
            ("civil", "Civil"),
            ("penal", "Penal"),
            ("social", "Social / Laboral"),
            ("administrative", "Contencioso-administrativo"),
            ("commercial", "Mercantil"),
            ("family", "Familia"),
            ("tax", "Fiscal y tributario"),
            ("immigration", "Extranjería"),
            ("other", "Otros")
        ],
        validators=[DataRequired(message="Selecciona un área jurídica.")]
    )

    procedure_type = StringField(
        "Tipo de procedimiento",
        filters=[clean_text],
        validators=[Optional(), Length(max=150)]
    )

    court = StringField(
        "Órgano judicial",
        filters=[clean_text],
        validators=[Optional(), Length(max=200)]
    )

    court_reference = StringField(
        "Número de autos",
        filters=[clean_text],
        validators=[Optional(), Length(max=100)]
    )

    opposing_party = StringField(
        "Parte contraria",
        filters=[clean_text],
        validators=[Optional(), Length(max=200)]
    )

    status = SelectField(
        "Estado",
        choices=[
            ("open", "Abierto"),
            ("in_progress", "En trámite"),
            ("suspended", "Suspendido"),
            ("closed", "Cerrado"),
            ("archived", "Archivado")
        ],
        default="open",
        validators=[DataRequired()]
    )

    priority = SelectField(
        "Prioridad",
        choices=[
            ("low", "Baja"),
            ("normal", "Normal"),
            ("high", "Alta"),
            ("urgent", "Urgente")
        ],
        default="normal",
        validators=[DataRequired()]
    )

    opening_date = DateField(
        "Fecha de apertura",
        default=date.today,
        validators=[DataRequired(message="Introduce la fecha de apertura.")]
    )

    closing_date = DateField(
        "Fecha de cierre",
        validators=[Optional()]
    )

    next_deadline = DateField(
        "Próximo vencimiento",
        validators=[Optional()]
    )

    notes = TextAreaField(
        "Observaciones internas",
        filters=[clean_text],
        validators=[Optional(), Length(max=10000)]
    )

    def __init__(self, *args, obj=None, **kwargs):
        super().__init__(*args, obj=obj, **kwargs)

        query = db.select(Client)

        if obj:
            query = query.where(
                (Client.is_active.is_(True)) |
                (Client.id == obj.client_id)
            )
        else:
            query = query.where(Client.is_active.is_(True))

        clients = db.session.scalars(
            query.order_by(Client.name, Client.id)
        ).all()

        self.client_id.choices = [(0, "Seleccionar cliente")] + [
            (client.id, f"{client.name} (CLI-{client.id:05d})")
            for client in clients
        ]

    def validate_closing_date(self, field):
        if field.data and self.opening_date.data:
            if field.data < self.opening_date.data:
                raise ValidationError(
                    "La fecha de cierre no puede ser anterior a la apertura."
                )

    def validate_next_deadline(self, field):
        if field.data and self.opening_date.data:
            if field.data < self.opening_date.data:
                raise ValidationError(
                    "El vencimiento no puede ser anterior a la apertura."
                )
