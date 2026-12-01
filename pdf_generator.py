from io import BytesIO

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer


def generate_pdf(title: str, content: str) -> bytes:
    output = BytesIO()
    document = SimpleDocTemplate(output, pagesize=A4, title=title)
    styles = getSampleStyleSheet()
    story = [
        Paragraph(title.replace("&", "&amp;"), styles["Title"]),
        Spacer(1, 12),
    ]
    for block in content.split("\n"):
        text = block.strip()
        if text:
            text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            story.append(Paragraph(text, styles["BodyText"]))
            story.append(Spacer(1, 4))
    document.build(story)
    return output.getvalue()
