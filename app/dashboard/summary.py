from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import func
from sqlalchemy.orm import joinedload

from app.extensions import db
from app.models import Case, Document, Task


def build_summary(today=None):
    today = today or datetime.now(
        ZoneInfo("Europe/Madrid")
    ).date()

    end = today + timedelta(days=6)

    active = Case.status.in_(("open", "in_progress"))
    urgent = active & (Case.priority == "urgent")
    upcoming = active & Case.next_deadline.between(today, end)
    overdue = active & (Case.next_deadline < today)

    stats = db.session.execute(db.select(
        func.count(Case.id).label("total"),
        func.count().filter(
            Case.status == "open"
        ).label("opened"),
        func.count().filter(
            Case.status == "in_progress"
        ).label("in_progress"),
        func.count().filter(urgent).label("urgent"),
        func.count().filter(upcoming).label("upcoming"),
        func.count().filter(overdue).label("overdue"),
    )).mappings().one()

    query = (
        db.select(Case)
        .options(joinedload(Case.client))
        .order_by(
            Case.next_deadline.asc().nulls_last(),
            Case.id
        )
    )

    # Keep the seven-day count separate from later dates shown in quiet weeks.
    later = [] if stats["upcoming"] else db.session.scalars(
        query.where(active, Case.next_deadline > end).limit(5)
    ).all()
    pending = db.session.scalars(
        db.select(Task).options(joinedload(Task.case))
        .where(Task.completed_at.is_(None))
        .order_by(Task.due_date, Task.id).limit(5)
    ).all()

    return {
        "later": later,
        "pending_tasks": pending,
        "overdue_tasks": db.session.scalar(
            db.select(func.count(Task.id)).where(
                Task.completed_at.is_(None), Task.due_date < today
            )
        ),
        "today": today,
        "end": end,
        "stats": stats,
        "documents": db.session.scalar(
            db.select(func.count(Document.id))
        ),
        "deadlines": db.session.scalars(
            query.where(upcoming)
        ).all(),
        "overdue_cases": db.session.scalars(
            query.where(overdue)
        ).all(),
        "urgent_cases": db.session.scalars(
            query.where(urgent)
        ).all(),
    }
