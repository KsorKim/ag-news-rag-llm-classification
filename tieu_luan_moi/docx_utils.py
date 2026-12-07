# -*- coding: utf-8 -*-
"""
tieu_luan_moi/docx_utils.py
Tiện ích dựng tài liệu Word chuẩn học thuật theo quy định Danh-gia-2026IE46.pdf:
- Khổ A4, lề Trên 2 cm, Dưới 2 cm, Trái 3 cm, Phải 2 cm
- Font Times New Roman 13pt, giãn dòng 1,4
- Trang bìa đúng mẫu trang 3 Danh-gia-2026IE46.pdf
- Mục lục tự động đồng bộ số trang thực tế qua Word COM + PyMuPDF
"""

import os
import re
import copy
import shutil
import subprocess
import docx
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

FONT_NAME = "Times New Roman"
NAVY = RGBColor(15, 41, 66)
DARK_BLUE = RGBColor(30, 58, 138)
BODY_COLOR = RGBColor(20, 25, 35)
MUTED_COLOR = RGBColor(80, 90, 105)


def set_rpr_font(rPr, font_name=FONT_NAME, size_pt=None, bold=None, italic=None, color_hex=None):
    """Ép buộc font Times New Roman cho mọi thuộc tính ascii, hAnsi, eastAsia, cs trong XML."""
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), font_name)
    rFonts.set(qn("w:hAnsi"), font_name)
    rFonts.set(qn("w:eastAsia"), font_name)
    rFonts.set(qn("w:cs"), font_name)

    if size_pt is not None:
        half_pts = str(int(round(size_pt * 2)))
        for tag in ("w:sz", "w:szCs"):
            el = rPr.find(qn(tag))
            if el is None:
                el = OxmlElement(tag)
                rPr.append(el)
            el.set(qn("w:val"), half_pts)

    if bold is not None:
        for tag in ("w:b", "w:bCs"):
            el = rPr.find(qn(tag))
            if bold:
                if el is None:
                    el = OxmlElement(tag)
                    rPr.append(el)
                el.attrib.pop(qn("w:val"), None)
            elif el is not None:
                rPr.remove(el)

    if italic is not None:
        for tag in ("w:i", "w:iCs"):
            el = rPr.find(qn(tag))
            if italic:
                if el is None:
                    el = OxmlElement(tag)
                    rPr.append(el)
                el.attrib.pop(qn("w:val"), None)
            elif el is not None:
                rPr.remove(el)

    if color_hex is not None:
        el = rPr.find(qn("w:color"))
        if el is None:
            el = OxmlElement("w:color")
            rPr.append(el)
        el.set(qn("w:val"), color_hex)


def configure_document_styles(doc):
    """Thiết lập chuẩn Times New Roman 13pt, giãn dòng 1.4 cho toàn bộ style tài liệu."""
    styles_elm = doc.styles.element
    docDefaults = styles_elm.find(qn("w:docDefaults"))
    if docDefaults is not None:
        rPrDefault = docDefaults.find(qn("w:rPrDefault"))
        if rPrDefault is not None:
            rPr = rPrDefault.find(qn("w:rPr"))
            if rPr is None:
                rPr = OxmlElement("w:rPr")
                rPrDefault.append(rPr)
            set_rpr_font(rPr, FONT_NAME, size_pt=13)

    normal = doc.styles["Normal"]
    normal.font.name = FONT_NAME
    normal.font.size = Pt(13)
    normal.font.color.rgb = BODY_COLOR
    normal.paragraph_format.line_spacing = 1.4
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    set_rpr_font(normal.element.get_or_add_rPr(), FONT_NAME, size_pt=13, color_hex="141923")

    heading_specs = {
        "Heading 1": (15, True, False, "0F2942", 14, 6),
        "Heading 2": (14, True, False, "1E3A8A", 11, 5),
        "Heading 3": (13, True, True, "1E293B", 8, 4),
    }
    for style_name, (sz, b, it, hex_c, sb, sa) in heading_specs.items():
        if style_name in doc.styles:
            st = doc.styles[style_name]
            st.font.name = FONT_NAME
            st.font.size = Pt(sz)
            st.font.bold = b
            st.font.italic = it
            st.paragraph_format.line_spacing = 1.35
            st.paragraph_format.space_before = Pt(sb)
            st.paragraph_format.space_after = Pt(sa)
            st.paragraph_format.keep_with_next = True
            set_rpr_font(st.element.get_or_add_rPr(), FONT_NAME, size_pt=sz, bold=b, italic=it, color_hex=hex_c)

    for st in doc.styles:
        if st.type == docx.enum.style.WD_STYLE_TYPE.TABLE:
            rPr = st.element.get_or_add_rPr()
            set_rpr_font(rPr, FONT_NAME)


