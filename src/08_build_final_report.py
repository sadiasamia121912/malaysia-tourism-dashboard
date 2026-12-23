"""
08_build_final_report.py - builds the final report from src/final_report_content.py

Outputs
  report/latex/main.tex                     LaTeX source (article class; compile with pdflatex/xelatex,
                                            figures are read from ../../figures)
  report/CCS3133_Project_Report_SadiaAfrinSamia_KhandakarJahanjebFaheem_MahianIbneFredous.pdf   the same document typeset in the LaTeX layout (Computer Modern,
                                            article-class geometry) and printed with headless Chrome.
                                            Two passes: the first finds the page of every heading, figure
                                            and table, the second fills in the contents lists.

Run:  python src/08_build_final_report.py     (needs Google Chrome and pypdf)
"""
import html
import re
import shutil
import subprocess
import unicodedata
from pathlib import Path

from pypdf import PdfReader, PdfWriter

import final_report_content as C

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"
OUT_PDF = ROOT / "report" / "CCS3133_Project_Report_SadiaAfrinSamia_KhandakarJahanjebFaheem_MahianIbneFredous.pdf"
TEX = ROOT / "report" / "latex" / "main.tex"
BUILD = ROOT / "report" / "_build"
FONTS = ROOT / "report" / "assets" / "fonts"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

# --------------------------------------------------------------------------------------------- inline parsing
TOKEN = re.compile(
    r"(?P<b>\*\*(?P<bt>.+?)\*\*)"
    r"|(?P<i>\*(?P<it>[^*]+?)\*)"
    r"|(?P<c>`(?P<ct>[^`]+)`)"
    r"|(?P<u>https?://[^\s]+?)(?=[.,;:)]?(?:\s|$))"
    r"|(?P<x>(?:Table (?:[AB])?\d+|Figure \d+|Section \d+(?:\.\d+)?|Appendix [AB]|Equation 1))(?![\d.]\d)"
    r"|(?P<s>(?<![\w.])(?:rho|[rpnW])(?= [=<] [\d.]))"
    r"|(?P<e>10\^\{(?P<et>\d+)\})"
)


def xref_target(t):
    kind, num = t.split(" ", 1)
    return {"Table": "tab-", "Figure": "fig-", "Section": "sec-", "Appendix": "app-", "Equation": "eq-"}[kind] + num


def typo(t):
    """Typographic clean-up shared by both outputs (arrows and multiplication signs)."""
    t = t.replace(" -> ", " → ").replace("~", "∼")
    t = re.sub(r"(?<=[\w)]) x (?=[\w(])", " × ", t)
    return t


# ---------- HTML
def h_plain(t):
    t = typo(t)
    t = re.sub(r"(?<![\w])'(?=\S)([^']*?)'(?![\w])", r"‘\1’", t)   # 'quoted' -> curly quotes
    t = t.replace("'", "’")                                         # apostrophes
    t = re.sub(r'"([^"]*)"', r"“\1”", t)                            # "quoted" -> curly quotes
    return html.escape(t, quote=False)


def h_inline(text, link=True):
    out, pos = [], 0
    for m in TOKEN.finditer(text):
        out.append(h_plain(text[pos:m.start()]))
        pos = m.end()
        if m["b"]:
            out.append(f"<b>{h_inline(m['bt'], link)}</b>")
        elif m["i"]:
            out.append(f"<i>{h_inline(m['it'], link)}</i>")
        elif m["c"]:
            out.append("<code>" + re.sub(r"([/_.])", r"\1<wbr>", html.escape(m["ct"])) + "</code>")
        elif m["u"]:
            u = html.escape(m["u"])
            out.append(f'<a class="url" href="{u}">{u}</a>' if link else f'<span class="url">{u}</span>')
        elif m["x"]:
            t = m["x"]
            out.append(f'<a href="#{xref_target(t)}">{t}</a>' if link else t)
        elif m["s"]:
            out.append("ρ" if m["s"] == "rho" else f"<i>{m['s']}</i>")
        elif m["e"]:
            out.append(f"10<sup>{m['et']}</sup>")
    out.append(h_plain(text[pos:]))
    return "".join(out)


# ---------- LaTeX
UNI = {"→": r"$\rightarrow$", "×": r"$\times$", "▲": r"$\blacktriangle$", "·": r"\textperiodcentered{}",
       "−": r"$-$", "Σ": r"$\Sigma$", "ρ": r"$\rho$", "∼": r"$\sim$"}


