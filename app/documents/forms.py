from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileRequired, FileAllowed
from wtforms import SelectField, TextAreaField
from wtforms.validators import DataRequired, Optional, Length

from app.extensions import db
from app.models import Client, Case


DOCUMENT_CATEGORIES = [
    ("identification", "Identificación"),
    ("contract", "Contrato"),
    ("claim", "Demanda"),
    ("judgment", "Sentencia"),
    ("resolution", "Resolución judicial"),
    ("notification", "Notificación"),
    ("evidence", "Prueba documental"),
    ("invoice", "Factura"),
    ("authorization", "Autorización"),
    ("report", "Informe"),
    ("other", "Otros")
]


class DocumentForm(FlaskForm):

    file = FileField(
        "Seleccionar archivo",
        validators=[
            FileRequired(message="Selecciona un archivo."),
            FileAllowed(
                ["pdf", "docx", "xlsx", "jpg", "jpeg", "png", "txt"],
                message="Formato de archivo no permitido."
            )
        ]
    )

    destination = SelectField(
        "Cliente o expediente de destino",
        validators=[
            DataRequired(message="Selecciona un destino.")
        ]
    )

    category = SelectField(
        "Categoría documental",
        choices=DOCUMENT_CATEGORIES,
        default="other",
        validators=[DataRequired()]
    )

    description = TextAreaField(
        "Descripción",
        validators=[Optional(), Length(max=2000)]
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        clients = db.session.scalars(
            db.select(Client)
            .order_by(Client.name, Client.id)
        ).all()

        cases = db.session.scalars(
            db.select(Case)
            .order_by(Case.created_at.desc(), Case.id.desc())
        ).all()

        self.destination.choices = {
            "Seleccionar destino": [
                ("", "Seleccionar cliente o expediente")
            ],
            "Clientes": [
                (f"client:{client.id}",
                 f"{client.name} (CLI-{client.id:05d})")
                for client in clients
            ],
            "Expedientes": [
                (f"case:{case.id}",
                 f"{case.reference} - {case.title}")
                for case in cases
            ]
        }