def configure_a4_margins(section):
    """Khổ A4, lề Trên 2cm, Dưới 2cm, Trái 3cm, Phải 2cm."""
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(3.0)
    section.right_margin = Cm(2.0)
    section.header_distance = Cm(1.0)
    section.footer_distance = Cm(1.1)


def add_cover_page_border(section):
    """Khung viền đôi trang nhã cho trang bìa (Section 0)."""
    sectPr = section._sectPr
    pgBorders = parse_xml(
        f'<w:pgBorders {nsdecls("w")} w:offsetFrom="page">'
        f'  <w:top w:val="double" w:sz="12" w:space="24" w:color="1E3A8A"/>'
        f'  <w:left w:val="double" w:sz="12" w:space="24" w:color="1E3A8A"/>'
        f'  <w:bottom w:val="double" w:sz="12" w:space="24" w:color="1E3A8A"/>'
        f'  <w:right w:val="double" w:sz="12" w:space="24" w:color="1E3A8A"/>'
        f'</w:pgBorders>'
    )
    sectPr.append(pgBorders)


def set_section_page_numbering(section, fmt="decimal", start=None):
    sectPr = section._sectPr
    for existing in sectPr.findall(qn("w:pgNumType")):
        sectPr.remove(existing)
    attrs = f'w:fmt="{fmt}"'
    if start is not None:
        attrs += f' w:start="{start}"'
    sectPr.append(parse_xml(f'<w:pgNumType {nsdecls("w")} {attrs}/>'))


