# Tailoring a resume to one job

Turn the person's resume into a tailored copy for one job post without changing what is true. Tailoring changes what is shown first and how it is phrased. It never adds history.

## Contents
1. Set up the job folder
2. Read the job post
3. Run the keyword gap
4. Decide per missing item
5. Reorder, reword, cut
6. Tailor the summary
7. What never changes
8. Save and hand off
9. Cover letter

## 1. Set up the job folder

- Create `my-resumes/<company>-<role>/` (lowercase, hyphens: `acme-junior-backend`).
- Save the post as `job.md`: full text, the link, the date you read it, location and any salary or visa line.
- Copy their resume's `resume.json` (e.g. `my-resumes/First-Last-Role/resume.json`) to `my-resumes/<company>-<role>/resume.json`. Edit only the copy. The original stays untouched so the next application starts clean, and the user can always compare.
- Optional: research the company (public website, product, engineering blog, stack) and write 5 lines to `company-brief.md`. Public pages only; never log in or contact anyone.

## 2. Read the job post

Split every line of the post into three buckets and write them at the top of `gap.md`.

| Bucket | How to spot it | What it means for the resume |
|---|---|---|
| **Must-have** | "Required", "You have", "Minimum", years of experience, named degree, the first 3–5 bullets of the requirements list, anything repeated in title and body | Must be visible in the top third of the resume and backed by a bullet |
| **Nice-to-have** | "Bonus", "Plus", "Ideally", "Familiarity with", "Exposure to", tools listed after "or similar" | Show if true; never worth a stretch |
| **Boilerplate** | Mission statement, "fast-paced", "team player", "passionate", benefits, equal-opportunity text, generic "strong communication" | Ignore for keywords; it can feed the cover letter tone at most |

Also note:
- **The real job.** Read the "What you'll do" section for the daily work (build UI, own services, write tests, talk to customers). The resume should lead with the closest match to that work.
- **Seniority signals.** "Mentor", "own", "lead" vs "learn", "grow", "with support". Match the level of claims to the level of the role.
- **Knockout items.** Work authorization, location, language, clearance, degree. These are usually asked on the application form, not read from the resume (r/EngineeringResumes wiki, linked ATS explainers). If the user fails one, say so plainly before spending time on tailoring.
- **Explicit asks that are easy to miss.** Junior posts now often ask for good use of AI tools, testing habits, Git and clear communication (in 11 junior EU/EMEA postings: AI tools 5, communication 6, testing 3, Git 3). These are cheap to show if true.

## 3. Run the keyword gap

```
python scripts/keyword_gap.py --job my-resumes/<company>-<role>/job.md --resume my-resumes/<company>-<role>/resume.json
```

It prints **matched** and **missing** keywords. Treat the output as a hint, not a score:
- It matches strings, not meaning. "Built REST endpoints in Express" covers "Node.js API development" even if the word "API" is missing. "PostgreSQL" covers "SQL databases".
- It cannot tell must-haves from boilerplate. "Communication" missing is not a gap worth fixing.
- It ignores where a word sits. A keyword buried in the last line of Skills counts the same as one in the first bullet, but a human sees only the first.

Copy the useful part of the output into `gap.md`, then judge each missing item yourself. No ATS rejects a resume for a low match percentage; humans read it, and recruiters search by keyword later (rules.md §10). So aim for honest coverage of the must-haves, not 100%.

## 4. Decide per missing item

For each missing must-have and important nice-to-have, pick one of three outcomes and log it in `gap.md` with a one-line reason.

**A. Already have it: add or reword.**
Ask the user before assuming. Typical cases:
- The skill is used but named differently ("Postgres" vs "PostgreSQL", "unit tests" vs "Jest"). Use the post's wording if it is accurate.
- The skill was used but never written down. Ask for one concrete example, then add it to an existing bullet or the Skills line.
- Mirror it: anything added to Skills should appear in at least one bullet, and vice versa (r/EngineeringResumes wiki).

**B. Skill to learn (flexible mode only).**
Only if the user wants to claim skills they will learn before the interview (ask once and note it in `about-me.md` as `flexible`; the default is `strict`), and only with their explicit yes per skill.
- Good candidates: close neighbours of what the user already knows (Vue after React, GitLab CI after GitHub Actions, Kotlin after Java).
- Bad candidates: anything the interview would test deeply on day one, or a must-have the whole role rests on.
- Show it modestly: in Skills, or in a small project the user will actually build. Never inside a past job bullet, because that would rewrite history.
- Add an entry to `prep.md`:

```
## Vue 3 (skill to learn, approved 2026-12-15)
Why: listed as must-have; resume now shows it in Skills and the "Tide" project
Plan (1–2 weeks):
- Days 1–3: official tutorial, rebuild one React component in Vue
- Days 4–8: port the Tide project front end, push to GitHub with a README
- Days 9–10: read the company's public Vue code or blog posts, prepare 2 stories
Interview line: "I moved from React to Vue for this project; here's what differed"
```

In `strict` mode, never add a skill to learn. Note it in `prep.md` as "learn later" if the user wants.

**C. Skip.**
Skip when it is boilerplate, a nice-to-have the user doesn't have, or a must-have that can't be bridged honestly. If several must-haves are skipped, tell the user the fit is weak and let them decide whether to apply. Recruiters can often see every application a candidate sends, so scattered applications cost something too (linked hiring-manager post on the r/EngineeringResumes wiki).

## 5. Reorder, reword, cut

Work in this order, smallest change that does the job.

**Reorder**
- Sections: if the post is project-heavy and the user is junior, Projects can move above Experience (rules.md §3).
- Bullets inside each role: the closest match to "What you'll do" goes first. Readers skim the top and left (r/EngineeringResumes wiki).
- Projects: the one using the post's stack goes first.
- Skills: within each line, the post's must-haves first, then the rest by strength.

**Reword**
- Use the post's exact term where it is accurate ("CI/CD" if the post says CI/CD, "TypeScript" not "TS").
- Bring the relevant result forward. If a bullet covers both speed and cost and the post cares about speed, lead with speed.
- Keep the user's own odd nouns and domain details. They make the resume read human (writing.md).
- Never stuff keywords, copy sentences from the post, or bold keywords inside bullets.

**Cut**
- Bullets, projects and skills unrelated to this role, to keep the length target (rules.md §2, regional-norms.md).
- Old or weak items before strong related ones. A shorter, sharper resume beats a complete one.
- Cut from the copy only. The original resume keeps everything.

## 6. Tailor the summary

Only if the resume uses one. Same rules as `writing.md` §1: 2–3 sentences, role + years + core stack, then what they can do. Lead with the 2–3 core skills this job needs that they really have. Never copy the post's sentences or traits, never "who…", no company name. The title line under the name stays the plain role ("Software Engineer"), never a stack list.

## 7. What never changes

In any truth mode, tailoring never touches:
- employers, job titles, dates, degrees, certifications, licenses, awards, publications, references, work authorization
- the facts inside bullets (what was built, by whom, at what scale)
- numbers, except to round or soften them

Retitling a job to match the post ("Software Engineer" to "Frontend Engineer") is a change of title, so it is out. A neutral team or focus line under the real title is fine if true ("Software Engineer, web platform team").

Estimated numbers may be added only in `flexible` mode, only with approval, and only if the user can explain it in an interview (writing.md §2).

## 8. Save and hand off

In `my-resumes/<company>-<role>/`:
- `job.md` (post text and link)
- `company-brief.md` (from research)
- `gap.md`: buckets, the keyword_gap.py output, a decision per item (A/B/C with reason)
- `prep.md`: skills to learn and interview prep notes
- `resume.json`, then build with `scripts/build_resume.py` to `First-Last-Role.tex/.pdf/.docx` (the name the employer sees)
- `cover-letter.md` if wanted (section 9)
- `notes.md`: approvals given, open questions, what changed vs the original

Before handing over, run `lint_rules.py --job job.md --original <original resume PDF>` on the tailored resume and re-run keyword_gap.py to confirm the must-haves now appear. Then show the user a short diff: what moved up, what was reworded, what was cut, and any skills to learn they committed to.

**Approval:** show every change as before → after in the chat and wait for a yes, exactly like the original resume.

## 9. Cover letter

Write one when it's expected (UK, most of the EU, MENA, public sector), for small companies or career changes, or when asked.
- 3 short paragraphs, under 250 words. (1) The role and why this company, with one specific fact from `company-brief.md`. (2) The 2 strongest results from the resume that match the job's must-haves. (3) Availability, location or work permit, and a plain close.
- Same slop list as the resume. No "I am writing to express my interest", no "passionate".
- Draft it in the chat, get approval, then save it to `cover-letter.md` (template: `assets/templates/cover-letter.tex`).
