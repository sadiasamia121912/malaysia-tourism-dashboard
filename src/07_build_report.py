"""
07_build_report.py  -  renders the project report (src/report_content.py) to
  report/CCS3133_Project_Report.docx   (python-docx, editable in Word)
  report/CCS3133_Project_Report.pdf    (HTML printed with headless Chrome; cover + report merged)
Layout: cover sheet in the format of the question paper (unnumbered) + contents, then the report
with page numbers from 1, running header, numbered sections, figures and tables.
Formatting: A4, 2.54 cm margins, Arial 11 pt body, single line spacing.

Run:  python src/07_build_report.py
"""
import html
import re
import subprocess
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from pypdf import PdfWriter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import report_content as C  # noqa: E402

FIG = ROOT / "figures"
OUT = ROOT / "report"
OUT.mkdir(exist_ok=True)
NAME = "CCS3133_Project_Report"
COURSE = "CCS3133 Information Visualisation"
DARK = RGBColor(0x0E, 0x3D, 0x7E)
GREY = RGBColor(0x55, 0x55, 0x55)
TEXT_W = 15.92  # cm, A4 minus 2 x 2.54 cm
INLINE = re.compile(r"(\*\*.+?\*\*|\*[^*\s][^*]*?\*|_\{.+?\}|\^\{.+?\})")


def pieces(text):
    """yield (text, style) where style is '', 'b', 'i', 'sub' or 'sup'"""
    for part in INLINE.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            yield part[2:-2], "b"
        elif part.startswith("_{"):
            yield part[2:-1], "sub"
        elif part.startswith("^{"):
            yield part[2:-1], "sup"
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            yield part[1:-1], "i"
        else:
            yield part, ""


# =========================================================================== DOCX helpers
def set_font(run, size=11, bold=None, italic=None, color=None):
    run.font.name = "Arial"
    run._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "Arial")
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color is not None:
        run.font.color.rgb = color


def para_fmt(p, before=0, after=6, align=WD_ALIGN_PARAGRAPH.JUSTIFY, keep=False):
    f = p.paragraph_format
    f.space_before, f.space_after = Pt(before), Pt(after)
    f.line_spacing_rule = WD_LINE_SPACING.SINGLE
    f.alignment = align
    f.keep_with_next = keep


def add_text(p, text, size=11, color=None, bold=False, italic=False):
    for t, s in pieces(text):
        r = p.add_run(t)
        set_font(r, size, bold or s == "b", italic or s == "i", color)
        if s == "sub":
            r.font.subscript = True
        elif s == "sup":
            r.font.superscript = True


def shade(cell, hex_fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_fill)
    tcPr.append(shd)


def para_border(p, side="bottom", color="0E3D7E", size=6):
    pPr = p._p.get_or_add_pPr()
    bdr = OxmlElement("w:pBdr")
    el = OxmlElement(f"w:{side}")
    el.set(qn("w:val"), "single")
    el.set(qn("w:sz"), str(size))
    el.set(qn("w:space"), "1")
    el.set(qn("w:color"), color)
    bdr.append(el)
    pPr.append(bdr)


def add_field(run, instr):
    for tag, txt in (("begin", None), (None, instr), ("end", None)):
        if tag:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), tag)
        else:
            el = OxmlElement("w:instrText")
            el.set(qn("xml:space"), "preserve")
            el.text = txt
        run._r.append(el)


def caption(doc, text, before=4, after=8, keep=False):
    p = doc.add_paragraph()
    para_fmt(p, before=before, after=after, align=WD_ALIGN_PARAGRAPH.CENTER, keep=keep)
    label, rest = text.split(":", 1)
    add_text(p, f"**{label}:**{rest}", 10)
    return p


def docx_table(doc, cap, rows, widths, note=None, font=10):
    caption(doc, cap, before=4, after=3, keep=True)
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    wide = len(rows[0]) > 4
    long_table = len(rows) > 6  # long tables may continue on the next page with a repeated header row
    for r, row in enumerate(rows):
        tr = t.rows[r]._tr
        trPr = tr.get_or_add_trPr()
        cant = OxmlElement("w:cantSplit")
        trPr.append(cant)
        if r == 0:
            hdr = OxmlElement("w:tblHeader")
            trPr.append(hdr)
        for c, val in enumerate(row):
            cell = t.cell(r, c)
            cell.width = Cm(widths[c])
            p = cell.paragraphs[0]
            para_fmt(p, after=0, align=WD_ALIGN_PARAGRAPH.CENTER if (wide and c > 0) else WD_ALIGN_PARAGRAPH.LEFT)
            add_text(p, val, font, bold=(r == 0))
            if r == 0:
                shade(cell, "D9E9FB")
            p.paragraph_format.keep_with_next = (r < 2) if long_table else (r < len(rows) - 1)
    p = doc.add_paragraph()
    para_fmt(p, before=2, after=6, align=WD_ALIGN_PARAGRAPH.LEFT)
    if note:
        add_text(p, note, 9, GREY)


