from pathlib import Path
from docx import Document
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

def make_txt(text, path="answer.txt"):
    Path(path).write_text(text, encoding="utf-8")
    return path

def make_docx(text, path="answer.docx"):
    doc = Document()
    for line in text.splitlines() or [""]:
        doc.add_paragraph(line)
    doc.save(path)
    return path

def make_pdf(text, path="answer.pdf"):
    font_path = Path(__file__).with_name("DejaVuSans.ttf")
    if font_path.exists():
        try:
            pdfmetrics.registerFont(TTFont("DejaVu", str(font_path)))
            body = ParagraphStyle("CyrillicBody", parent=getSampleStyleSheet()["BodyText"],
                                  fontName="DejaVu", leading=15)
        except Exception:
            body = getSampleStyleSheet()["BodyText"]
    else:
        body = getSampleStyleSheet()["BodyText"]
    story = []
    for line in text.splitlines() or [""]:
        safe = (line.replace("&", "&amp;").replace("<", "&lt;")
                    .replace(">", "&gt;")) or " "
        story.append(Paragraph(safe, body))
        story.append(Spacer(1, 6))
    SimpleDocTemplate(path, pagesize=A4).build(story)
    return path
