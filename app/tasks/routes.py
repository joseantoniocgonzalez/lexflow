from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import login_required
from sqlalchemy import or_
from sqlalchemy.orm import joinedload

from app.extensions import db
from app.models import Case, Client, Task
from app.tasks.forms import PRIORITIES, TaskForm

tasks = Blueprint("tasks", __name__, url_prefix="/tareas")
MADRID = ZoneInfo("Europe/Madrid")


@tasks.get("/")
@login_required
def index():
    today = datetime.now(MADRID).date()
    pending = Task.completed_at.is_(None)
    filters = {
        "pending": ("Pendientes", pending),
        "today": ("Para hoy", pending & (Task.due_date == today)),
        "late": ("Vencidas", pending & (Task.due_date < today)),
        "done": ("Completadas", Task.completed_at.is_not(None)),
        "all": ("Todas", None),
    }
    status = request.args.get("status", "pending")
    if status not in filters:
        status = "pending"
    case_id = request.args.get("case_id", type=int)
    case = db.get_or_404(Case, case_id) if case_id is not None else None
    q = request.args.get("q", "").strip()[:200]
    query = db.select(Task).options(joinedload(Task.case).joinedload(Case.client))
    if case:
        query = query.where(Task.case_id == case.id)
    if q:
        query = query.join(Task.case).join(Case.client).where(or_(
            Task.title.icontains(q, autoescape=True),
            Case.title.icontains(q, autoescape=True),
            Client.name.icontains(q, autoescape=True)))
    condition = filters[status][1]
    if condition is not None:
        query = query.where(condition)
    query = query.order_by(Task.completed_at.is_not(None), Task.due_date, Task.id)
    page = db.paginate(query, per_page=20, error_out=False)
    return render_template("tasks/index.html", page=page, today=today, q=q, case=case,
                           statuses={k: v[0] for k, v in filters.items()},
                           status=status, priorities=PRIORITIES)


@tasks.route("/nueva", methods=["GET", "POST"])
@tasks.route("/<int:task_id>/editar", methods=["GET", "POST"])
@login_required
def form(task_id=None):
    task = db.get_or_404(Task, task_id) if task_id is not None else None
    fields = TaskForm(obj=task)
    allowed = Case.status.in_(("open", "in_progress", "suspended"))
    if task:
        allowed = or_(allowed, Case.id == task.case_id)
    cases = db.session.scalars(db.select(Case).where(allowed)
                               .options(joinedload(Case.client)).order_by(Case.id.desc())).all()
    fields.case_id.choices = [(0, "Selecciona un expediente")] + [
        (c.id, f"{c.reference} · {c.client.name} · {c.title}") for c in cases]
    if not task and request.method == "GET":
        case_id = request.args.get("case_id", type=int)
        if case_id is not None:
            selected = next((c for c in cases if c.id == case_id), None)
            if selected is None:
                abort(404)
            fields.case_id.data = case_id
            fields.priority.data = selected.priority
            fields.due_date.data = selected.next_deadline
            if request.args.get("from_notes") == "1":
                fields.title.data = (selected.notes or "")[:200]
    if fields.validate_on_submit():
        record = task or Task()
        fields.populate_obj(record)
        db.session.add(record)
        db.session.commit()
        flash("Tarea actualizada." if task else "Tarea creada.", "success")
        return redirect(url_for("tasks.index", case_id=record.case_id, status="all"))
    return render_template("tasks/form.html", form=fields, task=task, has_cases=bool(cases))


@tasks.post("/<int:task_id>/<action>")
@login_required
def change_status(task_id, action):
    if action not in {"completar", "reabrir"}:
        abort(404)
    task = db.get_or_404(Task, task_id)
    if action == "completar" and not task.completed_at:
        task.completed_at = datetime.now(timezone.utc)
    elif action == "reabrir":
        task.completed_at = None
    db.session.commit()
    flash("Tarea completada." if task.completed_at else "Tarea reabierta.", "success")
    return redirect(url_for("tasks.index", status=request.form.get("status", "pending"),
                            case_id=request.form.get("case_id", type=int), q=request.form.get("q") or None))
