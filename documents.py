
import os
from pathlib import Path

from docx import Document
from pptx import Presentation
from pptx.util import Inches, Pt
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


OUTPUT_DIR = Path("generated_files")
OUTPUT_DIR.mkdir(exist_ok=True)


def safe_title(title):
    title = str(title or "AI_914_document")
    for char in '\\/:*?"<>|':
        title = title.replace(char, "")
    return title.strip().replace(" ", "_")[:60] or "AI_914_document"


def find_unicode_font():
    possible_fonts = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
        "C:/Windows/Fonts/arial.ttf",
    ]

    for font_path in possible_fonts:
        if os.path.exists(font_path):
            return font_path

    return None


def create_document(title, content, file_type="docx"):
    title = safe_title(title)
    content = str(content or "")

    if file_type not in ("docx", "pdf", "txt"):
        raise ValueError("Неподдерживаемый формат.")

    path = OUTPUT_DIR / f"{title}.{file_type}"

    if file_type == "txt":
        path.write_text(content, encoding="utf-8")

    elif file_type == "docx":
        document = Document()
        document.add_heading(title.replace("_", " "), 0)

        for paragraph in content.split("\n"):
            document.add_paragraph(paragraph)

        document.save(path)

    elif file_type == "pdf":
        font_path = find_unicode_font()

        if not font_path:
            raise RuntimeError(
                "Для PDF с русским текстом нужен шрифт DejaVu Sans."
            )

        pdfmetrics.registerFont(
            TTFont("AI914Font", font_path)
        )

        pdf = canvas.Canvas(str(path), pagesize=A4)
        width, height = A4
        x = 50
        y = height - 50

        pdf.setFont("AI914Font", 16)
        pdf.drawString(x, y, title.replace("_", " ")[:70])
        y -= 35

        pdf.setFont("AI914Font", 11)

        for line in content.splitlines():
            words = line.split()
            current_line = ""

            for word in words:
                candidate = (
                    current_line + " " + word
                ).strip()

                if pdf.stringWidth(
                    candidate,
                    "AI914Font",
                    11
                ) > width - 100:
                    pdf.drawString(x, y, current_line)
                    y -= 17
                    current_line = word
                else:
                    current_line = candidate

                if y < 50:
                    pdf.showPage()
                    pdf.setFont("AI914Font", 11)
                    y = height - 50

            if current_line:
                pdf.drawString(x, y, current_line)
                y -= 17

            if y < 50:
                pdf.showPage()
                pdf.setFont("AI914Font", 11)
                y = height - 50

        pdf.save()

    return str(path)


def create_presentation(title, slides):
    title = safe_title(title)
    presentation = Presentation()

    for index, slide_data in enumerate(slides):
        slide = presentation.slides.add_slide(
            presentation.slide_layouts[1]
        )

        slide_title = slide_data.get(
            "title",
            f"Слайд {index + 1}"
        )

        slide_content = slide_data.get(
            "content",
            ""
        )

        slide.shapes.title.text = str(slide_title)

        body = slide.placeholders[1]
        body.text = str(slide_content)

        for paragraph in body.text_frame.paragraphs:
            for run in paragraph.runs:
                run.font.size = Pt(20)

    path = OUTPUT_DIR / f"{title}.pptx"
    presentation.save(path)

    return str(path)
