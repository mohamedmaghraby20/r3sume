#!/usr/bin/env python3
"""Compare a job post with a resume and list matched and missing skills/keywords.

Usage:
    python keyword_gap.py --job job.md --resume resume.json [--report gap.md]
    python keyword_gap.py --job job.md --resume My-resume.txt

The result is a hint, not a verdict. It finds known technology and skill terms
(with common aliases, e.g. "JS" = JavaScript, "k8s" = Kubernetes) plus frequent
capitalised terms in the job post that the resume never mentions. Judge each item by
meaning: already have it (reword or add), a skill to learn (flexible mode, with the
user's approval), or skip.
Standard library only.
"""
import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

# canonical name: aliases (lowercase regex fragments)
TERMS = {
    # languages
    "JavaScript": [r"javascript", r"\bjs\b", r"ecmascript", r"es6"], "TypeScript": [r"typescript", r"\bts\b"],
    "Python": [r"python"], "Java": [r"\bjava\b(?!script)"], "Kotlin": [r"kotlin"], "Swift": [r"\bswift\b"],
    "Go": [r"\bgolang\b", r"\bgo\b(?= |,|\)|/)(?=.*(?:language|developer|engineer|backend|services|lang))"],
    "Rust": [r"\brust\b"], "C": [r"\bc\b(?=[ ,/])(?!\+\+|#)"], "C++": [r"c\+\+"], "C#": [r"c#", r"csharp"],
    "Ruby": [r"\bruby\b"], "PHP": [r"\bphp\b"], "Scala": [r"\bscala\b"], "Elixir": [r"elixir"], "Dart": [r"\bdart\b"],
    "SQL": [r"\bsql\b"], "HTML": [r"\bhtml5?\b"], "CSS": [r"\bcss3?\b"], "Bash": [r"\bbash\b", r"shell script"],
    "R": [r"\br\b(?= |,)(?=.*(?:statistic|data|analys))"],
    # frontend
    "React": [r"\breact(\.js|js)?\b(?! native)"], "React Native": [r"react native"], "Next.js": [r"next\.?js"],
    "Vue": [r"\bvue(\.js|js)?\b"], "Nuxt": [r"\bnuxt"], "Angular": [r"\bangular\b"], "Svelte": [r"svelte"],
    "Redux": [r"\bredux\b"], "Zustand": [r"zustand"], "TanStack Query": [r"tanstack", r"react query"],
    "Tailwind CSS": [r"tailwind"], "Sass": [r"\bsass\b", r"\bscss\b"], "Webpack": [r"webpack"], "Vite": [r"\bvite\b"],
    "Storybook": [r"storybook"], "GraphQL": [r"graphql"], "Apollo": [r"\bapollo\b"], "Accessibility": [r"accessibilit", r"\ba11y\b", r"wcag"],
    "Responsive design": [r"responsive"], "Web performance": [r"web vitals", r"web performance", r"lighthouse"],
    # backend
    "Node.js": [r"node(\.js|js)?\b"], "Express": [r"\bexpress(\.js|js)?\b"], "NestJS": [r"nest\.?js"],
    "Django": [r"django"], "Flask": [r"\bflask\b"], "FastAPI": [r"fastapi"], "Spring": [r"\bspring( boot)?\b"],
    ".NET": [r"\.net\b", r"dotnet", r"asp\.net"], "Rails": [r"\brails\b"], "Laravel": [r"laravel"],
    "REST APIs": [r"\brest(ful)?\b"], "gRPC": [r"grpc"], "Microservices": [r"micro-?services"],
    "Event-driven architecture": [r"event[- ]driven"], "WebSockets": [r"websocket"],
    # data
    "PostgreSQL": [r"postgres"], "MySQL": [r"mysql"], "MongoDB": [r"mongo"], "Redis": [r"\bredis\b"],
    "Elasticsearch": [r"elasticsearch", r"opensearch"], "Kafka": [r"kafka"], "RabbitMQ": [r"rabbitmq"],
    "DynamoDB": [r"dynamodb"], "Snowflake": [r"snowflake"], "BigQuery": [r"bigquery"], "Spark": [r"\bspark\b"],
    "Airflow": [r"airflow"], "dbt": [r"\bdbt\b"], "pandas": [r"pandas"], "NumPy": [r"numpy"],
    "PyTorch": [r"pytorch"], "TensorFlow": [r"tensorflow"], "scikit-learn": [r"scikit", r"sklearn"],
    "LLMs": [r"\bllms?\b", r"large language model"], "Machine learning": [r"machine learning", r"\bml\b"],
    # cloud / devops
    "AWS": [r"\baws\b", r"amazon web services"], "Azure": [r"\bazure\b"], "GCP": [r"\bgcp\b", r"google cloud"],
    "Docker": [r"docker", r"container"], "Kubernetes": [r"kubernetes", r"\bk8s\b"], "Terraform": [r"terraform"],
    "CI/CD": [r"ci/cd", r"\bci\b", r"continuous integration", r"continuous delivery", r"continuous deployment"],
    "GitHub Actions": [r"github actions"], "Jenkins": [r"jenkins"], "Linux": [r"linux", r"unix"],
    "Serverless": [r"serverless", r"lambda"], "Observability": [r"observability", r"monitoring", r"prometheus", r"grafana", r"datadog"],
    "Cloudflare": [r"cloudflare"], "Vercel": [r"vercel"], "Firebase": [r"firebase"], "Supabase": [r"supabase"],
    # testing / practice
    "Git": [r"\bgit\b"], "Unit testing": [r"unit test"], "Jest": [r"\bjest\b"], "Vitest": [r"vitest"],
    "Cypress": [r"cypress"], "Playwright": [r"playwright"], "Selenium": [r"selenium"], "TDD": [r"\btdd\b", r"test[- ]driven"],
    "Code review": [r"code review"], "Agile": [r"\bagile\b"], "Scrum": [r"\bscrum\b"], "System design": [r"system design"],
    "Data structures and algorithms": [r"data structures", r"algorithms"], "Security": [r"\bsecurity\b", r"owasp"],
    "AI-assisted development": [r"ai tools", r"copilot", r"\bcursor\b", r"claude", r"chatgpt", r"ai-assisted", r"leverage ai"],
    # mobile
    "iOS": [r"\bios\b"], "Android": [r"android"], "Flutter": [r"flutter"], "Expo": [r"\bexpo\b"], "SwiftUI": [r"swiftui"],
    "Jetpack Compose": [r"jetpack compose"],
    # general
    "Communication": [r"communicat"], "English": [r"\benglish\b"], "Mentoring": [r"mentor"], "Ownership": [r"ownership", r"\bown\b"],
    "Degree in CS or related": [r"bachelor", r"degree", r"computer science"],
}
REQUIRED_HINTS = re.compile(r"(must|required|requirements|you have|you bring|minimum|essential|qualifications)", re.I)
NICE_HINTS = re.compile(r"(nice to have|bonus|plus|preferred|ideally|advantage)", re.I)
STOP = set("""The A An And Or For With You Your We Our Us In On Of To At By From As Is Are Be This That Will Can
About Who What Why How Job Role Team Company Work Working Experience Skills Requirements Responsibilities Benefits
Apply Location Remote Hybrid Full Time Part Salary Equal Opportunity Please Join Help Build Skip Show More Save""".split())


