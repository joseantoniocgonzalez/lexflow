"""Integration tests use a fresh, in-memory DB and a temporary upload folder."""
import os
import re
import tempfile
from types import SimpleNamespace
import unittest
from datetime import date, timedelta
from io import BytesIO
from pathlib import Path

os.environ.setdefault("SECRET_KEY", "local-test")
os.environ.setdefault("DATABASE_URL", "sqlite://")

from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject as Name
from app import create_app
from app.ai.analysis import Passage, rank
from app.dashboard.summary import build_summary
from app.extensions import db
from app.models import Case, Client, Document, Task, User


def text_pdf():
    doc = PdfWriter()
    doc.add_blank_page(350, 350)
    page = doc.add_blank_page(350, 350)
    font = DictionaryObject({Name("/Type"): Name("/Font"), Name("/Subtype"): Name("/Type1"),
                             Name("/BaseFont"): Name("/Helvetica")})
    page[Name("/Resources")] = DictionaryObject({Name("/Font"): DictionaryObject({Name("/F"): font})})
    stream = DecodedStreamObject()
    stream.set_data(b"BT /F 12 Tf 25 200 Td (Falta el albaran de entrega.) Tj ET")
    page.replace_contents(stream)
    out = BytesIO()
    doc.write(out)
    out.seek(0)
    return out


class DemoTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.app = create_app(SimpleNamespace(TESTING=True, SECRET_KEY="testing",
                                   SQLALCHEMY_DATABASE_URI="sqlite://",
                                   UPLOAD_FOLDER=Path(folder.name)))
        ctx = self.app.app_context()
        ctx.push()
        self.addCleanup(ctx.pop)
        self.addCleanup(db.engine.dispose)
        self.addCleanup(db.session.remove)
        db.create_all()
        self.web = self.app.test_client()
        user = User(name="Demo", email="test@example.com")
        user.set_password("prueba-local")
        client = Client(name="Cliente de ejemplo")
        for i in [1, 2]:
            db.session.add(Case(client=client, title=f"Asunto {i}", jurisdiction="civil",
                                notes="Revisar copias", opening_date=date(2026, 12, 1),
                                next_deadline=date(2027, 1, 4)))
        db.session.add(user)
        db.session.commit()
        self.token = re.search(r'name="csrf_token"[^>]+value="([^"]+)"',
                               self.web.get("/login").text).group(1)
        self.assertEqual(self.post("/login", email=user.email, password="prueba-local").status_code, 302)

    def post(self, url, **data):
        return self.web.post(url, data=dict(data, csrf_token=self.token))

    def upload(self, cid, file, name):
        response = self.post("/documentos/subir", destination=f"case:{cid}",
                             category="report", file=(file, name))
        self.assertEqual(response.status_code, 302)

    def test_session_and_csrf(self):
        self.assertEqual(self.web.post("/tareas/nueva").status_code, 400)
        self.assertEqual(self.web.post("/asistente/1").status_code, 400)
        self.post("/logout")
        for url in ["/", "/asistente/1", "/tareas/", "/documentos/1/ver", "/expedientes/1"]:
            self.assertEqual(self.web.get(url).status_code, 302)

    def test_create_edit_complete_and_reopen(self):
        form = dict(title="Preparar escrito", case_id="1", due_date="2026-12-20", priority="urgent")
        self.assertEqual(self.post("/tareas/nueva", **form).status_code, 302)
        task = db.session.get(Task, 1)
        self.assertEqual(task.case.next_deadline, date(2027, 1, 4))
        for url in ["/", "/expedientes/1", "/tareas/?q=Preparar"]:
            self.assertIn("Preparar escrito", self.web.get(url).text)
        self.assertNotIn("Preparar escrito", self.web.get("/expedientes/2").text)
        form["title"] = "Entregar escrito"
        self.assertEqual(self.post("/tareas/1/editar", **form).status_code, 302)
        self.assertEqual(task.title, "Entregar escrito")
        self.assertEqual(self.web.get("/tareas/1/completar").status_code, 405)
        self.assertEqual(self.web.post("/tareas/1/completar").status_code, 400)
        self.post("/tareas/1/completar")
        self.assertIsNotNone(task.completed_at)
        self.assertNotIn("Entregar escrito", self.web.get("/tareas/").text)
        self.assertIn("Entregar escrito", self.web.get("/tareas/?status=done").text)
        self.post("/tareas/1/reabrir")
        self.assertIsNone(task.completed_at)

    def test_task_validation_and_prefill(self):
        self.assertIn("Revisar copias", self.web.get("/tareas/nueva?case_id=1&from_notes=1").text)
        self.assertIsNone(db.session.scalar(db.select(Task)))
        self.post("/tareas/nueva", title=" ", case_id="1", priority="low", due_date="2026-12-20")
        self.post("/tareas/nueva", title="Test", case_id="88", priority="low", due_date="2026-12-20")
        db.session.get(Case, 1).status = "closed"
        db.session.commit()
        self.post("/tareas/nueva", title="Test", case_id="1", priority="low", due_date="2026-12-20")
        self.assertIsNone(db.session.scalar(db.select(Task)))

    def test_deadline_boundaries_and_fallback(self):
        day = date(2026, 12, 28)
        self.assertEqual(len(build_summary(day)["later"]), 2)
        case = db.session.get(Case, 1)
        case.next_deadline = day + timedelta(days=6)
        self.assertEqual(build_summary(day)["stats"]["upcoming"], 1)
        self.assertEqual(build_summary(day)["later"], [])
        case.next_deadline = day - timedelta(days=1)
        self.assertEqual(build_summary(day)["stats"]["overdue"], 1)
        case.status = "archived"
        self.assertEqual(build_summary(day)["stats"]["overdue"], 0)

    def test_pdf_source_page_and_download(self):
        self.upload(1, text_pdf(), "prueba.pdf")
        page = self.post("/asistente/1", question="albarán").text
        self.assertIn("Falta el albaran", page)
        self.assertIn("#page=2", page)
        self.assertIn("Página 2", page)
        with self.web.get("/documentos/1/descargar") as response:
            self.assertTrue(response.data.startswith(b"%PDF-"))

    def test_document_scope_escaping_and_missing_file(self):
        self.upload(1, BytesIO(b"Escrito <script>texto</script>"), "nota.txt")
        self.upload(2, BytesIO(b"Otro expediente: aeropuerto"), "vuelo.txt")
        self.assertIn("&lt;script&gt;", self.post("/asistente/1", question="escrito").text)
        page = self.post("/asistente/1", question="aeropuerto").text
        self.assertNotIn("vuelo.txt", page)
        self.assertIn("No se encontraron", page)
        (self.app.config["UPLOAD_FOLDER"] / db.session.get(Document, 1).stored_name).unlink()
        self.assertIn("No se pudo leer", self.post("/asistente/1", question="").text)

    def test_unreadable_pdf(self):
        self.post("/documentos/subir", destination="case:1", category="report",
                  file=(BytesIO(b"No es un PDF"), "falso.pdf"))
        self.assertIsNone(db.session.scalar(db.select(Document)))

    def test_extractive_ranking(self):
        rows = [Passage("Revisión del contrato", "Notas"), Passage("Factura pendiente", "Ficha")]
        self.assertEqual(rank(rows, "revision"), rows[:1])
        self.assertEqual(rank(rows, "sanción"), [])
        self.assertEqual(len(rank(rows + rows)), 2)

    def test_create_account_interactively(self):
        runner = self.app.test_cli_runner()
        args = ["crear-usuario", "--nombre", "Equipo", "--correo", "Equipo@example.com"]
        self.assertNotEqual(runner.invoke(args=args, input="corta\ncorta\n").exit_code, 0)
        secret = "solo-para-test-local"
        result = runner.invoke(args=args, input=(secret + "\n") * 2)
        self.assertEqual(result.exit_code, 0, result.output)
        self.assertNotIn(secret, result.output)
        user = db.session.scalar(db.select(User).filter_by(email="equipo@example.com"))
        self.assertTrue(user.check_password(secret))
        self.assertIn("ya está registrado", runner.invoke(args=args).output)
        self.assertNotIn("--password", runner.invoke(args=["crear-usuario", "--help"]).output)

    def test_task_filters(self):
        from datetime import datetime
        from zoneinfo import ZoneInfo
        today = datetime.now(ZoneInfo("Europe/Madrid")).date()
        for delta, title in [(-1, "Plazo anterior"), (0, "Plazo actual"), (1, "Plazo posterior")]:
            db.session.add(Task(case_id=1, title=title, due_date=today + timedelta(days=delta)))
        db.session.commit()
        for status, expected in [("today", "Plazo actual"), ("late", "Plazo anterior")]:
            html = self.web.get("/tareas/?status=" + status).text
            self.assertIn(expected, html)
            self.assertEqual(html.count("Plazo "), 1)
        self.assertNotIn("Plazo ", self.web.get("/tareas/?case_id=2").text)

    def test_summary_from_labeled_amount_and_case(self):
        target = db.session.get(Case, 1)
        target.title = "Reclamación de cantidad por incumplimiento contractual"
        target.priority = "high"
        target.status = "in_progress"
        target.description = "Reclamación de 12500,00 euros por el contrato."
        db.session.commit()
        self.upload(1, BytesIO("IMPORTE RECLAMADO\n12.500 €\nESTADO\nCerrado".encode()), "carta.txt")
        for form in ({"question": "¿Cuál es el importe reclamado y por qué motivo?"},
                     {"question": "  "}, {"mode": "summary", "question": "justificantes"}):
            page = self.post("/asistente/1", **form).text
            for field in ("Resumen del expediente", "12.500 €", "Incumplimiento contractual",
                          "En trámite", "Alta", "04/01/2027", "carta.txt", "/expedientes/1/editar#notes"):
                self.assertIn(field, page)
            self.assertNotIn("Hay varios importes", page)

    def test_summary_ignores_unrelated_price_and_other_cases(self):
        self.upload(1, BytesIO("Factura abonada por 51 €.".encode()), "pago.txt")
        self.upload(2, BytesIO("IMPORTE RECLAMADO\n700 €".encode()), "otro.txt")
        page = self.post("/asistente/1", question="importe").text
        self.assertIn("Sin importe explícito", page)
        self.assertNotIn("700 €", page)
        self.assertNotIn("otro.txt", page)

    def test_summary_different_amounts_keep_page_references(self):
        from app.ai.summary import claimed_amounts
        from app.ai.analysis import excerpts
        text = "IMPORTE RECLAMADO\n1.400,50 €\nPRIORIDAD\nAlta"
        rows = [Passage(t, "a.pdf", 1, 2) for t in excerpts(text)]
        rows.append(Passage("Se reclaman 1.800 euros.", "b.pdf", 2, 4))
        self.assertEqual([(c.amount, c.passage.page) for c in claimed_amounts(rows)],
                         [("1.400,50 €", 2), ("1.800 €", 4)])
        self.upload(1, BytesIO(text.encode()), "uno.txt")
        self.upload(1, BytesIO("Se reclaman 1.800 euros.".encode()), "dos.txt")
        self.assertIn("Hay varios importes", self.post("/asistente/1", question="").text)

    def test_excerpt_preserves_document_pending_section(self):
        from app.ai.analysis import excerpts
        text = ("Informe de seguimiento\nDocumentación pendiente\n"
                "Solicitar los justificantes que faltan.\nPróximo vencimiento\n5 de enero")
        rows = list(excerpts(text))
        self.assertEqual(rows[0], "Documentación pendiente Solicitar los justificantes que faltan.")
        self.assertNotIn("Próximo vencimiento", rows[0])

    def test_dashboard_overdue_task_count_and_link(self):
        from datetime import datetime
        from zoneinfo import ZoneInfo
        today = datetime.now(ZoneInfo("Europe/Madrid")).date()
        yesterday = today - timedelta(days=1)
        self.assertEqual(build_summary(today)["overdue_tasks"], 0)
        tasks = [Task(title=f"Atrasada {i}", case_id=1, due_date=yesterday)
                 for i in range(7)]
        db.session.add_all(tasks + [
            Task(title="Hoy", case_id=1, due_date=today),
            Task(title="Mañana", case_id=2, due_date=today + timedelta(days=1)),
        ])
        db.session.commit()
        self.assertEqual(build_summary(today)["overdue_tasks"], 7)
        self.assertEqual(len(build_summary(today)["pending_tasks"]), 5)
        ident = tasks[0].id
        self.post(f"/tareas/{ident}/completar")
        self.assertEqual(build_summary(today)["overdue_tasks"], 6)
        home = self.web.get("/").text
        link = 'href="/tareas/?status=late"'
        self.assertIn(link, home)
        card = home.split(link, 1)[1].split("</a>", 1)[0]
        self.assertIn("Tareas vencidas", card)
        self.assertRegex(card, r'text-danger">\s*6\s*<')
        self.assertIn("6 tareas · Vencidas", self.web.get("/tareas/?status=late").text)
        self.post(f"/tareas/{ident}/reabrir")
        self.assertEqual(build_summary(today)["overdue_tasks"], 7)
