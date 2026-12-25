from pathlib import Path
from tempfile import NamedTemporaryFile

from flask import current_app

from app.extensions import db
from app.models import Document, Client, Case
from app.documents.validators import (
    validate_document,
    DocumentValidationError
)


def save_document(form, user_id):
    file = form.file.data

    extension, mime_type, file_size = validate_document(file)

    original_name = Path(
        file.filename.replace("\\", "/")
    ).name.strip()

    if not original_name or len(original_name) > 255:
        raise DocumentValidationError(
            "El nombre del archivo no es válido."
        )

    if any(ord(char) < 32 for char in original_name):
        raise DocumentValidationError(
            "El nombre contiene caracteres no permitidos."
        )

    destination_type, destination_id = form.destination.data.split(":")
    destination_id = int(destination_id)

    client_id = None
    case_id = None

    if destination_type == "client":
        client = db.session.get(Client, destination_id)

        if client is None:
            raise DocumentValidationError(
                "El cliente seleccionado no existe."
            )

        client_id = client.id

    elif destination_type == "case":
        case = db.session.get(Case, destination_id)

        if case is None:
            raise DocumentValidationError(
                "El expediente seleccionado no existe."
            )

        case_id = case.id

    else:
        raise DocumentValidationError(
            "Destino del documento no válido."
        )

    upload_folder = Path(current_app.config["UPLOAD_FOLDER"])
    upload_folder.mkdir(parents=True, exist_ok=True)

    stored_path = None

    try:
        with NamedTemporaryFile(
            dir=upload_folder,
            prefix="doc_",
            suffix=f".{extension}",
            delete=False
        ) as target:
            stored_path = Path(target.name)
            file.stream.seek(0)
            file.save(target)
            target.flush()

        document = Document(
            original_name=original_name,
            stored_name=stored_path.name,
            mime_type=mime_type,
            file_size=file_size,
            category=form.category.data,
            description=(form.description.data or "").strip() or None,
            client_id=client_id,
            case_id=case_id,
            uploaded_by=user_id
        )

        db.session.add(document)
        db.session.commit()

        return document

    except Exception:
        db.session.rollback()

        if stored_path is not None:
            stored_path.unlink(missing_ok=True)

        raise
