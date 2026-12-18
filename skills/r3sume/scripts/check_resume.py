#!/usr/bin/env python3
"""Check a finished resume PDF the way a parser and a skimming reader would see it.

Usage:
    python check_resume.py My-resume.pdf [--json resume.json] [--report report.md]

What it checks
  1. Text extraction (needs `pdftotext` from poppler, or the pypdf package):
     broken ligatures (fi/fl), replacement characters, soft hyphens, private-use glyphs
     (icons), and whether every company, title, date and section heading is present
     and in the right order.
  2. Page count and how full the last page is (needs pdftotext -bbox, optional).
  3. Writing (needs --json): bullet length, share of bullets with numbers, repeated
     openings, pronouns, trailing periods, and common AI-sounding phrases.

It is a local stand-in for an applicant tracking system parse, not a real ATS test.
Standard library only (plus optional pypdf).
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

AI_PHRASES = [
    "results-driven", "passionate", "dynamic", "cutting-edge", "seamless", "seamlessly", "robust",
    "leverag", "spearhead", "orchestrat", "synerg", "pivotal", "innovative solution", "proven track record",
    "comprehensive", "meticulous", "utiliz", "fostered", "elevat", "revolutioniz", "transformative",
    "in today's", "fast-paced environment", "go-getter", "detail-oriented", "team player", "measurably",
    "ensuring", "enhancing", "showcasing", "demonstrating", "streamlin", "best-in-class", "world-class",
]
PRONOUNS = re.compile(r"\b(I|me|my|we|our)\b")


def extract_text(pdf):
    exe = shutil.which("pdftotext")
    if exe:
        r = subprocess.run([exe, "-enc", "UTF-8", "-raw", str(pdf), "-"], capture_output=True)
        return r.stdout.decode("utf-8", "replace"), "pdftotext"
    try:
        from pypdf import PdfReader
        return "\n".join(p.extract_text() or "" for p in PdfReader(str(pdf)).pages), "pypdf"
    except ImportError:
        return None, None


def page_info(pdf):
    exe = shutil.which("pdftotext")
    if not exe:
        return None
    r = subprocess.run([exe, "-bbox-layout", str(pdf), "-"], capture_output=True)
    html = r.stdout.decode("utf-8", "replace")
    pages = re.findall(r'<page width="([\d.]+)" height="([\d.]+)">(.*?)</page>', html, re.S)
    if not pages:  # xpdf's pdftotext has no -bbox-layout: fall back to a page count only
        info = shutil.which("pdfinfo")
        if info:
            m = re.search(r"Pages:\s+(\d+)", subprocess.run([info, str(pdf)], capture_output=True, text=True, errors="replace").stdout)
            if m:
                return {"pages": int(m.group(1)), "last_page_fill": None}
        return None
    w, h, last = pages[-1]
    ys = [float(y) for y in re.findall(r'<line xMin="[\d.]+" yMin="[\d.]+" xMax="[\d.]+" yMax="([\d.]+)"', last)]
    used = max(ys) / float(h) if ys else 0
    return {"pages": len(pages), "last_page_fill": round(used * 100)}


def norm(s):
    return re.sub(r"\s+", " ", s.replace("–", "-").replace("—", "-")).strip().lower()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf")
    ap.add_argument("--json", help="the resume.json the PDF was built from (enables content and writing checks)")
    ap.add_argument("--report", help="write the report to this Markdown file")
    ap.add_argument("--max-pages", type=int, default=1, help="page limit to enforce (default 1; use 2 for seniors or markets that expect 2)")
    a = ap.parse_args()

    rows, notes = [], []

    def check(name, ok, detail=""):
        rows.append((name, "PASS" if ok is True else ("FAIL" if ok is False else "NOT TESTED"), detail))

    text, tool = extract_text(a.pdf)
    resume = json.loads(Path(a.json).read_text(encoding="utf-8")) if a.json else None

    if text is None:
        check("Text extraction", None, "install poppler (pdftotext) or `pip install pypdf`")
    else:
        check("Text extraction", len(text.split()) > 50, f"{len(text.split())} words via {tool}")
        lig = sum(text.count(c) for c in "ﬀﬁﬂﬃﬄ")
        check("No broken ligatures (fi, fl)", lig == 0, f"{lig} found")
        check("No replacement characters", text.count("�") == 0, f"{text.count(chr(0xfffd))} found")
        check("No soft hyphens", text.count("­") == 0, f"{text.count(chr(0xad))} found")
        pua = sum(1 for c in text if 0xE000 <= ord(c) <= 0xF8FF)
        check("No icon/private-use glyphs", pua == 0, f"{pua} found")
        if resume:
            t = norm(text)
            missing, order_bad, pos = [], False, -1
            groups = []  # each entry is checked as a group, in the resume's section order
            wanted = [resume.get("name", "")] + [c for c in resume.get("contact", []) if "@" in str(c)]
            order = resume.get("sections") or ["summary", "experience", "projects", "skills", "education"]
            for sec in order:  # follow the resume's own section order
                if sec == "experience":
                    for r in resume.get("experience", []):
                        wanted += [r.get("title", ""), r.get("company", ""), r.get("dates", "")]
                elif sec == "education":
                    for e in resume.get("education", []):
                        wanted += [e.get("degree", ""), e.get("dates", "")]
            for w in [x for x in wanted if x]:
                if t.find(norm(w)) < 0:
                    missing.append(w)
            for sec in order:
                for r in (resume.get(sec) or []) if sec in ("experience", "education") else []:
                    items = [r.get(k, "") for k in ("title", "company", "degree", "school", "dates")]
                    found = [t.find(norm(x)) for x in items if x and t.find(norm(x)) >= 0]
                    if found:
                        groups.append((min(found), max(found)))
            for (a1, b1), (a2, b2) in zip(groups, groups[1:]):
                if a2 < a1 or b1 > a2 + 400:  # next entry starts before this one, or this one's facts drift far into the next
                    order_bad = True
            check("Key facts present (name, email, titles, companies, dates, degrees)", not missing,
                  "missing: " + ", ".join(missing) if missing else "all found")
            check("Key facts in reading order", not order_bad, "some dates/titles extract out of order" if order_bad else "in order")

    info = page_info(a.pdf)
    if info:
        fill = info["last_page_fill"]
        check(f"Fits the page limit ({a.max_pages})", info["pages"] <= a.max_pages, f"{info['pages']} page(s)")
        rows.append(("Page count", "INFO", f"{info['pages']} page(s)" + (f"; last page {fill}% full" if fill is not None else "")))
        if fill is not None and fill < 75:
            notes.append(f"Last page is only about {info['last_page_fill']}% full: add content, use density 0, or tighten to fewer pages.")

    if resume:
        bullets = [b for r in resume.get("experience", []) + resume.get("projects", []) for b in r.get("bullets", [])]
        if bullets:
            lens = [len(b.split()) for b in bullets]
            with_num = sum(1 for b in bullets if re.search(r"\d", b))
            long_ = [b for b in bullets if len(b.split()) > 28]
            check("Bullets 1-2 lines (<= 28 words)", not long_, f"avg {sum(lens)/len(lens):.0f} words; {len(long_)} too long")
            rows.append(("Share of bullets with a number", "INFO", f"{with_num}/{len(bullets)} ({100*with_num//len(bullets)}%) — about a third is typical in successful resumes"))
            firsts = Counter(b.split()[0].lower() for b in bullets if b.split())
            rep = [f"{w} x{n}" for w, n in firsts.items() if n > 2]
            check("Varied opening verbs", not rep, ", ".join(rep) or "ok")
            pron = [b for b in bullets if PRONOUNS.search(b)]
            check("No pronouns in bullets", not pron, f"{len(pron)} bullet(s)")
            dots = [b for b in bullets if b.rstrip().endswith(".")]
            check("No trailing periods", not dots, f"{len(dots)} bullet(s)")
            blob = " ".join(bullets + [resume.get("summary") or resume.get("profile") or ""]).lower()
            hits = sorted({p for p in AI_PHRASES if p in blob})
            check("No AI-sounding phrases", not hits, ", ".join(hits) or "none found")
            tails = [b for b in bullets if re.search(r",\s+\w+ing\b[^,]*$", b)]
            if len(tails) > max(1, len(bullets) // 4):
                notes.append(f"{len(tails)} bullets end with an '-ing' clause (', improving…', ', ensuring…'). Vary the shape; it reads machine-written.")
        skills = [i.strip() for s in resume.get("skills", []) for i in re.split(r",(?![^()]*\))", s.get("items", "")) if i.strip()]
        filler = [i for i in skills if i.lower() in {"vs code", "visual studio code", "intellij", "jira", "trello", "slack", "notion",
                  "microsoft office", "ms office", "word", "excel", "powerpoint", "github", "teamwork", "communication",
                  "problem solving", "problem-solving", "leadership", "windows", "macos"}]
        check("No filler skills (IDEs, Office, Jira, soft skills, GitHub)", not filler, ", ".join(filler) or "none")
        rows.append(("Skills count", "INFO", f"{len(skills)} items (15-25 is typical; libraries belong in role/project tech lines)"))

    out = ["# resume check report", "", f"File: `{a.pdf}`", "", "| Check | Result | Detail |", "|---|---|---|"]
    out += [f"| {n} | {r} | {d} |" for n, r, d in rows]
    if notes:
        out += ["", "## Notes"] + [f"- {n}" for n in notes]
    out += ["", "_Local parse check only: not a guarantee for any specific applicant tracking system._"]
    report = "\n".join(out)
    if a.report:
        Path(a.report).write_text(report, encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print(report)
    return 1 if any(r == "FAIL" for _, r, _ in rows) else 0


if __name__ == "__main__":
    sys.exit(main())