def l_escape(t):
    t = typo(t)
    rep = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_",
           "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}
    t = "".join(rep.get(ch, ch) for ch in t)
    for k, v in UNI.items():
        t = t.replace(k, v)
    t = re.sub(r'"([^"]*)"', r"``\1''", t)                       # straight double quotes
    t = re.sub(r"(?<![\w])'(?=\S)([^']*?)'(?![\w])", r"`\1'", t)  # 'quoted' -> `quoted'
    return t


def l_code(t):
    e = l_escape(t)
    e = re.sub(r"(\\_|/|\.)", r"\1\\allowbreak{}", e)
    return r"\texttt{" + e + "}"


def l_inline(text, link=True):
    out, pos = [], 0
    for m in TOKEN.finditer(text):
        out.append(l_escape(text[pos:m.start()]))
        pos = m.end()
        if m["b"]:
            out.append(r"\textbf{" + l_inline(m["bt"], link) + "}")
        elif m["i"]:
            out.append(r"\emph{" + l_inline(m["it"], link) + "}")
        elif m["c"]:
            out.append(l_code(m["ct"]))
        elif m["u"]:
            out.append(r"\url{" + m["u"] + "}")
        elif m["x"]:
            t = m["x"]
            out.append(r"\hyperref[" + xref_target(t) + "]{" + t + "}" if link else t)
        elif m["s"]:
            out.append(r"$\rho$" if m["s"] == "rho" else f"${m['s']}$")
        elif m["e"]:
            out.append(f"$10^{{{m['et']}}}$")
    out.append(l_escape(text[pos:]))
    return "".join(out)


NUM = re.compile(r"^[-+]?[\d,.]+%?$")


def numeric_cols(rows):
    return [all(NUM.match(r[c]) for r in rows) for c in range(len(rows[0]))]


