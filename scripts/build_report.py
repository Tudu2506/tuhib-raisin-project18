"""Generate the formal UTEHY-standard Project 18 report (DOCX) matching NguyenDuyThuan-NguyenQuocViet-BaoCao.docx style.

Formatting:
- A4 paper; margins Top 2.0 cm, Bottom 2.0 cm, Left 3.0 cm, Right 2.0 cm
- Times New Roman, 13 pt body, 1.32 line spacing, justified, 1.0 cm first-line indent
- Double-bordered cover page with official UTEHY logo
- Front matter: Nhận xét GVHD, Lời cam đoan, Lời cảm ơn, Mục lục, Danh mục thuật ngữ/bảng/hình, Tóm tắt
- Main body: 5 Chapters + Tài liệu tham khảo (target 18-24 pages, strictly within 15-25 pages excluding appendices)
- Appendices A-D: Reproducibility, 23-candidate CV table, Demo/Technical provenance, Group forms template
"""
from __future__ import annotations

import json
from pathlib import Path
from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
DELIV = ROOT / "deliverables"
FIG = ROOT / "reports/figures"
SHOTS = ROOT / "reports/screenshots"
LOGO = ROOT / "docs/assets/utehy_logo.png"
PAGE_MAP_FILE = ROOT / ".cache/report_page_map.json"

FONT = "Times New Roman"
BLACK = RGBColor(0x00, 0x00, 0x00)
DARK_GREEN = RGBColor(0x13, 0x2A, 0x24)
TEAL = RGBColor(0x1F, 0x5E, 0x4B)
MUTED = RGBColor(0x33, 0x33, 0x33)
HEX_HEAD = "1F5E4B"
HEX_SUB = "E6F1EC"
HEX_BORDER = "333333"

DEFAULT_PAGES = {
    "M_NX": "2", "M_LC": "3", "M_CO": "4", "M_TN": "6", "M_BL": "7", "M_HL": "8", "M_TT": "9",
    "C1": "10", "1.1": "10", "1.2": "10", "1.3": "11", "1.4": "11",
    "C2": "12", "2.1": "12", "2.2": "12", "2.3": "13", "2.4": "14",
    "C3": "15", "3.1": "15", "3.2": "15", "3.3": "17", "3.4": "19", "3.5": "21", "3.6": "23",
    "C4": "24", "4.1": "24", "4.2": "24", "4.3": "27", "4.4": "28",
    "C5": "29", "5.1": "29", "5.2": "29", "5.3": "29", "TLTK": "30",
    "PA": "31", "PB": "32", "PC": "33", "PD": "34",
    "Bảng 1-1": "10", "Bảng 1-2": "11",
    "Bảng 2-1": "12", "Bảng 2-2": "12", "Bảng 2-3": "13", "Bảng 2-4": "14",
    "Bảng 3-1": "15", "Bảng 3-2": "15", "Bảng 3-3": "16", "Bảng 3-4": "17",
    "Bảng 3-5": "19", "Bảng 3-6": "21", "Bảng 3-7": "22",
    "Bảng 4-1": "24", "Bảng 4-2": "27", "Bảng 4-3": "27", "Bảng 4-4": "28",
    "Bảng 5-1": "29",
    "Hình 2-1": "13", "Hình 2-2": "14",
    "Hình 3-1": "16", "Hình 3-2": "17", "Hình 3-3": "17", "Hình 3-4": "18",
    "Hình 3-5": "18", "Hình 3-6": "19", "Hình 3-7": "20", "Hình 3-8": "21",
    "Hình 3-9": "21", "Hình 3-10": "22", "Hình 3-11": "23",
    "Hình 4-1": "25", "Hình 4-2": "25", "Hình 4-3": "26", "Hình 4-4": "26", "Hình 4-5": "27",
}


def load(rel: str):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def load_page_map() -> dict[str, str]:
    pm = dict(DEFAULT_PAGES)
    if PAGE_MAP_FILE.exists():
        pm.update({k: str(v) for k, v in json.loads(PAGE_MAP_FILE.read_text(encoding="utf-8")).items()})
    return pm


def rstyle(run, size=13, bold=False, italic=False, underline=False, color=BLACK, name=FONT):
    run.font.name = name
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.get_or_add_rFonts()
    rFonts.set(qn("w:ascii"), name)
    rFonts.set(qn("w:hAnsi"), name)
    rFonts.set(qn("w:eastAsia"), name)
    rFonts.set(qn("w:cs"), name)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.underline = underline
    run.font.color.rgb = color
    return run


def set_cell_bg(cell, fill_hex: str):
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>'))


def set_cell_pad(cell, top=55, bottom=55, left=80, right=80):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for k, v in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        n = OxmlElement(f"w:{k}")
        n.set(qn("w:w"), str(v))
        n.set(qn("w:type"), "dxa")
        tcMar.append(n)
    tcPr.append(tcMar)


def set_grid_borders(table, color=HEX_BORDER, sz="4"):
    tblPr = table._tbl.tblPr
    tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="6" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    ))


