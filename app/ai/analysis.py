"""Extractive Spanish summaries and ranked excerpts. No external model calls."""
import json
from itertools import islice
import math
import re
import subprocess
import sys
import unicodedata
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from flask import current_app

STOP = set("""
a al ante bajo con contra cual cuales cuanto cuando como de del desde donde el en
entre era es esta estan este fue ha hay la las le lo los me mi nos o para por que
se sin sobre son su sus un una unos unas y ya tiene tengo necesito quisiera saber
expediente cliente lexflow documento documentos demostracion ficticio
""".split())


@dataclass(frozen=True)
class Passage:
    text: str
    source: str
    document_id: int | None = None
    page: int | None = None


def tokens(text):
    text = unicodedata.normalize("NFKD", text.casefold())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return [word for word in re.findall(r"[a-z0-9]+", text) if word not in STOP]


def vector(words, idf):
    weights = {word: (1 + math.log(count)) * idf[word]
               for word, count in Counter(words).items() if word in idf}
    length = math.sqrt(sum(x * x for x in weights.values())) or 1
    return {word: weight / length for word, weight in weights.items()}


def cosine(a, b):
    return sum(value * b.get(word, 0) for word, value in a.items())


def rank(passages, question="", limit=4):
    """TF-IDF, cosine similarity and a penalty for redundant excerpts."""
    unique = list(dict.fromkeys(passages))
    corpus = [tokens(p.text) for p in unique]
    counts = Counter(word for words in corpus for word in set(words))
    idf = {word: 1 + math.log((len(corpus) + 1) / (n + 1)) for word, n in counts.items()}
    vectors = [vector(words, idf) for words in corpus]
    if question:
        query = vector(tokens(question), idf)
    else:
        query = vector([word for words in corpus for word in words], idf)
    scores = [cosine(v, query) for v in vectors]
    chosen = []
    while len(chosen) < limit and any(scores):
        i = max(range(len(scores)), key=scores.__getitem__)
        chosen.append(unique[i])
        for j, v in enumerate(vectors):
            overlap = cosine(v, vectors[i])
            scores[j] = 0 if overlap > 0.78 else scores[j] * (1 - 0.6 * overlap)
        scores[i] = 0
    return chosen


def read_pages(document):
    root = Path(current_app.config["UPLOAD_FOLDER"]).resolve()
    path = (root / document.stored_name).resolve()
    if path.parent != root or path.stat().st_size > 8 * 1024**2:
        raise ValueError("File outside extraction limits")
    if document.mime_type == "text/plain":
        with path.open(encoding="utf-8-sig") as file:
            text = file.read(60001)
        return [text[:60000]], len(text) > 60000
    output = subprocess.run(
        [sys.executable, "-I", str(Path(__file__).with_name("extract.py")), str(path)],
        timeout=4, check=True, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        env={},
    )
    return json.loads(output.stdout)


def excerpts(text):
    # Keep table rows apart, but preserve short labels with their values
    # and join lines wrapped in the middle of a sentence.
    lines = [" ".join(line.split()) for line in text.splitlines() if line.strip()]
    rows = []
    for line in lines:
        if line.casefold() in {"inventario de documentación bancaria", "inventario de documentos",
                              "datos del expediente", "objeto de la revisión", "informe de seguimiento"}:
            continue
        if rows and (rows[-1].casefold().rstrip(":") in {
            "importe reclamado", "cantidad reclamada", "cuantía reclamada",
            "prioridad", "estado", "órgano judicial", "fecha de apertura",
            "parte contraria", "procedimiento", "próximo vencimiento", "documentación pendiente",
        } or (len(rows[-1]) >= 60 and rows[-1][-1] not in ".!?" and line[0].islower())):
            rows[-1] += " " + line
        else:
            rows.append(line)
    for sentence in re.split(r"(?<=[.!?])\s+|\n", "\n".join(rows)):
        while len(sentence) > 340:
            boundary = sentence.rfind(" ", 0, 340)
            cut = boundary if boundary > 0 else 340
            yield sentence[:cut]
            sentence = sentence[cut:].lstrip()
        if sentence:
            yield sentence


def collect(case, documents):
    passages = [Passage(case.title, "Asunto")]
    for field, label in [(case.description, "Descripción"), (case.notes, "Observaciones internas")]:
        passages.extend(Passage(text, label) for text in excerpts(field or ""))
    warnings = []
    for doc in documents:
        try:
            pages, partial = read_pages(doc)
        except (OSError, ValueError, subprocess.SubprocessError):
            warnings.append(f"{doc.original_name} · No se pudo leer dentro de los límites.")
            continue
        if not any(text.strip() for text in pages):
            warnings.append(f"{doc.original_name} · Sin texto legible. No se aplica OCR.")
        elif partial:
            warnings.append(f"{doc.original_name} · Lectura parcial por extensión.")
        for n, text in enumerate(pages, start=1):
            fragments = list(islice(excerpts(text), 81))
            if len(fragments) > 80:
                warnings.append(f"{doc.original_name} · Se limitaron los fragmentos de la página {n}.")
            passages.extend(Passage(fragment, doc.original_name, doc.id,
                                    n if doc.mime_type == "application/pdf" else None)
                            for fragment in fragments[:80])
    return passages, warnings