# ============================================================================================ LaTeX
def latex():
    L = []
    w = L.append
    w(r"""\documentclass[11pt,a4paper]{article}
% Final report - CCS3133 Information Visualisation. Generated by src/08_build_final_report.py.
% Compile from this folder:  pdflatex main.tex  (run twice for the contents lists)
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{lmodern}
\usepackage[a4paper,margin=2.5cm,headheight=14pt]{geometry}
\usepackage{microtype}
\usepackage{graphicx}
\graphicspath{{../../figures/}}
\usepackage{array,booktabs,xltabular}
\usepackage[font=small,labelfont=bf,skip=5pt]{caption}
\usepackage{amsmath,amssymb}
\usepackage{xcolor}
\usepackage{enumitem}
\setlist{itemsep=2pt,topsep=4pt}
\usepackage{fancyhdr}
\usepackage{xurl}
\usepackage{hyperref}
\usepackage{bookmark}
\definecolor{linkblue}{HTML}{1F3F8F}
\hypersetup{colorlinks=true,linkcolor=linkblue,urlcolor=linkblue,citecolor=linkblue,
  pdftitle={""" + l_escape(C.TITLE) + r"""},
  pdfauthor={Sadia Afrin Samia, Mahian Ibne Ferdous, Khandakar Jahanjeb Faheem},
  pdfsubject={CCS3133 Information Visualisation - Project},
  pdfkeywords={information visualisation, dashboard, tourism, Malaysia, EDA}}
\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{\small\itshape """ + C.COURSE + r"""}
\fancyhead[R]{\small\itshape """ + l_escape(C.SHORT) + r"""}
\fancyfoot[C]{\thepage}
\renewcommand{\headrulewidth}{0.4pt}
\newcolumntype{Y}{>{\raggedright\arraybackslash}X}
\newcommand{\liveview}[1]{\par\vspace{2pt}{\footnotesize\href{#1}{$\blacktriangleright$\ Open this view in the live dashboard}}}
\setlength{\LTpre}{6pt}\setlength{\LTpost}{8pt}
\begin{document}
""")
    # ---- title page
    w(r"\begin{titlepage}" "\n" r"\centering" "\n" r"{\large\bfseries\underline{PROJECT}}\par\vspace{8pt}" "\n")
    w(r"\renewcommand{\arraystretch}{1.35}" "\n" r"\begin{tabular}{|p{3.4cm}|p{11.2cm}|}\hline" "\n")
    for k, v in C.COVER:
        w(r"\textbf{" + l_escape(k) + r"} & \textbf{" + l_escape(v) + r"} \\\hline" "\n")
    w(r"\end{tabular}\par\vspace{1.6cm}" "\n")
    w(r"\rule{\linewidth}{1pt}\par\vspace{10pt}" "\n" r"{\large\scshape Project Report}\par\vspace{10pt}" "\n")
    w(r"{\LARGE\bfseries " + l_escape(C.TITLE) + r"\par}\vspace{8pt}" "\n" r"\rule{\linewidth}{1pt}\par\vspace{1.2cm}" "\n")
    w(r"{\large Group members:\par}\vspace{6pt}" "\n")
    for n, i in C.MEMBERS:
        w(r"{\large " + n + r" \quad(" + i + r")\par}" "\n")
    w(r"\vspace{1.2cm}" "\n" r"{\normalsize " + l_escape(C.AFFIL) + r"\par}\vfill" "\n")
    w(r"\fbox{\begin{minipage}{0.9\linewidth}\small" "\n"
      r"\textbf{Live dashboard:} \url{" + C.LIVE + r"}\\[2pt]" "\n"
      r"\textbf{GitHub repository:} \url{" + C.REPO + r"}" "\n" r"\end{minipage}}" "\n")
    w(r"\end{titlepage}" "\n")
    w(r"\pagenumbering{roman}" "\n" r"\tableofcontents" "\n" r"\clearpage" "\n" r"\listoffigures" "\n"
      r"\clearpage" "\n" r"\listoftables" "\n" r"\clearpage" "\n" r"\pagenumbering{arabic}" "\n\n")

    in_app = False
    for b in C.B:
        k = b[0]
        if k == "sec":
            w(f"\n\\section{{{l_escape(b[1])}}}\\label{{sec-{b[2]}}}\n")
        elif k == "sub":
            w(f"\n\\subsection{{{l_escape(b[1])}}}\\label{{sec-{b[2]}}}\n")
        elif k == "app":
            if not in_app:
                w("\n\\clearpage\n\\appendix\n")
                in_app = True
            w(f"\n\\section{{{l_escape(b[1])}}}\\label{{app-{b[2]}}}\n")
            w(f"\\renewcommand{{\\thetable}}{{{b[2]}\\arabic{{table}}}}\\setcounter{{table}}{{0}}\n")
        elif k == "refs":
            w("\n\\clearpage\n\\section*{References}\\addcontentsline{toc}{section}{References}\n"
              "\\begingroup\\small\\setlength{\\parindent}{0pt}\\setlength{\\parskip}{4pt}\n")
        elif k == "ref":
            w("\\hangindent=1.27cm\\hangafter=1 " + l_inline(b[1]) + "\\par\n")
            if b is [x for x in C.B if x[0] == "ref"][-1]:
                w("\\endgroup\n")
        elif k == "p":
            w("\n" + l_inline(b[1]) + "\n")
        elif k in ("ul", "ol"):
            env = "itemize" if k == "ul" else "enumerate"
            w(f"\\begin{{{env}}}\n" + "".join("  \\item " + l_inline(i) + "\n" for i in b[1]) + f"\\end{{{env}}}\n")
        elif k == "fig":
            _, f, n, cap, wd, live = b
            w("\\begin{figure}[!htbp]\n\\centering\n"
              f"\\includegraphics[width={wd:.2f}\\linewidth]{{{f}}}\n"
              f"\\caption{{{l_inline(cap, link=False)}}}\\label{{fig-{n}}}\n")
            if live:
                url = (C.LIVE + "#" + live).replace("#", "\\#").replace("&", "\\&")
                w(f"\\liveview{{{url}}}\n")
            w("\\end{figure}\n")
        elif k == "tab":
            _, n, cap, widths, header, rows = b
            num = numeric_cols(rows)
            mean = sum(widths) / len(widths)
            spec = "".join(
                (r">{\raggedleft\arraybackslash" if num[c] else r">{\raggedright\arraybackslash") +
                f"\\hsize={wd / mean:.3f}\\hsize}}X" for c, wd in enumerate(widths))
            head = " & ".join(r"\textbf{" + l_inline(h, link=False) + "}" for h in header) + r" \\"
            w("{\\small\\renewcommand{\\arraystretch}{1.18}\n"
              f"\\begin{{xltabular}}{{\\linewidth}}{{@{{}}{spec}@{{}}}}\n"
              f"\\caption{{{l_inline(cap, link=False)}}}\\label{{tab-{n}}}\\\\\n"
              f"\\toprule\n{head}\n\\midrule\n\\endfirsthead\n"
              f"\\multicolumn{{{len(header)}}}{{@{{}}l}}{{\\footnotesize\\itshape Table \\thetable{{}} (continued)}}\\\\\n"
              f"\\toprule\n{head}\n\\midrule\n\\endhead\n\\bottomrule\n\\endlastfoot\n")
            for r in rows:
                w(" & ".join(l_inline(c) for c in r) + r" \\" + "\n")
            w("\\end{xltabular}}\n")
        elif k == "eq":
            w(f"\\begin{{equation}}\n{b[1]}\n\\label{{eq-1}}\n\\end{{equation}}\n")
    w("\n\\end{document}\n")
    TEX.parent.mkdir(parents=True, exist_ok=True)
    TEX.write_text("".join(L), encoding="utf-8")
    return TEX