def force_arial(doc):
    """remove theme-font / theme-colour overrides so Word really shows Arial everywhere"""
    root = doc.styles.element
    for rf in root.iter(qn("w:rFonts")):
        for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
            rf.attrib.pop(qn(a), None)
        for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
            rf.set(qn(a), "Arial")
    for col in root.iter(qn("w:color")):
        for a in ("w:themeColor", "w:themeShade", "w:themeTint"):
            col.attrib.pop(qn(a), None)


def setup_styles(doc):
    st = doc.styles["Normal"]
    st.font.name = "Arial"
    st.font.size = Pt(11)
    st.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    st.paragraph_format.space_after = Pt(6)
    for name, size, before in (("Heading 1", 12, 10), ("Heading 2", 11, 6)):
        h = doc.styles[name]
        h.font.name = "Arial"
        h.font.size = Pt(size)
        h.font.bold = True
        h.font.italic = False
        h.font.color.rgb = DARK
        h.paragraph_format.space_before = Pt(before)
        h.paragraph_format.space_after = Pt(4)
        h.paragraph_format.keep_with_next = True
        h.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE


# =========================================================================== DOCX build
def build_docx():
    doc = Document()
    setup_styles(doc)
    core = doc.core_properties
    core.title = C.TITLE
    core.subject = f"{COURSE} – project report"
    core.author = ", ".join(n for n, _ in C.MEMBERS)
    core.keywords = "information visualisation, dashboard, EDA, tourism, Malaysia"

    cov = doc.sections[0]
    cov.page_height, cov.page_width = Cm(29.7), Cm(21.0)
    for m in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(cov, m, Cm(2.54))

    # ---------------- cover sheet (section 1, no header/footer)
    p = doc.add_paragraph()
    para_fmt(p, before=24, after=10, align=WD_ALIGN_PARAGRAPH.CENTER)
    set_font(p.add_run("PROJECT"), 12, True)
    p.runs[0].underline = True
    t = doc.add_table(rows=len(C.COVER), cols=2)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for r, (k, v) in enumerate(C.COVER):
        for c, (val, w) in enumerate(((k, 3.8), (v, 12.1))):
            cell = t.cell(r, c)
            cell.width = Cm(w)
            pp = cell.paragraphs[0]
            para_fmt(pp, before=2, after=2, align=WD_ALIGN_PARAGRAPH.LEFT)
            set_font(pp.add_run(val), 11, c == 0 or r < 4)
    p = doc.add_paragraph()
    para_fmt(p, before=40, after=6, align=WD_ALIGN_PARAGRAPH.CENTER)
    set_font(p.add_run("PROJECT REPORT"), 11, True, False, GREY)
    p = doc.add_paragraph()
    para_fmt(p, after=16, align=WD_ALIGN_PARAGRAPH.CENTER)
    set_font(p.add_run(C.TITLE), 16, True, False, DARK)
    for line in ["Group members:"] + [f"{n} ({i})" for n, i in C.MEMBERS]:
        p = doc.add_paragraph()
        para_fmt(p, after=2, align=WD_ALIGN_PARAGRAPH.CENTER)
        set_font(p.add_run(line), 11, line.endswith(":"))
    p = doc.add_paragraph()
    para_fmt(p, before=24, after=0, align=WD_ALIGN_PARAGRAPH.CENTER)
    set_font(p.add_run(f"{C.UNIVERSITY}  ·  December 2026"), 11, False, True)
    p = doc.add_paragraph()
    para_fmt(p, before=26, after=4, align=WD_ALIGN_PARAGRAPH.LEFT)
    set_font(p.add_run("Contents"), 11, True, False, DARK)
    for h in [b[1] for b in C.BODY if b[0] == "h1"] + ["References"] + [b[1] for b in C.APPENDIX if b[0] == "h1"]:
        p = doc.add_paragraph()
        para_fmt(p, after=0, align=WD_ALIGN_PARAGRAPH.LEFT)
        set_font(p.add_run(h), 10)

    # ---------------- paper (section 2): header, footer, page numbers from 1
    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    sec.header.is_linked_to_previous = False
    sec.footer.is_linked_to_previous = False
    pg = OxmlElement("w:pgNumType")
    pg.set(qn("w:start"), "1")
    sec._sectPr.append(pg)
    hp = sec.header.paragraphs[0]
    para_fmt(hp, after=0, align=WD_ALIGN_PARAGRAPH.LEFT)
    hp.paragraph_format.tab_stops.add_tab_stop(Cm(TEXT_W), WD_TAB_ALIGNMENT.RIGHT)
    set_font(hp.add_run(f"{COURSE}\t{C.SHORT_TITLE}"), 8.5, False, True, GREY)
    para_border(hp, "bottom", "999999", 4)
    fp = sec.footer.paragraphs[0]
    para_fmt(fp, after=0, align=WD_ALIGN_PARAGRAPH.CENTER)
    r = fp.add_run()
    set_font(r, 9)
    add_field(r, "PAGE")

    # title block
    p = doc.add_paragraph()
    para_fmt(p, before=0, after=10, align=WD_ALIGN_PARAGRAPH.CENTER)
    set_font(p.add_run(C.TITLE), 14, True, False, DARK)
    para_border(p, "bottom", "0E3D7E", 8)

    def render(blocks):
        for b in blocks:
            kind = b[0]
            if kind == "h1":
                doc.add_heading(b[1], level=1)
            elif kind == "h2":
                doc.add_heading(b[1], level=2)
            elif kind == "p":
                p = doc.add_paragraph()
                para_fmt(p)
                add_text(p, b[1])
            elif kind in ("bullets", "numbered"):
                for item in b[1]:
                    p = doc.add_paragraph(style="List Bullet" if kind == "bullets" else "List Number")
                    para_fmt(p, after=3, align=WD_ALIGN_PARAGRAPH.LEFT if "http" in item else WD_ALIGN_PARAGRAPH.JUSTIFY)
                    p.paragraph_format.left_indent = Cm(0.9)
                    p.paragraph_format.first_line_indent = Cm(-0.5)
                    add_text(p, item)
            elif kind == "eq":
                p = doc.add_paragraph()
                para_fmt(p, before=2, after=6, align=WD_ALIGN_PARAGRAPH.LEFT)
                p.paragraph_format.tab_stops.add_tab_stop(Cm(TEXT_W / 2), WD_TAB_ALIGNMENT.CENTER)
                p.paragraph_format.tab_stops.add_tab_stop(Cm(TEXT_W), WD_TAB_ALIGNMENT.RIGHT)
                set_font(p.add_run("\t"), 11)
                add_text(p, b[1])
                set_font(p.add_run(f"\t({b[2]})"), 11)
            elif kind == "fig":
                _, fname, cap, width = b
                p = doc.add_paragraph()
                para_fmt(p, before=4, after=2, align=WD_ALIGN_PARAGRAPH.CENTER, keep=True)
                p.add_run().add_picture(str(FIG / fname), width=Cm(width))
                caption(doc, cap)
            elif kind == "table":
                docx_table(doc, b[1], b[2], b[3], b[4] if len(b) > 4 else None)

    render(C.BODY)

    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    doc.add_heading("References", level=1)
    for ref in C.REFERENCES:
        p = doc.add_paragraph()
        para_fmt(p, after=4, align=WD_ALIGN_PARAGRAPH.LEFT)
        p.paragraph_format.left_indent = Cm(1.27)
        p.paragraph_format.first_line_indent = Cm(-1.27)
        add_text(p, ref, 10.5)
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    render(C.APPENDIX)

    force_arial(doc)
    out = OUT / f"{NAME}.docx"
    doc.save(out)
    return out


