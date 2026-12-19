"""Build the four-page report from editable Markdown (small supported subset).

Run: uv run --no-project --with reportlab==4.4.9 python report/build_report.py
"""

import re
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parent
styles = getSampleStyleSheet()
styles.add(
    ParagraphStyle(
        "Body",
        fontName="Helvetica",
        fontSize=9.5,
        leading=13,
        spaceAfter=7,
        alignment=TA_LEFT,
    )
)
styles.add(
    ParagraphStyle(
        "CodeBlock", fontName="Courier", fontSize=7, leading=10, spaceAfter=8
    )
)
styles.add(
    ParagraphStyle(
        "MatrixBlock", fontName="Courier", fontSize=10, leading=14, spaceAfter=8
    )
)
styles["Heading1"].fontSize = 20
styles["Heading1"].leading = 24
styles["Heading2"].fontSize = 12
styles["Heading2"].leading = 15
styles["Heading2"].spaceBefore = 7
styles["Heading2"].spaceAfter = 6


def inline(text: str) -> str:
    text = escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"\^\{([^{}]+)\}", r"<super>\1</super>", text)
    return re.sub(r"_\{([^{}]+)\}", r"<sub>\1</sub>", text)


def build() -> None:
    lines = (ROOT / "report.md").read_text().splitlines()
    story = []
    index = 0
    while index < len(lines):
        line = lines[index]
        if not line:
            index += 1
            continue
        if line == "<!-- pagebreak -->":
            story.append(PageBreak())
        elif line.startswith("# "):
            story.append(Paragraph(inline(line[2:]), styles["Heading1"]))
        elif line.startswith("## "):
            story.append(Paragraph(inline(line[3:]), styles["Heading2"]))
        elif line.startswith("```"):
            block = []
            index += 1
            while index < len(lines) and not lines[index].startswith("```"):
                # Wrap CLI commands at option boundaries for printable width.
                value = lines[index]
                if len(value) > 90 and " --" in value:
                    prefix, option = value.rsplit(" --", 1)
                    block.extend([prefix + " " + chr(92), "  --" + option])
                else:
                    block.append(value)
                index += 1
            style = (
                "MatrixBlock"
                if block and block[0].lstrip().startswith("[")
                else "CodeBlock"
            )
            story.append(Preformatted("\n".join(block), styles[style]))
        elif line.startswith("| "):
            cells = []
            while index < len(lines) and lines[index].startswith("| "):
                if not lines[index].startswith("| ---"):
                    cells.append(
                        [
                            Paragraph(inline(cell.strip()), styles["Body"])
                            for cell in lines[index].strip("|").split("|")
                        ]
                    )
                index += 1
            table = Table(cells, colWidths=[150, 90, 110, 130], hAlign="LEFT")
            table.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8eef5")),
                        ("LINEBELOW", (0, 0), (-1, 0), 0.7, colors.HexColor("#4a6580")),
                        ("VALIGN", (0, 0), (-1, -1), "TOP"),
                        ("TOPPADDING", (0, 0), (-1, -1), 3),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
                    ]
                )
            )
            story.extend([table, Spacer(1, 8)])
            continue
        elif line.startswith("!["):
            image_path = line.split("](", 1)[1].rstrip(")")
            story.append(Image(str(ROOT / image_path), width=370, height=222))
            caption = line[2:].split("]", 1)[0]
            story.append(Paragraph(inline(caption), styles["Body"]))
        else:
            story.append(Paragraph(inline(line), styles["Body"]))
        index += 1

    def footer(canvas, document):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#526477"))
        canvas.drawString(18 * mm, 12 * mm, "CS930 | CHAMP experiment | Review draft")
        canvas.drawRightString(A4[0] - 18 * mm, 12 * mm, str(document.page))
        canvas.restoreState()

    document = SimpleDocTemplate(
        str(ROOT / "report.pdf"),
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=15 * mm,
        bottomMargin=18 * mm,
        title="CHAMP commuting-palindrome experiment",
        author="CS930 contributor; AI-assisted review draft",
    )
    document.build(story, onFirstPage=footer, onLaterPages=footer)


if __name__ == "__main__":
    build()