def add_page_number_field(para, size=11):
    run = para.add_run()
    rstyle(run, size=size, color=BLACK)
    run._r.append(parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w")))
    run._r.append(parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls("w")))
    run._r.append(parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w")))
    run._r.append(parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w")))


def set_double_page_border(section):
    sectPr = section._sectPr
    pgBorders = parse_xml(
        f'<w:pgBorders {nsdecls("w")} w:offsetFrom="page">'
        f'<w:top w:val="double" w:sz="12" w:space="24" w:color="000000"/>'
        f'<w:left w:val="double" w:sz="12" w:space="24" w:color="000000"/>'
        f'<w:bottom w:val="double" w:sz="12" w:space="24" w:color="000000"/>'
        f'<w:right w:val="double" w:sz="12" w:space="24" w:color="000000"/>'
        f'</w:pgBorders>'
    )
    sectPr.append(pgBorders)


def para(doc, text="", size=13, bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=1.0, space_before=0, space_after=5, line=1.32, color=BLACK, underline=False, keep_with_next=False):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.first_line_indent = Cm(indent) if indent else Cm(0)
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = line
    pf.keep_with_next = keep_with_next
    if text:
        rstyle(p.add_run(text), size=size, bold=bold, italic=italic, underline=underline, color=color)
    return p


def bullet(doc, lead: str, text: str, size=12.5, space_after=3.5):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.left_indent = Cm(1.1)
    pf.first_line_indent = Cm(-0.45)
    pf.space_before = Pt(0)
    pf.space_after = Pt(space_after)
    pf.line_spacing = 1.28
    rstyle(p.add_run("•  "), size=size, bold=True)
    if lead:
        rstyle(p.add_run(lead + " "), size=size, bold=True)
    rstyle(p.add_run(text), size=size)
    return p


def eq_line(doc, text: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.15
    rstyle(p.add_run(text), size=12.5, italic=True, color=DARK_GREEN)
    return p


def title_center(doc, text: str, page_break=True, size=14.5, space_after=10):
    if page_break:
        doc.add_page_break()
    return para(doc, text, size=size, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, space_before=4, space_after=space_after, line=1.2, keep_with_next=True)


def chapter(doc, text: str, page_break=True):
    if page_break:
        doc.add_page_break()
    return para(doc, text, size=14.5, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, space_before=2, space_after=10, line=1.2, color=BLACK, keep_with_next=True)


def sec(doc, text: str):
    return para(doc, text, size=13, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, indent=0, space_before=9, space_after=4, line=1.22, keep_with_next=True)


def toc_entry(doc, label: str, page_num: str, level=1):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.left_indent = Cm(0.85 if level == 2 else 0.0)
    pf.first_line_indent = Cm(0)
    pf.space_before = Pt(2.2 if level == 1 else 0.5)
    pf.space_after = Pt(1.8 if level == 1 else 1.0)
    pf.line_spacing = 1.12
    pf.tab_stops.add_tab_stop(Cm(15.8), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
    rstyle(p.add_run(label), size=11.8 if level == 1 else 11.2, bold=(level == 1))
    rstyle(p.add_run("\t" + str(page_num)), size=11.8 if level == 1 else 11.2, bold=(level == 1))
    return p


def add_table(doc, headers, rows, caption: str, source: str, col_widths=None, highlight_row=None, font_size=10.2):
    para(doc, caption, size=11.4, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, space_before=5, space_after=2.5, line=1.14, keep_with_next=True)
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_grid_borders(tbl)

    for j, h in enumerate(headers):
        cell = tbl.cell(0, j)
        set_cell_bg(cell, HEX_HEAD)
        set_cell_pad(cell, top=50, bottom=50, left=68, right=68)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.08
        rstyle(p.add_run(str(h)), size=font_size, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))
        if col_widths:
            cell.width = Cm(col_widths[j])

    for i, row in enumerate(rows):
        bg = HEX_SUB if highlight_row == i else "FFFFFF"
        for j, val in enumerate(row):
            cell = tbl.cell(i + 1, j)
            set_cell_bg(cell, bg)
            set_cell_pad(cell, top=38, bottom=38, left=68, right=68)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j == 0 else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.08
            rstyle(p.add_run(str(val)), size=font_size, bold=(highlight_row == i), color=BLACK)
            if col_widths:
                cell.width = Cm(col_widths[j])

    para(doc, f"Nguồn: {source}", size=9.6, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, space_before=1.8, space_after=4.5, line=1.08, color=MUTED)
    return tbl


def add_figure(doc, path: Path, caption: str, source: str, width_cm=13.8):
    if not path.exists():
        para(doc, f"[Chưa có hình: {path.name}]", size=11, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0)
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(1.5)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(path), width=Cm(width_cm))
    para(doc, caption, size=11.0, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, space_before=0, space_after=1, line=1.12, keep_with_next=True)
    para(doc, f"Nguồn: {source}", size=9.5, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, space_before=0, space_after=4.5, line=1.08, color=MUTED)


def main():
    DELIV.mkdir(parents=True, exist_ok=True)
    pm = load_page_map()

    manifest = load("data/source_manifest.json")
    quality = load("reports/data_quality.json")
    cv_sum = load("reports/cv_summary.json")
    ev = load("reports/evaluation.json")
    parity = load("reports/parity.json")
    perf = load("reports/performance.json")
    repro = load("reports/reproduction.json")
    meta = load("models/metadata.json")
    demo_prov = load("data/demo_samples_provenance.json")
    tech = load("data/technical_test_cases.json")
    env = load("reports/environment.json")
    features = load("shared/features.json")
    lock = load("models/selection_lock.json")

    doc = Document()
    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(13)

    # Section 0: Cover Page with double border
    s0 = doc.sections[0]
    s0.page_width = Cm(21.0)
    s0.page_height = Cm(29.7)
    s0.top_margin = Cm(2.0)
    s0.bottom_margin = Cm(2.0)
    s0.left_margin = Cm(3.0)
    s0.right_margin = Cm(2.0)
    s0.different_first_page_header_footer = True
    set_double_page_border(s0)

    # PAGE 1: COVER PAGE
    para(doc, "BỘ GIÁO DỤC VÀ ĐÀO TẠO", size=13.5, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, space_before=8, space_after=4, line=1.2)
    p_school = para(doc, "", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, space_before=0, space_after=24, line=1.2)
    rstyle(p_school.add_run("TRƯỜNG "), size=14, bold=True)
    rstyle(p_school.add_run("ĐẠI HỌC CÔNG NGHỆ KỸ THUẬT"), size=14, bold=True, underline=True)
    rstyle(p_school.add_run(" HƯNG YÊN"), size=14, bold=True)

    if LOGO.exists():
        pl = doc.add_paragraph()
        pl.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pl.paragraph_format.space_before = Pt(16)
        pl.paragraph_format.space_after = Pt(28)
        pl.add_run().add_picture(str(LOGO), width=Cm(5.0))

    para(doc, "BÀI TẬP LỚN", size=18, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, space_before=12, space_after=14, line=1.2)
    para(doc, "PHÂN LOẠI GIỐNG NHO KHÔ TỪ ẢNH\nĐÃ TRÍCH ĐẶC TRƯNG", size=17.5, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, space_before=4, space_after=14, line=1.35)
    para(doc, "HỆ THỐNG WEB & PIPELINE HỌC MÁY TÁI LẬP: TUHIB", size=12.5, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, space_before=0, space_after=46, line=1.25, color=TEAL)

    para(doc, "KHOA: CÔNG NGHỆ THÔNG TIN", size=13.5, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, space_after=6, line=1.3)
    para(doc, "HỌC PHẦN: HỌC MÁY CƠ BẢN (PROJECT 18)", size=13.5, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, space_after=36, line=1.3)

    p_sv = doc.add_paragraph()
    p_sv.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_sv.paragraph_format.left_indent = Cm(3.2)
    p_sv.paragraph_format.space_after = Pt(4)
    p_sv.paragraph_format.line_spacing = 1.45
    rstyle(p_sv.add_run("SINH VIÊN:  "), size=13.5)
    rstyle(p_sv.add_run("12424032 – ĐỖ NGỌC TÚ\n"), size=13.5, bold=True)
    rstyle(p_sv.add_run("                      12424010 – TRẦN ĐỨC HIỆP\n"), size=13.5, bold=True)
    rstyle(p_sv.add_run("MÃ LỚP:        "), size=13.5)
    rstyle(p_sv.add_run("124241\n"), size=13.5, bold=True)
    rstyle(p_sv.add_run("HƯỚNG DẪN: "), size=13.5)
    rstyle(p_sv.add_run("PGS. TS. NGUYỄN VĂN HẬU"), size=13.5, bold=True)

    para(doc, " ", indent=0, space_after=76)
    para(doc, "HƯNG YÊN – 2026", size=13.5, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, space_after=0)

    # Section 1: Content pages
    s1 = doc.add_section()
    s1.page_width = Cm(21.0)
    s1.page_height = Cm(29.7)
    s1.top_margin = Cm(2.0)
    s1.bottom_margin = Cm(2.0)
    s1.left_margin = Cm(3.0)
    s1.right_margin = Cm(2.0)
    s1.different_first_page_header_footer = True
    s1.header.is_linked_to_previous = False
    s1.footer.is_linked_to_previous = False
    s1.first_page_header.is_linked_to_previous = False
    s1.first_page_footer.is_linked_to_previous = False
    for bdr in s1._sectPr.findall(qn("w:pgBorders")):
        s1._sectPr.remove(bdr)

    hp = s1.header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    hp.paragraph_format.space_after = Pt(4)
    hp._p.get_or_add_pPr().append(parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="3" w:color="000000"/></w:pBdr>'))
    rstyle(hp.add_run("BÀI TẬP LỚN: PHÂN LOẠI GIỐNG NHO KHÔ TỪ ẢNH ĐÃ TRÍCH ĐẶC TRƯNG"), size=10.5)
    fp = s1.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_page_number_field(fp, size=11)

    # PAGE 2: NHẬN XÉT
    title_center(doc, "NHẬN XÉT", page_break=False, size=14.5, space_after=12)
    para(doc, "Nhận xét của giảng viên hướng dẫn:", size=13, bold=True, indent=0, space_after=10)
    for _ in range(19):
        para(doc, "." * 94, size=12, align=WD_ALIGN_PARAGRAPH.CENTER, indent=0, space_after=8, line=1.15)
    para(doc, " ", indent=0, space_after=10)
    para(doc, "GIẢNG VIÊN HƯỚNG DẪN", size=13, bold=True, align=WD_ALIGN_PARAGRAPH.RIGHT, indent=0, space_after=2)
    para(doc, "(Ký và ghi rõ họ tên)", size=12, italic=True, align=WD_ALIGN_PARAGRAPH.RIGHT, indent=0, space_after=36)
    para(doc, "PGS. TS. Nguyễn Văn Hậu", size=13, bold=True, align=WD_ALIGN_PARAGRAPH.RIGHT, indent=0, space_after=0)

    # PAGE 3: LỜI CAM ĐOAN
    title_center(doc, "LỜI CAM ĐOAN", page_break=True, size=14.5, space_after=14)
    para(doc, "Chúng em xin cam đoan bài tập lớn “Phân loại giống nho khô từ ảnh đã trích đặc trưng” (Project 18 — hệ thống Tuhib) là kết quả thực hiện của nhóm dưới sự hướng dẫn của thầy PGS. TS. Nguyễn Văn Hậu.")
    para(doc, "Toàn bộ nguồn dữ liệu (UCI Raisin ID 850, giấy phép CC BY 4.0), tài liệu tham khảo, bảng số liệu, biểu đồ và ảnh chụp giao diện trong báo cáo đều được trích dẫn rõ nguồn và sinh từ lần chạy thực tế. Phạm vi sử dụng công cụ AI hỗ trợ cùng cách kiểm chứng được khai báo minh bạch tại mục 5.2.")
    para(doc, "Các thông tin cá nhân chưa có bằng chứng (nhật ký 6 tuần, lịch sử Git commit của hai thành viên và biên bản chạy máy vật lý khác) được để trống dạng biểu mẫu tại Phụ lục D để nhóm tự hoàn thiện đúng thực tế.")
    para(doc, "Nếu vi phạm lời cam đoan này, chúng em xin chịu hoàn toàn trách nhiệm trước Khoa và Nhà trường.", space_after=22)
    para(doc, "Hưng Yên, ngày … tháng … năm 2026", size=12.5, italic=True, align=WD_ALIGN_PARAGRAPH.RIGHT, indent=0, space_after=10)
    sig = doc.add_table(rows=2, cols=2)
    sig.alignment = WD_TABLE_ALIGNMENT.CENTER
    sig.autofit = False
    for j, (t1, t2) in enumerate([("SINH VIÊN 1", "Đỗ Ngọc Tú (12424032)"), ("SINH VIÊN 2", "Trần Đức Hiệp (12424010)")]):
        c1 = sig.cell(0, j); c1.width = Cm(7.8)
        p1 = c1.paragraphs[0]; p1.alignment = WD_ALIGN_PARAGRAPH.CENTER; p1.paragraph_format.space_after = Pt(46)
        rstyle(p1.add_run(t1), size=12.5, bold=True)
        c2 = sig.cell(1, j); c2.width = Cm(7.8)
        p2 = c2.paragraphs[0]; p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        rstyle(p2.add_run(t2), size=12.5, bold=True)

    # PAGE 4: LỜI CẢM ƠN
    title_center(doc, "LỜI CẢM ƠN", page_break=True, size=14.5, space_after=14)
    para(doc, "Để có thể hoàn thành bài tập lớn này, lời đầu tiên nhóm chúng em xin gửi lời cảm ơn tới Khoa Công nghệ thông tin – Trường Đại học Công nghệ Kỹ thuật Hưng Yên đã tạo điều kiện thuận lợi cho chúng em thực hiện học phần Học máy cơ bản.")
    para(doc, "Đặc biệt, chúng em xin chân thành cảm ơn thầy PGS. TS. Nguyễn Văn Hậu đã tận tình hướng dẫn, truyền đạt tư duy khoa học về kiểm soát rò rỉ dữ liệu, đánh giá trung thực và cách xây dựng sản phẩm học máy có thể tái lập.")
    para(doc, "Chúng em cũng xin chân thành cảm ơn toàn thể quý Thầy, Cô trong Trường đã trang bị cho chúng em nền tảng kiến thức vững chắc trong quá trình học tập.")
    para(doc, "Mặc dù đã rất cố gắng hoàn thiện đề tài, nhưng với kinh nghiệm còn hạn chế, báo cáo khó tránh khỏi những thiếu sót. Nhóm rất mong nhận được những ý kiến nhận xét, góp ý của Thầy để hoàn thiện hơn nữa.")
    para(doc, "Chúng em xin trân trọng cảm ơn!", space_before=8)

    # MỤC LỤC
    title_center(doc, "MỤC LỤC", page_break=True, size=14.5, space_after=8)
    for lbl, pnum, lvl in [
        ("NHẬN XÉT", pm["M_NX"], 1),
        ("LỜI CAM ĐOAN", pm["M_LC"], 1),
        ("LỜI CẢM ƠN", pm["M_CO"], 1),
        ("DANH MỤC CÁC THUẬT NGỮ", pm["M_TN"], 1),
        ("DANH MỤC CÁC BẢNG", pm["M_BL"], 1),
        ("DANH MỤC CÁC HÌNH VẼ, ĐỒ THỊ", pm["M_HL"], 1),
        ("TÓM TẮT", pm["M_TT"], 1),
        ("CHƯƠNG 1: TỔNG QUAN BÀI TOÁN, LÝ THUYẾT VÀ PHẠM VI", pm["C1"], 1),
        ("1.1 Bối cảnh, mục tiêu và câu hỏi nghiên cứu", pm["1.1"], 2),
        ("1.2 Đặc tả bài toán và phạm vi thực hiện", pm["1.2"], 2),
        ("1.3 Cơ sở lý thuyết Cây quyết định, cắt tỉa và Random Forest", pm["1.3"], 2),
        ("1.4 Hệ thống chỉ số đánh giá", pm["1.4"], 2),
        ("CHƯƠNG 2: DỮ LIỆU UCI RAISIN, EDA VÀ KIỂM SOÁT RÒ RỈ", pm["C2"], 1),
        ("2.1 Nguồn chính thức, giấy phép CC BY 4.0 và checksum", pm["2.1"], 2),
        ("2.2 Từ điển 7 đặc trưng và kiểm định chất lượng", pm["2.2"], 2),
        ("2.3 Khám phá dữ liệu trên tập phát triển (EDA)", pm["2.3"], 2),
        ("2.4 Chia tập phân tầng, CV 5×5 và cơ chế chống rò rỉ", pm["2.4"], 2),
        ("CHƯƠNG 3: THỰC NGHIỆM MÔ HÌNH, KẾT QUẢ VÀ PHÂN TÍCH LỖI", pm["C3"], 1),
        ("3.1 Thiết kế 4 thí nghiệm E01–E04 và quy tắc khóa mô hình", pm["3.1"], 2),
        ("3.2 Kết quả E01–E02: Độ sâu cây và cắt tỉa ccp_alpha", pm["3.2"], 2),
        ("3.3 Kết quả E03–E04: Random Forest 50/100/300 và độ ổn định 5 seed", pm["3.3"], 2),
        ("3.4 Kết quả đánh giá một lần trên tập test độc lập", pm["3.4"], 2),
        ("3.5 Cây cuối cùng, ma trận nhầm lẫn và phân tích lỗi", pm["3.5"], 2),
        ("3.6 Phần mở rộng: Permutation Importance và Gini MDI", pm["3.6"], 2),
        ("CHƯƠNG 4: ỨNG DỤNG WEB/API TUHIB, PARITY VÀ TÁI LẬP", pm["C4"], 1),
        ("4.1 Kiến trúc tách huấn luyện offline khỏi suy luận", pm["4.1"], 2),
        ("4.2 Giao diện ứng dụng Tuhib thiết kế lại", pm["4.2"], 2),
        ("4.3 Hợp đồng API, cảnh báo OOD, kiểm thử và hiệu năng", pm["4.3"], 2),
        ("4.4 Đối chiếu Python–Node.js và khả năng tái lập", pm["4.4"], 2),
        ("CHƯƠNG 5: ĐẠO ĐỨC, GIỚI HẠN, KHAI BÁO AI VÀ KẾT LUẬN", pm["C5"], 1),
        ("5.1 Sử dụng có trách nhiệm và giới hạn của hệ thống", pm["5.1"], 2),
        ("5.2 Khai báo phạm vi sử dụng công cụ AI và cách kiểm chứng", pm["5.2"], 2),
        ("5.3 Kết luận và hướng phát triển", pm["5.3"], 2),
        ("TÀI LIỆU THAM KHẢO", pm["TLTK"], 1),
        ("PHỤ LỤC A: HƯỚNG DẪN TÁI LẬP VÀ MÔI TRƯỜNG CHẠY", pm["PA"], 1),
        ("PHỤ LỤC B: KẾT QUẢ ĐẦY ĐỦ 23 ỨNG VIÊN CROSS-VALIDATION", pm["PB"], 1),
        ("PHỤ LỤC C: TRUY VẾT MẪU DEMO & CA KIỂM THỬ", pm["PC"], 1),
        ("PHỤ LỤC D: BIỂU MẪU HỒ SƠ NHÓM & BIÊN BẢN CHẠY MÁY KHÁC", pm["PD"], 1),
    ]:
        toc_entry(doc, lbl, pnum, lvl)

    # DANH MỤC CÁC THUẬT NGỮ
    title_center(doc, "DANH MỤC CÁC THUẬT NGỮ", page_break=True, size=14.5, space_after=10)
    add_table(
        doc,
        ["Thuật ngữ / Ký hiệu", "Ý nghĩa"],
        [
            ["CART / Gini", "Thuật toán cây quyết định chọn phép chia tối đa hóa độ giảm tạp chất Gini"],
            ["ccp_alpha (α)", "Hệ số phạt độ phức tạp trong cắt tỉa cost-complexity pruning"],
            ["Cross-validation (CV)", "Kiểm chứng chéo phân tầng 5 fold lặp qua 5 seed (11, 23, 42, 67, 101)"],
            ["Development set", "720 mẫu phát triển dùng cho EDA, CV, chọn mô hình và ngưỡng OOD"],
            ["Test set (khóa)", "180 mẫu độc lập, chỉ đánh giá một lần sau khi khóa checksum"],
            ["F1-macro", "Trung bình cộng F1 của hai lớp Kecimen và Besni"],
            ["ROC-AUC", "Diện tích dưới đường cong ROC (lớp dương: Besni)"],
            ["Data leakage", "Rò rỉ thông tin từ tập validation/test vào quá trình học hoặc chọn mô hình"],
            ["OOD Warning", "Cảnh báo ngoài miền quan sát dựa trên min–max / Tukey IQR tập phát triển"],
            ["Parity check", "Đối chiếu nhãn và xác suất giữa Python (scikit-learn) và Node.js"],
            ["Permutation Importance", "Mức giảm F1-macro khi xáo trộn ngẫu nhiên từng đặc trưng"],
        ],
        "Bảng giải thích các thuật ngữ và ký hiệu chính",
        "Tổng hợp từ Project_18_phan_loai_hat_nho_kho.docx và ml/protocol.json",
        col_widths=[4.6, 11.4],
        font_size=10.8,
    )

    # DANH MỤC CÁC BẢNG
    title_center(doc, "DANH MỤC CÁC BẢNG", page_break=True, size=14.5, space_after=10)
    for k, title_txt in [
        ("Bảng 1-1", "Bảng 1-1: Đặc tả bài toán phân loại giống nho khô (Project 18)"),
        ("Bảng 1-2", "Bảng 1-2: Hệ thống chỉ số đánh giá sử dụng thống nhất"),
        ("Bảng 2-1", "Bảng 2-1: Danh mục tệp nguồn UCI và SHA-256 do dự án tính"),
        ("Bảng 2-2", "Bảng 2-2: Từ điển 7 đặc trưng hình học và nhãn lớp"),
        ("Bảng 2-3", "Bảng 2-3: Kiểm tra chất lượng và ngoại lệ thống kê IQR (tham khảo)"),
        ("Bảng 2-4", "Bảng 2-4: Phân chia dữ liệu và các hàng rào chống rò rỉ"),
        ("Bảng 3-1", "Bảng 3-1: Thiết kế 4 thí nghiệm bắt buộc (23 ứng viên, 575 fit)"),
        ("Bảng 3-2", "Bảng 3-2: Kết quả E01 — Train và Validation CV theo độ sâu"),
        ("Bảng 3-3", "Bảng 3-3: Kết quả E02 — Lựa chọn ccp_alpha trên tập phát triển"),
        ("Bảng 3-4", "Bảng 3-4: Kết quả E03 — So sánh Random Forest 50, 100 và 300 cây"),
        ("Bảng 3-5", "Bảng 3-5: So sánh bốn mô hình trên tập test độc lập (n = 180)"),
        ("Bảng 3-6", "Bảng 3-6: Chỉ số theo từng lớp của cây cắt tỉa trên tập test"),
        ("Bảng 3-7", "Bảng 3-7: Phân bố 29 lỗi test theo tứ phân vị Area và Eccentricity"),
        ("Bảng 4-1", "Bảng 4-1: Công nghệ sử dụng trong hệ thống Tuhib"),
        ("Bảng 4-2", "Bảng 4-2: Hợp đồng các endpoint API backend"),
        ("Bảng 4-3", "Bảng 4-3: Hiệu năng độ trễ HTTP cục bộ của API (p95)"),
        ("Bảng 4-4", "Bảng 4-4: Đối chiếu tương đương Python – Node.js (3.192 ca)"),
        ("Bảng 5-1", "Bảng 5-1: Khai báo sử dụng công cụ AI và cách kiểm chứng"),
    ]:
        toc_entry(doc, title_txt, pm.get(k, "—"), 1)

    # DANH MỤC CÁC HÌNH VẼ, ĐỒ THỊ
    title_center(doc, "DANH MỤC CÁC HÌNH VẼ, ĐỒ THỊ", page_break=True, size=14.5, space_after=10)
    for k, title_txt in [
        ("Hình 2-1", "Hình 2-1: Phân bố 7 đặc trưng trên tập phát triển (n = 720)"),
        ("Hình 2-2", "Hình 2-2: Ma trận tương quan Pearson trên tập phát triển (n = 720)"),
        ("Hình 3-1", "Hình 3-1: Đường cong E01 — Quá khớp theo độ sâu cây"),
        ("Hình 3-2", "Hình 3-2: Đường cong E02 — Lựa chọn tham số cắt tỉa ccp_alpha"),
        ("Hình 3-3", "Hình 3-3: E02 — Pruning path trên train của seed 11, fold 1"),
        ("Hình 3-4", "Hình 3-4: Đường cong E03 — Random Forest 50, 100 và 300 cây"),
        ("Hình 3-5", "Hình 3-5: E04 — Độ ổn định qua 5 seed (11, 23, 42, 67, 101)"),
        ("Hình 3-6", "Hình 3-6: Chênh lệch F1-macro giữa train cuối và test độc lập"),
        ("Hình 3-7", "Hình 3-7: Đường cong ROC của bốn mô hình trên tập test"),
        ("Hình 3-8", "Hình 3-8: Cây quyết định cắt tỉa cuối cùng (4 lá, độ sâu 2)"),
        ("Hình 3-9", "Hình 3-9: Ma trận nhầm lẫn của bốn mô hình trên tập test"),
        ("Hình 3-10", "Hình 3-10: Tỷ lệ lỗi theo tứ phân vị Area và Eccentricity"),
        ("Hình 3-11", "Hình 3-11: Gini Importance (MDI) vs Permutation Importance"),
        ("Hình 4-1", "Hình 4-1: Màn hình Tổng quan & Phạm vi của Tuhib"),
        ("Hình 4-2", "Hình 4-2: Màn hình Phân loại 2 cột với mẫu thật UCI r0239"),
        ("Hình 4-3", "Hình 4-3: Luồng Lô CSV (10 mẫu dev) và histogram phân bố"),
        ("Hình 4-4", "Hình 4-4: Dashboard Đánh giá & 4 thí nghiệm"),
        ("Hình 4-5", "Hình 4-5: Màn hình Hồ sơ Dữ liệu/Mô hình và đối chiếu parity"),
    ]:
        toc_entry(doc, title_txt, pm.get(k, "—"), 1)

    # TÓM TẮT
    tree_test = ev["models"]["tree"]["test"]
    rf_test = ev["models"]["forest"]["test"]
    title_center(doc, "TÓM TẮT", page_break=True, size=14.5, space_after=12)
    para(doc, "Đề tài xây dựng hệ thống Tuhib phục vụ phân loại hai giống nho khô Kecimen và Besni từ 7 đặc trưng hình học đã được trích xuất từ ảnh (bộ dữ liệu UCI Raisin, ID 850, 900 mẫu cân bằng 450/450, giấy phép CC BY 4.0). Hệ thống không nhận ảnh trực tiếp và chỉ đóng vai trò hỗ trợ sàng lọc tham khảo.")
    para(doc, "Pipeline học máy được chạy lại độc lập theo giao thức chia phân tầng 80/20 (seed 2026): 720 mẫu phát triển dùng cho khám phá dữ liệu, Stratified 5-fold CV qua 5 seed (11, 23, 42, 67, 101) và tính ngưỡng cảnh báo ngoài miền (OOD); 180 mẫu test được khóa checksum và chỉ đánh giá một lần sau khi khóa mô hình. Quá trình khảo sát gồm 23 ứng viên (575 lượt huấn luyện train–validation) bao phủ 2 baseline, E01 (độ sâu), E02 (pruning path/ccp_alpha), E03 (Random Forest 50/100/300 cây) và E04 (ổn định 5 seed).")
    para(doc, f"Theo tiêu chí F1-macro CV khóa trước khi mở test, mô hình được chọn là cây quyết định cắt tỉa ccp_alpha = 0,01 (7 node, 4 lá). Trên tập test độc lập 180 mẫu, mô hình đạt Accuracy {tree_test['accuracy']*100:.2f}%, F1-macro {tree_test['f1_macro']:.4f} và ROC-AUC {tree_test['roc_auc']:.4f}, ma trận nhầm lẫn [[75, 15], [14, 76]], chênh lệch F1 train–test {ev['models']['tree']['gap']['f1_macro']*100:.2f} điểm phần trăm. Random Forest 300 cây đạt cùng Accuracy {rf_test['accuracy']*100:.2f}% và ROC-AUC cao hơn ({rf_test['roc_auc']:.4f}), nhưng F1-macro thấp hơn nhẹ ({rf_test['f1_macro']:.4f}) và gap F1 lớn hơn ({ev['models']['forest']['gap']['f1_macro']*100:.2f} điểm phần trăm).")
    para(doc, f"Mô hình được xuất sang JSON kèm SHA-256 và nạp vào backend Node.js/Express, kết hợp giao diện React + TypeScript + Vite (Tuhib) kèm hai phần mở rộng an toàn là cảnh báo OOD đơn biến và Permutation Importance mô tả. Đối chiếu Python–Node.js trên {parity['totalCases']} trường hợp ({parity['totalDevelopmentCount']} dòng dev thật và {parity['totalSyntheticCount']} ca kỹ thuật tại ngưỡng float32) ghi nhận 0 lệch nhãn và sai số xác suất bằng 0. Kết quả tái lập cô lập trên cùng máy đạt 7/7 phép kiểm.")
    para(doc, "Từ khóa: phân loại nho khô, cây quyết định, cắt tỉa, Random Forest, chống rò rỉ dữ liệu, Tuhib, React, Node.js.", italic=True, indent=0, space_before=6)

    # CHƯƠNG 1
    chapter(doc, "CHƯƠNG 1: TỔNG QUAN BÀI TOÁN, LÝ THUYẾT VÀ PHẠM VI", page_break=True)
    sec(doc, "1.1 Bối cảnh, mục tiêu và câu hỏi nghiên cứu")
    para(doc, "Trong dây chuyền sơ chế và đóng gói nông sản, phân loại giống nho khô hỗ trợ phân luồng nguyên liệu, thống kê sản lượng và kiểm soát chất lượng. Khi phân loại thủ công hai giống Kecimen và Besni bằng mắt thường, các quả nằm ở vùng kích thước trung gian dễ bị đánh giá thiếu nhất quán giữa các người kiểm tra.")
    para(doc, "Mục tiêu của đề tài là xây dựng một quy trình học máy có thể tái lập từ dữ liệu thô đến mô hình phục vụ, giữ tập test độc lập, phân tích lỗi trung thực và đóng gói thành ứng dụng web Tuhib có API, kiểm tra đầu vào cùng hồ sơ giới hạn mô hình. Bốn câu hỏi nghiên cứu trọng tâm gồm:")
    bullet(doc, "RQ1:", "Các quy tắc của cây quyết định có vượt hai baseline đơn giản trên tập test độc lập hay không?")
    bullet(doc, "RQ2:", "Độ sâu cây và cắt tỉa ccp_alpha ảnh hưởng thế nào đến chênh lệch train–validation?")
    bullet(doc, "RQ3:", "Random Forest (50, 100, 300 cây) cải thiện F1-macro, ROC-AUC và độ ổn định bao nhiêu so với cây cắt tỉa?")
    bullet(doc, "RQ4:", "Mô hình JSON chạy trên Node.js có giữ nguyên nhãn và xác suất so với Python scikit-learn hay không?")

    sec(doc, "1.2 Đặc tả bài toán và phạm vi thực hiện")
    add_table(
        doc,
        ["Thành phần", "Đặc tả áp dụng trong Tuhib"],
        [
            ["Loại bài toán", "Phân loại nhị phân có giám sát (Binary Classification)"],
            ["Đơn vị quan sát", "Một quả nho khô đơn lẻ (1 dòng = 1 quả nho)"],
            ["Đầu vào (X)", "7 đặc trưng hình học đã trích xuất từ ảnh"],
            ["Đầu ra (y, p)", "Kecimen (0) hoặc Besni (1) và xác suất ước lượng 2 lớp"],
            ["Thời điểm dự đoán", "Sau khi trích xuất 7 số đo, trước khi biết nhãn thật"],
            ["Chỉ số chính", "F1-macro (chọn mô hình), Accuracy, ROC-AUC, gap train–test"],
            ["Ngưỡng ra nhãn", "P(Besni) ≥ 0,5 → Besni; còn lại → Kecimen"],
        ],
        "Bảng 1-1: Đặc tả bài toán phân loại giống nho khô (Project 18)",
        "Project_18_phan_loai_hat_nho_kho.docx và ml/protocol.json",
        col_widths=[4.6, 11.4],
        font_size=10.5,
    )
    para(doc, "Phạm vi bắt buộc gồm quản trị dữ liệu, EDA trên tập phát triển, chia tập chống leakage, bốn thí nghiệm E01–E04, đánh giá test một lần, phân tích lỗi, web/API, parity và hồ sơ tái lập. Hai phần mở rộng đơn giản được thêm vào là cảnh báo ngoài miền quan sát (OOD) tính từ tập phát triển và Permutation Importance mô tả. Đề tài không nhận ảnh thô trực tiếp, không dùng cơ sở dữ liệu người dùng và không tự động loại sản phẩm.")

    sec(doc, "1.3 Cơ sở lý thuyết Cây quyết định, cắt tỉa và Random Forest")
    para(doc, "Cây quyết định phân chia không gian đặc trưng bằng chuỗi câu hỏi nhị phân x_j ≤ t. Tại mỗi nút t có tỷ lệ lớp p_tk, độ không thuần Gini được định nghĩa bởi:")
    eq_line(doc, "G(t) = 1 − Σ p_tk²    (với bài toán nhị phân: G(t) = 2p(1 − p))")
    para(doc, "Khi phép chia tạo nút trái L và phải R, độ không thuần sau chia và độ giảm Gini cục bộ là:")
    eq_line(doc, "G_sau = (n_L / n_t)·G(L) + (n_R / n_t)·G(R);    Δ_t = G(t) − G_sau")
    para(doc, "Thuật toán CART tìm phép chia tối đa hóa Δ_t. Tuy nhiên, nếu cây phát triển tự do, các lá nhỏ sẽ ghi nhớ nhiễu và gây quá khớp. Để khắc phục, đề tài dùng cắt tỉa sau huấn luyện (cost-complexity pruning) tối thiểu hóa hàm mục tiêu:")
    eq_line(doc, "R_α(T) = R(T) + α·|L(T)|")
    para(doc, "Trong đó R(T) là tổng độ không thuần có trọng số của các lá, |L(T)| là số lá và α = ccp_alpha ≥ 0 là mức phạt độ phức tạp. Giá trị α phải được chọn trên validation/CV, tuyệt đối không chọn dựa vào test.")
    para(doc, "Random Forest là tập hợp nhiều cây học trên các mẫu bootstrap và chỉ xét một tập con ngẫu nhiên đặc trưng (√7) ở mỗi nút. Xác suất cuối là trung bình xác suất từ các cây. Nếu các cây có cùng phương sai σ² và tương quan cặp ρ thì:")
    eq_line(doc, "Var(trung bình) = σ² · [ρ + (1 − ρ) / B]")
    para(doc, "Khi số cây B tăng, thành phần (1 − ρ)/B giảm nhưng phần do tương quan ρ vẫn còn. Do đó cần thử nghiệm trực tiếp 50, 100 và 300 cây thay vì mặc định nhiều cây hơn luôn tốt hơn.")

    sec(doc, "1.4 Hệ thống chỉ số đánh giá")
    add_table(
        doc,
        ["Chỉ số", "Công thức / Ý nghĩa", "Vai trò"],
        [
            ["Accuracy", "(TP + TN) / N", "Tỷ lệ đúng tổng quát"],
            ["Precision", "TP / (TP + FP)", "Độ chính xác khi dự đoán một lớp"],
            ["Recall", "TP / (TP + FN)", "Tỷ lệ mẫu thật được nhận ra"],
            ["F1-macro", "(F1_Kecimen + F1_Besni) / 2", "Tiêu chí chính chọn mô hình trên CV"],
            ["ROC-AUC", "Diện tích dưới đường cong ROC", "Khả năng xếp hạng qua mọi ngưỡng"],
            ["Gap train–test", "Metric(train) − Metric(test)", "Dấu hiệu quá khớp thực nghiệm"],
        ],
        "Bảng 1-2: Hệ thống chỉ số đánh giá sử dụng thống nhất",
        "ml/common.py và ml/protocol.json",
        col_widths=[3.6, 6.2, 6.2],
        font_size=10.3,
    )

    # CHƯƠNG 2
    chapter(doc, "CHƯƠNG 2: DỮ LIỆU UCI RAISIN, EDA VÀ KIỂM SOÁT RÒ RỈ", page_break=True)
    sec(doc, "2.1 Nguồn chính thức, giấy phép CC BY 4.0 và checksum")
    para(doc, "Dữ liệu được tải trực tiếp từ UCI Machine Learning Repository (Raisin, ID 850) tại https://archive.ics.uci.edu/static/public/850/raisin.zip, DOI https://doi.org/10.24432/C5660T, giấy phép CC BY 4.0. Toàn bộ byte tệp nguồn được giữ nguyên trạng trong data/raw/.")
    add_table(
        doc,
        ["Tệp trong data/raw/", "Kích thước (byte)", "SHA-256 (22 ký tự đầu)"],
        [[f["path"], f"{f['bytes']:,}", f["sha256"][:22] + "…"] for f in manifest["files"]],
        "Bảng 2-1: Danh mục tệp nguồn UCI và SHA-256 do dự án tính",
        "data/source_manifest.json (checksum do dự án tính, UCI không công bố riêng)",
        col_widths=[7.4, 3.3, 5.3],
        font_size=9.6,
    )
    para(doc, f"Mã SHA-256 đầy đủ của raisin.zip là {manifest['archive_sha256']} (thu thập theo phương thức '{manifest['acquisition_mode']}', thời điểm {manifest['downloaded_at_utc']} UTC). Mã này được ghim trong ml/protocol.json để xác minh tính toàn vẹn giữa các lần tái lập.")

    sec(doc, "2.2 Từ điển 7 đặc trưng và kiểm định chất lượng")
    para(doc, "Dự án sử dụng duy nhất workbook Raisin_Dataset.xlsx, sheet Raisin_Grains_Dataset (header dòng 1, dữ liệu dòng 2–901, cột A:H). Không ghép thêm ARFF/TXT để tránh nhân đôi mẫu. Cột row_id (r0001–r0900) chỉ dùng để truy vết dòng Excel gốc (excel_row = id + 1), không đưa vào huấn luyện.")
    add_table(
        doc,
        ["Tên biến", "Đơn vị / Kiểu", "Ý nghĩa", "Miền hợp lệ API"],
        [[f["name"], f["unit"], f["label"], f"{'>' if f['exclusiveMin'] else '≥'} {f['min']}" + (f", ≤ {f['max']}" if f["max"] is not None else "")] for f in features] + [["Class", "Chuỗi (nhãn)", "Kecimen (0) / Besni (1)", "Chỉ dùng học/đánh giá"]],
        "Bảng 2-2: Từ điển 7 đặc trưng hình học và nhãn lớp",
        "data/DATA_DICTIONARY.md và shared/features.json",
        col_widths=[3.8, 3.2, 5.2, 3.8],
        font_size=9.6,
    )
    para(doc, "Kết quả kiểm tra chất lượng (ml/data.py) xác nhận: 900 mẫu cân bằng 450 Kecimen và 450 Besni; 0 ô thiếu; 0 vector đặc trưng trùng; 0 xung đột nhãn; 0 lỗi quan hệ hình học. Không có dòng nào bị xóa hoặc chỉnh sửa giá trị.")
    add_table(
        doc,
        ["Đặc trưng", "Min toàn tập*", "Max toàn tập*", "Điểm ngoài IQR"],
        [[f["name"], f"{quality['iqr_outlier_summary_informational_only'][f['name']]['min']:.3f}", f"{quality['iqr_outlier_summary_informational_only'][f['name']]['max']:.3f}", str(quality['iqr_outlier_summary_informational_only'][f['name']]['count'])] for f in features],
        "Bảng 2-3: Kiểm tra chất lượng và ngoại lệ thống kê IQR (tham khảo)",
        "reports/data_quality.json — *không dùng min/max toàn tập để chọn mô hình hay OOD",
        col_widths=[4.2, 4.0, 4.0, 3.8],
        font_size=9.8,
    )

    sec(doc, "2.3 Khám phá dữ liệu trên tập phát triển (EDA)")
    para(doc, "Toàn bộ biểu đồ EDA chỉ được tính trên 720 mẫu phát triển để tránh rò rỉ thông tin từ tập test.")
    add_figure(doc, FIG / "eda_distributions.png", "Hình 2-1: Phân bố 7 đặc trưng trên tập phát triển (n = 720)", "ml/train.py -> reports/figures/eda_distributions.png", width_cm=14.4)
    para(doc, "Các biến kích thước (Area, ConvexArea, MajorAxisLength, Perimeter) phân tách hai giống khá tốt ở giá trị trung bình nhưng chồng lấn mạnh ở vùng giữa; Extent chồng lấn gần như hoàn toàn. Do không có giá trị thiếu và mô hình họ cây không phụ thuộc thang đo đơn điệu, nhóm giữ nguyên 7 đặc trưng số thô (không chuẩn hóa hay PCA).")
    add_figure(doc, FIG / "eda_correlation.png", "Hình 2-2: Ma trận tương quan Pearson trên tập phát triển (n = 720)", "ml/train.py -> reports/figures/eda_correlation.png", width_cm=10.6)
    para(doc, "Nhóm biến kích thước có tương quan tuyến tính rất cao với nhau. Điều này lý giải vì sao cây cắt tỉa chỉ cần chọn biến đại diện mạnh nhất (Perimeter, MajorAxisLength). Lưu ý tương quan không mang nghĩa nhân quả.")

    sec(doc, "2.4 Chia tập phân tầng, CV 5×5 và cơ chế chống rò rỉ")
    add_table(
        doc,
        ["Tập / Cơ chế", "Quy mô", "Mục đích & Kiểm soát leakage"],
        [
            ["Phát triển (dev)", "720 (360/360)", "EDA, CV 5×5, chọn mô hình, ngưỡng OOD & tứ phân vị lỗi"],
            ["Test độc lập", "180 (90/90)", "Seed 2026; khóa checksum, chỉ chấm đúng 1 lần cuối"],
            ["Mỗi fold CV", "576 train / 144 val", "5-fold × 5 seed (11, 23, 42, 67, 101) = 25 lượt/ứng viên"],
            ["Khóa trước test", "selection_lock.json", "Kiểm tra SHA-256 & parity trước khi evaluate.py chạy"],
        ],
        "Bảng 2-4: Phân chia dữ liệu và các hàng rào chống rò rỉ",
        "ml/protocol.json, data/splits.json, models/selection_lock.json",
        col_widths=[3.8, 3.8, 8.4],
        font_size=10.0,
    )

    # CHƯƠNG 3
    chapter(doc, "CHƯƠNG 3: THỰC NGHIỆM MÔ HÌNH, KẾT QUẢ VÀ PHÂN TÍCH LỖI", page_break=True)
    sec(doc, "3.1 Thiết kế 4 thí nghiệm E01–E04 và quy tắc khóa mô hình")
    para(doc, "Mọi ứng viên chạy trên cùng 25 lượt fold (5 fold × 5 seed) của 720 mẫu phát triển, tạo thành 23 × 25 = 575 lượt fit. Sau đó 4 mô hình đại diện được huấn luyện lại trên 720 mẫu phát triển với final_seed = 42 và khóa checksum trước khi mở tập test. Quy tắc chọn ưu tiên F1-macro CV trung bình giảm dần (12 chữ số thập phân); hòa điểm xét lần lượt mean_leaves → n_trees → candidate ID.")
    add_table(
        doc,
        ["Mã", "Thí nghiệm", "Lưới tham số", "Ứng viên / fit"],
        [
            ["Base", "Hai mốc đối chứng", "majority; stump (max_depth = 1)", "2 / 50"],
            ["E01", "Độ sâu cây", "max_depth ∈ {1,2,3,4,5,6,8,10,12,None}", "10 / 250"],
            ["E02", "Cắt tỉa ccp_alpha", "α ∈ {0, 1e-5, 1e-4, 1e-3, 0.003, 0.01, 0.03, 0.1}", "8 / 200"],
            ["E03", "Random Forest", "n_estimators ∈ {50, 100, 300}; depth=8, min_leaf=2, sqrt", "3 / 75"],
            ["E04", "Ổn định 5 seed", "Tổng hợp mean ± std (ddof = 1) qua 5 seed", "23 ứng viên"],
        ],
        "Bảng 3-1: Thiết kế 4 thí nghiệm bắt buộc (23 ứng viên, 575 fit)",
        "ml/protocol.json và ml/train.py",
        col_widths=[1.4, 3.6, 8.2, 2.8],
        font_size=9.6,
    )

    sec(doc, "3.2 Kết quả E01–E02: Độ sâu cây và cắt tỉa ccp_alpha")
    add_table(
        doc,
        ["max_depth", "F1 train TB", "F1 val (mean ± std)", "AUC val TB", "Lá TB"],
        [[str(s["params"]["max_depth"] if s["params"]["max_depth"] is not None else "None"), f"{s['train_f1_macro_mean']:.4f}", f"{s['f1_macro_mean']:.4f} ± {s['f1_macro_std']:.4f}", f"{s['roc_auc_mean']:.4f}", f"{s['mean_leaves']:.1f}"] for s in cv_sum if s["experiment"] == "depth"],
        "Bảng 3-2: Kết quả E01 — Train và Validation CV theo độ sâu",
        "reports/cv_summary.json (experiment = 'depth')",
        col_widths=[2.6, 3.0, 4.4, 3.2, 2.8],
        font_size=9.8,
    )
    add_figure(doc, FIG / "depth_curve.png", "Hình 3-1: Đường cong E01 — Quá khớp theo độ sâu cây", "ml/train.py -> reports/figures/depth_curve.png", width_cm=13.4)
    para(doc, "Khi độ sâu tăng từ 1 lên không giới hạn (None), F1 train tiến đến 1,0000 (68,4 lá TB) nhưng F1 validation tụt xuống 0,8023 ± 0,0117, cho thấy quá khớp rõ rệt.")

    alpha_list = [s for s in cv_sum if s["experiment"] == "pruning"]
    sel_idx = next(i for i, s in enumerate(alpha_list) if s["id"] == meta["candidateId"])
    add_table(
        doc,
        ["ccp_alpha", "F1 train TB", "F1 val (mean ± std)", "AUC val TB", "Lá TB"],
        [[str(s["params"]["ccp_alpha"]), f"{s['train_f1_macro_mean']:.4f}", f"{s['f1_macro_mean']:.4f} ± {s['f1_macro_std']:.4f}", f"{s['roc_auc_mean']:.4f}", f"{s['mean_leaves']:.2f}"] for s in alpha_list],
        "Bảng 3-3: Kết quả E02 — Lựa chọn ccp_alpha trên tập phát triển",
        "reports/cv_summary.json (experiment = 'pruning')",
        col_widths=[2.6, 3.0, 4.4, 3.2, 2.8],
        highlight_row=sel_idx,
        font_size=9.8,
    )
    add_figure(doc, FIG / "alpha_curve.png", "Hình 3-2: Đường cong E02 — Lựa chọn tham số cắt tỉa ccp_alpha", "ml/train.py -> reports/figures/alpha_curve.png", width_cm=13.0)
    add_figure(doc, FIG / "pruning_path.png", "Hình 3-3: E02 — Pruning path trên train của seed 11, fold 1", "ml/train.py -> reports/figures/pruning_path.png", width_cm=13.2)
    para(doc, "Tại ccp_alpha = 0,01, cây rút từ 68,4 lá xuống trung bình 3,92 lá (cây cuối 4 lá), F1 validation tăng vọt từ 0,8023 lên 0,8638 ± 0,0050 (độ lệch chuẩn giảm hơn một nửa). Nếu tăng α lên 0,03–0,1, cây bị underfit về mức stump (2 lá).")

    sec(doc, "3.3 Kết quả E03–E04: Random Forest 50/100/300 và độ ổn định 5 seed")
    rf_list = [s for s in cv_sum if s["experiment"] == "forest"]
    rf50 = next(s for s in rf_list if s["params"]["n_estimators"] == 50)
    rf100 = next(s for s in rf_list if s["params"]["n_estimators"] == 100)
    rf300 = next(s for s in rf_list if s["params"]["n_estimators"] == 300)
    add_table(
        doc,
        ["Số cây", "F1 val (mean ± std)", "AUC val (mean ± std)", "Lá TB/cây", "Fit TB"],
        [[str(s["params"]["n_estimators"]), f"{s['f1_macro_mean']:.4f} ± {s['f1_macro_std']:.4f}", f"{s['roc_auc_mean']:.4f} ± {s['roc_auc_std']:.4f}", f"{s['mean_leaves']:.1f}", f"{s['fit_ms_mean']:.1f} ms"] for s in rf_list],
        "Bảng 3-4: Kết quả E03 — So sánh Random Forest 50, 100 và 300 cây",
        "reports/cv_summary.json (experiment = 'forest')",
        col_widths=[2.0, 4.1, 4.3, 2.8, 2.8],
        font_size=9.8,
    )
    add_figure(doc, FIG / "forest_curve.png", "Hình 3-4: Đường cong E03 — Random Forest 50, 100 và 300 cây", "ml/train.py -> reports/figures/forest_curve.png", width_cm=12.8)
    para(doc, f"Từ 50 lên 300 cây, ROC-AUC CV nhích nhẹ từ {rf50['roc_auc_mean']:.4f} lên {rf300['roc_auc_mean']:.4f} và std F1 giảm từ {rf50['f1_macro_std']:.4f} xuống {rf300['f1_macro_std']:.4f}, nhưng F1 trung bình không tăng đơn điệu (100 cây đạt {rf100['f1_macro_mean']:.4f} < 50 cây {rf50['f1_macro_mean']:.4f}) trong khi thời gian fit tăng gấp ~{rf300['fit_ms_mean']/rf50['fit_ms_mean']:.1f} lần ({rf50['fit_ms_mean']:.1f} ms → {rf300['fit_ms_mean']:.1f} ms).")
    add_figure(doc, FIG / "seed_stability.png", "Hình 3-5: E04 — Độ ổn định qua 5 seed (11, 23, 42, 67, 101)", "ml/train.py -> reports/figures/seed_stability.png", width_cm=12.8)
    para(doc, "Kết quả qua 5 seed dao động hẹp (0,858–0,871). Theo quy tắc khóa trước khi mở test, cây cắt tỉa alpha_0.01 (F1 CV 0,863752, 4 lá) nhỉnh hơn Random Forest 300 cây (0,863621, 300 cây) và giải thích dễ dàng nên được chọn làm mô hình phục vụ.")

    sec(doc, "3.4 Kết quả đánh giá một lần trên tập test độc lập")
    role_vi = {"majority": "Lớp phổ biến", "stump": "Decision stump", "tree": "Cây cắt tỉa ★", "forest": "RF 300 cây"}
    add_table(
        doc,
        ["Mô hình", "F1 CV (dev)", "Acc test", "F1 test", "AUC test", "Gap F1"],
        [[role_vi[r], f"{ev['models'][r]['cv']['f1_macro_mean']:.4f}", f"{ev['models'][r]['test']['accuracy']*100:.2f}%", f"{ev['models'][r]['test']['f1_macro']:.4f}", f"{ev['models'][r]['test']['roc_auc']:.4f}", f"{ev['models'][r]['gap']['f1_macro']*100:.2f} đ.%"] for r in ["majority", "stump", "tree", "forest"]],
        "Bảng 3-5: So sánh bốn mô hình trên tập test độc lập (n = 180)",
        "reports/evaluation.json (test_used_for_selection = false)",
        col_widths=[3.4, 2.5, 2.5, 2.5, 2.5, 2.6],
        highlight_row=2,
        font_size=9.8,
    )
    add_figure(doc, FIG / "train_test_gap.png", "Hình 3-6: Chênh lệch F1-macro giữa train cuối và test độc lập", "ml/evaluate.py -> reports/figures/train_test_gap.png", width_cm=13.0)
    add_figure(doc, FIG / "roc_test.png", "Hình 3-7: Đường cong ROC của bốn mô hình trên tập test", "ml/evaluate.py -> reports/figures/roc_test.png", width_cm=10.2)
    para(doc, "Cây cắt tỉa vượt xa baseline lớp phổ biến (+33,89 đ.% Accuracy) và vượt stump (+1,11 đ.% Accuracy). So với RF 300 cây, cả hai cùng đúng 151/180 mẫu (cùng đúng 146, cùng sai 24, cây sai/rừng đúng 5, cây đúng/rừng sai 5). Nhóm giữ nguyên cây cắt tỉa dù RF có AUC test cao hơn (0,9136 vs 0,8741) để không rò rỉ quyết định từ test; ngoài ra gap F1 của cây (4,17 đ.%) nhỏ hơn nhiều so với RF (10,17 đ.%).")

    sec(doc, "3.5 Cây cuối cùng, ma trận nhầm lẫn và phân tích lỗi")
    add_figure(doc, FIG / "final_tree.png", "Hình 3-8: Cây quyết định cắt tỉa cuối cùng (4 lá, độ sâu 2)", "ml/train.py -> reports/figures/final_tree.png", width_cm=13.8)
    add_figure(doc, FIG / "confusion_matrices.png", "Hình 3-9: Ma trận nhầm lẫn của bốn mô hình trên tập test", "ml/evaluate.py -> reports/figures/confusion_matrices.png", width_cm=14.4)
    pc = ev["models"]["tree"]["test"]["per_class"]
    add_table(
        doc,
        ["Giống nho", "Precision", "Recall", "F1-score", "Support", "Nhầm lớp kia"],
        [["Kecimen", f"{pc['Kecimen']['precision']:.4f}", f"{pc['Kecimen']['recall']:.4f}", f"{pc['Kecimen']['f1']:.4f}", "90", "15"], ["Besni", f"{pc['Besni']['precision']:.4f}", f"{pc['Besni']['recall']:.4f}", f"{pc['Besni']['f1']:.4f}", "90", "14"]],
        "Bảng 3-6: Chỉ số theo từng lớp của cây cắt tỉa trên tập test",
        "reports/evaluation.json (models.tree.test)",
        col_widths=[3.0, 2.6, 2.6, 2.6, 2.2, 3.0],
        font_size=10.0,
    )
    add_figure(doc, FIG / "error_groups.png", "Hình 3-10: Tỷ lệ lỗi theo tứ phân vị Area và Eccentricity", "ml/evaluate.py -> reports/figures/error_groups.png", width_cm=13.4)
    add_table(
        doc,
        ["Đặc trưng", "Nhóm", "Khoảng (ngưỡng dev)", "Lỗi / Tổng", "Tỷ lệ lỗi"],
        [[g["feature"], f"Q{g['group']}", f"{'−∞' if g['lower'] is None else f'{g['lower']:.2f}'} – {'+∞' if g['upper'] is None else f'{g['upper']:.2f}'}", f"{g['errors']} / {g['n']}", f"{g['error_rate']*100:.2f}%"] for g in ev["error_groups"]],
        "Bảng 3-7: Phân bố 29 lỗi test theo tứ phân vị Area và Eccentricity",
        "reports/evaluation.json (error_groups)",
        col_widths=[3.0, 1.6, 6.2, 2.6, 2.6],
        font_size=9.6,
    )
    para(doc, "Lỗi tập trung cao ở vùng trung gian (Area Q2–Q3: 23,26%–25,53%; Eccentricity Q2: 28,57%) và rất thấp ở vùng cực trị (Q4 ~ 4,5%). Ví dụ mẫu sai thật r0847 (dòng Excel 848, nhãn thật Besni nhưng dự đoán Kecimen với P(Besni) = 0,1130 do nằm sát vùng chồng lấn). Đây là quan sát mô tả, không kết luận nhân quả.")

    sec(doc, "3.6 Phần mở rộng: Permutation Importance và Gini MDI")
    add_figure(doc, FIG / "permutation_importance.png", "Hình 3-11: Gini Importance (MDI) vs Permutation Importance", "ml/evaluate.py -> reports/figures/permutation_importance.png", width_cm=14.0)
    para(doc, "Khi xáo trộn từng cột (n_repeats = 30, scoring = f1_macro), Perimeter làm F1-macro giảm mạnh nhất trên cả cây cắt tỉa (−0,3255) và Random Forest (−0,1618). Riêng MajorAxisLength trên cây cắt tỉa có độ giảm F1 bằng 0 vì hai lá con của nó đều dự đoán Besni (0,613 và 0,970). Kết quả chỉ mang tính mô tả bổ trợ, không dùng để chọn lại mô hình.")

    # CHƯƠNG 4
    chapter(doc, "CHƯƠNG 4: ỨNG DỤNG WEB/API TUHIB, PARITY VÀ TÁI LẬP", page_break=True)
    sec(doc, "4.1 Kiến trúc tách huấn luyện offline khỏi suy luận")
    para(doc, "Python chỉ chạy offline để audit dữ liệu, huấn luyện, khóa SHA-256 và xuất JSON. Backend Node.js/Express kiểm tra mã băm của serving.json, selection_lock.json, metadata.json và dev_feature_bounds.json rồi nạp một lần khi khởi động; không gọi Python và không train lại theo request.")
    add_table(
        doc,
        ["Thành phần", "Công nghệ", "Vai trò"],
        [
            ["Học máy offline", "Python 3.12, pandas, scikit-learn", "Audit, split, CV 5×5, khóa mô hình, Permutation Importance"],
            ["Backend API", "Node.js, Express 5", "Kiểm checksum, validation, cảnh báo OOD, API JSON"],
            ["Frontend", "React 19, TypeScript, Vite", "Giao diện Tuhib 4 màn hình (Sidebar + Split-Pane)"],
            ["Kiểm thử", "node:test, unittest, Edge CDP", "28 kiểm thử đơn vị và tích hợp, parity 3.192 ca, ảnh chụp thật"],
        ],
        "Bảng 4-1: Công nghệ sử dụng trong hệ thống Tuhib",
        "package.json, requirements-lock.txt, reports/environment.json",
        col_widths=[3.6, 5.4, 7.0],
        font_size=10.0,
    )

    sec(doc, "4.2 Giao diện ứng dụng Tuhib thiết kế lại")
    para(doc, "Giao diện Tuhib (Phương án W1) thay thế bố cục topbar/1 cột tông tím cũ bằng thanh điều hướng bên trái cố định xanh rừng đậm (#132A24) kết hợp màn hình phân loại 2 cột song song (cột trái nhập 1 mẫu hoặc lô CSV, cột phải neo cố định hiển thị ngay nhãn, xác suất, cảnh báo OOD và đường đi cây). Các ảnh dưới đây chụp thật từ trình duyệt headless khi chạy server đóng gói.")
    add_figure(doc, SHOTS / "overview.png", "Hình 4-1: Màn hình Tổng quan & Phạm vi của Tuhib", "reports/screenshots/overview.png (1440×920)", width_cm=13.0)
    add_figure(doc, SHOTS / "classify-single.png", "Hình 4-2: Màn hình Phân loại 2 cột với mẫu thật UCI r0239", "reports/screenshots/classify-single.png (1440×920)", width_cm=13.0)
    add_figure(doc, SHOTS / "classify-csv.png", "Hình 4-3: Luồng Lô CSV (10 mẫu dev) và histogram phân bố", "reports/screenshots/classify-csv.png (1440×920)", width_cm=13.0)
    add_figure(doc, SHOTS / "evaluation.png", "Hình 4-4: Dashboard Đánh giá & 4 thí nghiệm", "reports/screenshots/evaluation.png (1440×920)", width_cm=13.0)
    add_figure(doc, SHOTS / "cards.png", "Hình 4-5: Màn hình Hồ sơ Dữ liệu/Mô hình và đối chiếu parity", "reports/screenshots/cards.png (1440×920)", width_cm=13.0)

    sec(doc, "4.3 Hợp đồng API, cảnh báo OOD, kiểm thử và hiệu năng")
    add_table(
        doc,
        ["Phương thức", "Endpoint", "Chức năng & mã lỗi"],
        [
            ["GET", "/api/health", "Trạng thái server, app 'Tuhib', modelReady (200)"],
            ["GET", "/api/model", "Schema, metric, CV, OOD bounds, demo provenance (200)"],
            ["POST", "/api/raisin-classify", "Dự đoán 1–1000 mẫu, trả nhãn, xác suất, oodWarnings (200/400/413/415/422/503)"],
        ],
        "Bảng 4-2: Hợp đồng các endpoint API backend",
        "backend/src/app.js và backend/test/api.test.js",
        col_widths=[2.7, 4.6, 8.7],
        font_size=9.8,
    )
    add_table(
        doc,
        ["Batch size", "Số lần đo", "Min", "Median (p50)", "p95", "Max"],
        [[str(r["batch_size"]), str(r["requests"]), f"{r['min_ms']:.3f} ms", f"{r['median_ms']:.3f} ms", f"{r['p95_ms']:.3f} ms", f"{r['max_ms']:.3f} ms"] for r in perf["results"]],
        "Bảng 4-3: Hiệu năng độ trễ HTTP cục bộ của API (p95)",
        f"reports/performance.json (CPU: {perf['cpu']}, Node {perf['node']}, lặp mẫu {perf['sample_source']['row_id']})",
        col_widths=[2.6, 2.2, 2.8, 2.8, 2.8, 2.8],
        font_size=9.8,
    )
    para(doc, "Bộ kiểm thử tự động đạt 100%: 10/10 Python unittest, 8/8 frontend (CSV lỗi dòng/cột, histogram hằng số, export OOD), 9/9 backend API/model (mã lỗi 400/415/422/404/503, cảnh báo OOD), tsc --noEmit, vite build và kiểm tra responsive 375px không tràn ngang.")

    sec(doc, "4.4 Đối chiếu Python–Node.js và khả năng tái lập")
    prows = [[m["role"], str(m["cases"]), str(m["developmentCount"]), str(m["syntheticCount"]), str(m["labelMismatches"]), str(m["maxProbabilityError"])] for m in parity["models"]]
    prows.append(["Tổng cộng", str(parity["totalCases"]), str(parity["totalDevelopmentCount"]), str(parity["totalSyntheticCount"]), "0", "0"])
    add_table(
        doc,
        ["Mô hình", "Tổng ca", "Dòng thật (dev)", "Ca ngưỡng*", "Lệch nhãn", "Sai số max"],
        prows,
        "Bảng 4-4: Đối chiếu tương đương Python – Node.js (3.192 ca)",
        "reports/parity.json — *312 ca kỹ thuật tại ngưỡng float32 không tính vào chỉ số mô hình",
        col_widths=[2.8, 2.2, 3.0, 2.8, 2.6, 2.6],
        highlight_row=4,
        font_size=9.8,
    )
    para(doc, f"Do scikit-learn ép đầu vào cây sang float32 trước khi so ngưỡng, Node.js dùng Math.fround() để khớp tuyệt đối (tolerance = 10⁻⁶). Tái lập trong thư mục sạch cô lập trên cùng máy (scripts/reproduce.py) đạt {sum(repro['checks'].values())}/{len(repro['checks'])} phép kiểm. Lưu ý: chưa có xác nhận chạy trên một máy vật lý thứ hai.")

    # CHƯƠNG 5
    chapter(doc, "CHƯƠNG 5: ĐẠO ĐỨC, GIỚI HẠN, KHAI BÁO AI VÀ KẾT LUẬN", page_break=True)
    sec(doc, "5.1 Sử dụng có trách nhiệm và giới hạn của hệ thống")
    bullet(doc, "Chỉ hỗ trợ sàng lọc:", "Không tự động loại bỏ sản phẩm; người vận hành giữ quyết định cuối cùng.")
    bullet(doc, "Quy mô & nguồn dữ liệu:", "900 mẫu từ 1 nguồn duy nhất, thiếu ảnh thô và ID lô/quả để kiểm chứng group split.")
    bullet(doc, "Đơn vị & xác suất:", "Số đo theo pixel chưa hiệu chuẩn vật lý; xác suất tại lá chưa hiệu chuẩn (Platt/Isotonic).")
    bullet(doc, "Giới hạn OOD:", "Cảnh báo ngoài miền hiện kiểm tra đơn biến từng cột theo tập phát triển, chưa phát hiện bất thường đa biến.")

    sec(doc, "5.2 Khai báo phạm vi sử dụng công cụ AI và cách kiểm chứng")
    add_table(
        doc,
        ["Hạng mục", "Phạm vi AI hỗ trợ", "Cách kiểm chứng thực tế"],
        [
            ["Mã nguồn & UI", "Pipeline ML, API Node.js, giao diện Tuhib", "Chạy trực tiếp; 28/28 kiểm thử, build & ảnh thật"],
            ["Thực nghiệm", "Script tái lập, parity, Permutation Importance", "So SHA-256 bản gốc & cô lập; 3.192 ca parity"],
            ["Báo cáo & slide", "Bản thảo DOCX/PDF, PPTX 12 slide từ JSON mới", "Đối chiếu trực tiếp mọi số liệu, bảng và hình"],
            ["Hồ sơ cá nhân", "KHÔNG tạo giả commit, giờ làm, biên bản máy khác", "Để trống dạng biểu mẫu tại Phụ lục D"],
        ],
        "Bảng 5-1: Khai báo sử dụng công cụ AI và cách kiểm chứng",
        "Hồ sơ quản trị học thuật của nhóm Đỗ Ngọc Tú & Trần Đức Hiệp",
        col_widths=[3.4, 6.2, 6.4],
        font_size=10.0,
    )

    sec(doc, "5.3 Kết luận và hướng phát triển")
    para(doc, "Tuhib đã hoàn thành phần kỹ thuật và tái lập được trong thư mục cô lập trên cùng máy: dữ liệu UCI có truy nguồn/checksum, chống rò rỉ dữ liệu nghiêm ngặt, 4 thí nghiệm E01–E04 chứng minh hiệu quả cắt tỉa (từ 68,4 lá xuống 4 lá), đạt Accuracy 83,89% và F1-macro 0,8389 trên test độc lập, parity Python–Node tuyệt đối trên 3.192 ca và API phản hồi nhanh (p95 ~0,95 ms cho 1 mẫu).")
    para(doc, "Hướng phát triển ưu tiên gồm: bổ sung dữ liệu đa nguồn có mã lô, hiệu chuẩn xác suất, nâng cấp cảnh báo OOD đa biến và tích hợp trích xuất đặc trưng trực tiếp từ ảnh.")

    # TÀI LIỆU THAM KHẢO
    title_center(doc, "TÀI LIỆU THAM KHẢO", page_break=True, size=14.5, space_after=10)
    for ref in [
        "[1] Nguyễn Văn Hậu (2026), Bài 6 — Cây quyết định, cắt tỉa và rừng ngẫu nhiên, slide học phần Học máy cơ bản, Trường ĐH Công nghệ Kỹ thuật Hưng Yên.",
        "[2] Çinar, İ., Koklu, M., & Tasdemir, S. (2020), Raisin [Dataset], UCI Machine Learning Repository (ID 850, CC BY 4.0). https://doi.org/10.24432/C5660T",
        "[3] Cinar, I., Koklu, M., & Tasdemir, S. (2020), Classification of Raisin Grains Using Machine Vision and Artificial Intelligence Methods, Gazi Journal of Engineering Sciences, 6(3), 200–209.",
        "[4] Breiman, L., Friedman, J. H., Olshen, R. A., & Stone, C. J. (1984), Classification and Regression Trees, Wadsworth.",
        "[5] Breiman, L. (2001), Random Forests, Machine Learning, 45(1), 5–32.",
        "[6] Scikit-learn developers, Decision Trees — User Guide. https://scikit-learn.org/stable/modules/tree.html",
        "[7] Scikit-learn developers, Permutation Importance Documentation. https://scikit-learn.org/stable/modules/permutation_importance.html",
        "[8] Creative Commons, Attribution 4.0 International (CC BY 4.0). https://creativecommons.org/licenses/by/4.0/",
    ]:
        para(doc, ref, size=12, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=0, space_after=6, line=1.25)

    # PHỤ LỤC A - D
    chapter(doc, "PHỤ LỤC A: HƯỚNG DẪN TÁI LẬP VÀ MÔI TRƯỜNG CHẠY", page_break=True)
    para(doc, f"Môi trường thực nghiệm: {env['os']}, Python {env['python']}, " + ", ".join(f"{k}=={v}" for k, v in env["libraries"].items()) + f"; Node.js {perf['node']}.", size=11.5, indent=0)
    para(doc, "Lệnh cài đặt và chạy ứng dụng web Tuhib:", size=12, bold=True, indent=0, space_before=8, space_after=3)
    para(doc, "npm ci\nnpm run verify\nnpm run build && npm start", size=11, indent=0, line=1.2)
    para(doc, "Lệnh tái lập pipeline học máy offline (thư mục sạch cô lập):", size=12, bold=True, indent=0, space_before=8, space_after=3)
    para(doc, "python -m venv .venv\n.venv\\Scripts\\python -m pip install -r requirements-lock.txt\n.venv\\Scripts\\python ml/download_data.py\n.venv\\Scripts\\python -m unittest discover -s ml -p \"test_*.py\" -v\n.venv\\Scripts\\python scripts/reproduce.py", size=11, indent=0, line=1.2)

    chapter(doc, "PHỤ LỤC B: KẾT QUẢ ĐẦY ĐỦ 23 ỨNG VIÊN CROSS-VALIDATION", page_break=True)
    para(doc, f"Khóa lựa chọn: serving_role = {lock['serving_role']}, serving_sha256 = {lock['serving_sha256']}.", size=10.5, indent=0, space_after=4)
    add_table(
        doc,
        ["Candidate ID", "Thí nghiệm", "F1 train", "F1 val (mean±std)", "AUC val", "Lá TB", "Fit ms"],
        [[s["id"], s["experiment"], f"{s['train_f1_macro_mean']:.4f}", f"{s['f1_macro_mean']:.4f} ± {s['f1_macro_std']:.4f}", f"{s['roc_auc_mean']:.4f}", f"{s['mean_leaves']:.1f}", f"{s['fit_ms_mean']:.1f}"] for s in cv_sum],
        "Bảng B-1: Kết quả đầy đủ 23 ứng viên qua 5-fold × 5 seed (575 lượt fit)",
        "reports/cv_summary.json",
        col_widths=[2.6, 2.0, 1.9, 3.8, 1.9, 1.8, 2.0],
        font_size=8.6,
    )

    chapter(doc, "PHỤ LỤC C: TRUY VẾT MẪU DEMO THẬT UCI & CA KIỂM THỬ", page_break=True)
    add_table(
        doc,
        ["Mã mẫu", "row_id", "Dòng Excel", "Nhãn gốc", "Area", "Perimeter"],
        [[s["sample_id"], s["row_id"], str(s["excel_row"]), s["true_class"], str(s["features"]["Area"]), f"{s['features']['Perimeter']:.2f}"] for s in demo_prov["form_samples"]],
        "Bảng C-1: 3 mẫu thật UCI tập phát triển dùng cho form Tuhib",
        "data/demo_samples_provenance.json",
        col_widths=[4.0, 2.0, 2.2, 2.4, 2.5, 2.9],
        font_size=9.5,
    )
    add_table(
        doc,
        ["Dòng CSV", "row_id", "Dòng Excel", "Nhãn gốc", "Area", "Perimeter"],
        [[str(b["csv_data_row"]), b["row_id"], str(b["excel_row"]), b["true_class"], str(b["features"]["Area"]), f"{b['features']['Perimeter']:.2f}"] for b in demo_prov["batch_csv_samples"]],
        "Bảng C-2: Truy vết 10 dòng thật trong sample_uci_dev.csv (chỉ 7 đặc trưng)",
        "data/demo_samples_provenance.json",
        col_widths=[2.0, 2.2, 2.4, 2.6, 3.0, 3.8],
        font_size=9.2,
    )
    add_table(
        doc,
        ["Mã ca", "Bản sao từ", "Trường sửa", "HTTP", "Mục đích"],
        [[t["test_id"], t["source_row_id"], t["modified_field"], str(t["expected_http"]), t["purpose"]] for t in tech["cases"]],
        "Bảng C-3: Danh mục ca kiểm thử kỹ thuật (tách biệt khỏi huấn luyện/đánh giá)",
        "data/technical_test_cases.json",
        col_widths=[4.0, 1.8, 3.3, 1.4, 5.5],
        font_size=8.6,
    )

    chapter(doc, "PHỤ LỤC D: BIỂU MẪU HỒ SƠ NHÓM & BIÊN BẢN MÁY KHÁC", page_break=True)
    para(doc, "Biểu mẫu trống dành cho Đỗ Ngọc Tú (12424032) và Trần Đức Hiệp (12424010) tự điền từ bằng chứng thật (không tự tạo dữ liệu giả).", size=11, italic=True, indent=0, space_after=4)
    add_table(
        doc,
        ["Hạng mục", "Đỗ Ngọc Tú (12424032)", "Trần Đức Hiệp (12424010)", "Commit/PR"],
        [
            ["Dữ liệu & EDA dev", "[Sinh viên tự điền]", "[Sinh viên tự điền]", "[Điền]"],
            ["Baseline, E01–E04 & khóa", "[Sinh viên tự điền]", "[Sinh viên tự điền]", "[Điền]"],
            ["Test, lỗi & Perm. Importance", "[Sinh viên tự điền]", "[Sinh viên tự điền]", "[Điền]"],
            ["API, OOD & parity", "[Sinh viên tự điền]", "[Sinh viên tự điền]", "[Điền]"],
            ["Web Tuhib & test", "[Sinh viên tự điền]", "[Sinh viên tự điền]", "[Điền]"],
            ["Báo cáo, slide & demo", "[Sinh viên tự điền]", "[Sinh viên tự điền]", "[Điền]"],
        ],
        "Bảng D-1: Biểu mẫu phân công công việc hai thành viên",
        "docs/GROUP_FORMS_TEMPLATE.md",
        col_widths=[4.8, 4.1, 4.1, 3.0],
        font_size=9.5,
    )
    add_table(
        doc,
        ["Tuần", "Người làm", "Công việc thực tế", "Giờ", "Kết quả / Vấn đề"],
        [[f"Tuần {i}", "[Tự điền]", "[Mô tả công việc thật]", "[ ]", "[Commit/Ghi chú]"] for i in range(1, 7)],
        "Bảng D-2: Biểu mẫu nhật ký 6 tuần",
        "docs/GROUP_FORMS_TEMPLATE.md",
        col_widths=[1.8, 2.8, 5.6, 1.4, 4.4],
        font_size=9.5,
    )
    add_table(
        doc,
        ["Mục kiểm tra trên máy vật lý sạch khác", "Kết quả thực tế"],
        [
            ["Người thực hiện / Ngày giờ", "[Sinh viên tự điền — chưa có bằng chứng]"],
            ["OS / CPU / Node / Python", "[Sinh viên tự điền]"],
            ["Commit checkout / npm ci / npm run verify", "[ ] Đạt / [ ] Lỗi"],
            ["scripts/reproduce.py & SHA-256 mô hình", "[ ] Khớp / [ ] Khác"],
            ["Chữ ký xác nhận hai sinh viên", "[Sinh viên tự điền]"],
        ],
        "Bảng D-3: Biên bản tái lập trên máy vật lý sạch thứ hai",
        "docs/GROUP_FORMS_TEMPLATE.md",
        col_widths=[6.8, 9.2],
        font_size=9.5,
    )

    out_docx = DELIV / "DoNgocTu-TranDucHiep-BaoCao.docx"
    doc.save(str(out_docx))
    print(f"Saved UTEHY report DOCX: {out_docx} ({out_docx.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