# =========================================================================== HTML -> PDF
def inline_html(text):
    out = []
    for t, s in pieces(text):
        t = html.escape(t)
        t = re.sub(r"(https?://\S+)", r'<span class="url">\1</span>', t)
        out.append({"b": f"<b>{t}</b>", "i": f"<i>{t}</i>", "sub": f"<sub>{t}</sub>",
                    "sup": f"<sup>{t}</sup>"}.get(s, t))
    return "".join(out)


def html_caption(text):
    label, rest = text.split(":", 1)
    return f"<b>{html.escape(label)}:</b>{inline_html(rest)}"


def html_table(cap, rows, widths, note=None):
    total = sum(widths)
    cols = "".join(f'<col style="width:{w / total * 100:.1f}%">' for w in widths)
    wide = len(rows[0]) > 4
    body = []
    for r, row in enumerate(rows):
        tag = "th" if r == 0 else "td"
        cells = "".join(f'<{tag} class="{"c" if (wide and c > 0) else "l"}">{inline_html(v)}</{tag}>'
                        for c, v in enumerate(row))
        body.append(f"<tr>{cells}</tr>")
    nt = f'<p class="tnote">{inline_html(note)}</p>' if note else ""
    cls = "tbl long" if len(rows) > 6 else "tbl"
    return (f'<div class="{cls}"><p class="cap">{html_caption(cap)}</p>'
            f'<table style="width:{min(total, TEXT_W):.2f}cm"><colgroup>{cols}</colgroup>'
            f'<thead>{body[0]}</thead><tbody>{"".join(body[1:])}</tbody></table>{nt}</div>')


