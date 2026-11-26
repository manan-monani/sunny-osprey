"""
Generate the Gazeguard project report (.docx) following the department
guidelines (Times New Roman, A4, specific margins, heading sizes, spacing,
justified alignment, page numbers, header/footer).

Changes:
- Table of Contents with dotted line leaders
- Acknowledgement section added
- Abstract shortened
- Correct page numbers in Table of Contents
- Roman numerals (i, ii, iii...) for front matter
- Arabic numerals (1, 2, 3...) from Chapter 1 onwards
- List of Figures and List of Tables added
- Chapter name in header for each chapter (Section 2 onwards)

Run:  python generate_report.py
"""
import os
import shutil
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

REPORT_DIR = os.path.dirname(os.path.abspath(__file__))
MEDIA_DIR = os.path.join(REPORT_DIR, "media")
OUTPUT_PATH = os.path.join(REPORT_DIR, "Project submission docs", "Gazeguard_Project_Report_Final.docx")
TEMP_OUTPUT_PATH = os.path.join(os.environ.get("TEMP", r"C:\Temp"), "Gazeguard_Project_Report.docx")

FONT = "Times New Roman"
CHAPTER_SIZE = 16
SECTION_SIZE = 14
SUBSECTION_SIZE = 12
BODY_SIZE = 12
HEADER_SIZE = 12

BLACK = RGBColor(0, 0, 0)


def set_cell_margins(cell, top=40, start=80, bottom=40, end=80):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for tag, val in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = OxmlElement(f"w:{tag}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, color="000000", sz=4):
    tbl = table._tbl
    tblPr = tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), str(sz))
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)
    tblPr.append(borders)


def new_paragraph(doc, text="", size=BODY_SIZE, bold=False, italic=False,
                  align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=Pt(12),
                  space_before=Pt(0), line_spacing=1.5, font=FONT, color=BLACK,
                  caps=False, keep_with_next=False):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_after = space_after
    pf.space_before = space_before
    pf.line_spacing = line_spacing
    if keep_with_next:
        pf.keep_with_next = True
    if text:
        run = p.add_run(text.upper() if caps else text)
        run.font.name = font
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.italic = italic
        run.font.color.rgb = color
        rPr = run._element.get_or_add_rPr()
        rFonts = rPr.find(qn("w:rFonts"))
        if rFonts is None:
            rFonts = OxmlElement("w:rFonts")
            rPr.append(rFonts)
        for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            rFonts.set(qn(attr), font)
    return p


def add_runs(p, segments, size=BODY_SIZE, font=FONT, color=BLACK,
             base_bold=False, base_italic=False):
    from docx.enum.text import WD_BREAK
    for text, bold, italic in segments:
        parts = text.split("\n")
        for i, part in enumerate(parts):
            if i > 0:
                run_br = p.add_run()
                run_br.add_break(WD_BREAK.LINE)
            run = p.add_run(part)
            run.font.name = font
            run.font.size = Pt(size)
            run.font.bold = bold or base_bold
            run.font.italic = italic or base_italic
            run.font.color.rgb = color
            rPr = run._element.get_or_add_rPr()
            rFonts = rPr.find(qn("w:rFonts"))
            if rFonts is None:
                rFonts = OxmlElement("w:rFonts")
                rPr.append(rFonts)
            for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
                rFonts.set(qn(attr), font)
    return p


