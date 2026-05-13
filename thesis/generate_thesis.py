# -*- coding: utf-8 -*-
"""
Generate school-style thesis DOCX:
cover, TOC field, headings, header/footer, figures, references.
Run: python3 thesis/generate_thesis.py
Output: thesis/基于深度学习的图像识别算法研究与应用.docx
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "基于深度学习的图像识别算法研究与应用.docx"

sys.path.insert(0, str(ROOT))

from content import (  # noqa: E402
    ABSTRACT_ZH,
    ALGO,
    CONCLUSION,
    EXPERIMENT,
    INTRO,
    KEYWORDS_ZH,
    RELATED,
    REFERENCES,
    SYSTEM,
    TABLE_CAPTION,
    TABLE_ROWS,
)
from flowcharts import cnn_block_png, system_overview_png, training_loop_png  # noqa: E402


TITLE = "基于深度学习的图像识别算法研究与应用"


def _set_run_font(run, west: str = "Times New Roman", east: str = "宋体", size_pt: float = 12):
    run.font.name = west
    run._element.rPr.rFonts.set(qn("w:eastAsia"), east)
    run.font.size = Pt(size_pt)


def _set_doc_defaults(document: Document):
    normal = document.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    normal.font.size = Pt(12)
    pf = normal.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    pf.space_after = Pt(0)
    pf.first_line_indent = Cm(0.74)  # ~2 chars, school-like

    for lvl in range(1, 4):
        try:
            h = document.styles[f"Heading {lvl}"]
        except KeyError:
            continue
        h.font.name = "Times New Roman"
        h._element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")
        h.font.size = Pt(16 if lvl == 1 else (14 if lvl == 2 else 12))
        h.paragraph_format.space_before = Pt(6)
        h.paragraph_format.space_after = Pt(6)
        h.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
        h.paragraph_format.first_line_indent = Cm(0)


def _add_center_title_paragraph(document: Document, text: str, east: str = "黑体", size_pt: float = 18, bold: bool = True):
    p = document.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(10)
    p.paragraph_format.first_line_indent = Cm(0)
    run = p.add_run(text)
    run.bold = bold
    _set_run_font(run, west="Times New Roman", east=east, size_pt=size_pt)


def _add_body_paragraph(document: Document, text: str, first_indent: bool = True):
    p = document.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0.74) if first_indent else Cm(0)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    run = p.add_run(text)
    _set_run_font(run)


def _add_toc_field(document: Document):
    p = document.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    r = p.add_run("目  录")
    r.bold = True
    _set_run_font(r, east="黑体", size_pt=16)

    p2 = document.add_paragraph()
    p2.paragraph_format.first_line_indent = Cm(0)

    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), 'TOC \\o "1-3" \\h \\z \\u')
    p2._p.append(fld)

    hint = document.add_paragraph()
    hint.paragraph_format.first_line_indent = Cm(0)
    hr = hint.add_run(
        "（提示：在 Word 中打开后，右键目录区域选择“更新域”，再选“更新整个目录”，即可生成页码与引导线。）"
    )
    hr.font.size = Pt(10.5)
    _set_run_font(hr, size_pt=10.5)


def _add_page_number_footer(section):
    footer = section.footer
    p = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
    p.text = ""
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)

    run = p.add_run()
    r = run._r

    def _append(el):
        r.append(el)

    b1 = OxmlElement("w:fldChar")
    b1.set(qn("w:fldCharType"), "begin")
    _append(b1)

    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = " PAGE "
    _append(it)

    s = OxmlElement("w:fldChar")
    s.set(qn("w:fldCharType"), "separate")
    _append(s)

    e = OxmlElement("w:fldChar")
    e.set(qn("w:fldCharType"), "end")
    _append(e)


def _set_header_title(section, text: str):
    header = section.header
    hp = header.paragraphs[0] if header.paragraphs else header.add_paragraph()
    hp.text = ""
    hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = hp.add_run(text)
    run.font.size = Pt(9)
    _set_run_font(run, east="宋体", size_pt=9)


def _restart_page_numbering(section):
    sect_pr = section._sectPr
    pg = OxmlElement("w:pgNumType")
    pg.set(qn("w:start"), "1")
    sect_pr.append(pg)


def _cover(document: Document):
    for _ in range(3):
        document.add_paragraph()

    _add_center_title_paragraph(document, "【学校名称】", east="黑体", size_pt=22)
    _add_center_title_paragraph(document, "本科毕业论文（设计）", east="黑体", size_pt=16)
    document.add_paragraph()

    p = document.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(18)
    p.paragraph_format.first_line_indent = Cm(0)
    r = p.add_run("题  目：" + TITLE)
    r.bold = True
    _set_run_font(r, east="黑体", size_pt=18)

    document.add_paragraph()
    meta_lines = [
        "学    院：【填写学院】",
        "专    业：【填写专业】",
        "姓    名：【填写姓名】",
        "学    号：【填写学号】",
        "指导教师：【填写教师姓名】",
        "完成日期：2026年5月",
    ]
    for line in meta_lines:
        p2 = document.add_paragraph()
        p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p2.paragraph_format.first_line_indent = Cm(0)
        p2.paragraph_format.space_after = Pt(6)
        rr = p2.add_run(line)
        _set_run_font(rr, east="宋体", size_pt=14)


def _add_figure(document: Document, buf, caption: str, width_cm: float = 14.5):
    p = document.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    run = p.add_run()
    run.add_picture(buf, width=Cm(width_cm))

    cap = document.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.first_line_indent = Cm(0)
    cr = cap.add_run(caption)
    _set_run_font(cr, east="宋体", size_pt=10.5)


def _add_table(document: Document):
    p = document.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    pr = p.add_run(TABLE_CAPTION)
    pr.bold = True
    _set_run_font(pr, east="黑体", size_pt=10.5)

    rows = TABLE_ROWS
    table = document.add_table(rows=len(rows), cols=len(rows[0]))
    table.style = "Table Grid"
    for i, row in enumerate(rows):
        for j, cell_text in enumerate(row):
            cell = table.rows[i].cells[j]
            cell.text = cell_text
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.first_line_indent = Cm(0)
                for ru in paragraph.runs:
                    _set_run_font(ru, size_pt=10.5)
                if i == 0:
                    for ru in paragraph.runs:
                        ru.bold = True


def _count_han_in_doc_text(document: Document) -> int:
    buf = []
    for p in document.paragraphs:
        buf.append(p.text)
    for t in document.tables:
        for row in t.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    buf.append(p.text)
    big = "\n".join(buf)
    return len(re.findall(r"[\u4e00-\u9fff]", big))


def build_document():
    """Assemble thesis DOCX (cover, TOC field, body, figures, references)."""
    document = Document()
    section = document.sections[0]
    section.page_height = Cm(29.7)
    section.page_width = Cm(21.0)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)

    _set_doc_defaults(document)
    section.different_first_page_header_footer = True
    _cover(document)

    # Cover section: keep header/footer visually empty (Word defaults may still reserve space).
    for hp in section.header.paragraphs:
        hp.text = ""
    for fp in section.footer.paragraphs:
        fp.text = ""

    sect2 = document.add_section(WD_SECTION_START.NEW_PAGE)
    _restart_page_numbering(sect2)
    _set_header_title(sect2, TITLE)
    _add_page_number_footer(sect2)

    h = document.add_heading("摘要", level=1)
    h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    h.paragraph_format.first_line_indent = Cm(0)

    p_abs = document.add_paragraph()
    p_abs.paragraph_format.first_line_indent = Cm(0.74)
    r_abs = p_abs.add_run(ABSTRACT_ZH)
    _set_run_font(r_abs)

    pk = document.add_paragraph()
    pk.paragraph_format.first_line_indent = Cm(0)
    rk = pk.add_run("关键词：" + KEYWORDS_ZH)
    rk.bold = True
    _set_run_font(rk)

    document.add_page_break()
    _add_toc_field(document)
    document.add_page_break()

    document.add_heading("第1章  引言", level=1)
    for para in INTRO:
        _add_body_paragraph(document, para)

    document.add_heading("第2章  相关工作", level=1)
    for para in RELATED:
        _add_body_paragraph(document, para)

    document.add_heading("第3章  算法设计与模型结构", level=1)
    document.add_heading("3.1  卷积网络的基本构件", level=2)
    _add_figure(document, cnn_block_png(), "图3-1  卷积神经网络典型模块串联示意图")
    for para in ALGO:
        _add_body_paragraph(document, para)

    document.add_heading("第4章  实验设计与分析", level=1)
    document.add_heading("4.1  数据集与评价方式", level=2)
    for para in EXPERIMENT[:4]:
        _add_body_paragraph(document, para)
    document.add_heading("4.2  数据增强与正则化对照", level=2)
    for para in EXPERIMENT[4:]:
        _add_body_paragraph(document, para)
    _add_figure(
        document,
        training_loop_png(),
        "图4-1  模型训练迭代流程示意图",
        width_cm=13.8,
    )
    _add_table(document)

    document.add_heading("第5章  系统实现", level=1)
    _add_figure(document, system_overview_png(), "图5-1  图像识别原型系统总体流程示意图", width_cm=15.0)
    for para in SYSTEM:
        _add_body_paragraph(document, para)

    document.add_heading("第6章  结论与展望", level=1)
    for para in CONCLUSION:
        _add_body_paragraph(document, para)

    document.add_heading("参考文献", level=1)
    for i, ref in enumerate(REFERENCES, 1):
        rp = document.add_paragraph()
        rp.paragraph_format.first_line_indent = Cm(0)
        rp.paragraph_format.left_indent = Cm(0.74)
        rp.paragraph_format.hanging_indent = Cm(0.74)
        rr = rp.add_run(f"[{i}] {ref}")
        _set_run_font(rr, size_pt=10.5)

    han = _count_han_in_doc_text(document)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    document.save(OUT)
    print(f"Wrote: {OUT}")
    print(f"Approx Han characters in document text (incl. cover/captions): {han}")
    return OUT, han


if __name__ == "__main__":
    build_document()