def html_blocks(blocks):
    h = []
    for b in blocks:
        kind = b[0]
        if kind == "h1":
            h.append(f"<h1>{html.escape(b[1])}</h1>")
        elif kind == "h2":
            h.append(f"<h2>{html.escape(b[1])}</h2>")
        elif kind == "p":
            h.append(f"<p>{inline_html(b[1])}</p>")
        elif kind in ("bullets", "numbered"):
            tag = "ul" if kind == "bullets" else "ol"
            h.append(f"<{tag}>" + "".join(f"<li{' class=\"link\"' if 'http' in i else ''}>{inline_html(i)}</li>" for i in b[1]) + f"</{tag}>")
        elif kind == "eq":
            h.append(f'<div class="eq"><span>{inline_html(b[1])}</span><span class="eqn">({b[2]})</span></div>')
        elif kind == "fig":
            _, fname, cap, width = b
            h.append(f'<figure><img src="../figures/{fname}" style="width:{width}cm">'
                     f'<figcaption>{html_caption(cap)}</figcaption></figure>')
        elif kind == "table":
            h.append(html_table(b[1], b[2], b[3], b[4] if len(b) > 4 else None))
    return "\n".join(h)


BASE_CSS = """
html { font-family: Arial, Helvetica, sans-serif; font-size: 11pt; line-height: 1.15; color: #000; }
body { margin: 0; }
p { margin: 0 0 6pt; text-align: justify; hyphens: none; }
sub, sup { font-size: 70%; line-height: 0; }
table { border-collapse: collapse; margin: 0 auto; font-size: 10pt; }
th, td { border: 0.6pt solid #000; padding: 1.5pt 4pt; vertical-align: top; }
"""

PAPER_CSS = BASE_CSS + """
@page { size: A4; margin: 2.54cm;
  @top-left { content: "__COURSE__"; font: italic 8.5pt Arial; color: #555; vertical-align: bottom; padding-bottom: 4pt; border-bottom: 0.5pt solid #999; }
  @top-right { content: "__SHORT__"; font: italic 8.5pt Arial; color: #555; vertical-align: bottom; padding-bottom: 4pt; border-bottom: 0.5pt solid #999; }
  @bottom-center { content: counter(page); font: 9pt Arial; } }
h1 { font-size: 12pt; color: #0e3d7e; margin: 10pt 0 4pt; break-after: avoid; }
h2 { font-size: 11pt; color: #0e3d7e; margin: 6pt 0 4pt; break-after: avoid; }
ul, ol { margin: 0 0 6pt; padding-left: 0.9cm; }
li { margin: 0 0 3pt; text-align: justify; }
li.link { text-align: left; }
figure { margin: 4pt 0 8pt; text-align: center; break-inside: avoid; }
figure img { display: block; margin: 0 auto 2pt; }
figcaption { font-size: 10pt; }
.tbl { break-inside: avoid; margin: 4pt 0 6pt; }
.tbl.long { break-inside: auto; }
.cap { break-after: avoid; }
tr { break-inside: avoid; }
.cap { text-align: center; font-size: 10pt; margin: 0 0 3pt; }
.tnote { font-size: 9pt; color: #555; margin: 2pt 0 0; text-align: left; }
th { background: #d9e9fb; text-align: left; }
td.c, th.c { text-align: center; } td.l, th.l { text-align: left; }
.eq { position: relative; text-align: center; margin: 2pt 0 6pt; }
.eq .eqn { position: absolute; right: 0; }
.ptitle { text-align: center; color: #0e3d7e; font-weight: bold; font-size: 15pt; margin: 0 0 8pt; }
.auth { text-align: center; margin: 0 0 2pt; }
.aff { text-align: center; font-size: 10pt; margin: 0; }
.corr { text-align: center; font-size: 10pt; margin: 0; padding-bottom: 8pt; border-bottom: 1pt solid #0e3d7e; }
.abs { border: 0.6pt solid #000; background: #f2f6fc; padding: 3pt 6pt; margin: 0 0 6pt; font-size: 10.5pt; }
.abs .ah { color: #0e3d7e; font-weight: bold; font-size: 11pt; margin: 0 0 4pt; text-align: left; }
.abs p { margin-bottom: 4pt; }
.refs p { text-align: left; padding-left: 1.27cm; text-indent: -1.27cm; margin-bottom: 4pt; font-size: 10.5pt; }
.url { overflow-wrap: anywhere; }
.newpage { break-before: page; }
"""

