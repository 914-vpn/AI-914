
import os
from io import BytesIO

from docx import Document
from pptx import Presentation
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


OUTPUT_DIR = "generated_files"


def prepare_directory():
    os.makedirs(OUTPUT_DIR, exist_ok=True)


def create_txt(title, content):
    prepare_directory()

    path = os.path.join(OUTPUT_DIR, f"{title}.txt")

    with open(path, "w", encoding="utf-8") as file:
        file.write(content)

    return path


def create_docx(title, content):
    prepare_directory()

    document = Document()
    document.add_heading(title, level=1)

    for paragraph in content.split("\n"):
        document.add_paragraph(paragraph)

    path = os.path.join(OUTPUT_DIR, f"{title}.docx")
    document.save(path)

    return path


def create_pdf(title, content):
    prepare_directory()

    path = os.path.join(OUTPUT_DIR, f"{title}.pdf")

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)

    width, height = A4
    y = height - 60

    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(50, y, title[:70])

    y -= 35
    pdf.setFont("Helvetica", 11)

    for line in content.split("\n"):
        if y < 50:
            pdf.showPage()
            pdf.setFont("Helvetica", 11)
            y = height - 50

        pdf.drawString(50, y, line[:100])
        y -= 18

    pdf.save()

    with open(path, "wb") as file:
        file.write(buffer.getvalue())

    return path


def create_presentation(title, slides):
    prepare_directory()

    presentation = Presentation()

    for index, slide_data in enumerate(slides):
        layout = presentation.slide_layouts[1]
        slide = presentation.slides.add_slide(layout)

        slide.shapes.title.text = slide_data.get(
            "title",
            f"Слайд {index + 1}",
        )

        body = slide.placeholders[1]
        body.text = slide_data.get("content", "")

    path = os.path.join(OUTPUT_DIR, f"{title}.pptx")
    presentation.save(path)

    return path


def create_document(title, content, file_type="docx"):
    if file_type == "txt":
        return create_txt(title, content)

    if file_type == "pdf":
        return create_pdf(title, content)

    return create_docx(title, content)