# ============================================================================================ HTML
CSS = """
@font-face { font-family: CMU; src: url("FONTS/cmunrm.woff"); font-weight: normal; font-style: normal; }
@font-face { font-family: CMU; src: url("FONTS/cmunbx.woff"); font-weight: bold; font-style: normal; }
@font-face { font-family: CMU; src: url("FONTS/cmunti.woff"); font-weight: normal; font-style: italic; }
@font-face { font-family: CMU; src: url("FONTS/cmunbi.woff"); font-weight: bold; font-style: italic; }
@font-face { font-family: CMUTT; src: url("FONTS/cmuntt.woff"); }
@page { size: A4; margin: 2.5cm 2.5cm 2.5cm 2.5cm;
  @top-left { content: "COURSE"; font: italic 9.5pt CMU; vertical-align: bottom; padding-bottom: 3pt;
              border-bottom: 0.4pt solid #000; margin-bottom: 0.62cm; }
  @top-center { content: ""; border-bottom: 0.4pt solid #000; vertical-align: bottom; margin-bottom: 0.62cm; }
  @top-right { content: "SHORT"; font: italic 9.5pt CMU; vertical-align: bottom; padding-bottom: 3pt;
               border-bottom: 0.4pt solid #000; margin-bottom: 0.62cm; }
  @bottom-center { content: counter(page); font: 10.5pt CMU; } }
@page :first { @top-left { content: none; border: 0 } @top-center { content: none; border: 0 }
               @top-right { content: none; border: 0 } @bottom-center { content: none } }
html { font-family: CMU, "Latin Modern Roman", "Times New Roman", serif; font-size: 11pt; line-height: 1.24;
       color: #000; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { margin: 0; }
a { color: #1f3f8f; text-decoration: none; }
p { margin: 0; text-align: justify; hyphens: auto; text-indent: 1.5em; orphans: 2; widows: 2; }
h2 + p, h3 + p, .noindent { text-indent: 0; }
code { font-family: CMUTT, Consolas, monospace; font-size: 0.97em; overflow-wrap: anywhere; }
.url { font-family: CMUTT, Consolas, monospace; font-size: 0.95em; overflow-wrap: anywhere; }
sup, sub { font-size: 70%; line-height: 0; }
h2 { font-size: 14.4pt; font-weight: bold; margin: 18pt 0 8pt; break-after: avoid; }
h3 { font-size: 12pt; font-weight: bold; margin: 13pt 0 6pt; break-after: avoid; }
h2 .n, h3 .n { display: inline-block; min-width: 1.6em; padding-right: 0.5em; }
h2.toc-title { font-size: 20.7pt; margin: 0 0 22pt; }
ul, ol { margin: 5pt 0 6pt; padding-left: 2.2em; }
li { margin: 0 0 2.5pt; text-align: justify; hyphens: auto; padding-left: 0.2em; }
li.link { text-align: left; }
ol > li::marker { font-weight: normal; }
figure { margin: 11pt 0 11pt; text-align: center; break-inside: avoid; }
figure img { display: block; margin: 0 auto 5pt; }
.cap { font-size: 10pt; line-height: 1.2; text-align: center; margin: 0; text-indent: 0; }
.cap > span { display: inline-block; text-align: justify; }
.cap b { font-weight: bold; }
.live { font-size: 9pt; margin-top: 3pt; }
.tbl { margin: 10pt 0 12pt; }
.tbl .cap { margin-bottom: 5pt; break-after: avoid; }
table { border-collapse: collapse; width: 100%; font-size: 10pt; line-height: 1.2; }
thead { display: table-header-group; }
tr { break-inside: avoid; }
th { font-weight: bold; text-align: left; padding: 3pt 5pt 3pt 5pt; border-top: 0.9pt solid #000;
     border-bottom: 0.5pt solid #000; vertical-align: bottom; }
td { padding: 2.2pt 5pt; vertical-align: top; text-align: left; hyphens: auto; }
th:first-child, td:first-child { padding-left: 0; } th:last-child, td:last-child { padding-right: 0; }
tbody tr:last-child td { border-bottom: 0.9pt solid #000; padding-bottom: 3pt; }
td.num, th.num { text-align: right; }
.eq { display: flex; align-items: center; margin: 9pt 0; }
.eq .m { flex: 1; text-align: center; font-size: 11.5pt; }
.eq .no { width: 3em; text-align: right; }
.refs p { text-indent: -1.27cm; padding-left: 1.27cm; text-align: left; margin-bottom: 5pt; font-size: 10pt;
          hyphens: manual; }
.newpage { break-before: page; }
/* title page */
.title { text-align: center; height: 24.6cm; display: flex; flex-direction: column; }
.title .proj { font-weight: bold; font-size: 12pt; text-decoration: underline; margin-bottom: 8pt; }
.cover { border-collapse: collapse; width: 15cm; margin: 0 auto; font-size: 11pt; }
.cover td { border: 0.6pt solid #000; padding: 4pt 6pt; font-weight: bold; text-align: left; }
.cover td:first-child { width: 3.4cm; padding-left: 6pt; }
.rule { border-top: 1pt solid #000; margin: 0; }
.title .kind { font-variant: small-caps; font-size: 13pt; letter-spacing: 0.04em; margin: 10pt 0; }
.title .tt { font-size: 19pt; font-weight: bold; line-height: 1.25; margin: 0 0 10pt; }
.title .grp { font-size: 12.5pt; line-height: 1.5; margin-top: 1.1cm; }
.title .aff { margin-top: 1cm; font-size: 11pt; }
.title .links { margin-top: auto; border: 0.6pt solid #000; padding: 7pt 10pt; text-align: left; font-size: 10pt;
                line-height: 1.5; }
/* contents lists */
.toc { font-size: 11pt; }
.toc .e { display: flex; align-items: last baseline; margin: 0; }
.toc .e .t { flex: 0 1 auto; }
.toc a { color: #000; }
.toc .e .d { flex: 1 1 0; margin: 0 4pt; min-width: 1em; overflow: hidden; white-space: nowrap; direction: rtl;
             letter-spacing: 0.32em; }
.toc .e .pg { flex: 0 0 auto; min-width: 1.6em; text-align: right; }
.toc .s1 { font-weight: bold; margin-top: 9pt; }
.toc .s1 .d { visibility: hidden; }
.toc .s2 { padding-left: 1.5em; margin-top: 2.5pt; }
.toc .s2 .n { display: inline-block; min-width: 2.3em; }
.toc .s1 .n { display: inline-block; min-width: 1.5em; }
.toc .lf { margin-top: 4pt; }
.toc .lf .n { display: inline-block; min-width: 2.6em; text-indent: 0; }
.toc .lf .t { padding-left: 2.6em; text-indent: -2.6em; }
"""


