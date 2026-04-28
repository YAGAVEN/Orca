from __future__ import annotations

from datetime import datetime, timezone
from io import BytesIO
from textwrap import wrap

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from .schemas import PrescriptionDocument


def build_prescription_pdf(
    prescription: PrescriptionDocument,
    patient_id: str | None = None,
    encounter_id: str | None = None,
) -> bytes:
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)

    page_width, page_height = A4
    margin = 48
    line_height = 14
    max_chars = 95

    y = page_height - margin

    def start_page(title: str) -> None:
        nonlocal y
        pdf.setFont("Helvetica-Bold", 16)
        pdf.drawString(margin, page_height - margin, title)
        pdf.setFont("Helvetica", 10)
        y = page_height - margin - 24

    def write_wrapped(text: str, bold: bool = False) -> None:
        nonlocal y
        font_name = "Helvetica-Bold" if bold else "Helvetica"
        pdf.setFont(font_name, 10)
        lines = wrap(text, width=max_chars) or [""]
        for line in lines:
            if y <= margin:
                pdf.showPage()
                start_page("Prescription (continued)")
                pdf.setFont(font_name, 10)
            pdf.drawString(margin, y, line)
            y -= line_height

    start_page("Medical Prescription")

    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    write_wrapped(f"Generated: {generated_at}")
    write_wrapped(f"Patient ID: {patient_id or 'Not provided'}")
    write_wrapped(f"Encounter ID: {encounter_id or 'Not provided'}")
    write_wrapped(f"Status: {prescription.status}")
    y -= 6

    if not prescription.items:
        write_wrapped("No prescribed medications were extracted from the consultation text.")
    else:
        for index, item in enumerate(prescription.items, start=1):
            write_wrapped(f"Medication {index}", bold=True)
            write_wrapped(f"Drug: {item.drug_name}")
            write_wrapped(f"Dosage: {item.dosage}")
            write_wrapped(f"Frequency: {item.frequency}")
            write_wrapped(f"Duration: {item.duration}")
            write_wrapped(f"Instructions: {item.instructions or 'Not provided'}")
            write_wrapped(f"RxNorm Code: {item.rxnorm_code or 'Not provided'}")
            y -= 4

    pdf.save()
    buffer.seek(0)
    return buffer.read()