def load_resume_text(path):
    p = Path(path)
    raw = p.read_text(encoding="utf-8", errors="replace")
    if p.suffix.lower() == ".json":
        resume = json.loads(raw)
        def walk(x):
            if isinstance(x, dict):
                return " ".join(walk(v) for v in x.values())
            if isinstance(x, list):
                return " ".join(walk(v) for v in x)
            return str(x)
        return walk({k: v for k, v in resume.items() if k != "meta"})
    return raw


def find_terms(text):
    low = text.lower()
    return {name for name, pats in TERMS.items() if any(re.search(p, low) for p in pats)}


def section_of(job, term):
    """Rough guess: is the term in a 'required' or 'nice to have' part of the post?"""
    low = job.lower()
    for p in TERMS[term]:
        m = re.search(p, low)
        if m:
            before = job[max(0, m.start() - 600):m.start()]
            heads = [(mm.start(), "nice") for mm in NICE_HINTS.finditer(before)] + \
                    [(mm.start(), "required") for mm in REQUIRED_HINTS.finditer(before)]
            return max(heads)[1] if heads else "mentioned"
    return "mentioned"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--job", required=True, help="job post as text/markdown")
    ap.add_argument("--resume", "--resume", dest="resume", required=True, help="resume.json or plain text of the resume")
    ap.add_argument("--report", help="write a Markdown report here (e.g. gap.md)")
    a = ap.parse_args()

    job = Path(a.job).read_text(encoding="utf-8", errors="replace")
    resume = load_resume_text(a.resume)
    in_job, in_resume = find_terms(job), find_terms(resume)
    matched = sorted(in_job & in_resume)
    missing = sorted(in_job - in_resume, key=lambda t: (section_of(job, t) != "required", t))

    caps = Counter(w for w in re.findall(r"\b[A-Z][A-Za-z0-9+#.]{1,}\b", job) if w not in STOP)
    known = {x.lower() for pats in TERMS.values() for x in pats} | {k.lower() for k in TERMS}
    other = [f"{w} ({n})" for w, n in caps.most_common(40)
             if n >= 2 and w.lower() not in resume.lower() and w.lower() not in known][:15]

    out = ["# Keyword gap", "",
           f"Matched ({len(matched)}): " + (", ".join(matched) or "none"), "",
           f"Missing ({len(missing)}):"]
    out += [f"- {t} — {section_of(job, t)}" for t in missing] or ["- none"]
    out += ["", "Other frequent terms in the post that the resume never mentions (check by hand):",
            ", ".join(other) or "none", "",
            "Next: for each missing item decide — already have it (add or reword), skill to learn "
            "(flexible mode, user approves, goes in prep.md), or skip. Never stuff keywords."]
    report = "\n".join(out)
    if a.report:
        Path(a.report).write_text(report, encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
