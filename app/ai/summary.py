"""Datos verificables de la ficha y cuantías expresamente reclamadas en euros."""
from dataclasses import dataclass
import re

from app.ai.analysis import Passage, tokens


@dataclass(frozen=True)
class Claim:
    amount: str
    passage: Passage


# Solo se aceptan rótulos o frases explícitas. Una factura o un pago
# mencionados en el mismo asunto pueden corresponder a otra cantidad.
_AMOUNT = re.compile(
    r"^(?:importe reclamado|cantidad reclamada|cuantía reclamada|"
    r"reclamación de|(?:el cliente |la parte actora )?reclama|se reclaman?)"
    r"(?:\s*:\s*|\s+)(\d{1,3}(?:[. ]\d{3})+|\d+)(,\d{1,2})?"
    r"\s*(?:€|euros?\b|EUR\b)(?=$|[.,;]?$|\s+(?:por|derivad[oa]s? de)\s)",
    re.IGNORECASE,
)


def claimed_amounts(passages):
    amounts = {}
    # Si la misma cuantía figura en la ficha y en un PDF, enlazar la página.
    for item in sorted(passages, key=lambda p: p.page is None):
        match = _AMOUNT.match(item.text)
        if not match:
            continue
        whole, decimals = match.groups()
        whole = whole.replace(".", "").replace(" ", "").lstrip("0") or "0"
        cents = (decimals or ",00")[1:].ljust(2, "0")
        label = f"{match.group(1)}{decimals or ''} €"
        amounts.setdefault((whole, cents), Claim(label, item))
    return list(amounts.values())


def subject(title):
    reason = re.fullmatch(r"Reclamación(?: de cantidad)? por (.+)", title.strip(), re.I)
    if reason:
        value = reason[1]
        return "Motivo", value[:1].upper() + value[1:]
    return "Asunto", title


def wants_summary(question):
    words = set(tokens(question))
    return not question or bool(words & {
        "resumen", "importe", "cuantia", "reclamado", "reclamada", "reclama",
        "motivo", "estado", "prioridad", "vencimiento",
    })
