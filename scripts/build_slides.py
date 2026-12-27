"""Generate the 12-slide Tuhib defense presentation (strictly 2 continuous halves, 1 handoff).

Half 1 (Slides 1-7): Đỗ Ngọc Tú (12424032) — Problem, Data, Leakage, E01-E04, Lock, Test & Error Analysis.
SINGLE HANDOFF between Slide 7 and Slide 8: Tú -> Hiệp.
Half 2 (Slides 8-12): Trần Đức Hiệp (12424010) — Architecture, Parity, UI/OOD, Live Demo, Repro/Limits/Conclusion.
"""
from __future__ import annotations

import json
from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
DELIV = ROOT / "deliverables"
FIG = ROOT / "reports/figures"
SHOTS = ROOT / "reports/screenshots"

# Tuhib colors
FOREST = RGBColor(0x13, 0x2A, 0x24)
TEAL = RGBColor(0x1F, 0x5E, 0x4B)
TEAL_SOFT = RGBColor(0xE6, 0xF1, 0xEC)
AMBER = RGBColor(0xC6, 0x7D, 0x24)
AMBER_SOFT = RGBColor(0xFB, 0xF1, 0xE2)
BG = RGBColor(0xF5, 0xF7, 0xF5)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x17, 0x23, 0x20)
MUTED = RGBColor(0x55, 0x64, 0x5F)
LINE = RGBColor(0xD6, 0xDF, 0xD9)

FONT = "Segoe UI"


def load(rel: str):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def set_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def rect(slide, left, top, width, height, fill_color=WHITE, border_color=None, border_pt=1.0, radius=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(left), Inches(top), Inches(width), Inches(height))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_color
    if border_color:
        shp.line.color.rgb = border_color
        shp.line.width = Pt(border_pt)
    else:
        shp.line.fill.background()
    if radius:
        try:
            shp.adjustments[0] = 0.06
        except Exception:
            pass
    return shp


def textbox(slide, left, top, width, height, text, size=14, bold=False, italic=False, color=INK, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.03)
    tf.margin_bottom = Inches(0.03)
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    return tb


def bullets(slide, left, top, width, height, items, size=13, color=INK, space_after=7):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        r = p.add_run()
        r.text = f"• {item}"
        r.font.name = FONT
        r.font.size = Pt(size)
        r.font.color.rgb = color
    return tb


def chrome(slide, num: int, total: int, kicker: str, title: str, speaker: str, time_est: str, source: str):
    set_bg(slide, BG)
    # Top accent bar
    rect(slide, 0, 0, 13.333, 0.1, fill_color=TEAL if speaker.startswith("Tú") else AMBER)
    # Speaker badge top right (elevated above title line to avoid overlap)
    badge_color = TEAL if speaker.startswith("Tú") else AMBER
    rect(slide, 10.05, 0.16, 2.78, 0.32, fill_color=badge_color, radius=True)
    textbox(slide, 10.05, 0.16, 2.78, 0.32, f"{speaker} · {time_est}", size=9.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    # Kicker & title
    textbox(slide, 0.55, 0.18, 9.2, 0.28, f"{kicker.upper()}   |   {num:02d} / {total:02d}", size=10.5, bold=True, color=TEAL)
    textbox(slide, 0.55, 0.56, 12.2, 0.56, title, size=21.5, bold=True, color=FOREST)
    rect(slide, 0.55, 1.15, 12.23, 0.025, fill_color=LINE)
    # Footer source bar
    rect(slide, 0, 7.05, 13.333, 0.45, fill_color=FOREST)
    textbox(slide, 0.55, 7.12, 10.6, 0.3, f"Tuhib · Project 18  |  Nguồn: {source}", size=9.2, color=RGBColor(0xC2, 0xD5, 0xCE))
    textbox(slide, 11.4, 7.12, 1.4, 0.3, f"{num:02d} / {total:02d}", size=9.2, bold=True, color=RGBColor(0xF5, 0xC2, 0x7A), align=PP_ALIGN.RIGHT)


def add_notes(slide, text: str):
    ns = slide.notes_slide
    ns.notes_text_frame.text = text


def add_pic(slide, path: Path, left, top, width=None, height=None):
    if not path.exists():
        rect(slide, left, top, width or 4, height or 3, fill_color=AMBER_SOFT, border_color=AMBER)
        textbox(slide, left + 0.1, top + 0.1, (width or 4) - 0.2, 0.8, f"Thiếu ảnh: {path.name}", size=11, color=AMBER)
        return
    kwargs = {"left": Inches(left), "top": Inches(top)}
    if width:
        kwargs["width"] = Inches(width)
    if height:
        kwargs["height"] = Inches(height)
    slide.shapes.add_picture(str(path), **kwargs)


def add_styled_table(slide, left, top, width, height, headers, rows, font_size=11, highlight_row=None):
    tbl_shp = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(width), Inches(height))
    tbl = tbl_shp.table
    for j, h in enumerate(headers):
        c = tbl.cell(0, j)
        c.fill.solid()
        c.fill.fore_color.rgb = TEAL
        c.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = c.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = str(h)
        r.font.name = FONT
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = WHITE
    for i, row in enumerate(rows):
        bg = TEAL_SOFT if highlight_row == i else (WHITE if i % 2 == 0 else RGBColor(0xF0, 0xF4, 0xF1))
        for j, val in enumerate(row):
            c = tbl.cell(i + 1, j)
            c.fill.solid()
            c.fill.fore_color.rgb = bg
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = c.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER
            r = p.add_run()
            r.text = str(val)
            r.font.name = FONT
            r.font.size = Pt(font_size)
            r.font.bold = (highlight_row == i)
            r.font.color.rgb = INK
    return tbl_shp


