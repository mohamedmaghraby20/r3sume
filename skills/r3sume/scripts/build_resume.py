#!/usr/bin/env python3
"""Build a resume from one JSON content file into LaTeX (.tex), PDF and Word (.docx).

Usage:
    python build_resume.py my-resumes/Alex-Morgan-Software-Engineer/resume.json --name Alex-Morgan-Software-Engineer
    python build_resume.py resume.json --template classic --paper letter --no-pdf

- .tex is always written. It is a complete, self-contained file: upload it to
  Overleaf (overleaf.com > New Project > Upload Project) to view, edit or download the PDF.
- .pdf is compiled when pdflatex/xelatex (or tectonic) is installed; otherwise use Overleaf.
- .docx needs the python-docx package (pip install python-docx); skipped with a note if missing.

Content schema: see ../assets/resume.example.json. Only "name" is required.
Standard library only, apart from optional python-docx.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATES = HERE.parent / "assets" / "templates"
TEMPLATE_NAMES = ["classic", "modern", "compact", "arabic-rtl"]
BEGIN, END = "% ==== BEGIN CONTENT ====", "% ==== END CONTENT ===="

TITLES = {
    "en": {"summary": "Summary", "profile": "Summary", "experience": "Experience", "projects": "Projects",
           "skills": "Skills", "education": "Education", "extra": "Additional"},
    "ar": {"summary": "نبذة", "profile": "نبذة", "experience": "الخبرة العملية", "projects": "المشاريع",
           "skills": "المهارات", "education": "التعليم", "extra": "معلومات إضافية"},
}

# ----------------------------------------------------------------------------- LaTeX helpers
_ESC = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#",
        "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}


def esc(text):
    text = "" if text is None else str(text)
    out = "".join(_ESC.get(c, c) for c in text)
    out = out.replace(" -- ", " – ").replace("--", "–")
    return out


LATIN_RUN = re.compile(r"[A-Za-z0-9][A-Za-z0-9 .,:/@+#()\-–_%'&]*[A-Za-z0-9)%+#]|[A-Za-z0-9]")


def t(text, rtl):
    """Escape text; in RTL documents wrap Latin runs (tech names, emails, dates) in \\en{}."""
    if not rtl:
        return esc(text)
    text = "" if text is None else str(text)
    parts, last = [], 0
    for m in LATIN_RUN.finditer(text):
        if not re.search(r"[A-Za-z]", m.group(0)):
            continue  # keep pure numbers inside the Arabic flow
        parts.append(esc(text[last:m.start()]))
        parts.append(r"\en{" + esc(m.group(0)) + "}")
        last = m.end()
    parts.append(esc(text[last:]))
    return "".join(parts)


def is_email(s):
    return bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[A-Za-z]{2,}", s.strip()))


def is_url(s):
    s = s.strip()
    return bool(re.match(r"^(https?://)?([\w-]+\.)+[A-Za-z]{2,}(/\S*)?$", s)) and not is_email(s)


def link_tex(s, rtl):
    s = s.strip()
    shown = re.sub(r"^https?://(www\.)?", "", s).rstrip("/")
    target = s if s.startswith("http") else "https://" + shown
    return r"\link{" + target.replace("%", r"\%").replace("#", r"\#") + "}{" + esc(shown) + "}"


def contact_tex(item, rtl):
    item = str(item).strip()
    if is_email(item):
        body = r"\href{mailto:" + item + "}{" + esc(item) + "}"
        body = r"\en{" + body + "}" if rtl else body
    elif is_url(item):
        body = link_tex(item, rtl)
    else:
        body = t(item, rtl)
    return r"\mbox{" + body + "}"


def bullets_tex(bullets, rtl):
    if not bullets:
        return ""
    lines = [r"\begin{bullets}"] + [r"  \item " + t(b, rtl) for b in bullets] + [r"\end{bullets}"]
    return "\n".join(lines) + "\n"


def content_tex(resume, rtl, lang):
    titles = dict(TITLES.get(lang, TITLES["en"]))
    titles.update(resume.get("section_titles") or {})
    out = []
    contact = r"\sep ".join(contact_tex(c, rtl) for c in resume.get("contact", []) if str(c).strip())
    out.append(r"\resumeheader{" + t(resume.get("name", ""), rtl) + "}{" + t(resume.get("headline", ""), rtl) + "}{" + contact + "}\n")
    order = resume.get("sections") or ["summary", "experience", "projects", "skills", "education", "extra"]
    for sec in order:
        data = resume.get(sec)
        if not data:
            continue
        out.append(r"\section{" + t(titles.get(sec, sec.title()), rtl) + "}")
        if sec in ("summary", "profile"):
            out.append(t(data, rtl) + "\n")
        elif sec == "experience":
            for r in data:
                loc = t(r.get("location"), rtl)
                if r.get("link"):
                    loc += r"\hfill\textup{" + link_tex(r["link"], rtl) + "}"
                out.append(r"\role{" + t(r.get("title"), rtl) + "}{" + t(r.get("company"), rtl) + "}{"
                           + t(r.get("dates"), rtl) + "}{" + loc + "}{" + t(r.get("stack"), rtl) + "}")
                out.append(bullets_tex(r.get("bullets"), rtl))
        elif sec == "projects":
            for p in data:
                right = [link_tex(p["link"], rtl)] if p.get("link") else []
                if p.get("dates"):
                    right.append(r"\textbf{" + t(p["dates"], rtl) + "}")
                out.append(r"\project{" + t(p.get("name"), rtl) + "}{" + t(p.get("stack"), rtl) + "}{" + r"\sep ".join(right) + "}")
                out.append(bullets_tex(p.get("bullets"), rtl))
        elif sec in ("skills", "extra"):
            for s in data:
                out.append(r"\skillline{" + t(s.get("label"), rtl) + "}{" + t(s.get("items"), rtl) + "}")
            out.append("")
        elif sec == "education":
            for e in data:
                out.append(r"\degree{" + t(e.get("degree"), rtl) + "}{" + t(e.get("school"), rtl) + "}{"
                           + t(e.get("dates"), rtl) + "}{" + t(e.get("details"), rtl) + "}")
        else:  # custom section: list of {"label","items"} or list of strings
            for s in data:
                if isinstance(s, dict):
                    out.append(r"\skillline{" + t(s.get("label"), rtl) + "}{" + t(s.get("items"), rtl) + "}")
                else:
                    out.append(t(s, rtl) + r"\par")
    return "\n".join(out) + "\n"


def template_path(template):
    """A built-in name (modern, classic, compact, arabic-rtl) or a path to a custom .tex
    that keeps the same macros and the BEGIN/END CONTENT markers."""
    p = Path(template)
    if p.suffix == ".tex" and p.exists():
        return p
    return TEMPLATES / f"{template}.tex"


def is_rtl(template, src=""):
    return template == "arabic-rtl" or "babelprovide[import,main]{arabic}" in src


def render_tex(resume, template, paper, density):
    src = template_path(template).read_text(encoding="utf-8")
    rtl = is_rtl(template, src)
    lang = (resume.get("meta") or {}).get("language", "ar" if rtl else "en")
    body = content_tex(resume, rtl, lang)
    a, b = src.index(BEGIN) + len(BEGIN), src.index(END)
    src = src[:a] + "\n" + body + src[b:]
    paper_opt = "letterpaper" if paper.lower() in ("letter", "us", "letterpaper") else "a4paper"
    src = re.sub(r"\\usepackage\[(a4paper|letterpaper),", r"\\usepackage[" + paper_opt + ",", src, count=1)
    src = re.sub(r"\\newcommand\{\\density\}\{\d\}", r"\\newcommand{\\density}{" + str(int(density)) + "}", src, count=1)
    return src


# ----------------------------------------------------------------------------- PDF
def find_engine(rtl):
    names = ["xelatex"] if rtl else ["pdflatex"]
    for n in names + ["tectonic"]:
        p = shutil.which(n)
        if p:
            return n, p
    # common Windows MiKTeX location
    for base in [Path.home() / "AppData/Local/Programs/MiKTeX/miktex/bin/x64", Path("C:/Program Files/MiKTeX/miktex/bin/x64")]:
        for n in names:
            p = base / f"{n}.exe"
            if p.exists():
                return n, str(p)
    return None, None


def compile_pdf(tex_path, rtl):
    name, exe = find_engine(rtl)
    if not exe:
        return None, "No LaTeX engine found. Upload the .tex to Overleaf (pdfLaTeX; XeLaTeX for Arabic) to get the PDF."
    if name == "tectonic" and not rtl:
        return None, "Only tectonic found (XeTeX-based); these templates need pdfLaTeX. Use Overleaf for the PDF."
    with tempfile.TemporaryDirectory() as tmp:
        if name == "tectonic":
            cmd = [exe, "--outdir", tmp, str(tex_path)]
        else:
            cmd = [exe, "-no-shell-escape", "-interaction=nonstopmode", "-halt-on-error", f"-output-directory={tmp}", str(tex_path)]
        r = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
        pdf = Path(tmp) / (tex_path.stem + ".pdf")
        if r.returncode != 0 or not pdf.exists():
            log = Path(tmp) / (tex_path.stem + ".log")
            err = log.read_text(errors="replace") if log.exists() else r.stdout
            lines = [l for l in err.splitlines() if l.startswith("!")][:5]
            return None, f"{name} failed: " + (" | ".join(lines) or r.stdout[-500:])
        dest = tex_path.with_suffix(".pdf")
        shutil.copy(pdf, dest)
        return dest, f"compiled with {name}"


# ----------------------------------------------------------------------------- DOCX
def build_docx(resume, path, paper, rtl, lang):
    try:
        import docx
        from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
        from docx.oxml import OxmlElement
        from docx.oxml.ns import qn
        from docx.shared import Pt, Inches, RGBColor
    except ImportError:
        return None, "python-docx not installed (pip install python-docx); .docx skipped."

    look = (resume.get("meta") or {}).get("docx") or {}
    accent = look.get("accent", "003366")
    navy = RGBColor.from_string(accent.upper())
    font = look.get("font", "Calibri")
    company_first = look.get("entry") == "company-first"
    d = docx.Document()
    sec = d.sections[0]
    if paper.lower() in ("letter", "us", "letterpaper"):
        sec.page_width, sec.page_height = Inches(8.5), Inches(11)
    else:
        sec.page_width, sec.page_height = Inches(8.27), Inches(11.69)
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sec, side, Inches(0.6))
    width = sec.page_width - sec.left_margin - sec.right_margin

    st = d.styles["Normal"]
    st.font.name = font
    st.font.size = Pt(float(look.get("size", 10.5)))
    st.element.rPr.rFonts.set(qn("w:eastAsia"), font)
    st.paragraph_format.space_after = Pt(0)
    st.paragraph_format.space_before = Pt(0)

    def para(text="", bold=False, italic=False, size=None, color=None, align=None, after=0):
        p = d.add_paragraph()
        if rtl:
            p.paragraph_format.element.get_or_add_pPr().append(OxmlElement("w:bidi"))
        if align:
            p.alignment = align
        p.paragraph_format.space_after = Pt(after)
        if text:
            r = p.add_run(text)
            r.bold, r.italic = bold, italic
            if size:
                r.font.size = Pt(size)
            if color:
                r.font.color.rgb = color
        return p

    def heading(text):
        p = para(text.upper() if not rtl else text, bold=True, size=12, color=navy, after=2)
        p.paragraph_format.space_before = Pt(8)
        pPr = p._p.get_or_add_pPr()
        bdr = OxmlElement("w:pBdr")
        bottom = OxmlElement("w:bottom")
        for k, v in (("w:val", "single"), ("w:sz", "6"), ("w:space", "1"), ("w:color", accent)):
            bottom.set(qn(k), v)
        bdr.append(bottom)
        pPr.append(bdr)

    def left_right(left_bold, left_rest, right):
        p = para()
        p.paragraph_format.tab_stops.add_tab_stop(width, WD_TAB_ALIGNMENT.RIGHT)
        r = p.add_run(left_bold)
        r.bold = True
        if left_rest:
            p.add_run(left_rest)
        if right:
            r2 = p.add_run("\t" + right)
            r2.bold = True
        return p

    def bullets(items):
        # A typed "•" with a hanging indent, not Word's List Bullet style: that style draws the
        # bullet from the Symbol font, which text extraction turns into an icon character.
        for b in items or []:
            p = para()
            p.paragraph_format.left_indent = Inches(0.18)
            p.paragraph_format.first_line_indent = Inches(-0.14)
            p.paragraph_format.space_after = Pt(1)
            p.add_run("\u2022 " + b)

    titles = dict(TITLES.get(lang, TITLES["en"]))
    titles.update(resume.get("section_titles") or {})
    center = WD_ALIGN_PARAGRAPH.CENTER
    para(resume.get("name", ""), bold=True, size=22, color=navy, align=center)
    if resume.get("headline"):
        para(resume["headline"], size=12, align=center, after=1)
    para("  |  ".join(str(c) for c in resume.get("contact", []) if str(c).strip()), size=9.5, align=center, after=4)

    for s in resume.get("sections") or ["summary", "experience", "projects", "skills", "education", "extra"]:
        data = resume.get(s)
        if not data:
            continue
        heading(titles.get(s, s.title()))
        if s in ("summary", "profile"):
            para(data)
        elif s == "experience":
            for r in data:
                if company_first:
                    left_right(r.get("company", ""), "  |  " + r.get("location", "") if r.get("location") else "", r.get("dates", ""))
                    sub = r.get("title", "") + ("  |  " + r["stack"] if r.get("stack") else "")
                else:
                    left_right(r.get("title", ""), "  |  " + r.get("company", "") if r.get("company") else "", r.get("dates", ""))
                    sub = r.get("location", "") + ("  |  " + r["stack"] if r.get("stack") else "")
                if sub.strip():
                    para(sub, italic=True)
                bullets(r.get("bullets"))
                para(after=3)
        elif s == "projects":
            for p in data:
                left_right(p.get("name", ""), "  |  " + p.get("stack", "") if p.get("stack") else "",
                           "  |  ".join(x for x in (p.get("link", ""), p.get("dates", "")) if x))
                bullets(p.get("bullets"))
                para(after=3)
        elif s == "education":
            for e in data:
                if company_first:
                    left_right(e.get("school", ""), "", e.get("dates", ""))
                    para(e.get("degree", ""))
                else:
                    left_right(e.get("degree", ""), "", e.get("dates", ""))
                    para(e.get("school", ""))
                if e.get("details"):
                    para(e["details"], size=9.5)
        else:
            for item in data:
                if isinstance(item, dict):
                    p = para()
                    r = p.add_run(item.get("label", "") + ": ")
                    r.bold = True
                    p.add_run(item.get("items", ""))
                else:
                    para(str(item))
    d.save(path)
    return path, "written with python-docx"


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("content", help="resume.json content file")
    ap.add_argument("--out", default=None, help="output folder (default: next to resume.json)")
    ap.add_argument("--name", default=None, help="file name without extension, e.g. Alex-Morgan-Software-Engineer")
    ap.add_argument("--template", default=None, help="classic (default) | modern | compact | arabic-rtl | path/to/custom.tex")
    ap.add_argument("--paper", choices=["a4", "letter"], default=None)
    ap.add_argument("--density", type=int, choices=[0, 1, 2], default=None)
    ap.add_argument("--no-pdf", action="store_true")
    ap.add_argument("--no-docx", action="store_true")
    a = ap.parse_args()

    src = Path(a.content)
    resume = json.loads(src.read_text(encoding="utf-8"))
    meta = resume.get("meta") or {}
    template = a.template or meta.get("template", "classic")
    paper = a.paper or meta.get("paper", "a4")
    density = a.density if a.density is not None else meta.get("density", 1)
    rtl = is_rtl(template, template_path(template).read_text(encoding="utf-8"))
    lang = meta.get("language", "ar" if rtl else "en")
    out = Path(a.out) if a.out else src.parent
    out.mkdir(parents=True, exist_ok=True)
    base = a.name or (re.sub(r"[^\w\-]+", "-", resume.get("name", "Resume")).strip("-") + "-Resume")

    tex = out / f"{base}.tex"
    tex.write_text(render_tex(resume, template, paper, density), encoding="utf-8")
    print(f"[tex]  {tex}")
    if not a.no_pdf:
        pdf, msg = compile_pdf(tex, rtl)
        print(f"[pdf]  {pdf or 'not built'} - {msg}")
    if not a.no_docx:
        dx, msg = build_docx(resume, out / f"{base}.docx", paper, rtl, lang)
        print(f"[docx] {dx or 'not built'} - {msg}")


if __name__ == "__main__":
    sys.exit(main())
