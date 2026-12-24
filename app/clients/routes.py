from flask import (
    Blueprint, render_template, request, redirect, url_for, flash
)
from flask_login import login_required
from sqlalchemy import or_, func
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models import Client
from app.clients.forms import ClientForm


clients = Blueprint("clients", __name__, url_prefix="/clientes")


@clients.get("/")
@login_required
def index():
    search = request.args.get("q", "").strip()
    status = request.args.get("status", "active")
    page = max(1, request.args.get("page", 1, type=int))

    query = db.select(Client)

    if status == "active":
        query = query.where(Client.is_active.is_(True))
    elif status == "inactive":
        query = query.where(Client.is_active.is_(False))

    if search:
        normalized = search.lower().translate(
            str.maketrans("áéíóúü", "aeiouu")
        )

        conditions = [
            func.translate(
                func.lower(Client.name), "áéíóúü", "aeiouu"
            ).contains(normalized, autoescape=True),
            Client.email.icontains(search, autoescape=True),
            Client.tax_id.icontains(
                search.replace(" ", "").replace("-", ""),
                autoescape=True
            )
        ]

        phone = "".join(c for c in search if c.isdigit())

        if phone and not any(c.isalpha() for c in search):
            conditions.append(
                func.regexp_replace(
                    Client.phone, "[^0-9]", "", "g"
                ).contains(phone)
            )

        query = query.where(or_(*conditions))

    query = query.order_by(func.lower(Client.name), Client.id)

    pagination = db.paginate(
        query, page=page, per_page=20, error_out=False
    )

    return render_template(
        "clients/index.html",
        pagination=pagination,
        search=search,
        status=status
    )


@clients.get("/<int:client_id>")
@login_required
def detail(client_id):
    client = db.get_or_404(Client, client_id)
    return render_template("clients/detail.html", client=client)


@clients.route("/nuevo", methods=["GET", "POST"])
@login_required
def create():
    return save_client()


@clients.route("/<int:client_id>/editar", methods=["GET", "POST"])
@login_required
def edit(client_id):
    client = db.get_or_404(Client, client_id)
    return save_client(client)


def save_client(client=None):
    form = ClientForm(obj=client)
    editing = client is not None

    if form.validate_on_submit():
        if not editing:
            client = Client()
            db.session.add(client)

        form.populate_obj(client)

        try:
            db.session.commit()
            message = (
                "Cliente actualizado correctamente."
                if editing else "Cliente creado correctamente."
            )
            flash(message, "success")
            return redirect(url_for("clients.detail", client_id=client.id))

        except IntegrityError as exc:
            db.session.rollback()

            if getattr(exc.orig, "sqlstate", None) == "23505":
                form.tax_id.errors.append(
                    "Ya existe un cliente con este DNI/NIF."
                )
            else:
                raise

    return render_template(
        "clients/form.html",
        form=form,
        client=client,
        editing=editing
    )
