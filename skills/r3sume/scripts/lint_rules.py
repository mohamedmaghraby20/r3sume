#!/usr/bin/env python3
"""Strict r/EngineeringResumes rule check on the text of a resume (PDF, .txt or .md).

Usage:
    python lint_rules.py resume.pdf [--job job.md] [--market us|eu|mena|uk] [--years N]

Reads the resume the way a parser does (plain text), then checks the wiki rules that can be
checked from text: section names, summary/objective, contact line, dates, bullets (verbs,
pronouns, periods, length, numbers, & and /), skills (pipes, slash-combos, filler, official
names, mirrored in bullets), education (coursework, GPA, date ranges) and, with --job,
which of the job's hard keywords are missing.

Every FAIL is a wiki rule broken. Exit code 1 if any FAIL. Score = passed / checked.
Standard library only (pdftotext or pypdf for PDFs).
"""
import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

WEAK_VERBS = {"aided", "assisted", "coded", "collaborated", "communicated", "executed", "helped", "participated",
              "programmed", "ran", "used", "utilized", "worked", "responsible", "involved", "tasked", "handled",
              "delivered", "contributed", "supported"}
BUZZ = ["spearhead", "orchestrat", "leverag", "enhanc", "foster", "crafted", "elevat", "honed", "pioneer",
        "revolutioniz", "transform", "utiliz", "synerg", "seamless", "robust", "cutting-edge", "passionate",
        "hardworking", "hard-working", "dynamic", "results-driven", "detail-oriented", "team player", "fast-paced",
        "successfully", "excellent", "innovative", "expert", "meticulous", "strategically", "various",
        "throughout the software development lifecycle", "across the software development lifecycle"]
FILLER_SKILLS = {"github", "gitlab", "bitbucket", "vs code", "visual studio code", "intellij", "jira", "trello", "slack",
                 "notion", "microsoft office", "ms office", "word", "excel", "powerpoint", "teamwork", "communication",
                 "problem solving", "problem-solving", "leadership", "windows", "macos", "linux os",
                 "software development life cycle (sdlc)", "sdlc", "testing & debugging", "testing and debugging",
                 "oop", "data structures", "algorithms", "agile", "scrum"}
BAD_NAMES = {"react.js": "React", "reactjs": "React", "express.js": "Express", "golang": "Go", "nodejs": "Node.js",
             "node": "Node.js", "javascript es6": "JavaScript", "js": "JavaScript", "ts": "TypeScript",
             "postgres": "PostgreSQL", "mongo": "MongoDB", "next": "Next.js", "nextjs": "Next.js"}
BAD_HEADINGS = {"professional experience": "Experience", "work history": "Experience", "employment history": "Experience",
                "technical skills": "Skills", "core competencies": "Skills", "personal projects": "Projects",
                "academic projects": "Projects", "selected projects": "Projects", "relevant coursework": "(remove)",
                "objective": "(remove)", "career objective": "(remove)", "professional summary": "Summary / none",
                "references": "(remove)"}
HEADINGS = ["summary", "profile", "objective", "experience", "work experience", "projects", "skills", "education",
            "languages", "certifications"] + list(BAD_HEADINGS)
MONTH = r"(Jan|Feb|Mar|Apr|May|June?|July?|Aug|Sept?|Oct|Nov|Dec)[a-z]*\.?"
GLYPH_BULLET = re.compile(r"^\s*[•●▪◦\-*–]\s+\S")
IRREGULAR_PAST = {"built", "led", "cut", "kept", "made", "ran", "wrote", "let", "gave", "taught", "set", "won",
                  "drove", "grew", "took", "sent", "held", "put", "found", "brought", "shipped", "rebuilt", "split",
                  "began", "chose", "shot", "spent", "sold", "got", "helped", "worked", "spoke", "met"}


def verb_start(ln):
    """Bullet line without a glyph (some PDFs draw bullets as shapes): starts with a capitalised past-tense verb."""
    w = ln.strip().split()
    if not w or not w[0][:1].isupper():
        return False
    v = w[0].lower().strip(",")
    return v in IRREGULAR_PAST or (v.endswith("ed") and len(v) > 4)