def add_field(paragraph, field_text, size_pt=11, bold=False, color=MUTED_COLOR):
    for kind in ("begin", "instr", "separate", "end"):
        r = paragraph.add_run()
        r.font.name = FONT_NAME
        r.font.size = Pt(size_pt)
        r.font.bold = bold
        if color:
            r.font.color.rgb = color
        set_rpr_font(r._r.get_or_add_rPr(), FONT_NAME, size_pt=size_pt, bold=bold)
        if kind == "begin":
            r._r.append(parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="begin"/>'))
        elif kind == "instr":
            r._r.append(parse_xml(f'<w:instrText {nsdecls("w")} xml:space="preserve"> {field_text} </w:instrText>'))
        elif kind == "separate":
            r._r.append(parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="separate"/>'))
        elif kind == "end":
            r._r.append(parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="end"/>'))


def setup_footer_and_header(section, left_label="Tiểu luận Học phần: Học Máy — Trường ĐH Quy Nhơn", show_header=True):
    section.different_first_page_header_footer = False
    header = section.header
    header.is_linked_to_previous = False
    if show_header:
        hp = header.paragraphs[0]
        hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        hp.paragraph_format.space_after = Pt(2)
        pPr = hp._p.get_or_add_pPr()
        pPr.append(parse_xml(
            f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="4" w:space="2" w:color="CBD5E1"/></w:pBdr>'
        ))
        add_run(hp, "Phân loại văn bản tin tức với kiến trúc RAG-LLM (AG News Benchmark)", size=10, italic=True, color=MUTED_COLOR)
    else:
        header.paragraphs[0].text = ""

    footer = section.footer
    footer.is_linked_to_previous = False
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fp.paragraph_format.space_before = Pt(2)
    pPr = fp._p.get_or_add_pPr()
    pPr.append(parse_xml(
        f'<w:pBdr {nsdecls("w")}><w:top w:val="single" w:sz="4" w:space="2" w:color="CBD5E1"/></w:pBdr>'
    ))
    add_run(fp, f"{left_label}   |   Trang ", size=10.5, italic=False, color=MUTED_COLOR)
    add_field(fp, "PAGE", size_pt=10.5, bold=True, color=NAVY)


def add_run(p, text, size=13, bold=False, italic=False, color=BODY_COLOR, subscript=False, superscript=False):
    r = p.add_run(text)
    r.font.name = FONT_NAME
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.subscript = subscript
    r.font.superscript = superscript
    if color is not None:
        r.font.color.rgb = color
    set_rpr_font(r._r.get_or_add_rPr(), FONT_NAME, size_pt=size, bold=bold, italic=italic)
    return r


def add_body_p(doc, parts, align=WD_ALIGN_PARAGRAPH.JUSTIFY, first_line_indent_cm=0.0, space_after=6, line_spacing=1.4):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.line_spacing = line_spacing
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    if first_line_indent_cm:
        p.paragraph_format.first_line_indent = Cm(first_line_indent_cm)

    if isinstance(parts, str):
        add_run(p, parts, size=13)
    else:
        for item in parts:
            if isinstance(item, str):
                add_run(p, item, size=13)
            elif isinstance(item, tuple):
                txt = item[0]
                opts = item[1] if len(item) > 1 else {}
                add_run(
                    p,
                    txt,
                    size=opts.get("size", 13),
                    bold=opts.get("bold", False),
                    italic=opts.get("italic", False),
                    color=opts.get("color", BODY_COLOR),
                    subscript=opts.get("sub", False),
                    superscript=opts.get("sup", False),
                )
    return p


def add_bullet_p(doc, lead_bold, text, level=0, space_after=4):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.4
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    left_indent = 0.6 + level * 0.6
    p.paragraph_format.left_indent = Cm(left_indent)
    p.paragraph_format.first_line_indent = Cm(-0.4)
    marker = "•  " if level == 0 else "–  "
    add_run(p, marker, size=13, bold=True, color=DARK_BLUE)
    if lead_bold:
        add_run(p, lead_bold, size=13, bold=True, color=BODY_COLOR)
    if isinstance(text, str):
        add_run(p, text, size=13, color=BODY_COLOR)
    else:
        for item in text:
            if isinstance(item, str):
                add_run(p, item, size=13)
            elif isinstance(item, tuple):
                txt, opts = item[0], item[1]
                add_run(
                    p, txt,
                    size=opts.get("size", 13),
                    bold=opts.get("bold", False),
                    italic=opts.get("italic", False),
                    color=opts.get("color", BODY_COLOR),
                    subscript=opts.get("sub", False),
                    superscript=opts.get("sup", False),
                )
    return p


def add_heading_block(doc, text, level=1, page_break_before=False):
    if page_break_before:
        doc.add_page_break()
    h = doc.add_heading(level=level)
    h.alignment = WD_ALIGN_PARAGRAPH.LEFT
    h.paragraph_format.keep_with_next = True
    if level == 1:
        sz, col, sb, sa, it = 15, NAVY, 12, 6, False
    elif level == 2:
        sz, col, sb, sa, it = 14, DARK_BLUE, 10, 4, False
    else:
        sz, col, sb, sa, it = 13, NAVY, 8, 3, True
    h.paragraph_format.space_before = Pt(sb)
    h.paragraph_format.space_after = Pt(sa)
    h.paragraph_format.line_spacing = 1.35
    add_run(h, text, size=sz, bold=True, italic=it, color=col)
    if level == 1:
        pPr = h._p.get_or_add_pPr()
        pPr.append(parse_xml(
            f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="8" w:space="3" w:color="1E3A8A"/></w:pBdr>'
        ))
    return h


def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top=90, bottom=90, left=120, right=120):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'  <w:top w:w="{top}" w:type="dxa"/>'
        f'  <w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'  <w:left w:w="{left}" w:type="dxa"/>'
        f'  <w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    tcPr.append(tcMar)


def set_row_cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))


def set_row_header(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))


def set_academic_table_borders(table, border_color="94A3B8"):
    tblPr = table._tbl.tblPr
    tblBorders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="12" w:space="0" w:color="1E3A8A"/>'
        f'  <w:bottom w:val="single" w:sz="12" w:space="0" w:color="1E3A8A"/>'
        f'  <w:left w:val="single" w:sz="4" w:space="0" w:color="{border_color}"/>'
        f'  <w:right w:val="single" w:sz="4" w:space="0" w:color="{border_color}"/>'
        f'  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="{border_color}"/>'
        f'  <w:insideV w:val="single" w:sz="4" w:space="0" w:color="{border_color}"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(tblBorders)


