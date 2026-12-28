from flask import Blueprint, render_template
from flask_login import login_required
from flask_wtf import FlaskForm
from wtforms import StringField
from wtforms.validators import Length

from app.ai.analysis import collect, rank
from app.extensions import db
from app.models import Case, Document

ai = Blueprint("ai", __name__, url_prefix="/asistente")


class ConsultForm(FlaskForm):
    question = StringField("Pregunta o términos", validators=[
        Length(max=240, message="Usa una consulta de hasta 240 caracteres.")])


@ai.route("/<int:case_id>", methods=["GET", "POST"])
@login_required
def review(case_id):
    case = db.get_or_404(Case, case_id)
    form = ConsultForm()
    warnings, results = [], None
    eligible = db.session.scalars(
        db.select(Document).where(
            Document.case_id == case.id,
            Document.mime_type.in_(["application/pdf", "text/plain"]),
        ).order_by(Document.id.desc()).limit(5)
    ).all()
    question = (form.question.data or "").strip()
    if form.validate_on_submit():
        passages, warnings = collect(case, eligible)
        results = rank(passages, question)
    return render_template("ai/review.html", case=case, form=form, results=results,
                           question=question, files=eligible, warnings=warnings)