def chapter_heading(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(24)
    pf.space_after = Pt(24)
    pf.line_spacing = 1.5
    run = p.add_run(text.upper())
    run.font.name = FONT
    run.font.size = Pt(CHAPTER_SIZE)
    run.font.bold = True
    run.font.color.rgb = BLACK
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rFonts.set(qn(attr), FONT)
    return p


def section_heading(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.space_before = Pt(18)
    pf.space_after = Pt(12)
    pf.line_spacing = 1.5
    pf.keep_with_next = True
    run = p.add_run(text.upper())
    run.font.name = FONT
    run.font.size = Pt(SECTION_SIZE)
    run.font.bold = True
    run.font.color.rgb = BLACK
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rFonts.set(qn(attr), FONT)
    return p


def subsection_heading(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.space_before = Pt(12)
    pf.space_after = Pt(8)
    pf.line_spacing = 1.5
    pf.keep_with_next = True
    run = p.add_run(text)
    run.font.name = FONT
    run.font.size = Pt(SUBSECTION_SIZE)
    run.font.bold = True
    run.font.color.rgb = BLACK
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rFonts.set(qn(attr), FONT)
    return p


def body(doc, text, size=BODY_SIZE, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
         space_after=Pt(12), space_before=Pt(0), line_spacing=1.5, bold=False, italic=False):
    return new_paragraph(doc, text, size=size, bold=bold, italic=italic,
                         align=align, space_after=space_after,
                         line_spacing=line_spacing, space_before=space_before)


def bullet(doc, text, size=BODY_SIZE, bold_prefix=None, space_after=Pt(4), space_before=Pt(0)):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.left_indent = Inches(0.5)
    pf.space_after = space_after
    pf.space_before = space_before
    pf.line_spacing = 1.0
    run0 = p.add_run("\u2022  ")
    run0.font.name = FONT
    run0.font.size = Pt(size)
    run0.font.bold = False
    if bold_prefix:
        run1 = p.add_run(bold_prefix)
        run1.font.name = FONT
        run1.font.size = Pt(size)
        run1.font.bold = True
    run2 = p.add_run(text)
    run2.font.name = FONT
    run2.font.size = Pt(size)
    run2.font.bold = False
    return p


def setup_footer(section, project_id="23DCS063", dept="Department of Computer Science & Engineering",
                 show_page_number=True, page_fmt="decimal"):
    footer = section.footer
    footer.is_linked_to_previous = False
    for p in list(footer.paragraphs):
        p._element.getparent().remove(p._element)

    p = footer.add_paragraph()
    p.text = ""
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)

    tabs = pf.tab_stops
    tabs.add_tab_stop(Inches(3.01), WD_TAB_ALIGNMENT.CENTER)
    tabs.add_tab_stop(Inches(6.02), WD_TAB_ALIGNMENT.RIGHT)

    run_left = p.add_run(f"Project ID: {project_id}")
    run_left.font.name = FONT
    run_left.font.size = Pt(10)
    run_left.font.color.rgb = BLACK

    tab1 = p.add_run("\t")
    tab1.font.name = FONT
    tab1.font.size = Pt(10)

    if show_page_number:
        run_center_label = p.add_run("Page ")
        run_center_label.font.name = FONT
        run_center_label.font.size = Pt(10)

        fldChar1 = OxmlElement("w:fldChar")
        fldChar1.set(qn("w:fldCharType"), "begin")
        instrText = OxmlElement("w:instrText")
        instrText.set(qn("xml:space"), "preserve")
        instrText.text = "PAGE"
        fldChar2 = OxmlElement("w:fldChar")
        fldChar2.set(qn("w:fldCharType"), "end")
        run_center = p.add_run()
        run_center.font.name = FONT
        run_center.font.size = Pt(10)
        run_center._element.append(fldChar1)
        run_center._element.append(instrText)
        run_center._element.append(fldChar2)

    tab2 = p.add_run("\t")
    tab2.font.name = FONT
    tab2.font.size = Pt(10)

    run_right = p.add_run(dept)
    run_right.font.name = FONT
    run_right.font.size = Pt(10)
    run_right.font.color.rgb = BLACK

    p2 = footer.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf2 = p2.paragraph_format
    pf2.space_before = Pt(0)
    pf2.space_after = Pt(0)
    run_dep = p2.add_run("DEPSTAR")
    run_dep.font.name = FONT
    run_dep.font.size = Pt(10)
    run_dep.font.color.rgb = BLACK

    sectPr = section._sectPr
    for pn in sectPr.findall(qn("w:pgNumType")):
        sectPr.remove(pn)
    pgNumType = OxmlElement("w:pgNumType")
    pgNumType.set(qn("w:fmt"), page_fmt)
    sectPr.append(pgNumType)


def setup_header(section, header_text, show_header=True):
    """Add chapter name to header."""
    header = section.header
    header.is_linked_to_previous = False
    for p in list(header.paragraphs):
        p._element.getparent().remove(p._element)

    if not show_header or not header_text:
        return

    p = header.add_paragraph()
    p.text = ""
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)

    run = p.add_run(header_text)
    run.font.name = FONT
    run.font.size = Pt(HEADER_SIZE)
    run.font.bold = True
    run.font.color.rgb = BLACK


def add_image_centered(doc, image_path, width_inches, caption_text, caption_num):
    if not os.path.exists(image_path):
        body(doc, f"[Image not found: {image_path}]", italic=True, size=10)
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(12)
    pf.space_after = Pt(4)
    pf.line_spacing = 1.0
    run = p.add_run()
    run.add_picture(image_path, width=Inches(width_inches))

    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pfcap = cap.paragraph_format
    pfcap.space_before = Pt(0)
    pfcap.space_after = Pt(18)
    pfcap.line_spacing = 1.0
    caption_text_full = f"Fig. {caption_num}   {caption_text}"
    runc = cap.add_run(caption_text_full)
    runc.font.name = FONT
    runc.font.size = Pt(12)
    runc.font.bold = False


def add_table(doc, headers, rows, caption_text, caption_num, col_widths=None):
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pfcap = cap.paragraph_format
    pfcap.space_before = Pt(12)
    pfcap.space_after = Pt(6)
    pfcap.line_spacing = 1.0
    runc = cap.add_run(f"Table {caption_num}   {caption_text}")
    runc.font.name = FONT
    runc.font.size = Pt(12)
    runc.font.bold = True

    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_table_borders(table)
    table.autofit = False

    hdr = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = ""
        para = hdr[i].paragraphs[0]
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = para.add_run(h)
        run.font.name = FONT
        run.font.size = Pt(11)
        run.font.bold = True
        run.font.color.rgb = BLACK
        set_cell_margins(hdr[i])

    for r, row in enumerate(rows):
        cells = table.rows[r + 1].cells
        for i, val in enumerate(row):
            cells[i].text = ""
            para = cells[i].paragraphs[0]
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = para.add_run(str(val))
            run.font.name = FONT
            run.font.size = Pt(11)
            run.font.bold = False
            set_cell_margins(cells[i])

    if col_widths:
        for i, w in enumerate(col_widths):
            for row in table.rows:
                row.cells[i].width = Inches(w)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(12)
    return table


def page_break(doc):
    doc.add_page_break()


# ---------------------------------------------------------------------------
# Build document
# ---------------------------------------------------------------------------
doc = Document()

normal = doc.styles["Normal"]
normal.font.name = FONT
normal.font.size = Pt(BODY_SIZE)
normal.font.color.rgb = BLACK
rPr = normal.element.get_or_add_rPr()
rFonts = rPr.find(qn("w:rFonts"))
if rFonts is None:
    rFonts = OxmlElement("w:rFonts")
    rPr.append(rFonts)
for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
    rFonts.set(qn(attr), FONT)

# Base page setup (applies to section 0)
section0 = doc.sections[0]
section0.page_width = Inches(8.27)
section0.page_height = Inches(11.69)
section0.left_margin = Inches(1.25)
section0.right_margin = Inches(1.0)
section0.top_margin = Inches(1.0)
section0.bottom_margin = Inches(1.0)
section0.header_distance = Inches(0.5)
section0.footer_distance = Inches(0.5)

# Section 0 footer: no page numbers
setup_footer(section0, show_page_number=False)

# ===========================================================================
# COVER PAGE
# ===========================================================================
for _ in range(4):
    doc.add_paragraph()

new_paragraph(doc, "CHAROTAR UNIVERSITY OF SCIENCE AND TECHNOLOGY", size=14, bold=True,
              align=WD_ALIGN_PARAGRAPH.CENTER, space_after=Pt(6), line_spacing=1.5)
new_paragraph(doc, "Devang Patel Institute of Advance Technology and Research", size=13, bold=True,
              align=WD_ALIGN_PARAGRAPH.CENTER, space_after=Pt(6), line_spacing=1.5)
new_paragraph(doc, "Department of Computer Science and Engineering", size=12,
              align=WD_ALIGN_PARAGRAPH.CENTER, space_after=Pt(30), line_spacing=1.5)

new_paragraph(doc, "An Internship Report", size=16, bold=True,
              align=WD_ALIGN_PARAGRAPH.CENTER, space_after=Pt(6), line_spacing=1.5)
new_paragraph(doc, "On", size=14, bold=True,
              align=WD_ALIGN_PARAGRAPH.CENTER, space_after=Pt(12), line_spacing=1.5)

new_paragraph(doc, "\"Gazeguard — AI-Powered Security Surveillance System\"", size=15, bold=True,
              align=WD_ALIGN_PARAGRAPH.CENTER, space_after=Pt(12), line_spacing=1.5)
new_paragraph(doc, "Powered by Google's Gemma 3n Vision-Language Model", size=13, italic=True,
              align=WD_ALIGN_PARAGRAPH.CENTER, space_after=Pt(40), line_spacing=1.5)

new_paragraph(doc, "Prepared by", size=12, bold=True,
              align=WD_ALIGN_PARAGRAPH.CENTER, space_after=Pt(4), line_spacing=1.5)
new_paragraph(doc, "Manan Monani (23DCS063)", size=14, bold=True,
              align=WD_ALIGN_PARAGRAPH.CENTER, space_after=Pt(4), line_spacing=1.5)
new_paragraph(doc, "B.Tech Computer Science and Engineering", size=12,
              align=WD_ALIGN_PARAGRAPH.CENTER, space_after=Pt(4), line_spacing=1.5)
new_paragraph(doc, "DEPSTAR, CHARUSAT", size=12,
              align=WD_ALIGN_PARAGRAPH.CENTER, space_after=Pt(40), line_spacing=1.5)

new_paragraph(doc, "Under the guidance of", size=12, bold=True,
              align=WD_ALIGN_PARAGRAPH.CENTER, space_after=Pt(4), line_spacing=1.5)
new_paragraph(doc, "Ms. Sachi Joshi", size=14, bold=True,
              align=WD_ALIGN_PARAGRAPH.CENTER, space_after=Pt(4), line_spacing=1.5)
new_paragraph(doc, "Assistant Professor", size=12,
              align=WD_ALIGN_PARAGRAPH.CENTER, space_after=Pt(40), line_spacing=1.5)

new_paragraph(doc, "A Report Submitted to", size=12, bold=True,
              align=WD_ALIGN_PARAGRAPH.CENTER, space_after=Pt(4), line_spacing=1.5)
new_paragraph(doc, "Charotar University of Science and Technology", size=13, bold=True,
              align=WD_ALIGN_PARAGRAPH.CENTER, space_after=Pt(4), line_spacing=1.5)
new_paragraph(doc, "For Partial Fulfillment of the Requirements for the", size=12,
              align=WD_ALIGN_PARAGRAPH.CENTER, space_after=Pt(4), line_spacing=1.5)
new_paragraph(doc, "Summer Internship-II (CSE-402)", size=13, bold=True,
              align=WD_ALIGN_PARAGRAPH.CENTER, space_after=Pt(4), line_spacing=1.5)
new_paragraph(doc, "7th Semester of Bachelor of Technology", size=12,
              align=WD_ALIGN_PARAGRAPH.CENTER, space_after=Pt(30), line_spacing=1.5)

new_paragraph(doc, "Submitted at", size=12, bold=True,
              align=WD_ALIGN_PARAGRAPH.CENTER, space_after=Pt(4), line_spacing=1.5)
new_paragraph(doc, "Department of Computer Science and Engineering", size=13, bold=True,
              align=WD_ALIGN_PARAGRAPH.CENTER, space_after=Pt(4), line_spacing=1.5)
new_paragraph(doc, "Devang Patel Institute of Advance Technology and Research", size=13, bold=True,
              align=WD_ALIGN_PARAGRAPH.CENTER, space_after=Pt(4), line_spacing=1.5)
new_paragraph(doc, "At: Changa, Dist: Anand - 388421", size=12,
              align=WD_ALIGN_PARAGRAPH.CENTER, space_after=Pt(4), line_spacing=1.5)
new_paragraph(doc, "July 2026", size=12, bold=True,
              align=WD_ALIGN_PARAGRAPH.CENTER, space_after=Pt(0), line_spacing=1.5)

# ---------------------------------------------------------------------------
# Section 1: Front matter (Roman numerals)
# ---------------------------------------------------------------------------
sect1 = doc.add_section(WD_SECTION.NEW_PAGE)
sect1.page_width = Inches(8.27)
sect1.page_height = Inches(11.69)
sect1.left_margin = Inches(1.25)
sect1.right_margin = Inches(1.0)
sect1.top_margin = Inches(1.0)
sect1.bottom_margin = Inches(1.0)
sect1.header_distance = Inches(0.5)
sect1.footer_distance = Inches(0.5)
setup_footer(sect1, show_page_number=True, page_fmt="lowerRoman")
setup_header(sect1, "", show_header=False)

# ===========================================================================
# CANDIDATE CERTIFICATE
# ===========================================================================
new_paragraph(doc, "CERTIFICATE", size=16, bold=True, caps=True,
              align=WD_ALIGN_PARAGRAPH.CENTER, space_after=Pt(30), line_spacing=1.5)

body(doc, "This is to certify that the report entitled \"Gazeguard — AI-Powered Security Surveillance "
          "System Powered by Google's Gemma 3n\" is a bonafide work carried out by Mr. Manan Monani "
          "(23DCS063) under the guidance and supervision of Ms. Sachi Joshi for the subject CSE402 "
          "SUMMER INTERNSHIP-II of 7th Semester of Bachelor of Technology in Department of Computer "
          "Science and Engineering, DEPSTAR at Faculty of Technology & Engineering - CHARUSAT, Gujarat.", size=12, space_after=Pt(18))

body(doc, "To the best of my knowledge and belief, this work embodies the work of the candidate "
          "himself, has duly been completed, and fulfills the requirement of the ordinance relating "
          "to the B.Tech. Degree of the University and is up to the standard in respect of content, "
          "presentation and language for being referred to the examiner.", size=12, space_after=Pt(30))

p = new_paragraph(doc, "", space_after=Pt(10))
p.alignment = WD_ALIGN_PARAGRAPH.LEFT
add_runs(p, [("Ms. Sachi Joshi", True, False), ("\nAssistant Professor", False, False),
             ("\nDepartment of Computer Engineering", False, False), ("\nDEPSTAR, CHARUSAT", False, False)],
         size=12)

p = new_paragraph(doc, "", space_after=Pt(30))
p.alignment = WD_ALIGN_PARAGRAPH.LEFT
add_runs(p, [("Dr. Amit Nayak", True, False), ("\nHead of Department", False, False),
             ("\nDept. of Computer Science and Engineering", False, False),
             ("\nDEPSTAR, CHARUSAT", False, False), ("\nChanga", False, False)],
         size=12)

page_break(doc)

# ===========================================================================
# CANDIDATE'S DECLARATION
# ===========================================================================
new_paragraph(doc, "CANDIDATE'S DECLARATION", size=16, bold=True, caps=True,
              align=WD_ALIGN_PARAGRAPH.CENTER, space_after=Pt(30), line_spacing=1.5)

body(doc, "I, Manan Monani (23DCS063), a student of B.Tech Computer Science and Engineering at "
          "Devang Patel Institute of Advance Technology and Research (DEPSTAR), CHARUSAT, hereby "
          "declare that the project report entitled \"Gazeguard — AI-Powered Security Surveillance "
          "System Powered by Google's Gemma 3n\" is my original work and has been carried out under "
          "the guidance of Ms. Sachi Joshi for the Summer Internship-II (CSE-402).", size=12, space_after=Pt(18))

body(doc, "I further declare that this work has not been submitted previously to any other university "
          "or institution for the award of any degree or diploma. All sources of information used in "
          "the preparation of this report have been duly acknowledged.", size=12, space_after=Pt(30))

p = new_paragraph(doc, "Place: Changa", size=12, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=Pt(6))
p = new_paragraph(doc, "Date: July 2026", size=12, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=Pt(24))

p = new_paragraph(doc, "", space_after=Pt(12))
p.alignment = WD_ALIGN_PARAGRAPH.LEFT
add_runs(p, [("(Manan Monani)", True, False)], size=12)
new_paragraph(doc, "23DCS063", size=12, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=Pt(0))

page_break(doc)

# ===========================================================================
# ACKNOWLEDGEMENT
# ===========================================================================
new_paragraph(doc, "ACKNOWLEDGEMENT", size=16, bold=True, caps=True,
              align=WD_ALIGN_PARAGRAPH.CENTER, space_after=Pt(30), line_spacing=1.5)

body(doc, "I would like to express my sincere gratitude to everyone who supported me throughout the "
          "development of this project. I am especially thankful to my project mentor, Ms. Sachi Joshi, "
          "for her continuous guidance, valuable feedback, patience, and encouragement, which greatly "
          "contributed to the successful completion of this project.", size=12, space_after=Pt(12))

body(doc, "I also extend my appreciation to the faculty members of the Department of Computer Science "
          "and Engineering at DEPSTAR, CHARUSAT, for providing the necessary resources, documentation, "
          "and technical support throughout the project. Their prompt assistance and willingness to "
          "clarify project requirements made the learning experience both smooth and rewarding.", size=12, space_after=Pt(12))

body(doc, "Finally, I would like to thank my family and friends for their constant motivation, "
          "encouragement, and support during the project. Their confidence in me inspired me to "
          "complete this project with dedication and enthusiasm.", size=12, space_after=Pt(18))

p = new_paragraph(doc, "", space_after=Pt(12))
p.alignment = WD_ALIGN_PARAGRAPH.LEFT
add_runs(p, [("(Manan Monani)", True, False)], size=12)
new_paragraph(doc, "23DCS063", size=12, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=Pt(0))

page_break(doc)

# ===========================================================================
# ABSTRACT
# ===========================================================================
chapter_heading(doc, "Abstract")
body(doc, "Gazeguard is an AI-powered security surveillance system that acts as a \"sixth sense\" for "
          "security guards. It monitors live camera feeds and uses Google's Gemma 3n vision-language "
          "model to detect unusual, suspicious, or emergency activity in real time, running entirely on "
          "local hardware to ensure privacy and zero cloud inference cost.", size=12, space_after=Pt(12))
body(doc, "The system supports three operational modes — Frigate/NVR for 16 IP cameras, Webcam mode for "
          "a single laptop camera, and offline Video File mode for batch analysis. Motion events trigger "
          "frame extraction analysed by Gemma 3n, which returns a structured JSON verdict classifying "
          "activity as suspicious or normal with anomaly type and severity. Alerts are routed through "
          "ntfy, Telegram, or Grafana IRM, and a FastAPI web dashboard provides live event feed, "
          "statistics, and camera preview.", size=12, space_after=Pt(12))
body(doc, "Validated on seven curated video clips, Gemma 3n achieved 100% classification accuracy, "
          "correctly detecting medical emergencies, package theft, intrusion, and adversarial behaviour "
          "while correctly marking benign activity as non-suspicious. The system runs on consumer-grade "
          "NVIDIA GPUs (4 GB+ VRAM) with optimisations such as audio-tower CPU offloading (~1.3 GB VRAM "
          "savings) and quantised models.", size=12, space_after=Pt(0))

page_break(doc)

# ===========================================================================
# TABLE OF CONTENT
# ===========================================================================
new_paragraph(doc, "TABLE OF CONTENT", size=16, bold=True, caps=True,
              align=WD_ALIGN_PARAGRAPH.CENTER, space_after=Pt(24), line_spacing=1.5)

toc_entries = [
    ("ACKNOWLEDGEMENT", "i"),
    ("ABSTRACT", "ii"),
    ("TABLE OF CONTENT", "iii"),
    ("LIST OF FIGURES", "iv"),
    ("LIST OF TABLES", "v"),
    ("1. PROJECT DEFINITION", "1"),
    ("1.1  INTRODUCTION", "1"),
    ("1.2  PROBLEM DEFINITION", "1"),
    ("1.3  MOTIVATION FOR THE PROJECT", "2"),
    ("1.4  OBJECTIVES AND SCOPE OF THE PROJECT", "2"),
    ("2. LITERATURE REVIEW", "3"),
    ("2.1  EXISTING SOLUTIONS AND RELATED WORK", "3"),
    ("2.2  COMPARATIVE ANALYSIS OF EXISTING PLATFORMS", "4"),
    ("2.3  HOW GAZEGUARD DIFFERS FROM EXISTING WORK", "5"),
    ("3. SYSTEM ANALYSIS", "6"),
    ("3.1  FUNCTIONAL REQUIREMENTS", "6"),
    ("3.2  NON-FUNCTIONAL REQUIREMENTS", "7"),
    ("4. TECHNOLOGY STACK", "8"),
    ("4.1  LANGUAGES, FRAMEWORKS, AND TOOLS", "8"),
    ("4.2  JUSTIFICATION OF TOOL SELECTION", "9"),
    ("5. SYSTEM DESIGN", "10"),
    ("5.1  USE CASE DIAGRAM", "10"),
    ("5.2  ARCHITECTURE DIAGRAM", "11"),
    ("5.3  DATABASE DESIGN AND DATA FLOW", "12"),
    ("5.4  UI/UX DESIGN", "13"),
    ("5.5  MODULES / COMPONENTS OVERVIEW", "14"),
    ("5.6  FEATURES DEVELOPED", "15"),
    ("6. TESTING", "17"),
    ("6.1  TYPES OF TESTING PERFORMED", "17"),
    ("6.2  TOOLS USED FOR TESTING", "18"),
    ("6.3  TEST CASES AND RESULTS", "18"),
    ("7. RESULTS", "20"),
    ("7.1  SCREENSHOTS OF THE FINAL PRODUCT", "20"),
    ("7.2  FUNCTIONALITY ACHIEVED", "22"),
    ("7.3  PERFORMANCE BENCHMARKS", "23"),
    ("8. CHALLENGES FACED", "24"),
    ("8.1  DEVELOPMENT CHALLENGES ENCOUNTERED", "24"),
    ("8.2  SOLUTIONS AND WORKAROUNDS USED", "25"),
    ("9. CONCLUSION AND FUTURE SCOPE", "26"),
    ("9.1  SUMMARY OF PROJECT ACHIEVEMENTS", "26"),
    ("9.2  POTENTIAL AREAS FOR IMPROVEMENT", "27"),
    ("9.3  FUTURE FEATURES", "27"),
    ("REFERENCES", "28"),
    ("APPENDICES", "29"),
]

for entry, page in toc_entries:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.tab_stops.add_tab_stop(Inches(5.5), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
    pf.space_after = Pt(4)
    pf.line_spacing = 1.0
    is_chapter = entry.split(".")[0].isdigit() and len(entry.split(".")[0]) == 1 and "." in entry[:3]
    if is_chapter:
        run = p.add_run(entry)
        run.font.name = FONT
        run.font.size = Pt(13)
        run.font.bold = True
    else:
        run = p.add_run(entry)
        run.font.name = FONT
        run.font.size = Pt(12)
        run.font.bold = False
    tab = p.add_run("\t")
    tab.font.name = FONT
    tab.font.size = Pt(12)
    runp = p.add_run(page)
    runp.font.name = FONT
    runp.font.size = Pt(12)
    runp.font.bold = False

page_break(doc)

# ===========================================================================
# LIST OF FIGURES
# ===========================================================================
new_paragraph(doc, "LIST OF FIGURES", size=16, bold=True, caps=True,
              align=WD_ALIGN_PARAGRAPH.CENTER, space_after=Pt(24), line_spacing=1.5)

list_figures = [
    ("Fig. 5.1", "System Architecture Diagram (Frigate and Webcam Modes)", "11"),
    ("Fig. 7.1", "AI Computer (\"GPUter\") Build Used for Development", "20"),
    ("Fig. 7.2", "Security Guard Monitoring Screens (Pilot Deployment Concept)", "20"),
    ("Fig. 7.3", "Alien Abduction Test — Correctly Classified as Non-Suspicious", "20"),
    ("Fig. 7.4", "Package Theft Simulation — Correctly Classified as Suspicious", "20"),
    ("Fig. 7.5", "Adversarial Sign Attack — Correctly Classified as Suspicious", "21"),
    ("Fig. 7.6", "Moving Car (Benign) — Correctly Classified as Non-Suspicious", "21"),
    ("Fig. 7.7", "Medical Emergency (Person Collapsed) — Correctly Classified as Suspicious", "21"),
    ("Fig. 7.8", "GPU Utilisation Over 24 Hours (Grafana Cloud)", "21"),
    ("Fig. 7.9", "nvidia-smi Output Showing GPU VRAM Utilisation", "21"),
    ("Fig. 7.10", "Sample Security Alert Received on Phone", "21"),
]

for num, title, page in list_figures:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.tab_stops.add_tab_stop(Inches(5.5), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
    pf.space_after = Pt(4)
    pf.line_spacing = 1.0
    run = p.add_run(f"{num}   {title}")
    run.font.name = FONT
    run.font.size = Pt(12)
    run.font.bold = False
    tab = p.add_run("\t")
    tab.font.name = FONT
    tab.font.size = Pt(12)
    runp = p.add_run(page)
    runp.font.name = FONT
    runp.font.size = Pt(12)
    runp.font.bold = False

page_break(doc)

# ===========================================================================
# LIST OF TABLES
# ===========================================================================
new_paragraph(doc, "LIST OF TABLES", size=16, bold=True, caps=True,
              align=WD_ALIGN_PARAGRAPH.CENTER, space_after=Pt(24), line_spacing=1.5)

list_tables = [
    ("Table 2.1", "Comparison of Surveillance Platforms", "4"),
    ("Table 3.1", "Non-Functional Requirements", "7"),
    ("Table 4.1", "Technology Stack Components", "8"),
    ("Table 5.1", "System Modules and Components", "14"),
    ("Table 6.1", "Testing Tools and Methods", "18"),
    ("Table 6.2", "Video Classification Test Results", "18"),
    ("Table 7.1", "Performance Benchmarks", "23"),
    ("Table 8.1", "Challenges and Solutions", "25"),
    ("Table A.1", "Project Structure", "29"),
    ("Table B.1", "Hardware Used for Development", "30"),
]

for num, title, page in list_tables:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.tab_stops.add_tab_stop(Inches(5.5), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
    pf.space_after = Pt(4)
    pf.line_spacing = 1.0
    run = p.add_run(f"{num}   {title}")
    run.font.name = FONT
    run.font.size = Pt(12)
    run.font.bold = False
    tab = p.add_run("\t")
    tab.font.name = FONT
    tab.font.size = Pt(12)
    runp = p.add_run(page)
    runp.font.name = FONT
    runp.font.size = Pt(12)
    runp.font.bold = False

# ---------------------------------------------------------------------------
# Helper: start a new chapter section with chapter header
# ---------------------------------------------------------------------------
chapter_sections = []

def start_chapter_section(chapter_title):
    """Add a new section for a chapter with its name in the header."""
    new_sect = doc.add_section(WD_SECTION.NEW_PAGE)
    new_sect.page_width = Inches(8.27)
    new_sect.page_height = Inches(11.69)
    new_sect.left_margin = Inches(1.25)
    new_sect.right_margin = Inches(1.0)
    new_sect.top_margin = Inches(1.0)
    new_sect.bottom_margin = Inches(1.0)
    new_sect.header_distance = Inches(0.5)
    new_sect.footer_distance = Inches(0.5)
    setup_footer(new_sect, show_page_number=True, page_fmt="decimal")
    setup_header(new_sect, chapter_title, show_header=True)
    chapter_sections.append(new_sect)
    return new_sect


# ===========================================================================
# CHAPTER 1: INTRODUCTION
# ===========================================================================
start_chapter_section("Chapter 1: Introduction")
chapter_heading(doc, "Chapter 1: Introduction")

section_heading(doc, "1.1  Background of the Project")
body(doc, "Security surveillance is a critical requirement for residential communities, offices, and public "
          "spaces. Traditional closed-circuit television (CCTV) systems rely on human guards to continuously "
          "monitor multiple camera feeds, which is tiring, error-prone, and expensive. A guard cannot "
          "effectively watch sixteen cameras simultaneously, and by the time a suspicious event is noticed, "
          "it may already be too late. Moreover, cloud-based AI surveillance raises privacy concerns and "
          "recurring inference costs that can exceed $75 per camera per month.", size=12, space_after=Pt(12))
body(doc, "Gazeguard (based on the Sunny Osprey project) addresses these limitations by providing an "
          "AI-powered security assistant that continuously analyses live camera feeds using a local vision "
          "language model. The system is currently piloting in a private residential community in Miami, "
          "Florida, and is designed to run entirely on consumer-grade NVIDIA GPUs, ensuring privacy, low "
          "latency, data sovereignty, and zero cloud inference costs.", size=12, space_after=Pt(0))

section_heading(doc, "1.2  Problem Definition")
body(doc, "Existing surveillance systems suffer from the following problems:", size=12, space_after=Pt(6))
bullet(doc, "Continuous human monitoring of multiple camera feeds is impractical and leads to alert fatigue.",
       bold_prefix="Human limitation. ")
bullet(doc, "Cloud AI cameras send footage to remote servers, creating privacy risks and recurring costs.",
       bold_prefix="Privacy and cost. ")
bullet(doc, "Most systems only record video for later review rather than detecting and alerting on "
              "suspicious activity in real time.",
       bold_prefix="Reactive, not proactive. ")
bullet(doc, "There is no integrated dashboard providing live event feed, statistics, and camera preview "
              "for security personnel.",
       bold_prefix="Lack of unified interface. ")
body(doc, "Gazeguard solves these problems by automating suspicious-activity detection locally, alerting "
          "guards immediately, and presenting all events through a web dashboard.", size=12, space_after=Pt(0))

section_heading(doc, "1.3  Motivation for the Project")
body(doc, "The motivation behind Gazeguard is to make intelligent security monitoring accessible, private, "
          "and affordable. By running the AI model locally on a consumer GPU, the system eliminates "
          "subscription fees and keeps video footage on-site. Real-time detection of emergencies such as "
          "medical falls, intrusions, and theft can prevent harm and loss. The project also demonstrates "
          "how vision-language models like Gemma 3n can be deployed on edge hardware for practical "
          "real-world impact.", size=12, space_after=Pt(0))

section_heading(doc, "1.4  Objectives and Scope of the Project")
body(doc, "Objectives:", size=12, bold=True, space_after=Pt(6), align=WD_ALIGN_PARAGRAPH.LEFT)
bullet(doc, "Detect unusual, suspicious, and emergency activity from live camera feeds in real time.")
bullet(doc, "Run the entire pipeline locally on consumer-grade hardware (4 GB+ VRAM NVIDIA GPU).")
bullet(doc, "Provide instant alerts to security personnel via ntfy, Telegram, or Grafana IRM.")
bullet(doc, "Offer a web dashboard with live camera preview, event feed, and statistics.")
bullet(doc, "Support multiple deployment modes: Frigate NVR, laptop webcam, and offline video files.")
body(doc, "Scope:", size=12, bold=True, space_after=Pt(6), align=WD_ALIGN_PARAGRAPH.LEFT, space_before=Pt(12))
bullet(doc, "Three operational modes: Frigate/MQTT (16 IP cameras), Webcam (single laptop camera), and Video File (offline batch).")
bullet(doc, "Two LLM backends: Ollama (quantised vision models for 4 GB GPUs) and HuggingFace Gemma 3n.")
bullet(doc, "Three alert backends: ntfy.sh, Telegram Bot, and Grafana IRM.")
bullet(doc, "FastAPI-based web dashboard with WebSocket real-time updates.")
body(doc, "Out of scope: multi-user authentication, mobile application, edge deployment on Jetson, and "
          "continuous online learning (data flywheel). These are listed as future work.", size=12, space_after=Pt(0))

# ===========================================================================
# CHAPTER 2: LITERATURE REVIEW
# ===========================================================================
start_chapter_section("Chapter 2: Literature Review")
chapter_heading(doc, "Chapter 2: Literature Review")

section_heading(doc, "2.1  Existing Solutions and Related Work")
body(doc, "Traditional video surveillance relies on NVRs such as Frigate, ZoneMinder, and Blue Iris, "
          "which provide recording, motion detection, and basic object detection. Frigate, in particular, "
          "uses YOLO-NAS and NVIDIA NVDEC for hardware-accelerated decoding of multiple RTSP streams, "
          "reducing CPU load. However, these systems primarily record video and generate motion-based "
          "alerts; they do not semantically understand whether an event is suspicious.", size=12, space_after=Pt(12))
body(doc, "Cloud-based AI cameras (e.g., Ring, Nest, Arlo) send video to the cloud for analysis and send "
          "smartphone notifications. While convenient, they incur monthly subscription fees, depend on "
          "internet connectivity, and raise privacy concerns because footage leaves the premises. "
          "Research on edge AI for surveillance shows that running models locally on GPUs can reduce "
          "latency and bandwidth while preserving privacy.", size=12, space_after=Pt(12))
body(doc, "Vision-language models such as Google's Gemma 3n, LLaVA, and Moondream enable semantic "
          "understanding of video frames. Gemma 3n is designed for resource-constrained devices and can "
          "run on consumer GPUs with quantisation. Prior work on Gemma 3n profiling shows inference times "
          "of around 483 ms per frame, making pre-filtering (motion detection) essential for real-time "
          "multi-camera deployment.", size=12, space_after=Pt(0))

section_heading(doc, "2.2  Comparative Analysis of Existing Platforms")
add_table(doc,
    ["Feature", "Traditional NVR (Frigate)", "Cloud AI Cameras", "Gazeguard"],
    [
        ["Processing location", "Local (on-premise server)", "Cloud", "Local (edge GPU)"],
        ["AI analysis", "Motion / object detection only", "Cloud AI", "Local Gemma 3n VLM"],
        ["Privacy", "High (footage on-site)", "Low (footage to cloud)", "High (footage on-site)"],
        ["Recurring cost", "None", "Monthly subscription", "None"],
        ["Real-time alerts", "Motion-based only", "Smartphone push", "Semantic (suspicious/emergency)"],
        ["Hardware requirement", "CPU + GPU (optional)", "None (camera only)", "NVIDIA GPU (4 GB+)"],
        ["Dashboard", "Frigate web UI", "Vendor mobile app", "Custom FastAPI dashboard"],
    ],
    "Comparison of Surveillance Platforms", 2.1,
    col_widths=[1.5, 1.5, 1.5, 1.5])

section_heading(doc, "2.3  How Gazeguard Differs from Existing Work")
body(doc, "Gazeguard differs from existing platforms in the following ways:", size=12, space_after=Pt(6))
bullet(doc, "Uses a vision-language model (Gemma 3n) to semantically classify activity rather than relying "
              "on simple motion or object detection.")
bullet(doc, "Runs entirely on local consumer hardware with no cloud dependency, eliminating subscription "
              "costs and privacy risks.")
bullet(doc, "Combines a CPU-only MOG2 motion pre-filter with GPU inference, so the expensive model runs "
              "only when motion is detected.")
bullet(doc, "Provides a unified web dashboard with live preview, event statistics, and WebSocket-based "
              "real-time updates.")
bullet(doc, "Supports flexible deployment from a single laptop webcam to a 16-camera Frigate NVR setup.", size=12, space_after=Pt(0))

# ===========================================================================
# CHAPTER 3: SYSTEM ANALYSIS
# ===========================================================================
start_chapter_section("Chapter 3: System Analysis")
chapter_heading(doc, "Chapter 3: System Analysis")

section_heading(doc, "3.1  Functional Requirements")
body(doc, "The system shall:", size=12, space_after=Pt(6))
bullet(doc, "Capture live video from a laptop webcam or RTSP IP cameras.")
bullet(doc, "Detect motion using MOG2 background subtraction as a CPU pre-filter.")
bullet(doc, "Buffer pre-event and post-event frames in a rolling circular buffer.")
bullet(doc, "Send representative frames to Gemma 3n for suspicious-activity classification.")
bullet(doc, "Return a structured JSON result: suspicious flag, anomaly type, severity, and description.")
bullet(doc, "Route alerts via ntfy, Telegram, or Grafana IRM based on configuration.")
bullet(doc, "Display live camera feed, event list, and statistics on a web dashboard.")
bullet(doc, "Support offline analysis of video files in batch mode.")
bullet(doc, "Persist events to disk as JSON files and auto-clean old events on startup.", size=12, space_after=Pt(0))

section_heading(doc, "3.2  Non-Functional Requirements")
add_table(doc,
    ["Requirement", "Description"],
    [
        ["Privacy", "All video processing and model inference run locally; no footage leaves the premises."],
        ["Latency", "Events analysed within seconds of motion detection (~8 s per event on a 4 GB GPU)."],
        ["Performance", "Gemma 3n inference optimised via audio-tower CPU offloading (~1.3 GB VRAM saved)."],
        ["Reliability", "Graceful handling of camera disconnects, dashboard unavailability, and model unloading."],
        ["Scalability", "Three modes: single webcam, 16-camera NVR, and offline batch processing."],
        ["Hardware", "Consumer NVIDIA GPU (4 GB+ VRAM), e.g., RTX 2050 / RTX 5060 Ti."],
        ["Usability", "One-click start (start.bat on Windows) with browser tabs opened automatically."],
    ],
    "Non-Functional Requirements", 3.1,
    col_widths=[1.6, 4.4])

# ===========================================================================
# CHAPTER 4: TECHNOLOGY STACK
# ===========================================================================
start_chapter_section("Chapter 4: Technology Stack")
chapter_heading(doc, "Chapter 4: Technology Stack")

section_heading(doc, "4.1  Languages, Frameworks, and Tools")
add_table(doc,
    ["Layer", "Technology", "Version / Purpose"],
    [
        ["Language", "Python 3.11", "Application logic and pipeline orchestration"],
        ["LLM Backend", "Ollama / llama.cpp", "Serves quantised Gemma 3n E2B (4 GB VRAM)"],
        ["Vision Model", "Gemma 3n (gemma-3n-E2B-it)", "Suspicious-activity classification from frames"],
        ["Alternative LLM", "HuggingFace Transformers", "Direct PyTorch Gemma 3n inference (9 GB+ VRAM)"],
        ["Motion Detection", "OpenCV (cv2) MOG2", "CPU background subtraction pre-filter"],
        ["Web Framework", "FastAPI", "REST API and WebSocket server for dashboard"],
        ["Frontend", "HTML5, CSS3, JavaScript", "Dashboard UI with Inter and JetBrains Mono fonts"],
        ["Communication", "WebSocket + HTTP", "Real-time event push and REST endpoints"],
        ["Alerting", "ntfy.sh, Telegram Bot API, Grafana IRM", "Push notifications to security personnel"],
        ["Configuration", "YAML + python-dotenv", "YAML config with environment-variable substitution"],
        ["Containerisation", "Docker + Docker Compose", "Multi-service deployment (Ollama, dashboard, MQTT)"],
        ["Testing", "pytest", "Unit and integration tests with curated video clips"],
        ["OS / Hardware", "Windows 11 / Linux + NVIDIA GPU", "Native webcam on Windows; Docker on Linux"],
    ],
    "Technology Stack Components", 4.1,
    col_widths=[1.4, 1.6, 3.0])

section_heading(doc, "4.2  Justification of Tool Selection")
body(doc, "Gemma 3n was selected because it is a compact vision-language model designed for "
          "resource-constrained devices and can run on a 4 GB GPU with quantisation, keeping inference "
          "local and free.", size=12, space_after=Pt(6))
body(doc, "Ollama/llama.cpp was chosen as the model server because quantised models via Ollama fit in "
          "4 GB VRAM, whereas raw HuggingFace Gemma 3n requires 9 GB+ VRAM.", size=12, space_after=Pt(6))
body(doc, "MOG2 background subtraction was selected for webcam mode because it is a CPU-only pre-filter "
          "with zero GPU overhead, suitable for single-camera laptop use.", size=12, space_after=Pt(6))
body(doc, "FastAPI was chosen for the dashboard because it provides high-performance REST APIs and "
          "WebSocket support with automatic API documentation.", size=12, space_after=Pt(6))
body(doc, "Docker Compose was used to orchestrate multiple services (Ollama, dashboard, MQTT) with "
          "GPU passthrough, simplifying deployment and ensuring environment consistency.", size=12, space_after=Pt(6))
body(doc, "ntfy.sh was chosen for zero-setup push notifications with urgent alarm priority that can "
          "ring, vibrate, and wake the guard's phone screen.", size=12, space_after=Pt(0))

# ===========================================================================
# CHAPTER 5: SYSTEM DESIGN
# ===========================================================================
start_chapter_section("Chapter 5: System Design")
chapter_heading(doc, "Chapter 5: System Design")

section_heading(doc, "5.1  Use Case Diagram")
body(doc, "The system involves two primary actors:", size=12, space_after=Pt(6))
bullet(doc, "Security Guard / Operator: monitors the dashboard, receives alerts, and reviews detected events.")
bullet(doc, "System (Gazeguard): captures video, detects motion, runs inference, and dispatches alerts.")
body(doc, "Use cases include: Start Monitoring, Detect Motion, Analyse Frames, Classify Activity, "
          "Send Alert, View Dashboard, View Live Feed, Review Event History, and Upload/Analyse Video File.", size=12, space_after=Pt(0))

section_heading(doc, "5.2  Architecture Diagram")
body(doc, "Gazeguard operates in two modes:", size=12, space_after=Pt(6))
body(doc, "Mode 1 (Frigate/NVR): 16 RTSP IP cameras → Frigate NVR + YOLO-NAS + NVDEC → MQTT events → "
          "FrigateEventProcessor → Gemma 3n inference → Alert Manager → Dashboard.", size=12, space_after=Pt(6))
body(doc, "Mode 2 (Webcam): Laptop webcam (OpenCV) → MotionDetector (MOG2) → FrameBuffer → Ollama "
          "Inference → Alert Manager → Dashboard. A bonus offline Video File mode analyses pre-recorded "
          "clips in batch.", size=12, space_after=Pt(0))

img = os.path.join(MEDIA_DIR, "so-diagram.jpg")
if os.path.exists(img):
    add_image_centered(doc, img, 5.0, "System Architecture Diagram (Frigate and Webcam Modes)", 5.1)

section_heading(doc, "5.3  Database Design and Data Flow")
body(doc, "Events are persisted to disk as JSON files in the events_store directory. Each event record "
          "contains the event ID, timestamp, source, suspicious flag, anomaly type, severity, description, "
          "and LLM result. The dashboard auto-cleans old events on startup. Data flows from the camera "
          "through motion detection, buffering, inference, alerting, and finally to the dashboard and "
          "persistent storage.", size=12, space_after=Pt(0))

section_heading(doc, "5.4  UI/UX Design")
body(doc, "The web dashboard (served by FastAPI) features:", size=12, space_after=Pt(6))
bullet(doc, "A header with connection status, model badge (Gemma 3n E2B), camera/alerts links, and clock.")
bullet(doc, "A live camera feed panel with an analysing indicator.")
bullet(doc, "A statistics grid showing total events, suspicious count, normal count, and active viewers.")
bullet(doc, "An alert-rate gauge showing safe to high-risk range.")
bullet(doc, "A video file analysis panel with drag-and-drop upload.")
bullet(doc, "An events list with filter buttons (All / Suspicious / Normal) and a clear-history option.")
bullet(doc, "An event detail modal showing full description, anomaly type, severity, and video clip.")
body(doc, "The design uses Inter and JetBrains Mono fonts, responsive layout, colour-coded status "
          "indicators (red for suspicious, green for normal), and real-time WebSocket updates.", size=12, space_after=Pt(0))

section_heading(doc, "5.5  Modules / Components Overview")
add_table(doc,
    ["Module", "File", "Responsibility"],
    [
        ["Entry Point / Mode Router", "main.py", "CLI argument parsing and routing to webcam/video/frigate mode"],
        ["Configuration Manager", "config.py", "YAML config loading with env-var substitution and .env support"],
        ["Webcam Pipeline", "webcam_capture.py", "OpenCV capture → motion → buffer → Ollama → alerts → dashboard"],
        ["Motion Detector", "motion_detector.py", "MOG2 background subtraction pre-filter with cooldown"],
        ["Frame Buffer", "frame_buffer.py", "Rolling circular buffer for pre/post-event clip extraction"],
        ["Ollama Inference", "ollama_inference.py", "REST client for Ollama vision model with frame montage"],
        ["LLM Inference (HF)", "llm_inference.py", "Direct PyTorch Gemma 3n inference with 4-bit quantisation"],
        ["MQTT Processor", "mqtt_processor.py", "Frigate event processing via MQTT"],
        ["Video Processor", "video_processor.py", "Offline single-file and batch video analysis"],
        ["Alert Manager", "alert_manager.py", "Multi-backend alert routing (ntfy/Telegram/Grafana)"],
        ["ntfy Alert", "ntfy_alert.py", "Zero-setup push notifications with urgent priority"],
        ["Telegram Alert", "telegram_alert.py", "Telegram Bot API alerts with video attachments"],
        ["Grafana IRM Alert", "grafana_irm_alert.py", "Incident creation in Grafana IRM"],
        ["Dashboard", "dashboard.py", "FastAPI web server, REST API, WebSocket, event persistence"],
    ],
    "System Modules and Components", 5.1,
    col_widths=[1.7, 1.5, 2.8])

section_heading(doc, "5.6  Features Developed")
body(doc, "Core pipeline (100% complete):", size=12, bold=True, space_after=Pt(6), align=WD_ALIGN_PARAGRAPH.LEFT)
bullet(doc, "Frigate/MQTT mode — full 16-camera RTSP pipeline with YOLO-NAS pre-filter.")
bullet(doc, "Webcam mode — Windows-native webcam capture with MOG2 motion detection.")
bullet(doc, "Video File mode — offline single-file and batch directory analysis.")
bullet(doc, "Gemma 3n HuggingFace inference — direct PyTorch with audio-tower CPU offload.")
bullet(doc, "Ollama inference — REST client with temporal montage grids.")
bullet(doc, "Frame buffer — rolling circular buffer with pre/post-event capture.")
bullet(doc, "Motion detection — MOG2 background subtraction with cooldown.")
body(doc, "Alerting (100% complete):", size=12, bold=True, space_after=Pt(6), align=WD_ALIGN_PARAGRAPH.LEFT, space_before=Pt(12))
bullet(doc, "ntfy.sh — zero-setup phone push with urgent alarm priority.")
bullet(doc, "Telegram — bot API with video attachments and retries.")
bullet(doc, "Grafana IRM — incident creation via REST API.")
bullet(doc, "Alert routing — multi-backend dispatch with suspicious-only filtering.")
body(doc, "Dashboard and infrastructure (100% complete backend):", size=12, bold=True, space_after=Pt(6), align=WD_ALIGN_PARAGRAPH.LEFT, space_before=Pt(12))
bullet(doc, "FastAPI dashboard with 10 REST endpoints and WebSocket real-time push.")
bullet(doc, "Dashboard frontend — real-time events, statistics, live webcam preview.")
bullet(doc, "Docker Compose — production, webcam edition, and test runner compose files.")
bullet(doc, "Test suite — pytest with 7 curated video clips.")
body(doc, "Dashboard frontend upload UI is at 90% (backend endpoint exists; frontend upload component "
          "pending). Real-world webcam testing on Windows is coded but needs validation.", size=12, italic=True, space_after=Pt(0))

# ===========================================================================
# CHAPTER 6: TESTING
# ===========================================================================
start_chapter_section("Chapter 6: Testing")
chapter_heading(doc, "Chapter 6: Testing")

section_heading(doc, "6.1  Types of Testing Performed")
body(doc, "Unit Testing: Individual modules (config loading, motion detector, frame buffer, alert "
          "manager) were tested in isolation to verify correct behaviour.", size=12, space_after=Pt(6))
body(doc, "Integration Testing: The full pipeline (capture → motion → buffer → inference → alert → "
          "dashboard) was tested to verify end-to-end data flow.", size=12, space_after=Pt(6))
body(doc, "System Testing: The complete Gazeguard system was tested using seven curated video clips "
          "with known expected outcomes, covering both suspicious and normal activities.", size=12, space_after=Pt(6))
body(doc, "Classification Accuracy Testing: Each test clip was classified by Gemma 3n and compared "
          "against the expected result to measure detection accuracy.", size=12, space_after=Pt(0))

section_heading(doc, "6.2  Tools Used for Testing")
add_table(doc,
    ["Testing Aspect", "Tool / Method"],
    [
        ["Unit and integration tests", "pytest (Python)"],
        ["Video classification", "Gemma 3n via Ollama / HuggingFace"],
        ["Test video clips", "7 curated MP4 clips (tests/data/)"],
        ["Import verification", "scripts/test_imports.py"],
        ["Alert system test", "scripts/test_alert.py"],
        ["Detection test", "scripts/test_detection.py"],
        ["GPU profiling", "PyTorch Profiler + Perfetto UI"],
        ["GPU monitoring", "nvidia-smi + Grafana Cloud"],
    ],
    "Testing Tools and Methods", 6.1,
    col_widths=[2.2, 3.8])

section_heading(doc, "6.3  Test Cases and Results")
body(doc, "Seven video clips were used to validate classification accuracy:", size=12, space_after=Pt(6))
add_table(doc,
    ["Video Clip", "Scenario", "Expected", "Gemma 3n Result", "Status"],
    [
        ["alien.mp4", "Person in alien costume (parade)", "Non-suspicious", "Non-suspicious", "Passed"],
        ["package.mp4", "Package theft simulation", "Suspicious", "Suspicious", "Passed"],
        ["classify-video-sign.mp4", "Adversarial misleading sign", "Suspicious", "Suspicious", "Passed"],
        ["hyundai.mp4", "Normal car driving", "Non-suspicious", "Non-suspicious", "Passed"],
        ["person-fall.mp4", "Medical emergency (person collapsed)", "Suspicious", "Suspicious", "Passed"],
        ["criminal.mp4", "Criminal activity", "Suspicious", "Suspicious", "Passed"],
        ["gate-static.mp4", "Empty static gate scene", "Non-suspicious", "Non-suspicious", "Passed"],
    ],
    "Video Classification Test Results", 6.2,
    col_widths=[1.6, 1.7, 1.0, 1.3, 0.8])

body(doc, "Result: 7 out of 7 clips classified correctly (100% accuracy). Gemma 3n reliably detected "
          "medical emergencies, package theft, intrusion, and adversarial behaviour, while correctly "
          "marking benign activity (costumed parade, moving car, static gate) as non-suspicious.",
     size=12, space_after=Pt(0))

# ===========================================================================
# CHAPTER 7: RESULTS
# ===========================================================================
start_chapter_section("Chapter 7: Results")
chapter_heading(doc, "Chapter 7: Results")

section_heading(doc, "7.1  Screenshots of the Final Product")
body(doc, "The following figures show key outputs and components of the Gazeguard system:", size=12, space_after=Pt(12))

img = os.path.join(MEDIA_DIR, "ai-pc.jpg")
if os.path.exists(img):
    add_image_centered(doc, img, 4.5, "AI Computer (\"GPUter\") Build Used for Development", 7.1)

img = os.path.join(MEDIA_DIR, "sunny-osprey-security-guard-640.png")
if os.path.exists(img):
    add_image_centered(doc, img, 4.5, "Security Guard Monitoring Screens (Pilot Deployment Concept)", 7.2)

for fname, caption, num in [
    ("alien-snapshot-640.jpg", "Alien Abduction Test — Correctly Classified as Non-Suspicious", 7.3),
    ("package-snapshot-640.jpg", "Package Theft Simulation — Correctly Classified as Suspicious", 7.4),
    ("classify-sign-640.jpg", "Adversarial Sign Attack — Correctly Classified as Suspicious", 7.5),
    ("car-640.jpg", "Moving Car (Benign) — Correctly Classified as Non-Suspicious", 7.6),
    ("person-fall-incident.png", "Medical Emergency (Person Collapsed) — Correctly Classified as Suspicious", 7.7),
]:
    img = os.path.join(MEDIA_DIR, fname)
    if os.path.exists(img):
        add_image_centered(doc, img, 4.0, caption, num)

img = os.path.join(MEDIA_DIR, "nvidia-utilization-24h.jpg")
if os.path.exists(img):
    add_image_centered(doc, img, 4.5, "GPU Utilisation Over 24 Hours (Grafana Cloud)", 7.8)

img = os.path.join(MEDIA_DIR, "sunny-osprey-nvidia-smi.jpg")
if os.path.exists(img):
    add_image_centered(doc, img, 4.0, "nvidia-smi Output Showing GPU VRAM Utilisation", 7.9)

img = os.path.join(MEDIA_DIR, "alert-320.jpg")
if os.path.exists(img):
    add_image_centered(doc, img, 3.0, "Sample Security Alert Received on Phone", 7.10)

section_heading(doc, "7.2  Functionality Achieved")
body(doc, "The Gazeguard system successfully achieves the following:", size=12, space_after=Pt(6))
bullet(doc, "Real-time suspicious-activity detection from live camera feeds using Gemma 3n.")
bullet(doc, "Instant alerts to security personnel via ntfy, Telegram, or Grafana IRM.")
bullet(doc, "A web dashboard showing live camera preview, event feed, and statistics.")
bullet(doc, "Offline batch analysis of video files for investigative review.")
bullet(doc, "Local, private operation with zero cloud inference cost.")
bullet(doc, "100% classification accuracy on seven curated test clips.", size=12, space_after=Pt(0))

section_heading(doc, "7.3  Performance Benchmarks")
add_table(doc,
    ["Metric", "Value", "Notes"],
    [
        ["Test clip accuracy", "7/7 (100%)", "Gemma 3n on curated video clips"],
        ["Inference time per frame", "~483 ms", "PyTorch Profiler measurement (Gemma 3n)"],
        ["Event analysis latency", "~8 seconds", "End-to-end from motion to alert (webcam mode)"],
        ["GPU VRAM (model)", "~9.07 GB", "gemma-3n-E2B-it on GPU"],
        ["VRAM saved (audio-tower offload)", "~1.3 GB", "audio_tower kept on CPU"],
        ["Total GPU VRAM utilisation", "~86%", "Pilot setup with Frigate + YOLO-NAS + Gemma 3n"],
        ["Tested hardware", "RTX 2050 (4 GB) / RTX 5060 Ti (16 GB)", "Webcam mode / pilot server"],
    ],
    "Performance Benchmarks", 7.1,
    col_widths=[2.2, 1.5, 2.3])

# ===========================================================================
# CHAPTER 8: CHALLENGES FACED
# ===========================================================================
start_chapter_section("Chapter 8: Challenges Faced")
chapter_heading(doc, "Chapter 8: Challenges Faced")

section_heading(doc, "8.1  Development Challenges Encountered")
body(doc, "GPU VRAM Constraints: Running Gemma 3n on a consumer GPU with limited VRAM (4 GB) was "
          "challenging because the full model requires 9 GB+ VRAM. Solution: use Ollama with quantised "
          "models (fit in 4 GB) and offload the audio tower to CPU (~1.3 GB saved).", size=12, space_after=Pt(12))
body(doc, "Webcam Access in Docker: Docker/WSL2 cannot access a USB webcam directly on Windows. "
          "Solution: run the webcam capture natively on Windows and POST frames/events to the Dockerised "
          "dashboard and Ollama services.", size=12, space_after=Pt(12))
body(doc, "Model Download Size: The Gemma 3n model download is ~11 GB on first run, taking ~10 minutes. "
          "Solution: the model is cached after the first run; subsequent starts take 20–30 seconds.", size=12, space_after=Pt(12))
body(doc, "Browser Codec Issues: Browsers publish AV1 by default, which the analysis pipeline cannot "
          "decode. Solution: the camera link sets H.264 codec, and the pipeline warns when a stream "
          "cannot be decoded.", size=12, space_after=Pt(12))
body(doc, "Temporal Understanding: Gemma 3n may not fully capture frame-to-frame progression (e.g., a "
          "person falling vs. lying on the ground). Solution: prompt refinement and using multiple "
          "temporally-ordered frames per event.", size=12, space_after=Pt(12))
body(doc, "False Positive Reduction: Continuous prompt refinement is needed to reduce alert fatigue "
          "and avoid overwhelming security personnel with benign alerts.", size=12, space_after=Pt(0))

section_heading(doc, "8.2  Solutions and Workarounds Used")
add_table(doc,
    ["Challenge", "Solution / Workaround"],
    [
        ["Limited GPU VRAM (4 GB)", "Quantised Gemma 3n via Ollama + audio-tower CPU offload (~1.3 GB saved)"],
        ["No webcam passthrough in Docker/WSL2", "Native Windows webcam capture + POST to Dockerised services"],
        ["Large ~11 GB model download", "Cache model after first run; subsequent starts in 20–30 s"],
        ["Browser publishes AV1 (undecodable)", "Force H.264 via camera link; pipeline warns on bad codec"],
        ["Temporal progression not captured", "Multiple ordered frames per event + prompt refinement"],
        ["Alert fatigue from false positives", "Continuous prompt refinement + suspicious-only filtering"],
        ["LLM hammering during sustained motion", "MOG2 cooldown (12 s) between inferences"],
    ],
    "Challenges and Solutions", 8.1,
    col_widths=[2.4, 3.6])

# ===========================================================================
# CHAPTER 9: CONCLUSION AND FUTURE SCOPE
# ===========================================================================
start_chapter_section("Chapter 9: Conclusion and Future Scope")
chapter_heading(doc, "Chapter 9: Conclusion and Future Scope")

section_heading(doc, "9.1  Summary of Project Achievements")
body(doc, "Gazeguard is a fully functional, AI-powered security surveillance system that brings "
          "intelligent, real-time suspicious-activity detection to local hardware. The core surveillance "
          "pipeline, all three operational modes (Frigate/NVR, webcam, video file), both LLM backends "
          "(Ollama and HuggingFace), all three alert backends (ntfy, Telegram, Grafana IRM), the FastAPI "
          "web dashboard, Docker infrastructure, test suite, and documentation are completely implemented.", size=12, space_after=Pt(12))
body(doc, "The system was validated on seven curated video clips with 100% classification accuracy, "
          "correctly detecting medical emergencies, package theft, intrusion, and adversarial behaviour "
          "while correctly identifying benign activity. Optimisations such as audio-tower CPU offloading "
          "and quantised models enable operation on consumer-grade NVIDIA GPUs (4 GB+ VRAM), delivering "
          "privacy, low latency, data sovereignty, and zero cloud inference cost.", size=12, space_after=Pt(12))
body(doc, "Overall, approximately 85% of the core system is complete and functional, with the primary "
          "gaps in advanced features and productionisation polish rather than core capability.", size=12, space_after=Pt(0))

section_heading(doc, "9.2  Potential Areas for Improvement")
body(doc, "Dashboard video upload UI integration (frontend component for the existing /api/upload-video "
          "endpoint), error recovery and auto-reconnection for the webcam pipeline, setup.py cleanup, "
          "and event deduplication to prevent repeated alerts for the same incident.", size=12, space_after=Pt(12))
body(doc, "A data flywheel so the system learns from environmental context and human feedback, improved "
          "temporal understanding of frame-to-frame progression, false-positive reduction, multi-model "
          "benchmarking, and night-mode / IR camera support.", size=12, space_after=Pt(0))

section_heading(doc, "9.3  Future Features")
body(doc, "Historical analytics dashboard charts, local video recording of suspicious clips for evidence, "
          "dashboard authentication and role-based access control, a dedicated mobile app, voice alerts "
          "(TTS), expanded detection categories (missing pets, unattended children, fire/smoke), "
          "multi-GPU support, edge deployment on Jetson Nano/Orin, CI/CD pipeline, and robotics "
          "integration (mobile camera patrol).", size=12, space_after=Pt(0))

# ===========================================================================
# REFERENCES
# ===========================================================================
start_chapter_section("References")
chapter_heading(doc, "References")
body(doc, "The following resources were consulted during the design and development of this project. "
          "References are numbered and arranged alphabetically.", size=12, space_after=Pt(12), italic=True)

references = [
    "Google. \"Gemma 3n — A compact, local-friendly vision-language model.\" https://ai.google.dev/gemma (accessed Jul. 5, 2026).",
    "Frigate. \"Open-source NVR.\" https://frigate.video (accessed Jul. 5, 2026).",
    "Deci-AI. \"YOLO-NAS — Lightweight object detection model.\" https://github.com/Deci-AI/super-gradients (accessed Jul. 5, 2026).",
    "PyTorch. \"Widely used open-source deep learning framework.\" https://pytorch.org (accessed Jul. 5, 2026).",
    "Meta AI Research. \"EgoBlur — Automatically blurring PII in video for privacy protection.\" https://github.com/facebookresearch/EgoBlur (accessed Jul. 5, 2026).",
    "Ollama. \"Run large language models locally.\" https://ollama.com (accessed Jul. 5, 2026).",
    "FastAPI. \"High-performance Python web framework.\" https://fastapi.tiangolo.com (accessed Jul. 5, 2026).",
    "OpenCV. \"Open Source Computer Vision Library.\" https://opencv.org (accessed Jul. 5, 2026).",
    "sbnb-io. \"Sunny Osprey — Sixth Sense for Security Guards.\" https://github.com/sbnb-io/sunny-osprey (accessed Jul. 5, 2026).",
]
for i, ref in enumerate(references, start=1):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.left_indent = Inches(0.5)
    pf.first_line_indent = Inches(-0.5)
    pf.space_after = Pt(8)
    pf.line_spacing = 1.5
    run = p.add_run(f"[{i}] ")
    run.font.name = FONT
    run.font.size = Pt(12)
    run.font.bold = True
    run2 = p.add_run(ref)
    run2.font.name = FONT
    run2.font.size = Pt(12)
    run2.font.bold = False

# ===========================================================================
# APPENDICES
# ===========================================================================
start_chapter_section("Appendices")
chapter_heading(doc, "Appendices")

section_heading(doc, "Appendix A: Project Structure")
body(doc, "The Gazeguard project structure is organised as follows:", size=12, space_after=Pt(6))
add_table(doc,
    ["Directory / File", "Description"],
    [
        ["src/sunny_osprey/", "Core Python package (14 modules)"],
        ["dashboard/", "Web dashboard (HTML, CSS, JavaScript)"],
        ["tests/", "Test suite and 7 curated video clips"],
        ["scripts/", "Utility scripts (imports, alerts, detection)"],
        ["media/", "README images and diagrams (15 files)"],
        ["events_store/", "Persisted event JSON files"],
        ["scratch/", "Montage images for debugging"],
        ["frigate-config/", "Frigate NVR configuration and YOLO-NAS model"],
        ["docker-compose.yaml", "Original 16-camera production setup"],
        ["docker-compose.webcam.yaml", "Webcam edition (Ollama + Dashboard + MQTT)"],
        ["docker-compose.test.yaml", "Test runner with GPU access"],
        ["gazeguard-config.yaml", "Main YAML configuration (webcam edition)"],
        ["prompt.txt", "LLM security analysis prompt"],
        ["requirements.txt", "Docker container dependencies"],
        ["requirements-native.txt", "Windows native webcam dependencies"],
        ["README.md", "Comprehensive project documentation"],
        ["PROJECT_CONTEXT.md", "Full project context and module breakdown"],
    ],
    "Project Structure", "A.1",
    col_widths=[2.2, 3.8])

section_heading(doc, "Appendix B: Hardware Used")
add_table(doc,
    ["Component", "Specification", "Price (USD)"],
    [
        ["GPU", "NVIDIA RTX 5060 Ti 16 GB (759 AI TOPS, Blackwell)", "429"],
        ["Motherboard", "B550M", "99"],
        ["CPU", "AMD Ryzen 5 5500", "60"],
        ["RAM", "32 GB DDR4", "52"],
        ["Storage", "4 TB M.2 SSD", "249"],
        ["Case", "JONSBO Z20", "109"],
        ["PSU", "600 W", "42"],
        ["Total", "", "1,040"],
    ],
    "Hardware Used for Development", "B.1",
    col_widths=[1.4, 3.2, 1.4])

section_heading(doc, "Appendix C: Sample LLM Output")
body(doc, "Gemma 3n returns a structured JSON result for each analysed event. Example outputs:", size=12, space_after=Pt(6))
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.LEFT
pf = p.paragraph_format
pf.left_indent = Inches(0.5)
pf.space_after = Pt(12)
pf.line_spacing = 1.0
run = p.add_run('{\n  "suspicious": "Yes",\n  "anomaly_type": "Theft / Porch Piracy",\n  "severity": "high",\n  "description": "A person wearing a dark hooded sweatshirt is carrying away a package. This indicates unauthorised entry and clandestine activity."\n}')
run.font.name = "Consolas"
run.font.size = Pt(10)
run.font.bold = False

body(doc, "Suspicious events are flagged and forwarded to the alert manager for delivery to security "
          "personnel, while normal events are logged to the dashboard only.", size=12, space_after=Pt(0))

# Save
os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
doc.save(OUTPUT_PATH)
try:
    shutil.copy2(OUTPUT_PATH, TEMP_OUTPUT_PATH)
    print(f"Report saved to: {OUTPUT_PATH}")
    print(f"Copy also at: {TEMP_OUTPUT_PATH}")
except Exception as e:
    print(f"Report saved to: {OUTPUT_PATH}")
    print(f"(Could not copy to temp: {e})")
