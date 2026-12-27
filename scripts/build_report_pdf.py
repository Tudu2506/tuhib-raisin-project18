"""Build exact-mirror A4 print HTML (UTEHY Times New Roman 13pt formal layout) from DoNgocTu-TranDucHiep-BaoCao.docx."""
from __future__ import annotations

import base64
import html
from pathlib import Path
from docx import Document
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph

ROOT = Path(__file__).resolve().parents[1]
DOCX_PATH = ROOT / "deliverables/DoNgocTu-TranDucHiep-BaoCao.docx"
HTML_PATH = ROOT / ".cache/report_print.html"


def iter_block_items(doc):
    for child in doc.element.body.iterchildren():
        if child.tag.endswith("}p"):
            yield Paragraph(child, doc)
        elif child.tag.endswith("}tbl"):
            yield Table(child, doc)


def has_break(para: Paragraph) -> str | None:
    for br in para._p.findall(".//" + qn("w:br")):
        if br.get(qn("w:type")) == "page":
            return "page"
    sectPr = para._p.find("./" + qn("w:pPr") + "/" + qn("w:sectPr"))
    if sectPr is not None:
        return "section"
    return None


def get_run_images(run, doc) -> list[str]:
    imgs = []
    for blip in run._r.findall(".//{http://schemas.openxmlformats.org/drawingml/2006/main}blip"):
        rid = blip.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed")
        if rid and rid in doc.part.related_parts:
            part = doc.part.related_parts[rid]
            ctype = getattr(part, "content_type", "image/png")
            b64 = base64.b64encode(part.blob).decode("ascii")
            imgs.append(f'<img class="doc-img" src="data:{ctype};base64,{b64}" alt="" />')
    return imgs


def render_runs(para: Paragraph, doc) -> str:
    parts = []
    for run in para.runs:
        imgs = get_run_images(run, doc)
        if imgs:
            parts.extend(imgs)
        if run.text:
            txt = html.escape(run.text).replace("\n", "<br/>")
            st = []
            if run.bold:
                st.append("font-weight:700")
            if run.italic:
                st.append("font-style:italic")
            if run.underline:
                st.append("text-decoration:underline")
            if run.font.color and run.font.color.rgb:
                st.append(f"color:#{run.font.color.rgb}")
            if run.font.size:
                st.append(f"font-size:{run.font.size.pt:.1f}pt")
            parts.append(f'<span style="{";".join(st)}">{txt}</span>' if st else txt)
    return "".join(parts)


def cell_fill(cell) -> str | None:
    shd = cell._tc.find(".//" + qn("w:shd"))
    if shd is not None:
        fill = shd.get(qn("w:fill"))
        if fill and fill.lower() != "auto":
            return f"#{fill}"
    return None


