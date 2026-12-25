from pathlib import Path
from zipfile import ZipFile
from io import BytesIO

from PIL import Image
from pypdf import PdfReader
from defusedxml.ElementTree import fromstring


ALLOWED_TYPES = {
    "pdf": "application/pdf",
    "jpg": "image/jpeg",
    "jpeg": "image/jpeg",
    "png": "image/png",
    "txt": "text/plain",
    "docx": (
        "application/vnd.openxmlformats-officedocument."
        "wordprocessingml.document"
    ),
    "xlsx": (
        "application/vnd.openxmlformats-officedocument."
        "spreadsheetml.sheet"
    )
}


class DocumentValidationError(ValueError):
    pass


def validate_office(data, extension):
    required_file = (
        "word/document.xml"
        if extension == "docx"
        else "xl/workbook.xml"
    )

    with ZipFile(BytesIO(data)) as archive:
        files = archive.infolist()

        if len(files) > 2000:
            raise DocumentValidationError(
                "El documento contiene demasiados archivos internos."
            )

        if sum(item.file_size for item in files) > 80 * 1024 * 1024:
            raise DocumentValidationError(
                "El documento supera el tamaño descomprimido permitido."
            )

        names = archive.namelist()

        if required_file not in names or "[Content_Types].xml" not in names:
            raise DocumentValidationError(
                "La estructura del documento de Office no es válida."
            )

        if any(name.lower().endswith("vbaproject.bin") for name in names):
            raise DocumentValidationError(
                "No se admiten documentos con macros VBA."
            )

        for name in ("[Content_Types].xml", required_file):
            if archive.getinfo(name).file_size > 16 * 1024 * 1024:
                raise DocumentValidationError(
                    "El contenido XML es demasiado grande."
                )
            fromstring(archive.read(name))


def validate_document(file):
    extension = Path(file.filename or "").suffix.lower().lstrip(".")

    if extension not in ALLOWED_TYPES:
        raise DocumentValidationError(
            "Formato de archivo no permitido."
        )

    file.stream.seek(0)
    data = file.stream.read(16 * 1024 * 1024 + 1)
    file.stream.seek(0)

    if not data:
        raise DocumentValidationError(
            "El archivo está vacío."
        )

    if len(data) > 16 * 1024 * 1024:
        raise DocumentValidationError(
            "El archivo supera el límite de 16 MB."
        )

    try:
        if extension == "pdf":
            if not data.startswith(b"%PDF-"):
                raise DocumentValidationError("El PDF no es válido.")

            reader = PdfReader(BytesIO(data), strict=True)

            if reader.is_encrypted:
                raise DocumentValidationError(
                    "No se admiten PDF protegidos con contraseña."
                )

            if len(reader.pages) == 0:
                raise DocumentValidationError("El PDF no contiene páginas.")

        elif extension in ("jpg", "jpeg", "png"):
            expected = "PNG" if extension == "png" else "JPEG"

            with Image.open(BytesIO(data), formats=[expected]) as image:
                if image.width * image.height > 25000000:
                    raise DocumentValidationError(
                        "La imagen supera la resolución permitida."
                    )
                image.verify()

        elif extension in ("docx", "xlsx"):
            validate_office(data, extension)

        elif extension == "txt":
            text = data.decode("utf-8-sig")

            if "\x00" in text:
                raise DocumentValidationError(
                    "El archivo de texto contiene datos no válidos."
                )

    except DocumentValidationError:
        raise
    except Exception as exc:
        raise DocumentValidationError(
            "El archivo está dañado o su contenido no corresponde al formato."
        ) from exc

    return extension, ALLOWED_TYPES[extension], len(data)