def add_styled_table(doc, caption, headers, rows, col_widths_cm=None, highlight_substr=None, center_cols=None, font_size=11):
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_cap.paragraph_format.space_before = Pt(8)
    p_cap.paragraph_format.space_after = Pt(4)
    p_cap.paragraph_format.line_spacing = 1.3
    p_cap.paragraph_format.keep_with_next = True
    add_run(p_cap, caption, size=12, bold=True, color=NAVY)

    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_academic_table_borders(tbl)

    center_set = set(center_cols or [])

    hdr_row = tbl.rows[0]
    set_row_cant_split(hdr_row)
    set_row_header(hdr_row)
    for j, h_text in enumerate(headers):
        cell = hdr_row.cells[j]
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_background(cell, "1E3A8A")
        set_cell_margins(cell, top=100, bottom=100, left=100, right=100)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.2
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        add_run(p, str(h_text), size=font_size, bold=True, color=RGBColor(255, 255, 255))

    for i, r_data in enumerate(rows):
        row = tbl.rows[i + 1]
        set_row_cant_split(row)
        is_hl = bool(highlight_substr and any(highlight_substr in str(x) for x in r_data))
        bg = "E0F2FE" if is_hl else ("F8FAFC" if i % 2 == 1 else "FFFFFF")
        for j, val in enumerate(r_data):
            cell = row.cells[j]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_background(cell, bg)
            set_cell_margins(cell, top=80, bottom=80, left=100, right=100)
            p = cell.paragraphs[0]
            p.paragraph_format.line_spacing = 1.25
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j in center_set else WD_ALIGN_PARAGRAPH.LEFT
            add_run(p, str(val), size=font_size, bold=(is_hl and j == 0), color=BODY_COLOR)

    if col_widths_cm and len(col_widths_cm) == len(headers):
        for row in tbl.rows:
            for j, w_cm in enumerate(col_widths_cm):
                row.cells[j].width = Cm(w_cm)

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(0)
    p_sp.paragraph_format.space_after = Pt(4)
    return tbl


def add_equation(doc, eq_parts, eq_number):
    tbl = doc.add_table(rows=1, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tblPr = tbl._tbl.tblPr
    tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="none"/><w:bottom w:val="none"/>'
        f'  <w:left w:val="none"/><w:right w:val="none"/>'
        f'  <w:insideH w:val="none"/><w:insideV w:val="none"/>'
        f'</w:tblBorders>'
    ))
    row = tbl.rows[0]
    set_row_cant_split(row)
    c0, c1 = row.cells[0], row.cells[1]
    c0.width = Cm(14.0)
    c1.width = Cm(2.0)
    c0.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    c1.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    set_cell_margins(c0, top=60, bottom=60, left=60, right=60)
    set_cell_margins(c1, top=60, bottom=60, left=20, right=20)

    p0 = c0.paragraphs[0]
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p0.paragraph_format.line_spacing = 1.3
    p0.paragraph_format.space_after = Pt(0)
    if isinstance(eq_parts, str):
        add_run(p0, eq_parts, size=13, italic=True, color=NAVY)
    else:
        for item in eq_parts:
            if isinstance(item, str):
                add_run(p0, item, size=13, color=NAVY)
            else:
                txt, opts = item[0], item[1]
                add_run(
                    p0, txt,
                    size=opts.get("size", 13),
                    bold=opts.get("bold", False),
                    italic=opts.get("italic", False),
                    color=opts.get("color", NAVY),
                    subscript=opts.get("sub", False),
                    superscript=opts.get("sup", False),
                )

    p1 = c1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p1.paragraph_format.space_after = Pt(0)
    add_run(p1, f"({eq_number})", size=12.5, bold=False, color=MUTED_COLOR)

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_after = Pt(3)