COVER_CSS = BASE_CSS + """
@page { size: A4; margin: 2.54cm; }
.head { text-align: center; font-weight: bold; text-decoration: underline; font-size: 12pt; margin: 24pt 0 10pt; }
.cover td { padding: 3pt 5pt; font-size: 11pt; }
.rp { text-align: center; color: #555; font-weight: bold; margin: 40pt 0 6pt; }
.title { text-align: center; color: #0e3d7e; font-weight: bold; font-size: 16pt; margin: 0 0 16pt; }
.mem { text-align: center; margin: 0 0 2pt; }
.inst { text-align: center; font-style: italic; margin-top: 24pt; }
.toch { color: #0e3d7e; font-weight: bold; margin: 26pt 0 4pt; }
.toc { margin: 0; font-size: 10pt; text-align: left; }
"""


def build_html():
    rows = "".join(
        f'<tr><td style="width:3.8cm"><b>{html.escape(k)}</b></td>'
        f'<td>{"<b>" if r < 4 else ""}{html.escape(v)}{"</b>" if r < 4 else ""}</td></tr>'
        for r, (k, v) in enumerate(C.COVER))
    members = "".join(f'<p class="mem">{html.escape(f"{n} ({i})")}</p>' for n, i in C.MEMBERS)
    toc = "".join(f'<p class="toc">{html.escape(h)}</p>' for h in
                  [b[1] for b in C.BODY if b[0] == "h1"] + ["References"] + [b[1] for b in C.APPENDIX if b[0] == "h1"])
    cover = (f'<!doctype html><html><head><meta charset="utf-8"><style>{COVER_CSS}</style></head><body class="cover">'
             f'<p class="head">PROJECT</p><table style="width:15.9cm">{rows}</table>'
             f'<p class="rp">PROJECT REPORT</p><p class="title">{html.escape(C.TITLE)}</p>'
             f'<p class="mem"><b>Group members:</b></p>{members}'
             f'<p class="inst">{html.escape(C.UNIVERSITY)}  ·  December 2026</p>'
             f'<p class="toch">Contents</p>{toc}</body></html>')
    css = PAPER_CSS.replace("__COURSE__", COURSE).replace("__SHORT__", C.SHORT_TITLE)
    paper = "\n".join([
        f'<!doctype html><html><head><meta charset="utf-8"><title>{html.escape(C.TITLE)}</title><style>{css}</style></head><body>',
        f'<p class="ptitle corr">{html.escape(C.TITLE)}</p>',
        html_blocks(C.BODY),
        '<section class="refs newpage"><h1>References</h1>' + "".join(f"<p>{inline_html(r)}</p>" for r in C.REFERENCES) + "</section>",
        '<section class="newpage">' + html_blocks(C.APPENDIX) + "</section>",
        "</body></html>"])
    c_path, p_path = OUT / "_cover.html", OUT / "_paper.html"
    c_path.write_text(cover, encoding="utf-8")
    p_path.write_text(paper, encoding="utf-8")
    return c_path, p_path


def print_pdf(html_path):
    chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    pdf = html_path.with_suffix(".pdf")
    subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={pdf}", html_path.as_uri()], check=True, capture_output=True)
    return pdf


def build_pdf():
    c_html, p_html = build_html()
    c_pdf, p_pdf = print_pdf(c_html), print_pdf(p_html)
    w = PdfWriter()
    for f in (c_pdf, p_pdf):
        w.append(str(f))
    w.add_metadata({"/Title": C.TITLE, "/Subject": f"{COURSE} – project report"})
    out = OUT / f"{NAME}.pdf"
    with open(out, "wb") as fh:
        w.write(fh)
    for f in (c_html, p_html, c_pdf, p_pdf):
        f.unlink()
    return out


if __name__ == "__main__":
    print(build_docx())
    print(build_pdf())