def h_fig(b):
    _, f, n, cap, wd, live = b
    img = (FIG / f).as_uri()
    lv = (f'<div class="live"><a href="{C.LIVE}#{html.escape(live)}">▸ Open this view in the live dashboard</a></div>'
          if live else "")
    return (f'<figure id="fig-{n}"><img src="{img}" style="width:{wd * 16:.2f}cm">'
            f'<p class="cap"><span><b>Figure {n}:</b> {h_inline(cap, link=False)}</span></p>{lv}</figure>')


def h_tab(b):
    _, n, cap, widths, header, rows = b
    num = numeric_cols(rows)
    tot = sum(widths)
    cols = "".join(f'<col style="width:{x / tot * 100:.2f}%">' for x in widths)
    th = "".join(f'<th class="{"num" if num[c] else ""}">{h_inline(h, link=False)}</th>' for c, h in enumerate(header))
    trs = "".join("<tr>" + "".join(f'<td class="{"num" if num[c] else ""}">{h_inline(v)}</td>'
                                   for c, v in enumerate(r)) + "</tr>" for r in rows)
    return (f'<div class="tbl" id="tab-{n}"><p class="cap"><span><b>Table {n}:</b> {h_inline(cap, link=False)}'
            f'</span></p><table><colgroup>{cols}</colgroup><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>')


