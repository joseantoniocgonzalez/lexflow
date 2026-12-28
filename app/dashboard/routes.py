from flask import Blueprint, render_template
from flask_login import login_required
from sqlalchemy import func

from app.extensions import db
from app.models import Client
from app.dashboard.summary import build_summary


dashboard = Blueprint("dashboard", __name__)


@dashboard.route("/")
@login_required
def index():

    total_clients = db.session.scalar(
        db.select(func.count()).select_from(Client)
    )

    active_clients = db.session.scalar(
        db.select(func.count())
        .select_from(Client)
        .where(Client.is_active.is_(True))
    )

    inactive_clients = total_clients - active_clients

    recent_clients = db.session.scalars(
        db.select(Client)
        .order_by(Client.created_at.desc(), Client.id.desc())
        .limit(5)
    ).all()

    summary = build_summary()

    return render_template(
        "dashboard/index.html",
        total_clients=total_clients,
        active_clients=active_clients,
        inactive_clients=inactive_clients,
        recent_clients=recent_clients,
        summary=summary
    )
