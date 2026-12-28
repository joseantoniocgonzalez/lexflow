"""Management commands for LexFlow. Never accept passwords on the command line."""
import click
from flask.cli import with_appcontext
from email_validator import EmailNotValidError, validate_email

from app.extensions import db
from app.models import User


@click.command("crear-usuario")
@click.option("--nombre", prompt="Nombre")
@click.option("--correo", prompt="Correo de acceso")
@with_appcontext
def create_user(nombre, correo):
    """Crea un usuario del despacho sin modificar cuentas existentes."""
    try:
        correo = validate_email(correo.strip(), check_deliverability=False).normalized.lower()
    except EmailNotValidError as error:
        raise click.ClickException("Correo electrónico no válido.") from error
    if not 1 <= len(nombre.strip()) <= 120:
        raise click.ClickException("Indica un nombre de hasta 120 caracteres.")
    if db.session.scalar(db.select(User.id).filter_by(email=correo)):
        raise click.ClickException("Este correo ya está registrado.")
    password = click.prompt("Contraseña", hide_input=True, confirmation_prompt="Repite la contraseña")
    if len(password) < 12:
        raise click.ClickException("Indica una contraseña de al menos 12 caracteres.")
    user = User(name=nombre.strip(), email=correo)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    click.echo("Usuario creado.")