def main():
    DELIV.mkdir(parents=True, exist_ok=True)
    ev = load("reports/evaluation.json")
    cv_sum = load("reports/cv_summary.json")
    parity = load("reports/parity.json")
    meta = load("models/metadata.json")
    manifest = load("data/source_manifest.json")
    experiments = {item["id"]: item for item in cv_sum}
    selected = experiments[meta["candidateId"]]
    forest = experiments["forest_300"]
    reproduced = load("reports/reproduction.json")
    reproduction_checks = reproduced["checks"]
    reproduction_summary = f"{sum(reproduction_checks.values())}/{len(reproduction_checks)}"

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: COVER (Tú - 20s)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    set_bg(s, FOREST)
    rect(s, 0, 0, 0.35, 7.5, fill_color=AMBER)
    rect(s, 9.2, 0, 4.133, 7.5, fill_color=RGBColor(0x18, 0x3A, 0x31))
    textbox(s, 0.9, 1.0, 7.8, 0.45, "HỌC MÁY CƠ BẢN  ·  PROJECT 18  ·  LỚP 124241", size=12.5, bold=True, color=RGBColor(0xA7, 0xD7, 0xC5))
    textbox(s, 0.9, 1.55, 8.0, 1.85, "TUHIB\nPhân loại giống nho khô\ntừ 7 đặc trưng hình học", size=38, bold=True, color=WHITE)
    textbox(s, 0.9, 3.85, 7.8, 0.9, "Cây quyết định cắt tỉa, Random Forest & ứng dụng web tái lập\nDữ liệu UCI Raisin ID 850 (CC BY 4.0) · Kịch bản dự kiến: 14 phút 40 giây", size=15, color=RGBColor(0xCE, 0xDF, 0xD8))
    rect(s, 0.9, 5.15, 7.4, 0.03, fill_color=AMBER)
    textbox(s, 0.9, 5.4, 7.6, 1.3,
            "GVHD: PGS.TS. Nguyễn Văn Hậu\nTrường Đại học Công nghệ Kỹ thuật Hưng Yên\nHưng Yên — 2026",
            size=13.5, color=RGBColor(0xD8, 0xE7, 0xE0))

    # Right column: Team split structure
    rect(s, 9.65, 1.45, 3.25, 1.9, fill_color=TEAL, radius=True)
    textbox(s, 9.85, 1.62, 2.85, 0.35, "NỬA 1 · SLIDES 1–7", size=11, bold=True, color=RGBColor(0xA7, 0xD7, 0xC5))
    textbox(s, 9.85, 1.98, 2.85, 0.45, "Đỗ Ngọc Tú", size=20, bold=True, color=WHITE)
    textbox(s, 9.85, 2.43, 2.85, 0.75, "MSSV: 12424032\nBài toán, Dữ liệu, E01–E04,\nTest độc lập & Phân tích lỗi", size=11, color=RGBColor(0xE0, 0xF0, 0xEA))

    rect(s, 9.65, 3.7, 3.25, 1.9, fill_color=AMBER, radius=True)
    textbox(s, 9.85, 3.87, 2.85, 0.35, "NỬA 2 · SLIDES 8–12 + DEMO", size=11, bold=True, color=RGBColor(0xFF, 0xF3, 0xDC))
    textbox(s, 9.85, 4.23, 2.85, 0.45, "Trần Đức Hiệp", size=20, bold=True, color=WHITE)
    textbox(s, 9.85, 4.68, 2.85, 0.75, "MSSV: 12424010\nKiến trúc, Parity, Demo trực tiếp,\nTái lập, Giới hạn & Kết luận", size=11, color=RGBColor(0xFF, 0xF5, 0xE5))

    textbox(s, 9.65, 6.0, 3.25, 0.65, "Chỉ 01 điểm chuyển lời duy nhất\ngiữa Slide 7 và Slide 8", size=11, italic=True, color=RGBColor(0xB9, 0xD2, 0xC8), align=PP_ALIGN.CENTER)
    add_notes(s, "[Dự kiến: 20 giây — Đỗ Ngọc Tú]\nKính chào thầy. Nhóm em gồm Đỗ Ngọc Tú (12424032) và Trần Đức Hiệp (12424010), lớp 124241. Bài báo cáo được chia gọn thành hai nửa liên tục: em trình bày toàn bộ phần dữ liệu, thí nghiệm và phân tích lỗi (Slides 1–7); sau đó Hiệp trình bày phần triển khai web/API, demo trực tiếp Tuhib và kết luận (Slides 8–12).")

    # =========================================================================
    # SLIDE 2: PROBLEM, FEATURES & RQs (Tú - 45s)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    chrome(s, 2, 12, "Bối cảnh & Đặc tả", "Nhận diện Kecimen / Besni từ 7 số đo hình học đã trích xuất", "Tú (Nửa 1)", "45s", "Project_18.docx & shared/features.json")
    # Flow diagram boxes
    rect(s, 0.6, 1.5, 3.4, 1.25, fill_color=WHITE, border_color=TEAL, border_pt=2, radius=True)
    textbox(s, 0.75, 1.65, 3.1, 0.95, "ĐẦU VÀO\n7 đặc trưng hình học\n(không nhận ảnh thô)", size=14, bold=True, color=TEAL, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    textbox(s, 4.05, 1.85, 0.8, 0.5, "→", size=28, bold=True, color=AMBER, align=PP_ALIGN.CENTER)
    rect(s, 4.9, 1.5, 3.5, 1.25, fill_color=TEAL, radius=True)
    textbox(s, 5.05, 1.65, 3.2, 0.95, "MÔ HÌNH ĐÃ KHÓA\nCây cắt tỉa (4 lá)\nccp_alpha = 0,01", size=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    textbox(s, 8.45, 1.85, 0.8, 0.5, "→", size=28, bold=True, color=AMBER, align=PP_ALIGN.CENTER)
    rect(s, 9.3, 1.5, 3.4, 1.25, fill_color=AMBER_SOFT, border_color=AMBER, border_pt=2, radius=True)
    textbox(s, 9.45, 1.65, 3.1, 0.95, "ĐẦU RA\nKecimen / Besni\n+ xác suất (chưa hiệu chuẩn)", size=13.5, bold=True, color=FOREST, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    # Bottom 2 cards
    rect(s, 0.6, 3.1, 6.0, 3.55, fill_color=WHITE, border_color=LINE, radius=True)
    textbox(s, 0.85, 3.3, 5.5, 0.4, "7 đặc trưng đầu vào (1 dòng = 1 quả nho)", size=15, bold=True, color=FOREST)
    bullets(s, 0.85, 3.8, 5.5, 2.7, [
        "Kích thước (5): Area (pixel²), ConvexArea (pixel²), MajorAxisLength (pixel), MinorAxisLength (pixel), Perimeter (pixel).",
        "Hình dạng (2): Eccentricity ∈ [0, 1] (độ kéo dài ellipse), Extent ∈ (0, 1] (tỷ lệ lấp đầy hộp bao).",
        "Phạm vi: hỗ trợ sàng lọc tham khảo; không tự động loại sản phẩm.",
    ], size=13.5, space_after=12)

    rect(s, 6.85, 3.1, 5.85, 3.55, fill_color=WHITE, border_color=LINE, radius=True)
    textbox(s, 7.1, 3.3, 5.35, 0.4, "4 câu hỏi nghiên cứu (RQ1–RQ4)", size=15, bold=True, color=FOREST)
    bullets(s, 7.1, 3.8, 5.35, 2.7, [
        "RQ1: Cây quyết định có vượt baseline trên tập test độc lập?",
        "RQ2: Độ sâu và cắt tỉa giảm chênh lệch train–val ra sao?",
        "RQ3: Random Forest 50/100/300 cây cải thiện bao nhiêu?",
        "RQ4: Node.js suy luận có khớp tuyệt đối Python sklearn?",
    ], size=13.5, space_after=11)
    add_notes(s, "[Dự kiến: 45 giây — Đỗ Ngọc Tú]\nGiải thích đầu vào chỉ gồm 7 số đo đã trích xuất từ ảnh, không nhận ảnh trực tiếp. Nhấn mạnh vai trò hỗ trợ sàng lọc và 4 câu hỏi nghiên cứu xuyên suốt đề tài.")

    # =========================================================================
    # SLIDE 3: UCI DATA & QUALITY (Tú - 45s)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    chrome(s, 3, 12, "Dữ liệu & Chất lượng", "UCI Raisin ID 850: 900 mẫu cân bằng, 0 lỗi chất lượng", "Tú (Nửa 1)", "45s", "data/source_manifest.json & reports/data_quality.json")
    for idx, (lbl, val, sub, col) in enumerate([
        ("Tổng số mẫu", "900", "450 Kecimen · 450 Besni", TEAL),
        ("Đặc trưng", "07", "Không có ID quả / lô", FOREST),
        ("Ô thiếu / trùng", "0 / 0", "0 xung đột nhãn · 0 lỗi hình học", TEAL),
        ("Biến đổi dữ liệu", "0 dòng", "Giữ nguyên workbook gốc", AMBER),
    ]):
        x = 0.6 + idx * 3.1
        rect(s, x, 1.4, 2.9, 1.25, fill_color=WHITE, border_color=col, border_pt=2, radius=True)
        textbox(s, x + 0.12, 1.48, 2.66, 0.3, lbl, size=10.5, bold=True, color=MUTED, align=PP_ALIGN.CENTER)
        textbox(s, x + 0.12, 1.76, 2.66, 0.5, val, size=27, bold=True, color=col, align=PP_ALIGN.CENTER)
        textbox(s, x + 0.12, 2.28, 2.66, 0.3, sub, size=10, color=MUTED, align=PP_ALIGN.CENTER)

    add_pic(s, FIG / "eda_distributions.png", 0.6, 2.85, width=7.95)
    rect(s, 8.75, 2.9, 3.95, 3.7, fill_color=WHITE, border_color=LINE, radius=True)
    textbox(s, 8.95, 3.1, 3.55, 0.38, "Truy nguồn & giấy phép", size=14, bold=True, color=FOREST)
    bullets(s, 8.95, 3.55, 3.55, 2.9, [
        "DOI: 10.24432/C5660T · CC BY 4.0.",
        f"SHA-256 (ZIP dự án tính):\n{manifest['archive_sha256'][:18]}…",
        "Sheet: Raisin_Grains_Dataset (dòng 2–901).",
        "EDA chỉ thực hiện trên 720 mẫu dev; giữ nguyên 7 biến số thô.",
        "Hai giống chồng lấn rõ ở vùng kích thước trung gian.",
    ], size=12, space_after=8)
    add_notes(s, "[Dự kiến: 45 giây — Đỗ Ngọc Tú]\nTrình bày nguồn chính thức tải trực tiếp từ UCI, phân biệt rõ SHA-256 do dự án tính (không phải UCI công bố). Không có dòng bị loại hay sửa. Biểu đồ phân bố bên trái tính hoàn toàn trên tập phát triển 720 mẫu.")

    # =========================================================================
    # SLIDE 4: SPLIT, LEAKAGE & 5x5 CV (Tú - 50s)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    chrome(s, 4, 12, "Chống rò rỉ dữ liệu", "Chia phân tầng 80/20 và khóa mô hình trước khi mở tập test", "Tú (Nửa 1)", "50s", "ml/protocol.json & data/splits.json")
    rect(s, 4.15, 1.45, 5.0, 0.9, fill_color=FOREST, radius=True)
    textbox(s, 4.25, 1.52, 4.8, 0.76, "900 mẫu UCI Raisin\n450 Kecimen + 450 Besni", size=15, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    textbox(s, 3.5, 2.38, 1.5, 0.4, "↙  80%", size=16, bold=True, color=TEAL, align=PP_ALIGN.CENTER)
    textbox(s, 8.3, 2.38, 1.5, 0.4, "20%  ↘", size=16, bold=True, color=AMBER, align=PP_ALIGN.CENTER)

    rect(s, 0.7, 2.85, 6.2, 1.55, fill_color=TEAL_SOFT, border_color=TEAL, border_pt=2, radius=True)
    textbox(s, 0.9, 3.0, 5.8, 0.4, "Tập phát triển — 720 mẫu (360 / 360)", size=15.5, bold=True, color=TEAL)
    textbox(s, 0.9, 3.45, 5.8, 0.85, "Stratified 5-fold CV × 5 seed (11, 23, 42, 67, 101)\n25 lượt train–val / ứng viên (576 train + 144 val)\n23 ứng viên × 25 = 575 lượt fit", size=12.5, color=INK)

    rect(s, 7.25, 2.85, 5.45, 1.55, fill_color=AMBER_SOFT, border_color=AMBER, border_pt=2, radius=True)
    textbox(s, 7.45, 3.0, 5.05, 0.4, "Tập test khóa — 180 mẫu (90 / 90)", size=15.5, bold=True, color=AMBER)
    textbox(s, 7.45, 3.45, 5.05, 0.85, "Seed chia tập: 2026 (khớp 100% dự án gốc)\nChỉ mở DUY NHẤT 1 lần sau khi khóa checksum\ntrong models/selection_lock.json", size=12.5, color=INK)

    # Bottom 4 safeguard tiles
    rect(s, 0.7, 4.75, 12.0, 1.9, fill_color=WHITE, border_color=LINE, radius=True)
    textbox(s, 0.95, 4.92, 11.5, 0.35, "4 hàng rào kỹ thuật chống rò rỉ dữ liệu (leakage)", size=14, bold=True, color=FOREST)
    bullets(s, 0.95, 5.35, 11.4, 1.2, [
        "EDA, chọn siêu tham số, ngưỡng OOD (dev_feature_bounds.json) và tứ phân vị lỗi đều CHỈ dùng 720 mẫu phát triển.",
        "Tiêu chí chọn khóa trước: F1-macro CV trung bình 5 seed; hòa điểm xét ít lá hơn → ít cây hơn → candidate ID.",
        "ml/evaluate.py kiểm tra SHA-256 của protocol, split, serving.json và parity trước khi chấm test.",
        "Mẫu demo lấy từ dev. Parity dùng mẫu dev và ca kỹ thuật tổng hợp.",
    ], size=12, space_after=5)
    add_notes(s, "[Dự kiến: 50 giây — Đỗ Ngọc Tú]\nGiải thích vì sao 900 mẫu cần đánh giá nhiều seed (5 fold × 5 seed = 25 lượt/ứng viên). Nhấn mạnh khóa checksum trước khi chấm test để đảm bảo tập test độc lập hoàn toàn.")

    # =========================================================================
    # SLIDE 5: E01 & E02 DEPTH AND PRUNING (Tú - 65s)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    chrome(s, 5, 12, "Thí nghiệm E01 & E02", "Cắt tỉa nâng F1 kiểm định từ 0,8023 lên 0,8638", "Tú (Nửa 1)", "65s", "reports/cv_summary.json & pruning_path.json")
    add_pic(s, FIG / "depth_curve.png", 0.55, 1.4, width=6.05)
    add_pic(s, FIG / "pruning_path.png", 6.75, 1.4, width=6.05)

    rect(s, 0.55, 4.9, 5.85, 1.85, fill_color=AMBER_SOFT, border_color=AMBER, radius=True)
    textbox(s, 0.8, 5.05, 5.4, 0.35, "Cây tự do (max_depth = None, ccp_alpha = 0)", size=13.5, bold=True, color=AMBER)
    textbox(s, 0.8, 5.45, 5.4, 1.15, "F1 train CV: 1,0000  |  F1 val CV: 0,8023 ± 0,0117\nSố lá trung bình: 68,4 lá  |  Gap ≈ 19,77 đ.%\n→ Học vẹt tập train (quá khớp rõ rệt)", size=12.5, color=INK)

    rect(s, 6.75, 4.9, 6.05, 1.85, fill_color=TEAL_SOFT, border_color=TEAL, border_pt=2, radius=True)
    textbox(s, 7.0, 5.05, 5.6, 0.35, "Cây cắt tỉa được chọn (ccp_alpha = 0,01)", size=13.5, bold=True, color=TEAL)
    textbox(s, 7.0, 5.45, 5.6, 1.15, "F1 train CV: 0,8806  |  F1 val CV: 0,8638 ± 0,0050\nSố lá TB CV: 3,92 (cây cuối: 4 lá)  |  Gap ≈ 1,68 đ.%\n→ Tổng quát tốt hơn và dễ giải thích hơn", size=12.5, color=INK)
    add_notes(s, "[Dự kiến: 65 giây — Đỗ Ngọc Tú]\nĐối chiếu E01 bên trái (độ sâu tăng → train lên 1.0, val giảm về 0.8023) và E02 bên phải (ccp_alpha = 0.01 cắt nhánh nhiễu, nâng val lên 0.8638 và giảm độ lệch chuẩn hơn một nửa).")

    # =========================================================================
    # SLIDE 6: E03 & E04 RANDOM FOREST, STABILITY & LOCK (Tú - 65s)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    chrome(s, 6, 12, "Thí nghiệm E03 & E04", "Cây cắt tỉa có F1 kiểm định nhỉnh hơn rừng 300 cây", "Tú (Nửa 1)", "65s", "reports/cv_summary.json & models/selection_lock.json")
    rf_table = [
        [str(x["params"]["n_estimators"]), f"{x['f1_macro_mean']:.4f} ± {x['f1_macro_std']:.4f}", f"{x['roc_auc_mean']:.4f}", f"{x['fit_ms_mean']:.1f} ms"]
        for x in cv_sum if x["experiment"] == "forest"
    ]
    add_styled_table(s, 0.55, 1.45, 6.05, 1.85, ["Số cây", "F1-macro CV", "ROC-AUC CV", "Fit TB"], rf_table, font_size=12, highlight_row=2)
    add_pic(s, FIG / "seed_stability.png", 6.8, 1.4, width=6.0)

    rect(s, 0.55, 3.55, 6.05, 3.15, fill_color=WHITE, border_color=LINE, radius=True)
    textbox(s, 0.8, 3.72, 5.55, 0.4, "Quyết định khóa mô hình (trước khi mở test)", size=14.5, bold=True, color=FOREST)
    bullets(s, 0.8, 4.18, 5.55, 2.35, [
        f"Cây {selected['id']}: F1 CV {selected['f1_macro_mean']:.4f} ± {selected['f1_macro_std']:.4f}.",
        f"Rừng 300 cây: F1 CV {forest['f1_macro_mean']:.4f} ± {forest['f1_macro_std']:.4f}.",
        "F1 kiểm định giảm ở 100 cây rồi tăng ở 300 cây. Xem thời gian fit trong bảng.",
        "Giữ alpha_0.01 làm mô hình phục vụ theo đúng quy tắc khóa.",
    ], size=12.5, space_after=8)

    rect(s, 6.8, 5.15, 6.0, 1.55, fill_color=TEAL_SOFT, border_color=TEAL, radius=True)
    textbox(s, 7.05, 5.32, 5.5, 1.25, "Nhận xét E04 (5 seed: 11, 23, 42, 67, 101):\nMỗi điểm trên đồ thị là trung bình 5 fold của một seed.\nDùng cả 5 seed để tính trung bình và độ lệch chuẩn.", size=12.5, color=FOREST, anchor=MSO_ANCHOR.MIDDLE)
    add_notes(s, "[Dự kiến: 65 giây — Đỗ Ngọc Tú]\nGiải thích vì sao tăng số cây không luôn giải quyết overfit hay đảm bảo F1 tăng đơn điệu. Nhấn mạnh việc khóa alpha_0.01 trước khi mở test dựa trên tiêu chí F1-macro CV.")

    # =========================================================================
    # SLIDE 7: TEST RESULTS, ERROR ANALYSIS & PERM IMPORTANCE (Tú - 95s + HANDOFF!)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    chrome(s, 7, 12, "Test độc lập & Phân tích lỗi", "Cây cắt tỉa đạt F1-macro 0,8389 trên 180 mẫu test", "Tú (Nửa 1 → Chuyển)", "95s", "reports/evaluation.json")
    names = {"majority": "Lớp phổ biến", "stump": "Decision stump",
             "tree": "Cây cắt tỉa", "forest": "RF 300 cây"}
    trows = []
    for role, name in names.items():
        model = ev["models"][role]
        test = model["test"]
        gap = 100 * (model["train"]["f1_macro"] - test["f1_macro"])
        trows.append([
            name, f"{test['accuracy']:.2%}".replace(".", ","),
            f"{test['f1_macro']:.4f}".replace(".", ","),
            f"{test['roc_auc']:.4f}".replace(".", ","),
            f"{gap:.2f}".replace(".", ",") + " đ.%",
        ])
    add_styled_table(s, 0.55, 1.4, 6.2, 2.0, ["Mô hình", "Acc test", "F1 test", "AUC test", "Gap F1"], trows, font_size=11.5, highlight_row=2)
    # Confusion matrix summary card
    rect(s, 0.55, 3.6, 6.2, 1.35, fill_color=WHITE, border_color=LINE, radius=True)
    textbox(s, 0.78, 3.72, 5.75, 0.35, "Ma trận nhầm lẫn cây cắt tỉa (test, n = 180)", size=12.5, bold=True, color=FOREST)
    textbox(s, 0.78, 4.1, 5.75, 0.7, "Kecimen đúng: 75/90 (F1 0,8380)   |   Nhầm sang Besni: 15\nBesni đúng: 76/90 (F1 0,8398)       |   Nhầm sang Kecimen: 14", size=12, color=INK)

    # Error groups & permutation importance mini-summary
    rect(s, 0.55, 5.1, 6.2, 1.65, fill_color=AMBER_SOFT, border_color=AMBER, radius=True)
    textbox(s, 0.78, 5.22, 5.75, 0.35, "Phân tích lỗi & mở rộng Permutation Importance (mô tả)", size=12, bold=True, color=FOREST)
    textbox(s, 0.78, 5.58, 5.75, 1.05, "• Lỗi tập trung ở Area Q2–Q3 (23–26%) và Eccentricity Q2 (28,6%)\n  (so với Q4 chỉ ~4,5%). Ví dụ mẫu sai: r0847 (dòng Excel 848).\n• Trên dev, xáo Perimeter làm giảm F1 của cây 0,325 và rừng 0,162.\n• Không đổi sang RF sau khi xem AUC test để giữ tính độc lập.", size=11, color=INK)

    add_pic(s, FIG / "error_groups.png", 6.95, 1.4, width=5.85)
    add_pic(s, FIG / "permutation_importance.png", 6.95, 4.15, width=5.85)
    add_notes(s, "[Dự kiến: 95 giây — Đỗ Ngọc Tú]\nTrình bày bảng test 4 mô hình, lý do giữ cây cắt tỉa dù RF có AUC test cao hơn (gap F1 cây 4,17% << rừng 10,17%), ma trận [[75,15],[14,76]], lỗi ở vùng trung gian (không suy diễn nhân quả), và kết quả mở rộng Permutation Importance.\n\n>>> ĐIỂM CHUYỂN LỜI DUY NHẤT (TÚ → HIỆP):\n\"Trên đây là toàn bộ phần dữ liệu, thiết kế thí nghiệm, khóa mô hình và phân tích lỗi. Tiếp theo, em xin mời bạn Trần Đức Hiệp trình bày kiến trúc triển khai, kết quả đối chiếu Python–Node, demo trực tiếp trên Tuhib và kết luận của nhóm.\"")

    # =========================================================================
    # SLIDE 8: ARCHITECTURE & PARITY (Hiệp - 50s)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    chrome(s, 8, 12, "Kiến trúc & Kiểm chứng", "Python và Node.js khớp trên 3.192 ca đối chiếu", "Hiệp (Nửa 2)", "50s", "backend/src/model.js & reports/parity.json")
    for idx, (lbl, desc, col) in enumerate([
        ("1. Python Offline", "pandas · sklearn · openpyxl\nAudit → CV → Lock → JSON", FOREST),
        ("2. Artifact Khóa", "serving.json + SHA-256\ndev_feature_bounds.json", TEAL),
        ("3. Node.js / Express", "Nạp 1 lần · Checksum\nAPI /api/raisin-classify", AMBER),
        ("4. React Tuhib", "TypeScript + Vite\nForm · CSV · Dashboard", FOREST),
    ]):
        x = 0.55 + idx * 3.12
        rect(s, x, 1.45, 2.85, 1.25, fill_color=col, radius=True)
        textbox(s, x + 0.1, 1.6, 2.65, 0.35, lbl, size=13, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        textbox(s, x + 0.1, 1.98, 2.65, 0.6, desc, size=11, color=RGBColor(0xEB, 0xF3, 0xEF), align=PP_ALIGN.CENTER)
        if idx < 3:
            textbox(s, x + 2.84, 1.83, 0.3, 0.45, "→", size=18, bold=True, color=FOREST, align=PP_ALIGN.CENTER)

    prows = [
        [m["role"], str(m["cases"]), str(m["developmentCount"]), str(m["syntheticCount"]), str(m["labelMismatches"]), str(m["maxProbabilityError"])]
        for m in parity["models"]
    ]
    prows.append(["Tổng cộng", str(parity["totalCases"]), str(parity["totalDevelopmentCount"]), str(parity["totalSyntheticCount"]), "0", "0"])
    add_styled_table(s, 0.55, 3.05, 8.2, 2.8, ["Mô hình", "Tổng ca", "Dòng thật (dev)", "Ca ngưỡng*", "Lệch nhãn", "Sai số max"], prows, font_size=11.5, highlight_row=4)

    rect(s, 9.0, 3.05, 3.75, 2.8, fill_color=WHITE, border_color=TEAL, border_pt=2, radius=True)
    textbox(s, 9.2, 3.2, 3.35, 0.38, "Vì sao khớp tuyệt đối?", size=14, bold=True, color=TEAL)
    bullets(s, 9.2, 3.65, 3.35, 2.1, [
        "sklearn ép input cây sang float32 trước khi so ngưỡng.",
        "Node.js dùng Math.fround() để tái lập chính xác phép so sánh.",
        "*312 ca kỹ thuật tại ranh giới ngưỡng KHÔNG tính vào metric.",
        "Kiểm lỗi API: 400, 413, 415, 422, 503, 404.",
    ], size=11, space_after=7)
    textbox(s, 0.55, 6.05, 12.2, 0.55, "Ngưỡng sai số xác suất cho phép: 10⁻⁶  |  Đầu ra API gồm nhãn, xác suất, cảnh báo OOD và đường đi chi tiết trong cây quyết định.", size=11.5, italic=True, color=MUTED, align=PP_ALIGN.CENTER)
    add_notes(s, "[Dự kiến: 50 giây — Trần Đức Hiệp]\nCảm ơn Tú. Trình bày kiến trúc tách huấn luyện offline khỏi serving (backend không gọi Python). Giải thích tách bạch 2.880 dòng thật tập phát triển và 312 ca kỹ thuật sát ngưỡng float32 trong bảng parity 3.192 ca.")

    # =========================================================================
    # SLIDE 9: TUHIB UI, OOD & TESTING (Hiệp - 45s)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    chrome(s, 9, 12, "Giao diện & Kiểm thử", "Tuhib cảnh báo số đo bất thường và đạt 28/28 kiểm thử", "Hiệp (Nửa 2)", "45s", "reports/screenshots/ & reports/verification.json")
    add_pic(s, SHOTS / "classify-single.png", 0.55, 1.4, width=7.55)
    rect(s, 8.3, 1.4, 4.45, 5.2, fill_color=WHITE, border_color=LINE, radius=True)
    textbox(s, 8.55, 1.6, 4.0, 0.38, "Kiểm dữ liệu và giải thích dự đoán", size=14.5, bold=True, color=FOREST)
    bullets(s, 8.55, 2.05, 3.95, 2.55, [
        "Thanh điều hướng dọc cố định bên trái (4 mục rõ vai trò).",
        "Form và CSV dùng chung API. Mẫu đơn có đường đi trong cây.",
        "Mẫu demo thật UCI từ tập phát triển, kèm thẻ truy vết row_id & dòng Excel.",
        "Phần mở rộng OOD Warning: cảnh báo vượt min–max / IQR tập phát triển.",
    ], size=12, space_after=8)
    rect(s, 8.55, 4.55, 3.95, 1.8, fill_color=TEAL_SOFT, border_color=TEAL, radius=True)
    textbox(s, 8.75, 4.7, 3.55, 0.32, "Kiểm thử tự động (100% đạt)", size=12.5, bold=True, color=TEAL)
    textbox(s, 8.75, 5.05, 3.55, 1.15, "• Python unittest: 10 / 10 đạt\n• Frontend (node:test): 8 / 8 đạt\n• Backend API/model: 10 / 10 đạt\n• tsc --noEmit & vite build: đạt", size=11.5, color=INK)
    add_notes(s, "[Dự kiến: 45 giây — Trần Đức Hiệp]\nGiới thiệu giao diện thực tế Tuhib được thiết kế lại (không dùng mẫu giả lập nữa — mọi mẫu demo đều truy về dòng Excel UCI thật) và phần mở rộng cảnh báo OOD đơn biến.")

    # =========================================================================
    # SLIDE 10: LIVE DEMO (Hiệp - 5-6 minutes)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    chrome(s, 10, 12, "Demo trực tiếp", "Kịch bản demo Tuhib trên ứng dụng thật (5–6 phút)", "Hiệp (Nửa 2)", "5–6m", "http://127.0.0.1:4000 (npm run build && npm start)")
    steps = [
        ("01", "Trạng thái & Tổng quan", "Phiên bản tuhib-raisin-1-fe3677bd45ef,\n7 đặc trưng & dải quan sát dev.", TEAL),
        ("02", "1 mẫu thật UCI", "Nạp r0239 (Excel 240, Kecimen) và r0882\n(Excel 883, Besni) → xem đường đi cây.", FOREST),
        ("03", "Lỗi kỹ thuật & OOD", "Ca [422] Major < Minor (bản sao r0239)\nvà ca [200] cảnh báo oodWarnings.", AMBER),
        ("04", "Lô CSV thật & xuất tệp", "Tải sample_uci_dev.csv (10 dòng dev),\nxem histogram & tải CSV kết quả.", TEAL),
        ("05", "Dashboard & Model Card", "Đối chiếu tab E01–E04, ma trận nhầm lẫn,\nchecksum & bảng parity 3.192 ca.", FOREST),
    ]
    for i, (num_txt, hd, desc, col) in enumerate(steps):
        x = 0.55 + (i % 3) * 4.15
        y = 1.5 if i < 3 else 3.7
        rect(s, x, y, 3.9, 1.85, fill_color=WHITE, border_color=col, border_pt=2, radius=True)
        rect(s, x + 0.18, y + 0.18, 0.58, 0.45, fill_color=col, radius=True)
        textbox(s, x + 0.18, y + 0.2, 0.58, 0.41, num_txt, size=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        textbox(s, x + 0.9, y + 0.22, 2.8, 0.4, hd, size=14, bold=True, color=FOREST)
        textbox(s, x + 0.2, y + 0.78, 3.5, 0.92, desc, size=12, color=INK)

    add_pic(s, SHOTS / "classify-csv.png", 8.95, 3.72, height=1.95)
    rect(s, 0.55, 5.9, 12.2, 0.85, fill_color=FOREST, radius=True)
    textbox(s, 0.85, 6.03, 11.6, 0.6, "Lệnh khởi động demo:   npm run build   &&   npm start   →   http://127.0.0.1:4000   |   Model: " + meta["modelVersion"], size=13, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    add_notes(s, "[Dự kiến: 5–6 phút — Trần Đức Hiệp]\nChuyển sang trình duyệt chạy Tuhib thật tại http://127.0.0.1:4000.\n1. Tổng quan: chỉ trạng thái sẵn sàng và phiên bản tuhib-raisin-1-fe3677bd45ef.\n2. Phân loại 1 mẫu: nạp r0239 (Excel 240, Kecimen), bấm phân loại, giải thích 2 điều kiện đường đi cây; thử tiếp r0882 (Excel 883, Besni).\n3. Kiểm thử kỹ thuật: thử ca [422] Major < Minor và ca [200] ngoài miền quan sát (oodWarnings).\n4. Lô CSV: tải sample_uci_dev.csv (10 dòng thật tập phát triển), đổi đặc trưng trên histogram, phân loại và tải CSV kết quả.\n5. Đánh giá & Hồ sơ: mở tab E02, Phân tích lỗi & Importance, và màn hình Data/Model Card.")

    # =========================================================================
    # SLIDE 11: REPRODUCIBILITY & LIMITATIONS (Hiệp - 40s)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    chrome(s, 11, 12, "Tái lập & Giới hạn", "Tái lập trên cùng máy khớp cả 7 phép kiểm", "Hiệp (Nửa 2)", "40s", "reports/reproduction.json & docs/MODEL_CARD.md")
    rect(s, 0.55, 1.45, 5.95, 5.1, fill_color=WHITE, border_color=TEAL, border_pt=2, radius=True)
    textbox(s, 0.85, 1.65, 5.35, 0.4, "Bằng chứng tái lập đã xác minh", size=16, bold=True, color=TEAL)
    bullets(s, 0.85, 2.2, 5.35, 3.0, [
        "Tải trực tiếp UCI Raisin & kiểm tra khớp SHA-256.",
        f"{reproduction_summary} phép kiểm khớp trong thư mục cô lập.",
        "Đối chiếu cả dữ liệu chia, mô hình, điểm test, dự đoán và ngưỡng OOD.",
        "Khóa phiên bản: requirements-lock.txt & package-lock.json.",
    ], size=13, space_after=10)
    rect(s, 0.85, 5.25, 5.35, 0.95, fill_color=AMBER_SOFT, border_color=AMBER, radius=True)
    textbox(s, 1.0, 5.36, 5.05, 0.72, "Chưa xác minh: tái lập trên máy vật lý thứ hai\n(đã chuẩn bị biểu mẫu biên bản ở Phụ lục D báo cáo).", size=11.5, bold=True, color=FOREST, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    rect(s, 6.8, 1.45, 5.95, 5.1, fill_color=WHITE, border_color=AMBER, border_pt=2, radius=True)
    textbox(s, 7.1, 1.65, 5.35, 0.4, "Giới hạn & sử dụng có trách nhiệm", size=16, bold=True, color=AMBER)
    bullets(s, 7.1, 2.2, 5.35, 3.9, [
        "Chỉ nhận 7 số đo pixel (không ảnh thô, không tự đổi sang mm).",
        "900 mẫu từ 1 nguồn duy nhất; thiếu ID quả/lô để group split.",
        "Xác suất lá chưa được hiệu chuẩn (Platt / Isotonic).",
        "Cảnh báo OOD mới ở mức đơn biến (min–max / IQR).",
        "Chỉ hỗ trợ sàng lọc tham khảo; người vận hành giữ quyết định cuối.",
    ], size=13, space_after=11)
    add_notes(s, "[Dự kiến: 40 giây — Trần Đức Hiệp]\nNêu rõ phạm vi tái lập thực tế (thư mục cô lập cùng máy, chưa kiểm chứng trên máy vật lý khác) và các giới hạn dữ liệu/mô hình cần minh bạch trước hội đồng.")

    # =========================================================================
    # SLIDE 12: CONCLUSION & Q&A (Hiệp - 30s)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    set_bg(s, FOREST)
    rect(s, 0, 0, 13.333, 0.12, fill_color=AMBER)
    textbox(s, 0.75, 0.65, 11.8, 0.35, "TỔNG KẾT & SẴN SÀNG VẤN ĐÁP   |   12 / 12   |   HIỆP (NỬA 2 · 30s)", size=11, bold=True, color=RGBColor(0xA7, 0xD7, 0xC5))
    textbox(s, 0.75, 1.1, 11.8, 0.85, "Kết quả chính & Hướng phát triển", size=34, bold=True, color=WHITE)

    rect(s, 0.75, 2.2, 5.75, 3.3, fill_color=RGBColor(0x1B, 0x3D, 0x34), border_color=TEAL, border_pt=2, radius=True)
    textbox(s, 1.05, 2.45, 5.15, 0.4, "Đã hoàn thành", size=17, bold=True, color=RGBColor(0x88, 0xE2, 0xBE))
    bullets(s, 1.05, 3.0, 5.15, 2.25, [
        "Pipeline tái lập từ UCI thô → 575 lượt fit → khóa test.",
        "Cắt tỉa (4 lá): Accuracy 83,89%, F1-macro 0,8389.",
        "Parity Python–Node: 3.192 ca, 0 lệch nhãn.",
        "Tuhib hoàn chỉnh (OOD, Permutation Importance).",
    ], size=13, color=WHITE, space_after=10)

    rect(s, 6.83, 2.2, 5.75, 3.3, fill_color=RGBColor(0x1B, 0x3D, 0x34), border_color=AMBER, border_pt=2, radius=True)
    textbox(s, 7.13, 2.45, 5.15, 0.4, "Hướng phát triển tiếp theo", size=17, bold=True, color=RGBColor(0xF5, 0xC2, 0x7A))
    bullets(s, 7.13, 3.0, 5.15, 2.25, [
        "Thu thập dữ liệu đa nguồn kèm mã lô (group split).",
        "Hiệu chuẩn xác suất (Platt / Isotonic regression).",
        "Phát hiện ngoài miền đa biến (Isolation Forest / Mahalanobis).",
        "Kết nối pipeline trích đặc trưng trực tiếp từ ảnh.",
    ], size=13, color=WHITE, space_after=10)

    textbox(s, 0.75, 5.85, 11.83, 0.6, "Xin cảm ơn Thầy đã lắng nghe!  ·  Đỗ Ngọc Tú (12424032) & Trần Đức Hiệp (12424010)", size=18, bold=True, color=RGBColor(0xF5, 0xC2, 0x7A), align=PP_ALIGN.CENTER)
    textbox(s, 0.75, 6.45, 11.83, 0.4, "Kịch bản dự kiến (14 phút 40 giây gồm demo) — cần cập nhật thời lượng thực tế sau diễn tập thật.", size=11, italic=True, color=RGBColor(0xA7, 0xC3, 0xB8), align=PP_ALIGN.CENTER)
    add_notes(s, "[Dự kiến: 30 giây — Trần Đức Hiệp]\nTóm tắt 4 kết quả chính, 4 hướng phát triển tiếp theo và mời thầy đặt câu hỏi vấn đáp cho cả hai thành viên (cả Tú và Hiệp đều nắm toàn bộ pipeline ML và web/API).")

    out_pptx = DELIV / "Tuhib_Slide_BaoVe_12Slide.pptx"
    prs.save(str(out_pptx))
    print(f"Saved 12-slide PPTX: {out_pptx} ({out_pptx.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
