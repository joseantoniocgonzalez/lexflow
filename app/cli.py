"""Management commands for LexFlow. Never accept passwords on the command line."""
import click
from flask.cli import with_appcontext
from email_validator import EmailNotValidError, validate_email

from app.extensions import db
from app.models import User


@click.command("crear-usuario")
@click.option("--nombre", prompt="Nombre")
@click.option("--correo", prompt="Correo de acceso")
@click.password_option(prompt="Contraseña", confirmation_prompt="Repite la contraseña")
@with_appcontext
def create_user(nombre, correo, password):
    """Crea un usuario del despacho sin modificar cuentas existentes."""
    try:
        correo = validate_email(correo.strip(), check_deliverability=False).normalized.lower()
    except EmailNotValidError as error:
        raise click.ClickException("Correo electrónico no válido.") from error
    if not 1 <= len(nombre.strip()) <= 120 or len(password) < 12:
        raise click.ClickException("Indica un nombre y una contraseña de 12 caracteres o más.")
    if db.session.scalar(db.select(User.id).filter_by(email=correo)):
        raise click.ClickException("Este correo ya está registrado.")
    user = User(name=nombre.strip(), email=correo)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    click.echo("Usuario creado.")
