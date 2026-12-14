from datetime import date, datetime

from fpdf import FPDF

from evidenceguard.diary.database import get_evidence, get_incidents

CATEGORY_LABELS = {
    "vecinal": "Vecinal",
    "laboral": "Laboral",
    "escolar": "Escolar",
    "conduccion": "Conducción",
    "online": "Online",
}

DISCLAIMER = (
    "Documento generado a partir de los registros introducidos por la persona "
    "usuaria. No constituye una valoración jurídica."
)


def _safe(text: str) -> str:
    """Replace characters the built-in PDF fonts cannot draw (e.g. emojis)."""
    return text.encode("cp1252", "replace").decode("cp1252")


class ReportPDF(FPDF):
    """PDF with a fixed header and a page-numbered footer."""

    def header(self) -> None:
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(100, 100, 100)
        self.cell(0, 8, "EvidenceGuard", align="R")
        self.ln(12)

    def footer(self) -> None:
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(120, 120, 120)
        self.cell(0, 10, f"Página {self.page_no()} de {{nb}}", align="C")


def build_incident_report(start: date, end: date, category: str) -> bytes:
    """Build the chronological PDF report of one harassment case.

    Each report covers a single category, so it can be used on its own,
    for example as supporting material for a lawyer or a court.
    """
    incidents = get_incidents(
        start=start.isoformat(),
        end=end.isoformat(),
        category=category,
    )

    pdf = ReportPDF()
    pdf.core_fonts_encoding = "cp1252"
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()

    # Title and report parameters
    category_text = CATEGORY_LABELS.get(category, category)
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Helvetica", "B", 18)
    pdf.cell(0, 10, f"Informe de acoso {category_text.lower()}", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    generated = datetime.now().strftime("%d/%m/%Y %H:%M")
    for line in (
        f"Periodo: {start:%d/%m/%Y} - {end:%d/%m/%Y}",
        f"Tipo de acoso: {category_text}",
        f"Generado el: {generated}",
    ):
        pdf.cell(0, 7, line, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    # Summary
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 9, "Resumen", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 7, f"Total de incidentes: {len(incidents)}", new_x="LMARGIN", new_y="NEXT")
    if incidents:
        first = date.fromisoformat(incidents[0]["event_date"])
        last = date.fromisoformat(incidents[-1]["event_date"])
        pdf.cell(0, 7, f"Primer incidente: {first:%d/%m/%Y}", new_x="LMARGIN", new_y="NEXT")
        pdf.cell(0, 7, f"Último incidente: {last:%d/%m/%Y}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    # Chronological detail
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 9, "Cronología", new_x="LMARGIN", new_y="NEXT")
    if not incidents:
        pdf.set_font("Helvetica", "I", 11)
        pdf.cell(0, 7, "No hay incidentes registrados en este periodo.", new_x="LMARGIN", new_y="NEXT")
    for incident in incidents:
        event_date = date.fromisoformat(incident["event_date"])
        evidence_count = len(get_evidence(incident["id"]))

        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 7, f"{event_date:%d/%m/%Y}", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 11)
        pdf.multi_cell(0, 6, _safe(incident["description"]), new_x="LMARGIN", new_y="NEXT")
        if evidence_count:
            pdf.set_font("Helvetica", "I", 9)
            pdf.cell(0, 6, f"Pruebas asociadas: {evidence_count}", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(3)

    # Disclaimer
    pdf.ln(4)
    pdf.set_font("Helvetica", "I", 8)
    pdf.set_text_color(100, 100, 100)
    pdf.multi_cell(0, 5, DISCLAIMER, new_x="LMARGIN", new_y="NEXT")

    return bytes(pdf.output())