def toc_entries():
    """Contents / figures / tables entries in document order: (list, key, number, text)."""
    toc, figs, tabs = [], [], []
    for b in C.B:
        if b[0] == "sec":
            toc.append(("s1", f"sec-{b[2]}", b[2], b[1]))
        elif b[0] == "sub":
            toc.append(("s2", f"sec-{b[2]}", b[2], b[1]))
        elif b[0] == "app":
            toc.append(("s1", f"app-{b[2]}", b[2], b[1]))
        elif b[0] == "refs":
            toc.append(("s1", "refs", "", "References"))
        elif b[0] == "fig":
            figs.append(("lf", f"fig-{b[2]}", b[2], b[3]))
        elif b[0] == "tab":
            tabs.append(("lf", f"tab-{b[1]}", b[1], b[2]))
    return toc, figs, tabs


def h_list(title, entries, pages, first=False):
    rows = []
    for cls, key, n, t in entries:
        pg = pages.get(key, "")
        num = f'<span class="n">{html.escape(n)}</span>' if n else ""
        rows.append(f'<div class="e {cls}"><span class="t"><a href="#{key}">{num}{h_inline(t, link=False)}</a></span>'
                    f'<span class="d">{"." * 160}</span><span class="pg">{pg}</span></div>')
    return (f'<div class="toc newpage"><h2 class="toc-title" aria-label="{title}"{' id="contents"' if first else ""}>{title}</h2>'
            f'{"".join(rows)}</div>')


def html_doc(pages):
    H = []
    w = H.append
    cover = "".join(f"<tr><td>{html.escape(k)}</td><td>{html.escape(v)}</td></tr>" for k, v in C.COVER)
    members = "<br>".join(f"{n} ({i})" for n, i in C.MEMBERS)
    w(f'''<div class="title"><div class="proj">PROJECT</div><table class="cover">{cover}</table>
<div style="height:1.5cm"></div><hr class="rule"><div class="kind">Project Report</div>
<div class="tt">{h_plain(C.TITLE)}</div><hr class="rule">
<div class="grp">Group members:<br>{members}</div><div class="aff">{h_plain(C.AFFIL)}</div>
<div class="links"><b>Live dashboard:</b> <a class="url" href="{C.LIVE}">{C.LIVE}</a><br>
<b>GitHub repository:</b> <a class="url" href="{C.REPO}">{C.REPO}</a></div></div>''')
    toc, figs, tabs = toc_entries()
    w(h_list("Contents", toc, pages, first=True))
    w(h_list("List of Figures", figs, pages))
    w(h_list("List of Tables", tabs, pages))
    w('<div class="newpage" id="body"></div>')
    in_refs = False
    for b in C.B:
        k = b[0]
        if in_refs and k != "ref":
            w("</div>")
            in_refs = False
        if k == "sec":
            w(f'<h2 id="sec-{b[2]}" aria-label="{html.escape(b[2] + " " + b[1])}"><span class="n">{b[2]}</span>{h_plain(b[1])}</h2>')
        elif k == "sub":
            w(f'<h3 id="sec-{b[2]}" aria-label="{html.escape(b[2] + " " + b[1])}"><span class="n">{b[2]}</span>{h_plain(b[1])}</h3>')
        elif k == "app":
            brk = ' class="newpage"' if b[2] == "A" else ""
            w(f'<div{brk}></div><h2 id="app-{b[2]}" aria-label="{html.escape("Appendix " + b[2] + ": " + b[1])}"><span class="n">{b[2]}</span>{h_plain(b[1])}</h2>')
        elif k == "refs":
            w('<div class="newpage"></div><h2 id="refs">References</h2><div class="refs">')
            in_refs = True
        elif k == "ref":
            w(f"<p>{h_inline(b[1])}</p>")
        elif k == "p":
            w(f"<p>{h_inline(b[1])}</p>")
        elif k in ("ul", "ol"):
            w(f"<{k}>" + "".join(f'<li{" class=\"link\"" if "http" in i else ""}>{h_inline(i)}</li>' for i in b[1]) + f"</{k}>")
        elif k == "fig":
            w(h_fig(b))
        elif k == "tab":
            w(h_tab(b))
        elif k == "eq":
            w(f'<div class="eq" id="eq-1"><span class="no"></span><span class="m">{b[2]}</span>'
              f'<span class="no">(1)</span></div>')
    if in_refs:
        w("</div>")
    css = (CSS.replace("FONTS/", FONTS.as_uri() + "/").replace('"COURSE"', f'"{C.COURSE}"')
           .replace('"SHORT"', '"' + C.SHORT.replace("'", "’") + '"'))
    # paragraphs that follow a list, figure or table continue the text, LaTeX-style, with an indent;
    # paragraphs straight after a heading are not indented (handled in CSS).
    return (f'<!doctype html><html lang="en-GB"><head><meta charset="utf-8"><title>{html.escape(C.TITLE)}</title>'
            f'<style>{css}</style></head><body>{"".join(H)}</body></html>')