def add_callout_box(doc, title, paragraphs, bg_hex="F0F9FF", border_hex="0284C7"):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    row = tbl.rows[0]
    set_row_cant_split(row)
    cell = row.cells[0]
    cell.width = Cm(16.0)
    set_cell_background(cell, bg_hex)
    set_cell_margins(cell, top=110, bottom=110, left=180, right=160)
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'  <w:left w:val="single" w:sz="24" w:space="0" w:color="{border_hex}"/>'
        f'  <w:top w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f'  <w:right w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f'  <w:bottom w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f'</w:tcBorders>'
    ))

    p0 = cell.paragraphs[0]
    p0.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p0.paragraph_format.line_spacing = 1.35
    p0.paragraph_format.space_after = Pt(4)
    add_run(p0, title, size=12.5, bold=True, color=NAVY)

    for idx, text in enumerate(paragraphs):
        p = cell.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.35
        p.paragraph_format.space_after = Pt(2 if idx < len(paragraphs) - 1 else 0)
        add_run(p, text, size=12, color=BODY_COLOR)

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_after = Pt(4)


def add_cli_block(doc, title, text_content):
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_title.paragraph_format.space_before = Pt(6)
    p_title.paragraph_format.space_after = Pt(2)
    p_title.paragraph_format.keep_with_next = True
    add_run(p_title, title, size=11.5, bold=True, color=DARK_BLUE)

    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    cell = tbl.rows[0].cells[0]
    cell.width = Cm(16.0)
    set_cell_background(cell, "F8FAFC")
    set_cell_margins(cell, top=100, bottom=100, left=140, right=140)
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'  <w:left w:val="single" w:sz="16" w:space="0" w:color="334155"/>'
        f'  <w:top w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f'  <w:right w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f'  <w:bottom w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f'</w:tcBorders>'
    ))

    lines = text_content.strip("\n").split("\n")
    for idx, line in enumerate(lines):
        p = cell.paragraphs[0] if idx == 0 else cell.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(1)
        add_run(p, line if line else " ", size=10.5, color=RGBColor(30, 41, 59))

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_after = Pt(4)


def add_figure(doc, image_path, caption_text, width_cm=15.0):
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Không tìm thấy tệp hình ảnh: {image_path}")

    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(8)
    p_img.paragraph_format.space_after = Pt(4)
    p_img.paragraph_format.keep_with_next = True
    run = p_img.add_run()
    run.add_picture(image_path, width=Cm(width_cm))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(8)
    p_cap.paragraph_format.line_spacing = 1.3
    add_run(p_cap, caption_text, size=11.5, bold=True, italic=True, color=NAVY)


def _add_behind_page_image(p, img_path, x_cm, y_cm, w_cm, h_cm):
    """Chèn ảnh nền ẩn dưới chữ (behindDoc=1) cố định theo trang A4 cho khung viền bìa."""
    r = p.add_run()
    r.add_picture(img_path, width=Cm(w_cm), height=Cm(h_cm))
    drawing = r._r.find(qn("w:drawing"))
    inline = drawing.find(qn("wp:inline"))
    graphic = inline.find(qn("a:graphic"))
    doc_pr = inline.find(qn("wp:docPr"))
    c_nv = inline.find(qn("wp:cNvGraphicFramePr"))

    x_emu = int(round(x_cm * 360000))
    y_emu = int(round(y_cm * 360000))
    cx_emu = int(round(w_cm * 360000))
    cy_emu = int(round(h_cm * 360000))

    anchor = parse_xml(
        f'<wp:anchor {nsdecls("wp", "a", "r")} '
        f'distT="0" distB="0" distL="0" distR="0" '
        f'simplePos="0" relativeHeight="251658240" behindDoc="1" '
        f'locked="0" layoutInCell="1" allowOverlap="1">'
        f'  <wp:simplePos x="0" y="0"/>'
        f'  <wp:positionH relativeFrom="page"><wp:posOffset>{x_emu}</wp:posOffset></wp:positionH>'
        f'  <wp:positionV relativeFrom="page"><wp:posOffset>{y_emu}</wp:posOffset></wp:positionV>'
        f'  <wp:extent cx="{cx_emu}" cy="{cy_emu}"/>'
        f'  <wp:effectExtent l="0" t="0" r="0" b="0"/>'
        f'  <wp:wrapNone/>'
        f'</wp:anchor>'
    )
    anchor.append(copy.deepcopy(doc_pr))
    anchor.append(copy.deepcopy(c_nv))
    anchor.append(copy.deepcopy(graphic))
    drawing.remove(inline)
    drawing.append(anchor)