def main():
    doc = Document(str(DOCX_PATH))
    HTML_PATH.parent.mkdir(parents=True, exist_ok=True)

    cover_html = []
    body_html = []
    in_cover = True
    pending_pb = False

    for block in iter_block_items(doc):
        target = cover_html if in_cover else body_html
        if isinstance(block, Paragraph):
            brk = has_break(block)
            text = block.text.strip()
            raw_text = block.text
            inner = render_runs(block, doc)

            if brk == "section":
                in_cover = False
                continue

            if brk == "page" and not text and "<img" not in inner:
                pending_pb = True
                continue

            if not text and "<img" not in inner:
                target.append('<div class="spacer"></div>')
                continue

            # Dotted-leader TOC / list entries containing '\t'
            if "\t" in raw_text and len(raw_text.split("\t")) == 2 and not in_cover:
                left_txt, right_txt = raw_text.split("\t", 1)
                is_bold = bool(block.runs and block.runs[0].bold)
                indent_mm = (block.paragraph_format.left_indent.cm * 10) if block.paragraph_format.left_indent else 0
                cls_pb = " page-break" if pending_pb else ""
                pending_pb = False
                target.append(
                    f'<div class="toc-line{cls_pb}" style="margin-left:{indent_mm:.1f}mm;font-weight:{700 if is_bold else 400};">'
                    f'<span class="toc-label">{html.escape(left_txt.strip())}</span>'
                    f'<span class="toc-dots"></span>'
                    f'<span class="toc-page">{html.escape(right_txt.strip())}</span>'
                    f"</div>"
                )
                continue

            classes = []
            if pending_pb or brk == "page":
                classes.append("page-break")
                pending_pb = False

            align = "left"
            if block.alignment is not None:
                an = str(block.alignment)
                if "CENTER" in an:
                    align = "center"
                elif "RIGHT" in an:
                    align = "right"
                elif "JUSTIFY" in an:
                    align = "justify"

            indent_mm = 0.0
            if block.paragraph_format.first_line_indent:
                indent_mm = block.paragraph_format.first_line_indent.cm * 10
            left_mm = (block.paragraph_format.left_indent.cm * 10) if block.paragraph_format.left_indent else 0.0

            if "<img" in inner:
                classes.append("logo-para" if in_cover else "img-para")
            elif text.startswith(("CHƯƠNG ", "PHỤ LỤC ", "NHẬN XÉT", "LỜI CAM ĐOAN", "LỜI CẢM ƠN", "MỤC LỤC", "DANH MỤC ", "TÓM TẮT", "TÀI LIỆU THAM KHẢO")) and len(text) < 85:
                classes.append("chapter-head")
            elif text.startswith(("Bảng ", "Hình ")):
                classes.append("caption-para")
            elif text.startswith("Nguồn:"):
                classes.append("source-para")
            elif text.startswith("•"):
                classes.append("bullet-para")
            if block.paragraph_format.keep_with_next and "chapter-head" not in classes:
                classes.append("keep-next")

            sa = block.paragraph_format.space_after.pt if block.paragraph_format.space_after else 3.5
            sb = block.paragraph_format.space_before.pt if block.paragraph_format.space_before else 0.0
            cls_attr = f' class="{" ".join(classes)}"' if classes else ""
            target.append(
                f'<p{cls_attr} style="text-align:{align};text-indent:{indent_mm:.1f}mm;margin:{sb:.1f}pt 0 {sa:.1f}pt {left_mm:.1f}mm;">{inner}</p>'
            )

        elif isinstance(block, Table):
            pb_cls = " page-break" if pending_pb else ""
            pending_pb = False
            rows = block.rows
            if len(rows) == 2 and len(rows[0].cells) == 2 and "SINH VIÊN 1" in rows[0].cells[0].text:
                s_html = ['<table class="sig-table">']
                for ri, row in enumerate(rows):
                    s_html.append("<tr>")
                    for cell in row.cells:
                        s_html.append(f'<td style="padding-bottom:{34 if ri == 0 else 4}pt;">{render_runs(cell.paragraphs[0], doc)}</td>')
                    s_html.append("</tr>")
                s_html.append("</table>")
                target.append("".join(s_html))
                continue

            keep_cls = " keep-table" if len(rows) <= 10 else ""
            # Extract proportional column widths from DOCX tcW elements
            widths = []
            for cell in rows[0].cells:
                tcW = cell._tc.find(".//" + qn("w:tcW"))
                w = tcW.get(qn("w:w")) if tcW is not None else None
                widths.append(int(w) if (w and w.isdigit()) else 0)
            total_w = sum(widths)
            colgroup = ""
            if total_w > 0 and all(w > 0 for w in widths):
                cols = "".join(f'<col style="width:{w / total_w * 100:.2f}%;"/>' for w in widths)
                colgroup = f"<colgroup>{cols}</colgroup>"
            t_html = [f'<table class="grid-table{pb_cls}{keep_cls}">{colgroup}']
            for ri, row in enumerate(rows):
                tag = "th" if ri == 0 else "td"
                if ri == 0:
                    t_html.append("<thead><tr>")
                elif ri == 1:
                    t_html.append("<tbody><tr>")
                else:
                    t_html.append("<tr>")
                for ci, cell in enumerate(row.cells):
                    bg = cell_fill(cell)
                    bg_st = f"background:{bg};" if bg else ""
                    al = "center" if (ri == 0 or ci > 0) else "left"
                    cp = "<br/>".join(render_runs(p, doc) for p in cell.paragraphs)
                    t_html.append(f'<{tag} style="{bg_st}text-align:{al};">{cp}</{tag}>')
                t_html.append("</tr>")
                if ri == 0:
                    t_html.append("</thead>")
            if len(rows) > 1:
                t_html.append("</tbody>")
            t_html.append("</table>")
            target.append("".join(t_html))

    css = """
    @page {
      size: A4;
      margin: 20mm 20mm 20mm 30mm;
      @top-left {
        content: "";
        border-bottom: 0.6pt solid #000;
        padding-bottom: 2.5pt;
        margin-bottom: 4pt;
      }
      @top-center {
        content: "BÀI TẬP LỚN: PHÂN LOẠI GIỐNG NHO KHÔ TỪ ẢNH ĐÃ TRÍCH ĐẶC TRƯNG";
        font-family: "Times New Roman", Times, serif;
        font-size: 9.8pt;
        border-bottom: 0.6pt solid #000;
        padding-bottom: 2.5pt;
        margin-bottom: 4pt;
        white-space: nowrap;
      }
      @top-right {
        content: "";
        border-bottom: 0.6pt solid #000;
        padding-bottom: 2.5pt;
        margin-bottom: 4pt;
      }
      @bottom-center {
        content: counter(page);
        font-family: "Times New Roman", Times, serif;
        font-size: 11pt;
      }
    }
    @page cover {
      size: A4;
      margin: 14mm 14mm 14mm 14mm;
      @top-left { content: none; border: none; }
      @top-center { content: none; border: none; }
      @top-right { content: none; border: none; }
      @bottom-center { content: none; }
    }
    * { box-sizing: border-box; }
    body {
      font-family: "Times New Roman", Times, serif;
      font-size: 12.6pt;
      line-height: 1.32;
      color: #000;
      margin: 0;
      padding: 0;
    }
    .cover-page {
      page: cover;
      border: 3pt double #000;
      min-height: 267mm;
      padding: 16mm 14mm 14mm 14mm;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
    }
    .logo-para { text-align: center !important; margin: 12pt 0 18pt 0 !important; }
    .logo-para img { width: 48mm; height: auto; }
    .body-wrap { page: auto; }
    .page-break { break-before: page; page-break-before: always; }
    .spacer { height: 8pt; }
    .chapter-head, .keep-next { break-after: avoid; page-break-after: avoid; }
    .bullet-para { line-height: 1.26; }
    .toc-line {
      display: flex;
      align-items: baseline;
      font-size: 11.3pt;
      line-height: 1.23;
      margin-bottom: 1.8pt;
    }
    .toc-label { flex: 0 1 auto; }
    .toc-dots {
      flex: 1 1 auto;
      border-bottom: 0.75pt dotted #333;
      margin: 0 4pt 2.5pt 4pt;
      min-width: 14pt;
    }
    .toc-page { flex: 0 0 auto; min-width: 16pt; text-align: right; }
    .sig-table { width: 100%; border-collapse: collapse; margin-top: 12pt; }
    .sig-table td { text-align: center; width: 50%; border: 0; }
    .grid-table {
      width: 100%;
      border-collapse: collapse;
      margin: 3pt 0 3pt 0;
      font-size: 9.6pt;
      break-inside: auto;
    }
    .grid-table.keep-table { break-inside: avoid; page-break-inside: avoid; }
    .grid-table thead { display: table-header-group; }
    .grid-table tr { break-inside: avoid; page-break-inside: avoid; }
    .grid-table th, .grid-table td {
      border: 0.6pt solid #333;
      padding: 3.5pt 4.5pt;
      vertical-align: middle;
      overflow-wrap: break-word;
    }
    .img-para {
      text-align: center !important;
      margin: 5pt 0 2pt 0 !important;
      break-inside: avoid;
      break-after: avoid;
    }
    .doc-img {
      max-width: 95%;
      max-height: 112mm;
      height: auto;
      display: inline-block;
    }
    .caption-para { break-inside: avoid; break-after: avoid; line-height: 1.15; }
    .source-para { line-height: 1.12; margin-bottom: 5pt !important; }
    """

    full_html = (
        '<!doctype html><html lang="vi"><head><meta charset="utf-8" />'
        f"<title>Báo cáo BTL Project 18 — Đỗ Ngọc Tú &amp; Trần Đức Hiệp</title><style>{css}</style></head>"
        f'<body><div class="cover-page"><div>{"".join(cover_html)}</div></div>'
        f'<div class="body-wrap">{"".join(body_html)}</div></body></html>'
    )
    HTML_PATH.write_text(full_html, encoding="utf-8")
    print(f"Wrote UTEHY print HTML: {HTML_PATH} ({HTML_PATH.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