def print_pdf(doc, name):
    BUILD.mkdir(parents=True, exist_ok=True)
    src = BUILD / f"{name}.html"
    pdf = BUILD / f"{name}.pdf"
    src.write_text(doc, encoding="utf-8")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    "--generate-pdf-document-outline", "--virtual-time-budget=15000",
                    f"--print-to-pdf={pdf}", src.as_uri()], check=True, capture_output=True, timeout=300)
    return pdf


def norm(s):
    return re.sub(r"[^a-z0-9:]", "", unicodedata.normalize("NFKC", s).lower())


def find_pages(pdf):
    """Physical page number (1-based) of each heading, figure caption and table caption."""
    texts = [norm(p.extract_text() or "") for p in PdfReader(str(pdf)).pages]
    start = max(i for i, t in enumerate(texts) if "listoftables" in t) + 1
    toc, figs, tabs = toc_entries()
    pages = {}
    for entries, label in ((toc, None), (figs, "figure"), (tabs, "table")):
        cur = start
        for cls, key, n, t in entries:
            needle = norm(f"{label} {n}:" if label else f"{n} {t}")[:40]
            for i in range(cur, len(texts)):
                if needle in texts[i]:
                    pages[key] = i + 1
                    cur = i
                    break
            else:
                raise RuntimeError(f"could not place {key} ({needle})")
    return pages


def fix_outline(writer):
    """Chrome sometimes doubles a bookmark title when its heading starts a page; rewrite every title from
    the document structure (same order as the outline: three contents lists, then the headings)."""
    from pypdf.generic import NameObject, TextStringObject
    toc, _, _ = toc_entries()
    names = ["Contents", "List of Figures", "List of Tables"]
    for cls, key, n, t in toc:
        names.append(f"Appendix {n}: {t}" if key.startswith("app-") else (f"{n} {t}" if n else t))
    items = []

    def walk(node):
        while node is not None:
            node = node.get_object()
            items.append(node)
            if "/First" in node:
                walk(node["/First"])
            node = node.get("/Next")

    walk(writer._root_object["/Outlines"].get_object().get("/First"))
    assert len(items) == len(names), (len(items), len(names))
    for it, name in zip(items, names):
        it[NameObject("/Title")] = TextStringObject(name)


def build_pdf():
    toc, figs, tabs = toc_entries()
    dummy = {k: "00" for _, k, _, _ in toc + figs + tabs}
    p1 = print_pdf(html_doc(dummy), "pass1")
    pages = find_pages(p1)
    p2 = print_pdf(html_doc(pages), "pass2")
    check = find_pages(p2)
    assert check == pages, "page numbers moved between passes"
    w = PdfWriter(clone_from=str(p2))
    w.add_metadata({"/Title": C.TITLE,
                    "/Author": "Sadia Afrin Samia; Mahian Ibne Ferdous; Khandakar Jahanjeb Faheem",
                    "/Subject": "CCS3133 Information Visualisation - Project Report",
                    "/Keywords": "information visualisation; dashboard; tourism; Malaysia; EDA"})
    fix_outline(w)
    w.page_mode = "/UseOutlines"
    with open(OUT_PDF, "wb") as fh:
        w.write(fh)
    n = len(w.pages)
    shutil.rmtree(BUILD, ignore_errors=True)
    return OUT_PDF, n, pages


if __name__ == "__main__":
    print("LaTeX source:", latex())
    pdf, n, pages = build_pdf()
    print(f"PDF: {pdf} ({n} pages)")
