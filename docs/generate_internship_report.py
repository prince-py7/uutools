#!/usr/bin/env python3
"""Generate BCA Internship Assessment Report DOCX for UNITIANS (Priyansh Pandey)."""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor

OUT = Path(__file__).resolve().parent / (
    "Internship_Assessment_Report_UNITIANS_Priyansh_Pandey.docx"
)

NAVY = RGBColor(0x0A, 0x2A, 0x5E)
LIGHT_BLUE = "D9EAF7"
BLANK = "____________________"


def set_run_font(run, size=12, bold=False, color=None, name="Times New Roman"):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.bold = bold
    if color is not None:
        run.font.color.rgb = color


def add_para(
    doc,
    text="",
    *,
    size=12,
    bold=False,
    align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    space_after=6,
    space_before=0,
    color=None,
    first_line_indent=None,
):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_after = Pt(space_after)
    pf.space_before = Pt(space_before)
    pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    if first_line_indent is not None:
        pf.first_line_indent = first_line_indent
    if text:
        run = p.add_run(text)
        set_run_font(run, size=size, bold=bold, color=color)
    return p


def add_heading_custom(doc, text, level=1):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.space_before = Pt(14 if level == 1 else 10)
    pf.space_after = Pt(8)
    pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    # Keep outline for TOC
    p.style = f"Heading {level}"
    # Restyle runs in heading
    if p.runs:
        for r in p.runs:
            r.text = ""
    run = p.add_run(text)
    set_run_font(run, size=16 if level == 1 else 14, bold=True, color=NAVY)
    return p


def set_cell_shading(cell, hex_color: str):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), hex_color)
    shd.set(qn("w:val"), "clear")
    tcPr.append(shd)


def set_cell_border(cell, color="000000", sz="8"):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), sz)
        el.set(qn("w:color"), color)
        tcBorders.append(el)
    tcPr.append(tcBorders)


def fill_cell(cell, text, *, bold=False, size=11, center=True, shade=None):
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    if shade:
        set_cell_shading(cell, shade)
    set_cell_border(cell)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.space_before = Pt(4)
    pf.space_after = Pt(4)
    pf.line_spacing = 1.15
    # clear
    for r in list(p.runs):
        r.text = ""
    run = p.add_run(text)
    set_run_font(run, size=size, bold=bold)


def add_page_number(section):
    footer = section.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("Page ")
    set_run_font(run, size=10)

    fld1 = OxmlElement("w:fldChar")
    fld1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld2 = OxmlElement("w:fldChar")
    fld2.set(qn("w:fldCharType"), "end")

    run2 = p.add_run()
    run2._r.append(fld1)
    run2._r.append(instr)
    run2._r.append(fld2)
    set_run_font(run2, size=10)


def add_toc(doc):
    add_heading_custom(doc, "TABLE OF CONTENTS", level=1)
    add_para(
        doc,
        "Right-click this field in Microsoft Word and choose “Update Field” → “Update entire table” to refresh page numbers.",
        size=10,
        align=WD_ALIGN_PARAGRAPH.LEFT,
        space_after=8,
    )
    p = doc.add_paragraph()
    run = p.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = r' TOC \o "1-2" \h \z \u '
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_sep)
    # placeholder visible text until update
    run2 = p.add_run(
        "\n(Table of Contents will appear here after Update Field in Word.)"
    )
    set_run_font(run2, size=11)
    run3 = p.add_run()
    run3._r.append(fld_end)


def page_break(doc):
    doc.add_page_break()


