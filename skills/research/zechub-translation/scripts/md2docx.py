#!/usr/bin/env python3
"""Turn a ZecHub review kit pair (glossary + menus .md) into one editable .docx.

Usage: md2docx.py <glossary.md> <menus.md> <out.docx> "<Language>" ["<one-line instruction in the language>"]
Tables keep every column (ID included, so answers can be imported back);
the ✅ and Notes cells are shaded yellow for the reviewer.
"""
import re
import sys

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

WIDTHS = {"#": 0.8, "ID": 2.6, "English": 2.8, "Meaning": 7.0, "Occurrences": 1.7,
          "Proposed": 3.0, "Notes": 3.4, "Question": 7.0, "Current": 4.0}


def shade(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def add_inline(par, text, size=None):
    for part in re.split(r"(\*\*[^*]+\*\*|`[^`]+`)", text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            r = par.add_run(part[2:-2]); r.bold = True
        elif part.startswith("`") and part.endswith("`"):
            r = par.add_run(part[1:-1]); r.font.name = "Consolas"
        else:
            r = par.add_run(part)
        if size:
            r.font.size = Pt(size)


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def table(doc, block):
    head = cells(block[0])
    rows = [cells(b) for b in block[2:]]
    t = doc.add_table(rows=1, cols=len(head))
    t.style = "Table Grid"
    answer = {j for j, h in enumerate(head) if h.startswith("✅") or h == "Notes"}
    for j, h in enumerate(head):
        c = t.rows[0].cells[j]; c.text = ""
        r = c.paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(8)
        shade(c, "D9E2F3")
    for row in rows:
        rc = t.add_row().cells
        for j in range(len(head)):
            rc[j].text = ""
            add_inline(rc[j].paragraphs[0], row[j] if j < len(row) else "", size=8)
            if j in answer:
                shade(rc[j], "FFF2CC")
    trPr = t.rows[0]._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader"); el.set(qn("w:val"), "true"); trPr.append(el)
    ws = [WIDTHS.get(h) or (2.8 if h.startswith("✅") else 3.8 if h.startswith("Seen") else 3.5) for h in head]
    k = 26.5 / sum(ws)
    t.autofit = False
    # Word/LibreOffice ignore widths unless set on both columns and cells.
    for j, col in enumerate(t.columns):
        col.width = Cm(ws[j] * k)
    for row in t.rows:
        for j, c in enumerate(row.cells):
            c.width = Cm(ws[j] * k)
    doc.add_paragraph()


def render(doc, md_path):
    lines = open(md_path, encoding="utf-8").read().split("\n")
    i = 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("|"):
            block = []
            while i < len(lines) and lines[i].startswith("|"):
                block.append(lines[i]); i += 1
            table(doc, block)
            continue
        if ln.startswith("## "):
            doc.add_heading(ln[3:], level=1)
        elif ln.startswith("### "):
            doc.add_heading(ln[4:], level=2)
        elif ln.startswith("- "):
            add_inline(doc.add_paragraph(style="List Bullet"), ln[2:])
        elif ln.strip() and not ln.startswith("# "):
            add_inline(doc.add_paragraph(), ln)
        i += 1


def main():
    gl, mn, out, lang = sys.argv[1:5]
    native = sys.argv[5] if len(sys.argv) > 5 else ""
    doc = Document()
    s = doc.sections[0]
    s.orientation = WD_ORIENT.LANDSCAPE
    s.page_width, s.page_height = s.page_height, s.page_width
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(s, side, Cm(1.5))
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(10)
    doc.add_heading(f"ZecHub Translation Quality review: {lang}", level=0)
    add_inline(doc.add_paragraph(),
               "Two parts: **1. Glossary** (terms used in wiki pages) and **2. Menus** (labels of the website menus). "
               "Fill in only the yellow columns (**✅ Confirmed** and **Notes**). Do not change the other columns, "
               "especially **ID**. Send this file back in the bounty chat.")
    if native:
        r = doc.add_paragraph().add_run(native)
        r.italic = True; r.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
    doc.add_page_break(); doc.add_heading("1. Glossary", level=0); render(doc, gl)
    doc.add_page_break(); doc.add_heading("2. Menus", level=0); render(doc, mn)
    doc.save(out)


if __name__ == "__main__":
    main()