def build_cover_page(doc, topic_title):
    """Trang bìa theo mẫu ĐH Quy Nhơn (logo, khung viền hoa văn và thông tin học viên 2 cột)."""
    sec0 = doc.sections[0]
    configure_a4_margins(sec0)
    sec0.different_first_page_header_footer = True

    charts_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "charts")
    border_path = os.path.join(charts_dir, "cover_border_qnu.jpg")
    logo_path = os.path.join(charts_dir, "logo_qnu.jpg")

    navy_src = RGBColor(0x00, 0x20, 0x4F)
    red_src = RGBColor(0xC0, 0x00, 0x00)
    blue_src = RGBColor(0x2F, 0x54, 0x96)
    black = RGBColor(0x00, 0x00, 0x00)

    p_uni = doc.add_paragraph()
    p_uni.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_uni.paragraph_format.line_spacing = 1.35
    p_uni.paragraph_format.space_before = Pt(4)
    p_uni.paragraph_format.space_after = Pt(4)
    if os.path.exists(border_path):
        _add_behind_page_image(p_uni, border_path, x_cm=2.20, y_cm=1.11, w_cm=17.54, h_cm=27.52)
    else:
        add_cover_page_border(sec0)
    add_run(p_uni, "TRƯỜNG ĐẠI HỌC QUY NHƠN\n", size=14, bold=True, color=navy_src)
    add_run(p_uni, "KHOA SƯ PHẠM\n", size=14, bold=True, color=navy_src)
    add_run(p_uni, "Trách nhiệm - Chuyên nghiệp - Chất lượng - Sáng tạo - Nhân văn", size=13, italic=True, color=navy_src)

    if os.path.exists(logo_path):
        p_logo = doc.add_paragraph()
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_logo.paragraph_format.space_before = Pt(34)
        p_logo.paragraph_format.space_after = Pt(34)
        p_logo.add_run().add_picture(logo_path, width=Cm(5.8))

    p_type = doc.add_paragraph()
    p_type.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_type.paragraph_format.line_spacing = 1.35
    p_type.paragraph_format.space_before = Pt(6)
    p_type.paragraph_format.space_after = Pt(12)
    add_run(p_type, "BÁO CÁO TIỂU LUẬN\n", size=18, bold=True, color=red_src)
    add_run(p_type, "HỌC PHẦN: HỌC MÁY", size=17, bold=True, color=red_src)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.line_spacing = 1.35
    p_title.paragraph_format.space_before = Pt(4)
    p_title.paragraph_format.space_after = Pt(36)
    add_run(p_title, topic_title, size=13.5, bold=True, italic=True, color=blue_src)

    tbl = doc.add_table(rows=1, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tblPr = tbl._tbl.tblPr
    tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="none"/><w:bottom w:val="none"/>'
        f'  <w:left w:val="none"/><w:right w:val="none"/>'
        f'  <w:insideH w:val="none"/><w:insideV w:val="none"/>'
        f'</w:tblBorders>'
    ))
    row = tbl.rows[0]
    set_row_cant_split(row)
    c_left, c_right = row.cells[0], row.cells[1]
    c_left.width = Cm(9.8)
    c_right.width = Cm(5.8)
    c_left.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    c_right.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    set_cell_margins(c_left, top=40, bottom=40, left=100, right=60)
    set_cell_margins(c_right, top=40, bottom=40, left=80, right=40)

    left_lines = [
        ("Họ và tên sinh viên: ", "Ksor Kim"),
        ("Mã sinh viên: ", "4651130060"),
        ("Lớp: ", "SP Tin K46"),
        ("Giảng viên hướng dẫn: ", "TS. Lê Quang Hùng"),
    ]
    for idx, (lbl, val) in enumerate(left_lines):
        p = c_left.paragraphs[0] if idx == 0 else c_left.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.line_spacing = 1.4
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(3)
        add_run(p, lbl + val, size=13, bold=False, color=black)

    right_lines = [
        ("Ngành: ", "Sư phạm Tin học"),
        ("Khoa: ", "Sư phạm"),
    ]
    for idx, (lbl, val) in enumerate(right_lines):
        p = c_right.paragraphs[0] if idx == 0 else c_right.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.line_spacing = 1.4
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(3)
        add_run(p, lbl + val, size=13, bold=False, color=black)

    p_loc = doc.add_paragraph()
    p_loc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_loc.paragraph_format.space_before = Pt(64)
    p_loc.paragraph_format.space_after = Pt(0)
    add_run(p_loc, "Quy Nhơn, tháng 12 năm 2026", size=13, bold=True, color=black)


