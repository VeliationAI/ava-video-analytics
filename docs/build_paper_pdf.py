"""Render docs/research-paper.md to a printable PDF."""

import re
from pathlib import Path

from fpdf import FPDF
from fpdf.enums import TableBordersLayout, XPos, YPos
from fpdf.fonts import FontFace

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "research-paper.md"
OUT = ROOT / "research-paper.pdf"
FONTS = Path(r"C:\Windows\Fonts")


class Paper(FPDF):
    def footer(self):
        self.set_y(-14)
        self.set_font("Body", size=9)
        self.set_text_color(90, 90, 90)
        self.cell(0, 8, f"{self.page_no()}", align="C")
        self.set_text_color(0, 0, 0)


def ensure(pdf, height):
    if pdf.get_y() + height > pdf.page_break_trigger:
        pdf.add_page()


def write_md(pdf, text, size=11, height=5.6):
    text = re.sub(r"`([^`]+)`", lambda match: match.group(1).replace("*", "×"), text)
    pdf.set_font("Body", size=size)
    pdf.set_x(pdf.l_margin)
    pdf.multi_cell(pdf.epw, height, text, markdown=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT)


def parse_table(lines):
    rows = []
    aligns = []
    for index, line in enumerate(lines):
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if index == 1 and all(re.fullmatch(r":?-{3,}:?", cell.replace(" ", "")) for cell in cells):
            for cell in cells:
                token = cell.replace(" ", "")
                if token.startswith(":") and token.endswith(":"):
                    aligns.append("CENTER")
                elif token.endswith(":"):
                    aligns.append("RIGHT")
                else:
                    aligns.append("LEFT")
            continue
        rows.append(cells)
    return rows, aligns


def draw_table(pdf, lines):
    rows, aligns = parse_table(lines)
    for row in rows:
        for i, cell in enumerate(row):
            if cell == "Labels (thousands)":
                row[i] = "000s"
    cols = max(len(row) for row in rows)
    size = 8 if cols <= 8 else 7
    line_height = 4.6 if cols <= 8 else 4.0
    ensure(pdf, line_height * (len(rows) + 1) + 4)
    pdf.set_font("Body", size=size)
    pdf.ln(1)
    with pdf.table(
        width=pdf.epw,
        col_widths=((2.2,) + (1,) * (cols - 1)) if cols >= 12 else (1,) * cols,
        line_height=line_height,
        text_align=tuple(aligns or ("LEFT",) * cols),
        borders_layout=TableBordersLayout.ALL,
        first_row_as_headings=True,
        headings_style=FontFace(emphasis="BOLD", fill_color=(232, 232, 232)),
    ) as table:
        for row in rows:
            padded = row + [""] * (cols - len(row))
            table.row(padded)
    pdf.ln(2)
    pdf.set_font("Body", size=11)


def build():
    pdf = Paper(format="A4")
    pdf.set_auto_page_break(auto=True, margin=16)
    pdf.set_margins(18, 16, 18)
    for style, filename in (("", "times.ttf"), ("B", "timesbd.ttf"), ("I", "timesi.ttf"), ("BI", "timesbi.ttf")):
        pdf.add_font("Body", style, str(FONTS / filename))
    pdf.add_font("Mono", "", str(FONTS / "cour.ttf"))
    pdf.add_page()

    lines = SRC.read_text(encoding="utf-8").splitlines()
    index = 0
    while index < len(lines):
        line = lines[index]
        if not line.strip():
            index += 1
            continue
        if line.startswith("|"):
            block = []
            while index < len(lines) and lines[index].startswith("|"):
                block.append(lines[index])
                index += 1
            draw_table(pdf, block)
            continue
        if line.startswith("# "):
            ensure(pdf, 28)
            pdf.set_font("Body", "B", 18)
            pdf.multi_cell(pdf.epw, 8, line[2:].strip(), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
            pdf.ln(1)
        elif line.startswith("## "):
            ensure(pdf, 16)
            pdf.ln(3)
            pdf.set_font("Body", "B", 13)
            pdf.multi_cell(pdf.epw, 6.5, line[3:].strip(), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
            pdf.ln(1)
        elif line.startswith("### "):
            ensure(pdf, 12)
            pdf.ln(2)
            pdf.set_font("Body", "B", 11.5)
            pdf.multi_cell(pdf.epw, 6, line[4:].strip(), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
            pdf.ln(0.5)
        elif line.startswith("- "):
            write_md(pdf, "- " + line[2:].strip(), size=11, height=5.4)
        elif re.match(r"\d+\. ", line):
            write_md(pdf, line.strip(), size=11, height=5.4)
        else:
            paragraph = [line]
            index += 1
            while index < len(lines) and lines[index].strip() and not lines[index].startswith(("#", "|", "- ")) and not re.match(r"\d+\. ", lines[index]):
                paragraph.append(lines[index])
                index += 1
            pieces = []
            for piece in paragraph:
                hard_break = piece.endswith("  ")
                pieces.append(piece.strip())
                if hard_break:
                    pieces.append("\n")
            text = ""
            for piece in pieces:
                if piece == "\n":
                    text += "\n"
                elif text and not text.endswith("\n"):
                    text += " " + piece
                else:
                    text += piece
            write_md(pdf, text)
            pdf.ln(1.2)
            continue
        index += 1

    pdf.output(str(OUT))
    print(OUT, OUT.stat().st_size)


if __name__ == "__main__":
    build()
