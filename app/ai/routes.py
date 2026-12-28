from flask import Blueprint, render_template, request
from flask_login import login_required
from flask_wtf import FlaskForm
from wtforms import StringField
from wtforms.validators import Length

from app.ai.analysis import collect, rank
from app.ai.summary import claimed_amounts, subject, wants_summary
from app.cases.forms import CASE_STATUSES
from app.extensions import db
from app.models import Case, Document
from app.tasks.forms import PRIORITIES

ai = Blueprint("ai", __name__, url_prefix="/asistente")


class ConsultForm(FlaskForm):
    question = StringField("Pregunta o términos", validators=[
        Length(max=240, message="Usa una consulta de hasta 240 caracteres.")])


@ai.route("/<int:case_id>", methods=["GET", "POST"])
@login_required
def review(case_id):
    case = db.get_or_404(Case, case_id)
    form = ConsultForm()
    warnings, results, summary = [], None, None
    eligible = db.session.scalars(
        db.select(Document).where(
            Document.case_id == case.id,
            Document.mime_type.in_(["application/pdf", "text/plain"]),
        ).order_by(Document.id.desc()).limit(5)
    ).all()
    if request.form.get("mode") == "summary":
        form.question.data = ""
    question = (form.question.data or "").strip()
    if form.validate_on_submit():
        passages, warnings = collect(case, eligible)
        if wants_summary(question):
            summary = {
                "claims": claimed_amounts(passages),
                "subject": subject(case.title),
                "status": CASE_STATUSES[case.status],
                "priority": PRIORITIES[case.priority],
            }
        results = rank(passages, question)
    return render_template("ai/review.html", case=case, form=form, results=results,
                           summary=summary, question=question, files=eligible, warnings=warnings)
