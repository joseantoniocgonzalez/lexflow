from flask_wtf import FlaskForm
from wtforms import (
    StringField, SelectField, TextAreaField, BooleanField
)
from wtforms.validators import (
    DataRequired, Optional, Email, Length, ValidationError
)

from app.extensions import db
from app.models import Client


def clean_text(value):
    return value.strip() if value else None


def normalize_tax_id(value):
    if not value:
        return None
    return value.strip().upper().replace(" ", "").replace("-", "") or None


class ClientForm(FlaskForm):
    client_type = SelectField(
        "Tipo de cliente",
        choices=[
            ("individual", "Particular"),
            ("company", "Empresa")
        ],
        validators=[DataRequired()]
    )

    name = StringField(
        "Nombre completo o razón social",
        filters=[clean_text],
        validators=[
            DataRequired(message="El nombre es obligatorio."),
            Length(max=200)
        ]
    )

    tax_id = StringField(
        "DNI / NIE / NIF",
        filters=[normalize_tax_id],
        validators=[Optional(), Length(max=20)]
    )

    email = StringField(
        "Correo electrónico",
        filters=[clean_text],
        validators=[
            Optional(),
            Email(message="Correo electrónico no válido."),
            Length(max=254)
        ]
    )

    phone = StringField(
        "Teléfono",
        filters=[clean_text],
        validators=[Optional(), Length(max=30)]
    )

    address = StringField(
        "Dirección",
        filters=[clean_text],
        validators=[Optional(), Length(max=255)]
    )

    city = StringField(
        "Localidad",
        filters=[clean_text],
        validators=[Optional(), Length(max=100)]
    )

    postal_code = StringField(
        "Código postal",
        filters=[clean_text],
        validators=[Optional(), Length(max=10)]
    )

    province = StringField(
        "Provincia",
        filters=[clean_text],
        validators=[Optional(), Length(max=100)]
    )

    notes = TextAreaField(
        "Observaciones",
        filters=[clean_text],
        validators=[Optional(), Length(max=5000)]
    )

    is_active = BooleanField("Cliente activo", default=True)

    def __init__(self, *args, obj=None, **kwargs):
        super().__init__(*args, obj=obj, **kwargs)
        self.client_id = obj.id if obj else None

    def validate_tax_id(self, field):
        if not field.data:
            return

        query = db.select(Client).where(Client.tax_id == field.data)

        if self.client_id is not None:
            query = query.where(Client.id != self.client_id)

        if db.session.scalar(query):
            raise ValidationError(
                "Ya existe un cliente con este documento identificativo."
            )
