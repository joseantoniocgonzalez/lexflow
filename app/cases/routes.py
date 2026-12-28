from flask import (
    Blueprint, render_template, request, redirect, url_for, flash
)
from flask_login import login_required
from sqlalchemy import or_, func, cast, String
from sqlalchemy.orm import contains_eager

from app.extensions import db
from app.models import Case, Client, Task
from app.cases.forms import CaseForm


cases = Blueprint("cases", __name__, url_prefix="/expedientes")


@cases.get("/")
@login_required
def index():
    search = request.args.get("q", "").strip()
    status = request.args.get("status", "all")
    priority = request.args.get("priority", "all")
    client_id = request.args.get("client_id", type=int)
    page = max(1, request.args.get("page", 1, type=int))

    query = (
        db.select(Case)
        .join(Case.client)
        .options(contains_eager(Case.client))
    )

    if status in ("open", "in_progress", "suspended", "closed", "archived"):
        query = query.where(Case.status == status)

    if priority in ("low", "normal", "high", "urgent"):
        query = query.where(Case.priority == priority)

    if client_id:
        query = query.where(Case.client_id == client_id)

    if search:
        normalized = search.lower().translate(
            str.maketrans("áéíóúü", "aeiouu")
        )

        case_number = cast(Case.id, String)

        reference = (
            "EXP-" +
            func.to_char(Case.created_at, "YYYY") +
            "-" +
            func.lpad(
                case_number,
                func.greatest(4, func.length(case_number)),
                "0"
            )
        )

        query = query.where(or_(
            func.translate(
                func.lower(Case.title), "áéíóúü", "aeiouu"
            ).contains(normalized, autoescape=True),

            func.translate(
                func.lower(Client.name), "áéíóúü", "aeiouu"
            ).contains(normalized, autoescape=True),

            Case.court.icontains(search, autoescape=True),
            Case.court_reference.icontains(search, autoescape=True),
            Case.opposing_party.icontains(search, autoescape=True),
            reference.icontains(search, autoescape=True)
        ))

    query = query.order_by(Case.created_at.desc(), Case.id.desc())

    pagination = db.paginate(
        query, page=page, per_page=20, error_out=False
    )

    return render_template(
        "cases/index.html",
        pagination=pagination,
        search=search,
        status=status,
        priority=priority,
        client_id=client_id
    )


@cases.get("/<int:case_id>")
@login_required
def detail(case_id):
    case = db.get_or_404(Case, case_id)

    return render_template(
        "cases/detail.html",
        case=case,
        pending_tasks=db.session.scalars(
            db.select(Task).where(Task.case_id == case.id, Task.completed_at.is_(None))
            .order_by(Task.due_date, Task.id)
        ).all()
    )


@cases.route("/nuevo", methods=["GET", "POST"])
@login_required
def create():
    return save_case()


@cases.route("/<int:case_id>/editar", methods=["GET", "POST"])
@login_required
def edit(case_id):
    case = db.get_or_404(Case, case_id)
    return save_case(case)


def save_case(case=None):
    form = CaseForm(obj=case)
    editing = case is not None

    if not editing and request.method == "GET":
        client_id = request.args.get("client_id", type=int)

        if client_id:
            client = db.get_or_404(Client, client_id)

            if client.is_active:
                form.client_id.data = client.id

    if form.validate_on_submit():
        if not editing:
            case = Case()
            db.session.add(case)

        form.populate_obj(case)
        db.session.commit()

        message = (
            "Expediente actualizado correctamente."
            if editing else "Expediente creado correctamente."
        )

        flash(message, "success")

        return redirect(
            url_for("cases.detail", case_id=case.id)
        )

    return render_template(
        "cases/form.html",
        form=form,
        case=case,
        editing=editing
    )