def add_toc_entry(doc, title, page_label, level=1):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.line_spacing = 1.3
    p.paragraph_format.space_before = Pt(3 if level == 1 else 1)
    p.paragraph_format.space_after = Pt(1.5)
    indent_cm = {1: 0.0, 2: 0.5, 3: 1.0}.get(level, 0.0)
    if indent_cm > 0:
        p.paragraph_format.left_indent = Cm(indent_cm)
    p.paragraph_format.tab_stops.add_tab_stop(Cm(16.0), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)

    is_bold = (level == 1)
    sz = 12 if level <= 2 else 11.5
    col = NAVY if level == 1 else (DARK_BLUE if level == 2 else BODY_COLOR)
    add_run(p, title, size=sz, bold=is_bold, italic=(level == 3), color=col)
    add_run(p, "\t", size=sz, bold=False, color=MUTED_COLOR)
    add_run(p, str(page_label), size=sz, bold=is_bold, color=NAVY if is_bold else BODY_COLOR)


def build_front_matter(doc, toc_entries, abbreviations, tables_list, figures_list):
    sec1 = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_a4_margins(sec1)
    set_section_page_numbering(sec1, fmt="lowerRoman", start=1)
    setup_footer_and_header(sec1, left_label="Mục lục & Danh mục — Tiểu luận Học Máy", show_header=False)

    h_toc = doc.add_paragraph()
    h_toc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    h_toc.paragraph_format.space_before = Pt(4)
    h_toc.paragraph_format.space_after = Pt(12)
    add_run(h_toc, "MỤC LỤC", size=15, bold=True, color=NAVY)

    for level, title, page_label in toc_entries:
        add_toc_entry(doc, title, page_label, level=level)

    doc.add_page_break()

    h_abbr = doc.add_paragraph()
    h_abbr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    h_abbr.paragraph_format.space_before = Pt(4)
    h_abbr.paragraph_format.space_after = Pt(8)
    add_run(h_abbr, "DANH MỤC CÁC TỪ VIẾT TẮT", size=15, bold=True, color=NAVY)

    add_styled_table(
        doc,
        caption="Bảng danh mục các thuật ngữ và từ viết tắt sử dụng trong tiểu luận",
        headers=["Từ viết tắt", "Thuật ngữ tiếng Anh", "Nghĩa tiếng Việt"],
        rows=abbreviations,
        col_widths_cm=[3.0, 6.5, 6.5],
        center_cols=[0],
        font_size=11,
    )

    doc.add_page_break()

    h_list = doc.add_paragraph()
    h_list.alignment = WD_ALIGN_PARAGRAPH.CENTER
    h_list.paragraph_format.space_before = Pt(4)
    h_list.paragraph_format.space_after = Pt(8)
    add_run(h_list, "DANH MỤC BẢNG BIỂU VÀ HÌNH VẼ", size=15, bold=True, color=NAVY)

    p_tb = doc.add_paragraph()
    p_tb.paragraph_format.space_before = Pt(4)
    p_tb.paragraph_format.space_after = Pt(4)
    add_run(p_tb, "Danh mục bảng biểu", size=13, bold=True, color=DARK_BLUE)
    for b_id, b_desc in tables_list:
        add_bullet_p(doc, f"{b_id}: ", b_desc, level=0, space_after=3)

    p_fg = doc.add_paragraph()
    p_fg.paragraph_format.space_before = Pt(10)
    p_fg.paragraph_format.space_after = Pt(4)
    add_run(p_fg, "Danh mục hình vẽ và biểu đồ", size=13, bold=True, color=DARK_BLUE)
    for f_id, f_desc in figures_list:
        add_bullet_p(doc, f"{f_id}: ", f_desc, level=0, space_after=3)


def start_main_content_section(doc):
    sec2 = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_a4_margins(sec2)
    set_section_page_numbering(sec2, fmt="decimal", start=1)
    setup_footer_and_header(sec2, left_label="Tiểu luận Học phần: Học Máy — Trường ĐH Quy Nhơn", show_header=True)
    return sec2


