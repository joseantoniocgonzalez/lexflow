from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField
from wtforms.validators import DataRequired, Email, Length


class LoginForm(FlaskForm):
    email = StringField(
        "Correo electrónico",
        validators=[
            DataRequired(message="Introduce tu correo electrónico."),
            Email(message="Introduce un correo electrónico válido."),
            Length(max=254)
        ]
    )

    password = PasswordField(
        "Contraseña",
        validators=[
            DataRequired(message="Introduce tu contraseña.")
        ]
    )

    remember = BooleanField("Recordar sesión")