def read_text(path):
    p = Path(path)
    if p.suffix.lower() != ".pdf":
        return p.read_text(encoding="utf-8", errors="replace"), None
    exe = shutil.which("pdftotext")
    if exe:
        txt = subprocess.run([exe, "-enc", "UTF-8", "-layout", str(p), "-"], capture_output=True).stdout.decode("utf-8", "replace")
        info = shutil.which("pdfinfo")
        pages = None
        if info:
            m = re.search(r"Pages:\s+(\d+)", subprocess.run([info, str(p)], capture_output=True, text=True, errors="replace").stdout)
            pages = int(m.group(1)) if m else None
        return txt, pages
    from pypdf import PdfReader
    r = PdfReader(str(p))
    return "\n".join(pg.extract_text() or "" for pg in r.pages), len(r.pages)


def split_sections(lines):
    secs, cur = {"_header": []}, "_header"
    for ln in lines:
        key = re.sub(r"[^a-z &]", "", ln.strip().lower()).strip()
        if key in HEADINGS and len(ln.strip()) < 30:
            cur = key
            secs.setdefault(cur, [])
            continue
        secs[cur].append(ln)
    return secs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("resume", help="the resume to check (.pdf, .txt or .md)")
    ap.add_argument("--job", help="job post (text/markdown) to check hard keywords against")
    ap.add_argument("--market", default="eu", help="us | eu | uk | mena (summary and languages rules)")
    ap.add_argument("--years", type=float, default=2, help="years of experience (summary, pages)")
    ap.add_argument("--original", help="the person's original resume (.txt/.pdf): flags numbers and tools that are not in it")
    ap.add_argument("--quiet", action="store_true", help="only print the score line")
    a = ap.parse_args()

    text, pages = read_text(a.resume)
    lines = [l.rstrip() for l in text.splitlines() if l.strip()]
    secs = split_sections(lines)
    rows = []

    def check(rule, ok, detail=""):
        rows.append((rule, "PASS" if ok else "FAIL", detail))

    # --- sections
    bad = [f"{h.title()} -> {BAD_HEADINGS[h]}" for h in secs if h in BAD_HEADINGS]
    check("Section names: Experience / Projects / Skills / Education (W 3)", not bad, "; ".join(bad) or "ok")
    has_summary = any(h in secs for h in ("summary", "profile", "professional summary", "objective", "career objective"))
    summary_ok = (not has_summary) or (a.years >= 7) or (a.market != "us" and "objective" not in secs)
    check("No summary/objective for juniors unless market expects one (W 4.1)", summary_ok,
          "has summary" if has_summary else "none")
    if has_summary:
        stext = " ".join(secs.get("summary", []) + secs.get("profile", []) + secs.get("professional summary", []))
        sk_items = {i.strip().lower() for i in re.split(r"[,|;()]", " ".join(secs.get("skills", []) + secs.get("technical skills", [])))
                    if 1 < len(i.strip()) < 30}
        sk_items = {re.sub(r"^[a-z /&]+:\s*", "", i) for i in sk_items}
        stack = [i for i in sk_items if i and re.search(rf"(?<![\w.]){re.escape(i)}(?![\w])", stext, re.I)]
        check("Summary is 2-3 lines and names only the main stack (no tool lists)", len(stext.split()) <= 50 and len(stack) <= 5,
              f"{len(stext.split())} words, {len(stack)} tech names")
    # --- AI tells: personality claims and vague outcomes (generic, unprovable)
    stext_all = " ".join(secs.get("summary", []) + secs.get("profile", []) + secs.get("professional summary", []))
    writing = stext_all + " " + " ".join(l for l in lines if re.match(r"^\s*[•●▪◦\-*–]\s+\S", l))
    traits = sorted({m.group(0).lower() for m in re.finditer(
        r"\b(likes?|loves?|enjoys?|passionate|eager|motivated|curious|ambitious|self-starter|quick learner|"
        r"learns? (unfamiliar |new )?\w* ?quickly|fast learner|team player|detail-oriented|hard-?working|"
        r"explain\w* [\w ]{0,20}clearly|strong communication|go-getter|(?<![-\w])driven)\b", writing, re.I)})
    check("No personality claims (likes, passionate, quick learner): show it in a bullet instead", not traits,
          ", ".join(traits))
    templ = sorted({m.group(0) for m in re.finditer(
        r"\b(engineer|developer|professional|leader|specialist|manager|designer|analyst)\s+(who|with a (proven )?"
        r"track record|with (a )?passion|dedicated to|committed to|known for)\b|\b(I help|helping)\s+\w+|"
        r"\bwith \d+\+? years of experience in\b", stext_all, re.I)})
    check("Summary avoids template patterns ('Engineer who…', 'I help…', 'with a track record')", not templ,
          ", ".join(templ))
    vague = re.findall(r"\b(improv|enhanc|optimiz|boost|streamlin)\w*\s+(the\s+)?(application\s+|overall\s+|load\s+)?"
                       r"(performance|reliability|user experience|efficiency|quality|scalability|productivity)\b"
                       r"(?![^.\n]{0,60}(\d|\bby\b|\bfrom\b|\bwith\b|\bthrough\b|\busing\b|\bvia\b))", writing, re.I)
    check("No vague outcomes ('improved performance') without a number or a what/by-how-much", not vague,
          f"{len(vague)} found")

    order = [h for h in secs if h in ("experience", "work experience", "professional experience", "education")]
    if a.years >= 1 and len(order) == 2:
        check("Education after Experience once you have a job (W 3)", order[0] != "education", " > ".join(order))

    # --- contact line (first 4 lines)
    head = " ".join(lines[:4])
    labels = re.findall(r"\b(Email|Phone|Mobile|Tel|LinkedIn|GitHub|Portfolio|Website)\s*:", head, re.I)
    masked = [w for w in ("LinkedIn", "GitHub") if re.search(rf"(^|[|•·,]\s*){w}\s*($|[|•·,])", head)]
    check("Contact: no labels, links shown as linkedin.com/in/x (W 11.7, 1.15)", not labels and not masked,
          ", ".join(labels + [f"masked '{m}'" for m in masked]) or "ok")
    check("Contact: no https:// or www. (W 1.15)", not re.search(r"https?://|www\.", head), "")
    # contact lines: after the name, before the first heading; skip a plain title line ("Software Engineer")
    contact_lines = []
    for ln in lines[1:5]:
        if ln.strip().lower() in HEADINGS:
            break
        if re.search(r"[@|•·]|\d|\.com|\.org|\.io|/", ln):
            contact_lines.append(ln)
    items = [x for x in re.split(r"\s*[|•·]\s*|\s{3,}", " ".join(contact_lines)) if x.strip()]
    check("Contact: 4-5 items max (CL 2)", len(items) <= 5, f"{len(items)} items")

    # --- dates
    rng = re.findall(rf"{MONTH}\s+\d{{4}}\s*(-|–|—|to)\s*({MONTH}\s+\d{{4}}|Present|Current|Now|now|present)", text)
    hyph = [r for r in rng if r[1] in ("-", "—", "to")]
    check("Date ranges use an en dash with spaces (W 1.13)", not hyph, f"{len(hyph)} with hyphen/'to'")
    check("'Present', not Current/Now (W 1.11)", not re.search(r"(–|-|to)\s*(Current|Now|now|Ongoing)\b", text), "")
    check("No numeric months like 09/2023 (W 1.11)", not re.search(r"\b\d{1,2}/\d{4}\b", text), "")

    # --- bullets
    bl = [re.sub(r"^[\s•●▪◦\-*–]+", "", l).strip() for l in lines if re.match(r"^\s*[•●▪◦\-*–]\s+\S", l)]
    if not bl:  # bullets drawn as shapes: fall back to verb-led lines in Experience and Projects
        body_lines = secs.get("experience", []) + secs.get("work experience", []) + secs.get("projects", [])
        bl = [l.strip() for l in body_lines if verb_start(l)]
    # join PDF wrap-continuations: a line that is indented and not a bullet after a bullet
    if bl:
        first = [b.split()[0].lower().strip(",") for b in bl if b.split()]
        weak = sorted({w for w in first if w in WEAK_VERBS})
        check("Bullets start with a strong past-tense verb (W 5.3)", not weak, ", ".join(weak) or "ok")
        lowblob = " ".join(bl).lower()
        buzz = sorted({w for w in BUZZ if w in lowblob})
        check("No buzzwords or adjective padding (W 5.3)", not buzz, ", ".join(buzz) or "none")
        check("No pronouns (W 5.3)", not re.search(r"\b(I|me|my|we|our)\b", " ".join(bl)), "")
        dots = [b for b in bl if b.endswith(".")]
        check("No trailing periods (W 5.3)", not dots, f"{len(dots)} bullets")
        amp = [b for b in bl if "&" in b or re.search(r"\w/\w", b)]
        check("No & or / in bullets (W 5.3)", not amp, f"{len(amp)} bullets")
        nums = sum(1 for b in bl if re.search(r"\d", b))
        check("About a third of bullets have a number (W 5.5)", nums * 3 >= len(bl), f"{nums}/{len(bl)}")
    # --- bullets per role (counted between date lines in Experience; projects between title lines)
    exp_lines = secs.get("experience", []) + secs.get("work experience", []) + secs.get("professional experience", [])
    date_re = re.compile(rf"({MONTH}\s+\d{{4}})\s*[–-]\s*({MONTH}\s+\d{{4}}|Present)")
    roles, cur = [], None
    glyphs = any(GLYPH_BULLET.match(x) for x in exp_lines)
    for ln in exp_lines:
        m = date_re.search(ln)
        if m:
            cur = {"dates": m, "n": 0}
            roles.append(cur)
        elif cur is not None and (GLYPH_BULLET.match(ln) or (not glyphs and verb_start(ln))):
            cur["n"] += 1
    if roles:
        import datetime as _dt
        def _ym(sv):
            if sv.lower() == "present":
                t = _dt.date.today(); return t.year * 12 + t.month
            mm = re.match(r"([A-Za-z]{3})[a-z]*\.?\s+(\d{4})", sv)
            mon = ["jan","feb","mar","apr","may","jun","jul","aug","sep","oct","nov","dec"].index(mm.group(1).lower()) + 1
            return int(mm.group(2)) * 12 + mon
        over = []
        for i, r in enumerate(roles):
            if a.years < 1:
                cap = 3
            elif a.years < 7:
                cap = 6 if i == 0 else 3
            else:
                cap = 8 if i == 0 else (4 if i == 1 else 2)
            try:
                months = _ym(r["dates"].group(3)) - _ym(r["dates"].group(1))
            except Exception:
                months = 99
            if months < 6:
                cap = min(cap, 4)
            if r["n"] > cap:
                over.append(f"role {i + 1}: {r['n']} bullets (max {cap}{', under 6 months' if months < 6 else ''})")
        check("Bullets per role fit the level and tenure (WR 1)", not over, "; ".join(over) or ", ".join(str(r["n"]) for r in roles))
    # --- projects
    proj = secs.get("projects", []) + secs.get("personal projects", [])
    lbl = [l.strip() for l in proj if re.search(r"graduation project|personal project|group project|academic project", l, re.I)]
    check("No 'Project' labels in project titles (W 7.2)", not lbl, "; ".join(lbl)[:120] or "ok")

    # --- skills
    sk = " ".join(secs.get("skills", []) + secs.get("technical skills", []))
    if sk:
        check("Skills separated by commas, not pipes (W 6.5)", "|" not in sk, "")
        items = [i.strip(" .") for i in re.split(r",|\||\n|;", re.sub(r"^[A-Za-z &]+:", "", sk)) if i.strip()]
        items = [re.sub(r"^[A-Za-z ]+:\s*", "", i) for i in items]
        slash = [i for i in items if re.search(r"\w/\w", i) and "CI/CD" not in i]
        check("No slash-combos like C/C++ or JS/TS (W 6.6)", not slash, ", ".join(slash))
        filler = [i for i in items if i.lower() in FILLER_SKILLS]
        check("No filler skills: GitHub, IDEs, Office, soft skills, SDLC (W 6.10)", not filler, ", ".join(filler))
        names = [f"{i} -> {BAD_NAMES[i.lower()]}" for i in items if i.lower() in BAD_NAMES]
        check("Official names: React, Express, Go (TY)", not names, ", ".join(names))
        skill_lines = [l for l in secs.get("skills", []) + secs.get("technical skills", []) if l.strip()]
        check("Skills in 3-4 grouped lines (W 6.2)", len(skill_lines) <= 4 and (len(skill_lines) > 1 or len(items) < 10),
              f"{len(skill_lines)} line(s), {len(items)} items")
        body = " ".join(secs.get("experience", []) + secs.get("work experience", []) + secs.get("projects", [])).lower()
        unmirrored = [i for i in items if i.lower() not in FILLER_SKILLS and len(i) > 1
                      and re.sub(r"\.js$", "", i.lower()) not in body]
        check("Skills also appear in bullets/stack lines (W 6.9)", len(unmirrored) <= max(2, len(items) // 4),
              ", ".join(unmirrored[:8]))

    # --- education
    edu = " ".join(secs.get("education", []))
    if edu:
        check("No coursework (W 8.2)", not re.search(r"coursework|courses:|key modules", edu, re.I), "")
        g = re.search(r"GPA[:\s]*([\d.]+)\s*/\s*4", edu)
        check("GPA only if >= 3.75 (W 8.4)", not g or float(g.group(1)) >= 3.75, f"GPA {g.group(1)}" if g else "none")
        check("Degree spelled 'Bachelor of Science', no '(B.S.)' (W 8.5)", not re.search(r"\(B\.?S\.?c?\)|BSc\b|B\.S\.", edu), "")

    # --- length
    if pages:
        limit = 1 if a.years < 7 else 2
        check(f"Length: {limit} page(s) at {a.years:g} years (W 2.1)", pages <= limit, f"{pages} page(s)")

    # --- job keywords
    if a.job:
        jt = Path(a.job).read_text(encoding="utf-8", errors="replace")
        vocab = ["JavaScript", "TypeScript", "React", "Next.js", "Node.js", "HTML", "CSS", "REST", "GraphQL", "SQL",
                 "PostgreSQL", "MongoDB", "Redis", "Docker", "Kubernetes", "AWS", "GCP", "Azure", "Python", "Java", "Ruby",
                 "Go", "Scala", "Kotlin", "Swift", "Git", "CI/CD", "Jest", "Playwright", "Cypress", "testing",
                 "accessibility", "performance", "API", "Vue", "Angular", "Tailwind", "Redux", "web scraping",
                 "distributed systems", "AI", "design systems", "user experience"]
        want = [k for k in vocab if re.search(rf"(?<![\w.]){re.escape(k)}(?![\w])", jt, re.I)]
        have = [k for k in want if re.search(rf"(?<![\w.]){re.escape(k)}(?![\w])", text, re.I)]
        miss = [k for k in want if k not in have]
        rows.append((f"Job keywords present ({len(have)}/{len(want)})", "INFO", "missing: " + ", ".join(miss) if miss else "all"))
        # copied phrasing: any 4-word run shared by the resume's own sentences and the job post
        stop = {"and", "the", "a", "an", "of", "to", "in", "for", "with", "on", "or", "as", "at", "by", "your", "you", "our", "we", "is", "are"}
        def grams(s):
            w = re.findall(r"[a-z]+", s.lower())
            return {" ".join(w[i:i + 4]) for i in range(len(w) - 3) if len(set(w[i:i + 4]) - stop) >= 3}
        copied = sorted(grams(writing) & grams(jt))
        check("No phrases copied from the job post (keyword stuffing reads fake)", not copied, "; ".join(copied[:5]))

    if a.original:
        orig, _ = read_text(a.original)
        on = set(re.findall(r"\d+(?:\.\d+)?%?", orig))
        new_nums = sorted({n for n in re.findall(r"\d+(?:\.\d+)?%?", writing) if n not in on})
        check("No numbers that are not in the original (invented metrics)", not new_nums, ", ".join(new_nums))
        tools = ["JavaScript", "TypeScript", "React", "Next.js", "Node.js", "Express", "SQL", "PostgreSQL", "MongoDB",
                 "Redis", "Docker", "Kubernetes", "AWS", "GCP", "Azure", "Python", "Java", "Ruby", "Go", "Scala",
                 "GraphQL", "Jest", "Playwright", "Cypress", "Tailwind", "Redux", "Vue", "Angular", "Kafka", "Terraform"]
        new_tools = [t for t in tools if re.search(rf"(?<![\w.]){re.escape(t)}(?![\w])", text)
                     and not re.search(rf"(?<![\w.]){re.escape(t)}(?![\w])", orig)]
        check("No tools or skills that are not in the original (added without the person's yes)", not new_tools,
              ", ".join(new_tools))

    checked = [r for r in rows if r[1] in ("PASS", "FAIL")]
    passed = sum(1 for r in checked if r[1] == "PASS")
    sys.stdout.reconfigure(encoding="utf-8")
    if not a.quiet:
        for r in rows:
            print(f"{r[1]:5} {r[0]}" + (f"  — {r[2]}" if r[2] and r[1] != "PASS" else ""))
    print(f"\nSCORE {passed}/{len(checked)} wiki rules passed ({round(100 * passed / max(1, len(checked)))}%)")
    return 1 if passed < len(checked) else 0


if __name__ == "__main__":
    sys.exit(main())