def convert_docx_to_pdf_via_word(docx_path, pdf_path):
    """Xuất .docx sang .pdf qua Microsoft Word COM (dùng tệp tạm ASCII để tránh lỗi đường dẫn Unicode)."""
    work_dir = os.path.dirname(os.path.abspath(__file__))
    tmp_docx = os.path.join(work_dir, "_tmp_word_in.docx")
    tmp_pdf = os.path.join(work_dir, "_tmp_word_out.pdf")
    ps_file = os.path.join(work_dir, "_tmp_word_export.ps1")

    shutil.copy2(os.path.abspath(docx_path), tmp_docx)
    if os.path.exists(tmp_pdf):
        os.remove(tmp_pdf)

    ps_script = f'''
$w = New-Object -ComObject Word.Application
$w.Visible = $false
try {{
    $doc = $w.Documents.Open("{tmp_docx}")
    $doc.Fields.Update() | Out-Null
    $pages = $doc.ComputeStatistics(2)
    Write-Host "WORD_PAGES:$pages"
    $doc.SaveAs([ref]"{tmp_pdf}", [ref]17)
    $doc.Close([ref]$false)
}} finally {{
    $w.Quit()
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($w) | Out-Null
}}
'''
    with open(ps_file, "w", encoding="utf-8-sig") as f:
        f.write(ps_script)

    try:
        res = subprocess.run(["powershell", "-ExecutionPolicy", "Bypass", "-File", ps_file], capture_output=True, text=True)
        if res.returncode != 0 or not os.path.exists(tmp_pdf):
            raise RuntimeError(f"Word COM failed: {res.stderr}\n{res.stdout}")
        shutil.move(tmp_pdf, os.path.abspath(pdf_path))
    finally:
        for p in (ps_file, tmp_docx, tmp_pdf):
            if os.path.exists(p):
                try:
                    os.remove(p)
                except OSError:
                    pass
    return os.path.abspath(pdf_path)


def detect_heading_pages_in_pdf(pdf_path, toc_titles):
    """Quét PDF đã xuất từ Word để lấy số trang thực tế của từng mục theo đúng thứ tự."""
    import pymupdf

    pdf = pymupdf.open(pdf_path)
    total_pages = len(pdf)
    page_texts = [pdf[i].get_text("text") for i in range(total_pages)]
    pdf.close()

    def norm(s):
        return re.sub(r"\s+", " ", s.strip().lower())

    main_start_idx = None
    for idx, txt in enumerate(page_texts):
        if idx >= 2 and "1. giới thiệu chung" in norm(txt):
            if "MỤC LỤC" not in txt and txt.count("....") < 3 and "4.3. Thiết lập thực nghiệm" not in txt:
                main_start_idx = idx
                break
    if main_start_idx is None:
        main_start_idx = 4

    found_pages = {}
    roman_map = {1: "i", 2: "ii", 3: "iii", 4: "iv", 5: "v", 6: "vi", 7: "vii", 8: "viii", 9: "ix", 10: "x"}

    # 1. Xác định các mục phần đầu (La Mã)
    for idx in range(1, main_start_idx):
        raw_txt = page_texts[idx]
        if "MỤC LỤC" in raw_txt or raw_txt.count("....") >= 3:
            continue
        txt_norm = norm(raw_txt)
        for _, title in toc_titles:
            if title not in found_pages and norm(title) in txt_norm:
                found_pages[title] = roman_map.get(idx, str(idx))

    # 2. Xác định các mục phần chính (1, 2, 3...) theo thứ tự tăng dần để không bắt nhầm
    cursor_idx = main_start_idx
    for _, title in toc_titles:
        if title in found_pages:
            continue
        key = norm(title)
        for idx in range(cursor_idx, total_pages):
            lines_norm = [norm(line) for line in page_texts[idx].splitlines() if line.strip()]
            # Khớp chính xác theo dòng tiêu đề hoặc xuất hiện nguyên cụm
            matched = any(key == ln or ln.startswith(key) for ln in lines_norm) or (key in norm(page_texts[idx]))
            if matched:
                logical_page = idx - main_start_idx + 1
                found_pages[title] = str(logical_page)
                cursor_idx = idx
                break

    return total_pages, main_start_idx, found_pages