def info_table(doc, rows: list[tuple[str, str]]):
    table = doc.add_table(rows=len(rows), cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    for i, (label, value) in enumerate(rows):
        fill_cell(table.rows[i].cells[0], label, bold=True, size=11, shade=LIGHT_BLUE)
        fill_cell(table.rows[i].cells[1], value, bold=False, size=11)
        table.rows[i].cells[0].width = Inches(2.6)
        table.rows[i].cells[1].width = Inches(3.8)
    return table


def simple_table(doc, headers: list[str], rows: list[list[str]], col_widths=None):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, h in enumerate(headers):
        fill_cell(table.rows[0].cells[j], h, bold=True, size=10, shade=LIGHT_BLUE)
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            fill_cell(
                table.rows[i + 1].cells[j],
                val,
                bold=False,
                size=10,
                center=True,
            )
    if col_widths:
        for row in table.rows:
            for j, w in enumerate(col_widths):
                row.cells[j].width = w
    doc.add_paragraph()
    return table


def bullet(doc, text):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    p.paragraph_format.space_after = Pt(3)
    if p.runs:
        p.runs[0].text = text
        set_run_font(p.runs[0], size=12)
    else:
        run = p.add_run(text)
        set_run_font(run, size=12)


def figure_placeholder(doc, caption: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run("[ Insert screenshot here ]")
    set_run_font(run, size=11, bold=False, color=RGBColor(0x66, 0x66, 0x66))
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(10)
    r = cap.add_run(caption)
    set_run_font(r, size=11, bold=True)


def build():
    doc = Document()

    # ---- Page setup ----
    section = doc.sections[0]
    section.page_width = Inches(8.27)  # A4
    section.page_height = Inches(11.69)
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    add_page_number(section)

    # Styles baseline
    styles = doc.styles
    for style_name in ("Normal", "List Bullet"):
        try:
            st = styles[style_name]
            st.font.name = "Times New Roman"
            st.font.size = Pt(12)
            st._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        except KeyError:
            pass
    for level, size in ((1, 16), (2, 14)):
        try:
            st = styles[f"Heading {level}"]
            st.font.name = "Times New Roman"
            st.font.size = Pt(size)
            st.font.bold = True
            st.font.color.rgb = NAVY
            st._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        except KeyError:
            pass

    # ========== COVER ==========
    add_para(
        doc,
        "UNITED UNIVERSITY, PRAYAGRAJ",
        size=16,
        bold=True,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_after=2,
        color=NAVY,
    )
    add_para(
        doc,
        "UTTAR PRADESH",
        size=12,
        bold=True,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_after=8,
        color=NAVY,
    )
    add_para(
        doc,
        "DEPARTMENT OF COMPUTER APPLICATIONS",
        size=13,
        bold=True,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_after=16,
    )
    add_para(
        doc,
        "INTERNSHIP ASSESSMENT REPORT",
        size=18,
        bold=True,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_after=6,
        color=NAVY,
    )
    add_para(
        doc,
        "BACHELOR OF COMPUTER APPLICATIONS",
        size=13,
        bold=True,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_after=2,
    )
    add_para(
        doc,
        "3rd Semester  |  Course Code: CAPCMC315P",
        size=12,
        bold=True,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_after=4,
    )
    add_para(
        doc,
        "INTERNSHIP ASSESSMENT (B.C.A.)-I-P",
        size=11,
        bold=False,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_after=18,
    )

    add_para(
        doc,
        "Submitted in partial fulfilment of the requirements of the Summer Internship / Training",
        size=11,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_after=14,
    )

    info_table(
        doc,
        [
            ("Student Name", "PRIYANSH PANDEY"),
            ("Enrollment No.", ""),
            ("Programme / Section", "BCA  ·  Section: ________"),
            ("Session", "____________________"),
            ("Internship / Project Title", "UNITIANS – Campus Community Platform"),
            ("Organization / Company", ""),
            ("Internship Duration", "From ____________  To ____________"),
            ("Class Mentor", ""),
            ("Industry / Project Mentor", ""),
        ],
    )

    add_para(doc, "", space_after=18)
    add_para(
        doc,
        "United University  ·  Department of Computer Applications",
        size=10,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_after=0,
        color=RGBColor(0x44, 0x44, 0x44),
    )

    # ========== CERTIFICATE ==========
    page_break(doc)
    add_heading_custom(doc, "INTERNSHIP COMPLETION CERTIFICATE", level=1)
    add_para(
        doc,
        "Attach the original internship / training completion certificate issued by the organization, company, or training provider after this page (or paste a clear scan/photo in the box below).",
        size=12,
    )
    add_para(doc, "The certificate should preferably mention:", size=12)
    for t in (
        "Student’s full name and enrollment / roll number",
        "Organization name and internship / training domain",
        "Duration (start date – end date)",
        "Successful completion statement",
        "Authorized signature and seal (where applicable)",
    ):
        bullet(doc, t)

    add_para(doc, "", space_after=8)
    box = doc.add_table(rows=1, cols=1)
    cell = box.rows[0].cells[0]
    set_cell_border(cell, sz="12")
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(72)
    p.paragraph_format.space_after = Pt(72)
    run = p.add_run(
        "[ Paste / affix Internship Completion Certificate here ]\n\n"
        "Organization: ____________________\n"
        "Duration: ____________________"
    )
    set_run_font(run, size=11, color=RGBColor(0x66, 0x66, 0x66))

    # ========== DECLARATION ==========
    page_break(doc)
    add_heading_custom(doc, "DECLARATION", level=1)
    add_para(
        doc,
        "I hereby declare that the Internship Assessment Report entitled "
        "“UNITIANS – Campus Community Platform” (or as filled on the cover page) "
        "is based on the internship / training completed by me at "
        f"{BLANK} during the period {BLANK} to {BLANK}.",
        size=12,
        first_line_indent=Cm(1.25),
    )
    add_para(
        doc,
        "I further declare that the information presented in this report is based on my "
        "learning and work performed during the internship. This report has been prepared "
        "for academic assessment as part of the BCA 3rd Semester Internship Assessment "
        "(Course Code: CAPCMC315P) of the Department of Computer Applications, "
        "United University, Prayagraj.",
        size=12,
        first_line_indent=Cm(1.25),
    )
    add_para(
        doc,
        "I confirm that this report is my own work, that sources have been acknowledged "
        "where required, and that no fabricated certificates or false internship details "
        "have been included.",
        size=12,
        first_line_indent=Cm(1.25),
    )
    add_para(doc, "", space_after=20)
    add_para(doc, f"Student Name: PRIYANSH PANDEY", size=12, align=WD_ALIGN_PARAGRAPH.LEFT)
    add_para(doc, f"Enrollment No.: {BLANK}", size=12, align=WD_ALIGN_PARAGRAPH.LEFT)
    add_para(doc, f"Signature: {BLANK}", size=12, align=WD_ALIGN_PARAGRAPH.LEFT)
    add_para(doc, f"Date: {BLANK}", size=12, align=WD_ALIGN_PARAGRAPH.LEFT)

    # ========== ACKNOWLEDGEMENT ==========
    page_break(doc)
    add_heading_custom(doc, "ACKNOWLEDGEMENT", level=1)
    add_para(
        doc,
        "I express my sincere gratitude to the Department of Computer Applications, "
        "United University, Prayagraj, for providing the opportunity to undertake the "
        "summer internship / training as part of the BCA 3rd Semester curriculum.",
        size=12,
        first_line_indent=Cm(1.25),
    )
    add_para(
        doc,
        f"I thank my Class Mentor, {BLANK}, for academic guidance and timely support "
        "during the internship assessment process.",
        size=12,
        first_line_indent=Cm(1.25),
    )
    add_para(
        doc,
        f"I am also grateful to {BLANK} (Industry / Project Mentor) and the team / "
        "organization associated with the UNITIANS campus platform work for practical "
        "exposure, reviews, and feedback on implementation.",
        size=12,
        first_line_indent=Cm(1.25),
    )
    add_para(
        doc,
        "Finally, I thank my family and classmates for their encouragement throughout "
        "the internship period.",
        size=12,
        first_line_indent=Cm(1.25),
    )
    add_para(doc, "", space_after=16)
    add_para(doc, "PRIYANSH PANDEY", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.RIGHT)
    add_para(doc, "BCA – 3rd Semester", size=11, align=WD_ALIGN_PARAGRAPH.RIGHT)

    # ========== TOC ==========
    page_break(doc)
    add_toc(doc)

    # ========== CHAPTER 1 ==========
    page_break(doc)
    add_heading_custom(doc, "CHAPTER 1 – INTRODUCTION", level=1)
    add_para(
        doc,
        "A summer internship bridges classroom learning and real software delivery. "
        "This report records practical work completed during the BCA 3rd Semester "
        "Internship Assessment on UNITIANS — a full-stack campus community web "
        "application built for college students.",
        size=12,
        first_line_indent=Cm(1.25),
    )
    add_para(
        doc,
        "UNITIANS (also referred to in development as uutools) aims to give students "
        "one place for campus social updates, study material sharing, class tools "
        "(attendance projection, timetable, announcements), messaging between friends, "
        "and admin-managed academic structure (colleges, classes, semesters, sections, "
        "subjects).",
        size=12,
        first_line_indent=Cm(1.25),
    )
    add_para(
        doc,
        "The internship focused on end-to-end product work: designing features, "
        "implementing UI and APIs, integrating authentication and storage, improving "
        "upload and feed performance, and fixing production issues such as schema "
        "mismatches and smoother student workflows. The following chapters describe "
        "objectives, activities, technologies, major modules, problems faced, and "
        "learning outcomes — without turning this document into a lengthy thesis.",
        size=12,
        first_line_indent=Cm(1.25),
    )

    # ========== CHAPTER 2 ==========
    page_break(doc)
    add_heading_custom(doc, "CHAPTER 2 – ORGANIZATION PROFILE", level=1)
    add_para(
        doc,
        f"Organization / Company Name: {BLANK}",
        size=12,
        align=WD_ALIGN_PARAGRAPH.LEFT,
    )
    add_para(
        doc,
        f"Location / Mode: {BLANK}   (On-site / Online / Hybrid)",
        size=12,
        align=WD_ALIGN_PARAGRAPH.LEFT,
    )
    add_para(
        doc,
        f"Website / Product URL (if any): {BLANK}",
        size=12,
        align=WD_ALIGN_PARAGRAPH.LEFT,
        space_after=10,
    )
    add_para(
        doc,
        "During the internship, the primary product worked on was UNITIANS — a "
        "campus-focused web platform for United University–style student communities. "
        "The product domain is education / campus networking: authenticated students "
        "join a college structure, share campus and study posts, use utility tools, "
        "and interact through friend requests, stories, notifications, and private chat.",
        size=12,
        first_line_indent=Cm(1.25),
    )
    add_para(
        doc,
        "Work was carried out in a modern web stack (Next.js frontend with Supabase "
        "backend services) with deployment-oriented practices on Vercel. Day-to-day "
        "responsibilities included feature implementation, UI polish for new users, "
        "database and Row Level Security awareness, media upload handling, and "
        "iterative bug-fixing based on real usage scenarios.",
        size=12,
        first_line_indent=Cm(1.25),
    )
    add_para(
        doc,
        "Note: Fill organization name and mode above as applicable. If the internship "
        "was completed as an independent / own-project engagement, write that clearly "
        "and keep the product description consistent with the certificate.",
        size=11,
        align=WD_ALIGN_PARAGRAPH.LEFT,
    )

    # ========== CHAPTER 3 ==========
    page_break(doc)
    add_heading_custom(doc, "CHAPTER 3 – INTERNSHIP OBJECTIVES", level=1)
    add_para(
        doc,
        "The internship was planned around practical, measurable goals aligned with "
        "full-stack development and campus product needs:",
        size=12,
    )
    objectives = [
        "Gain practical exposure to building and shipping a real campus web product end-to-end.",
        "Apply academic concepts (databases, web programming, authentication, UI design) to production-like tasks.",
        "Implement secure login flows (email/password and Google OAuth) and profile onboarding.",
        "Build and refine student-facing modules: campus feed, study materials, favourites, and class tools.",
        "Improve performance and UX for media uploads, feed loading, and form inputs used daily by students.",
        "Work with cloud backend services (Supabase Auth, Postgres, Storage, RLS policies) and hosting on Vercel.",
        "Practice debugging, schema migration awareness, and documentation of fixes.",
        "Strengthen professional habits: clear UI copy, incremental delivery, and evidence-based testing.",
    ]
    for i, obj in enumerate(objectives, 1):
        add_para(doc, f"{i}. {obj}", size=12, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=4)

    # ========== CHAPTER 4 ==========
    page_break(doc)
    add_heading_custom(doc, "CHAPTER 4 – INTERNSHIP DURATION AND ACTIVITIES", level=1)
    add_heading_custom(doc, "4.1 Duration Summary", level=2)
    simple_table(
        doc,
        ["Field", "Details"],
        [
            ["Organization", BLANK],
            ["Domain", "Full-Stack Web Development / Campus Platform"],
            ["Start Date", BLANK],
            ["End Date", BLANK],
            ["Mode", "____________________ (Online / Offline / Hybrid)"],
            ["Supervisor / Mentor", BLANK],
        ],
        col_widths=[Inches(2.4), Inches(4.0)],
    )

    add_heading_custom(doc, "4.2 Week-wise Activity Summary", level=2)
    add_para(
        doc,
        "Fill actual calendar weeks as needed. Sample activity themes below reflect "
        "UNITIANS development work; adjust rows to match your real timeline.",
        size=11,
    )
    simple_table(
        doc,
        ["Week", "Focus / Activities", "Outcome"],
        [
            [
                "1",
                "Project setup, auth basics, onboarding fields (college/class/section)",
                "Students can sign up and complete campus profile",
            ],
            [
                "2",
                "Campus feed, posts, likes/comments, study post metadata",
                "Working social + study sharing loop",
            ],
            [
                "3",
                "Tools: timetable, attendance projection, study materials finder",
                "Utility tools usable from Tools hub",
            ],
            [
                "4",
                "Friends, stories, notifications, messaging basics",
                "Social graph and chat pathways",
            ],
            [
                "5",
                "Admin directory, roles, templates; upload speed & UX polish",
                "Admin can manage structure; smoother uploads",
            ],
            [
                "6",
                "Bug fixes (schema/media fields, integers, copy), deploy checks",
                "More stable production behaviour",
            ],
        ],
        col_widths=[Inches(0.8), Inches(3.4), Inches(2.2)],
    )

    # ========== CHAPTER 5 ==========
    page_break(doc)
    add_heading_custom(doc, "CHAPTER 5 – TECHNOLOGIES AND TOOLS USED", level=1)
    add_para(
        doc,
        "Only technologies actually used in UNITIANS development are listed below.",
        size=12,
    )
    simple_table(
        doc,
        ["Technology / Tool", "Where / Why It Was Used"],
        [
            ["Next.js (App Router)", "Main web application framework and routing"],
            ["React / TypeScript", "UI components and type-safe application logic"],
            ["Tailwind CSS", "Responsive layout and consistent dark campus UI"],
            ["Supabase Auth", "Email/password and Google sign-in sessions"],
            ["Supabase Postgres", "Profiles, posts, tools data, RLS-backed tables"],
            ["Supabase Storage", "Avatars, post images, PDFs, story media"],
            ["Vercel", "Hosting, previews, and production deployment"],
            ["Git / GitHub", "Version control and collaborative change history"],
            ["Playwright / Vitest (as used)", "Automated checks and unit tests where present"],
        ],
        col_widths=[Inches(2.5), Inches(3.9)],
    )
    add_para(
        doc,
        "Supporting practices included SQL migration/patch scripts for schema updates, "
        "client-side image compression before upload, and careful handling of optional "
        "database columns so older schemas do not break posting flows.",
        size=12,
        first_line_indent=Cm(1.25),
    )

    # ========== CHAPTER 6 ==========
    page_break(doc)
    add_heading_custom(doc, "CHAPTER 6 – INTERNSHIP WORK / PROJECT DESCRIPTION", level=1)

    add_heading_custom(doc, "6.1 Project / Work Title", level=2)
    add_para(
        doc,
        "UNITIANS – Campus Community Platform (full-stack student web application).",
        size=12,
    )

    add_heading_custom(doc, "6.2 Problem Statement", level=2)
    add_para(
        doc,
        "College students need a trusted campus space that combines classmates’ updates, "
        "study notes discovery, and everyday academic utilities. Generic social apps are "
        "not structured around college → class → semester → section, and scattered tools "
        "(timetable sheets, attendance calculators, notice groups) create friction. "
        "UNITIANS addresses this by providing an authenticated, college-scoped platform "
        "with feed, study filters, class announcements, and tools in one product.",
        size=12,
        first_line_indent=Cm(1.25),
    )

    add_heading_custom(doc, "6.3 Solution Overview", level=2)
    add_para(
        doc,
        "The solution is a Next.js web client backed by Supabase. After login, students "
        "complete onboarding (college, class, semester, section, College ID). The home "
        "feed shows campus and study posts with filters. A Tools area hosts Image Finder, "
        "Attendance, Timetable, Favourites, Study Materials, and staff announcements. "
        "Friends, stories, notifications, and messaging support campus social interaction. "
        "Admins manage colleges, classes, subjects, roles, and timetable templates.",
        size=12,
        first_line_indent=Cm(1.25),
    )

    add_heading_custom(doc, "6.4 Major Features / Responsibilities", level=2)
    for t in (
        "Authentication: login/signup, Google OAuth callback, password reset OTP flow, email verification helpers.",
        "Onboarding and profile: campus fields, College ID, avatar handling (including university photo import path).",
        "Feed & posts: campus/study posts, likes, favourites, comments UI, study metadata (subject, unit, year).",
        "Study materials finder: saved filters, verified/popular options, search over study posts.",
        "Class tools: weekly timetable grid with templates; attendance projection from lectures and leave dates.",
        "Social: friend requests, stories rail, notifications, private messages (text/media where enabled).",
        "Admin: directory CRUD, role assignments, timetable template editor, popular threshold settings.",
        "Reliability/UX: upload preparation/compression, schema-tolerant inserts, IntInput for numbers, short English UI copy.",
    ):
        bullet(doc, t)

    add_heading_custom(doc, "6.5 Architecture / Workflow", level=2)
    add_para(
        doc,
        "High-level flow: Browser (Next.js App Router UI) → Supabase Auth session → "
        "Postgres queries under RLS → Storage for media → Vercel deployment. "
        "Middleware protects routes; client libraries call Supabase for CRUD; "
        "demo mode can run locally without live cloud credentials for development demos.",
        size=12,
        first_line_indent=Cm(1.25),
    )
    add_para(
        doc,
        "Typical study-upload workflow: user selects Study post → chooses class/semester/"
        "subject/unit/year (recent subjects remembered) → picks image/PDF (compressed on "
        "pick) → insert post row (optional columns retried if schema cache misses) → "
        "post appears in feed / study finder.",
        size=12,
        first_line_indent=Cm(1.25),
    )

    add_heading_custom(doc, "6.6 Evidence of Work (Screenshots)", level=2)
    add_para(
        doc,
        "Replace each placeholder with a clear screenshot from your deployment or local run. "
        "Refer to figures in the text (for example, “as shown in Figure 6.1”).",
        size=11,
    )
    figure_placeholder(doc, "Figure 6.1: Login / Continue with Google screen")
    figure_placeholder(doc, "Figure 6.2: Home feed with Study / My class filters")
    figure_placeholder(doc, "Figure 6.3: Study post composer with subject fields")
    figure_placeholder(doc, "Figure 6.4: Tools hub (Attendance / Timetable / Study Materials)")
    figure_placeholder(doc, "Figure 6.5: Admin or timetable template screen (if applicable)")

    add_para(
        doc,
        "Source repository / deployment (fill if shareable):",
        size=12,
    )
    add_para(doc, f"GitHub: {BLANK}", size=12, align=WD_ALIGN_PARAGRAPH.LEFT)
    add_para(doc, f"Live URL: {BLANK}", size=12, align=WD_ALIGN_PARAGRAPH.LEFT)

    # ========== CHAPTER 7 ==========
    page_break(doc)
    add_heading_custom(doc, "CHAPTER 7 – SKILLS AND LEARNING OUTCOMES", level=1)

    add_heading_custom(doc, "7.1 Technical Skills", level=2)
    for t in (
        "Component-driven UI with React and Next.js App Router patterns.",
        "Typed application logic with TypeScript across pages, libs, and UI widgets.",
        "Relational data modelling for campus entities and feed interactions in Postgres.",
        "Auth session handling, OAuth redirect awareness, and profile lifecycle.",
        "File upload pipelines (validation, compression, storage paths, progress UX).",
        "Defensive API/schema handling when production databases lag behind new columns.",
        "Basic automated testing mindset (unit tests / e2e where configured).",
    ):
        bullet(doc, t)

    add_heading_custom(doc, "7.2 Problem-Solving Skills", level=2)
    for t in (
        "Tracing user-facing errors (for example, missing media_name column) to schema/cache causes.",
        "Improving forms where numeric inputs blocked natural typing (leading zeros / stuck zero).",
        "Balancing feature richness with simplicity for first-time student users.",
        "Prioritizing performance: feed pagination, lazy comments, dynamic imports for heavy widgets.",
    ):
        bullet(doc, t)

    add_heading_custom(doc, "7.3 Professional / Soft Skills", level=2)
    for t in (
        "Writing short, clear English UI strings for a mixed student audience.",
        "Iterating from feedback and real usage rather than over-documenting theory.",
        "Organizing work into modules (auth, feed, tools, admin) with readable structure.",
        "Documenting setup/SQL patches so another developer or mentor can reproduce steps.",
    ):
        bullet(doc, t)

    add_heading_custom(doc, "7.4 Industry / Workflow Exposure", level=2)
    add_para(
        doc,
        "The internship exposed a realistic product loop: define a student problem, "
        "implement a vertical slice, deploy, observe failures, patch schema or UI, and "
        "re-test. Collaboration happened through code history, feature branches, and "
        "checklist-style verification rather than only classroom assignments.",
        size=12,
        first_line_indent=Cm(1.25),
    )

    # ========== CHAPTER 8 ==========
    page_break(doc)
    add_heading_custom(doc, "CHAPTER 8 – PROBLEMS FACED AND SOLUTIONS", level=1)
    simple_table(
        doc,
        ["Problem / Challenge", "Approach / Solution"],
        [
            [
                "Post upload failed with media_name / schema cache errors",
                "Omit optional columns and retry inserts; provide SQL patch notes for Supabase",
            ],
            [
                "Integer fields hard to edit when value is 0",
                "Introduced string-while-focused IntInput; strip leading zeros on blur",
            ],
            [
                "Slow or heavy feeling on home / uploads",
                "Compress-on-pick, progress UI, feed pagination, deferred comment loading",
            ],
            [
                "Google login confusion (where to configure keys)",
                "Documented Supabase Auth provider setup vs Vercel hosting role",
            ],
            [
                "Long / unclear UI copy for new students",
                "Shortened English labels across tools, composer, onboarding, settings",
            ],
            [
                "Empty avatar despite College ID / UUID",
                "Auto-fetch university photo (Image Finder path) when avatar missing; photo controls in Settings",
            ],
        ],
        col_widths=[Inches(3.0), Inches(3.4)],
    )
    add_para(
        doc,
        "These issues were genuine implementation challenges. Solutions focused on "
        "student-visible reliability rather than rewriting the entire stack.",
        size=12,
        first_line_indent=Cm(1.25),
    )

    # ========== CHAPTER 9 ==========
    page_break(doc)
    add_heading_custom(doc, "CHAPTER 9 – PROFESSIONAL EXPERIENCE", level=1)
    add_para(
        doc,
        "Professionally, the internship reinforced communication with mentors/reviewers, "
        "keeping changes reviewable, and respecting deadlines for feature slices. Working "
        "on a campus product required thinking about privacy (college-scoped data), "
        "clarity for first-time users, and honesty in what was actually shipped.",
        size=12,
        first_line_indent=Cm(1.25),
    )
    add_para(
        doc,
        "Academic topics such as databases, web technologies, and software engineering "
        "practices became concrete: migrations must match production; auth is a product "
        "feature, not only a theory chapter; and performance shows up as user patience. "
        "Documentation (setup notes, SQL patches, concise report writing) was treated as "
        "part of delivery, not an afterthought.",
        size=12,
        first_line_indent=Cm(1.25),
    )
    add_para(
        doc,
        f"Additional notes / team practices (optional): {BLANK}",
        size=12,
        align=WD_ALIGN_PARAGRAPH.LEFT,
    )

    # ========== CHAPTER 10 ==========
    page_break(doc)
    add_heading_custom(doc, "CHAPTER 10 – CONCLUSION", level=1)
    add_para(
        doc,
        "The summer internship provided hands-on experience building UNITIANS, a "
        "full-stack campus community platform. Major work spanned authentication and "
        "onboarding, campus/study feeds, class tools (timetable, attendance, study "
        "materials), social features, admin structure, and production-minded fixes for "
        "uploads, schema drift, and usability.",
        size=12,
        first_line_indent=Cm(1.25),
    )
    add_para(
        doc,
        "Key technologies practiced include Next.js, TypeScript, Supabase, and Vercel. "
        "Beyond tools, the internship developed debugging discipline, empathy for student "
        "users, and the habit of shipping incremental improvements. Future learning may "
        "include deeper observability, richer moderation tools, and broader campus "
        "integrations — built on the same foundation of real student workflows.",
        size=12,
        first_line_indent=Cm(1.25),
    )
    add_para(
        doc,
        "Overall, the internship successfully connected BCA coursework with practical "
        "software construction and is submitted here for academic assessment under "
        "CAPCMC315P.",
        size=12,
        first_line_indent=Cm(1.25),
    )

    # ========== REFERENCES ==========
    page_break(doc)
    add_heading_custom(doc, "REFERENCES", level=1)
    refs = [
        "Next.js Documentation. Vercel. https://nextjs.org/docs (Accessed: ____ / ____ / ______).",
        "React Documentation. Meta Open Source. https://react.dev (Accessed: ____ / ____ / ______).",
        "Supabase Documentation (Auth, Database, Storage). https://supabase.com/docs (Accessed: ____ / ____ / ______).",
        "TypeScript Handbook. https://www.typescriptlang.org/docs/ (Accessed: ____ / ____ / ______).",
        "United University – Department of Computer Applications, Internship Assessment Report Guidelines (BCA & MCA – 3rd Semester), June–July 2026.",
        "UNITIANS / uutools project repository and deployment (fill official links if publicly shareable): ____________________",
        "Organization-provided training material / internal notes (if any): ____________________",
    ]
    for i, r in enumerate(refs, 1):
        add_para(doc, f"[{i}] {r}", size=12, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=6)

    # ========== APPENDIX ==========
    page_break(doc)
    add_heading_custom(doc, "APPENDIX", level=1)
    add_heading_custom(doc, "A. Checklist of Supporting Evidence", level=2)
    for t in (
        f"Internship completion certificate attached: Yes / No   ({BLANK})",
        f"Offer / joining letter (if any): {BLANK}",
        f"GitHub repository link: {BLANK}",
        f"Deployment / live demo link: {BLANK}",
        "Project screenshots included in Chapter 6: Yes / No (update figures)",
        f"Additional evidence (work log / attendance): {BLANK}",
    ):
        bullet(doc, t)

    add_heading_custom(doc, "B. Extra Screenshot Pages (Optional)", level=2)
    add_para(
        doc,
        "Use the following blank figure slots if you need more evidence pages.",
        size=11,
    )
    figure_placeholder(doc, "Figure A.1: ____________________")
    figure_placeholder(doc, "Figure A.2: ____________________")
    figure_placeholder(doc, "Figure A.3: ____________________")

    add_para(doc, "", space_after=20)
    add_para(
        doc,
        "— End of Internship Assessment Report —",
        size=11,
        bold=True,
        align=WD_ALIGN_PARAGRAPH.CENTER,
    )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    build()
