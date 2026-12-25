from flask import (
    Blueprint, render_template, request, redirect,
    url_for, flash, current_app, send_from_directory
)
from flask_login import login_required, current_user
from sqlalchemy import or_
from sqlalchemy.orm import joinedload
from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db
from app.models import Document, Case
from app.documents.forms import DocumentForm, DOCUMENT_CATEGORIES
from app.documents.storage import save_document
from app.documents.validators import DocumentValidationError


documents = Blueprint(
    "documents", __name__, url_prefix="/documentos"
)


@documents.get("/")
@login_required
def index():
    search = request.args.get("q", "").strip()
    category = request.args.get("category", "all")
    client_id = request.args.get("client_id", type=int)
    case_id = request.args.get("case_id", type=int)
    page = max(1, request.args.get("page", 1, type=int))

    query = db.select(Document).options(
        joinedload(Document.client),
        joinedload(Document.case).joinedload(Case.client),
        joinedload(Document.uploader)
    )

    if search:
        query = query.where(or_(
            Document.original_name.icontains(search, autoescape=True),
            Document.description.icontains(search, autoescape=True)
        ))

    if category in dict(DOCUMENT_CATEGORIES):
        query = query.where(Document.category == category)

    if client_id:
        query = query.where(or_(
            Document.client_id == client_id,
            Document.case.has(Case.client_id == client_id)
        ))

    if case_id:
        query = query.where(Document.case_id == case_id)

    query = query.order_by(
        Document.created_at.desc(),
        Document.id.desc()
    )

    pagination = db.paginate(
        query, page=page, per_page=20, error_out=False
    )

    return render_template(
        "documents/index.html",
        pagination=pagination,
        search=search,
        category=category,
        categories=dict(DOCUMENT_CATEGORIES),
        client_id=client_id,
        case_id=case_id
    )


@documents.route("/subir", methods=["GET", "POST"])
@login_required
def upload():
    form = DocumentForm()

    if request.method == "GET":
        client_id = request.args.get("client_id", type=int)
        case_id = request.args.get("case_id", type=int)

        if case_id:
            form.destination.data = f"case:{case_id}"
        elif client_id:
            form.destination.data = f"client:{client_id}"

    if form.validate_on_submit():
        try:
            document = save_document(form, current_user.id)

            flash("Documento subido correctamente.", "success")

            return redirect(url_for(
                "documents.index",
                client_id=document.client_id,
                case_id=document.case_id
            ))

        except DocumentValidationError as exc:
            flash(str(exc), "danger")

        except (OSError, SQLAlchemyError):
            current_app.logger.exception(
                "Error al almacenar el documento."
            )
            flash(
                "No se pudo guardar el documento. Inténtalo de nuevo.",
                "danger"
            )

    return render_template(
        "documents/upload.html",
        form=form
    )


@documents.get("/<int:document_id>/ver")
@login_required
def preview(document_id):
    document = db.get_or_404(Document, document_id)

    allowed_preview = {
        "application/pdf",
        "image/jpeg",
        "image/png",
        "text/plain"
    }

    if document.mime_type not in allowed_preview:
        return redirect(url_for(
            "documents.download",
            document_id=document.id
        ))

    response = send_from_directory(
        current_app.config["UPLOAD_FOLDER"],
        document.stored_name,
        mimetype=document.mime_type,
        download_name=document.original_name,
        as_attachment=False
    )

    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Cache-Control"] = "private, no-store"

    return response


@documents.get("/<int:document_id>/descargar")
@login_required
def download(document_id):
    document = db.get_or_404(Document, document_id)

    response = send_from_directory(
        current_app.config["UPLOAD_FOLDER"],
        document.stored_name,
        download_name=document.original_name,
        as_attachment=True,
        mimetype="application/octet-stream"
    )

    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Cache-Control"] = "private, no-store"

    return response
