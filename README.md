# r3sume

A resume coach for tech and engineering roles that works with you line by line.

**It doesn't write your resume for you.** You tell it what you did, and it turns your words into strong, rule-checked lines. You approve every line.

Its knowledge base draws on the rules and success stories of [r/EngineeringResumes](https://www.reddit.com/r/EngineeringResumes/) and other hiring guides. The examples and templates are tuned for software roles.

![Classic template](skills/r3sume/assets/previews/classic.png)

*The sample person, companies and contact details are fictional.*

> [!WARNING]
> **Don't trust AI 100%, including this tool.** AI can write generic, polished-sounding text ("slop"), get facts wrong, or make a line worse than the one you wrote. A resume a careful person writes can beat one an AI shaped.
>
> - **Check every line it suggests** before you approve it.
> - **Edit it yourself,** and tell it exactly what to change. You're the final reviewer, not the AI.
> - **Keep only what's true** and what you can explain for two minutes in an interview.

## Why not just let AI write it?

AI-written resumes sound alike, and recruiters skim past them. A line you didn't write is also a line you can't defend in an interview. So r3sume works like a coach:

- **You bring the facts.** It asks the questions, shapes your answers, fixes the grammar and suggests better words.
- **One section at a time.** Each change is shown as before → after, with the rule behind it. Nothing moves on until you say yes.
- **Answers come from the knowledge base first.** It tells you when a rule is from r/EngineeringResumes and when it had to search the web.

## Two ways to use it

**1. You have a resume.** It checks it against the rules, tells you what's wrong and what's already good, then improves it section by section. Keep your own template, or switch to the recommended Classic template.

**2. You don't have a resume yet.** You start from the Classic template, a clean one-page LaTeX layout based on proven designs, and build it section by section.

Both start with the 10 key points of a strong resume, so you know the target before writing.

## What to bring

For each job, internship and project, it asks you to tell it about the work. The more real detail, the better the resume.

- **About you:** target role, main job title, years of experience, country, LinkedIn, GitHub, portfolio, and any older resumes.
- **For every job and internship:**
  - what the product is and who uses it
  - your daily work and how your team works
  - what you built or changed yourself
  - what improved for users or the business
  - how it's measured: analytics dashboards, numbers from your manager, monitoring tools, app-store pages, reviews
  - evidence: GitHub repos, pull requests, live links, certificates
- **For every project:** what it does, the link, the hardest problem and any numbers.

Wrote a line yourself? It starts from your version and doesn't replace it.

## Install

**Claude Code**
```
/plugin marketplace add mohamedmaghraby20/r3sume
/plugin install r3sume@r3sume
```

**Claude.ai / Claude Desktop:** zip the `skills/r3sume` folder and upload it under Settings → Capabilities → Skills.

**Other agents:** copy `skills/r3sume` to wherever your agent loads skills from.

## Use

```
Improve my resume: ./my-resume.pdf
```
```
I don't have a resume yet. Help me build one.
```
```
Tailor my resume to this job: <paste the job post>
```
```
Should I put a summary on my resume?
```

You get a one-page **PDF**, a **Word** file and an **Overleaf-ready LaTeX** file, each resume in its own folder under `my-resumes/`.

## What's inside

```
skills/r3sume/
├── SKILL.md                    the workflows and rules for the AI
├── references/                 the knowledge base
│   ├── rules.md                r/EngineeringResumes rules, with the 10 key points
│   ├── writing.md              bullets, summary, skills, words to avoid
│   ├── success-stories.md      what 19 success-story resumes actually did
│   ├── regional-norms.md       page size, photo and summary by country
│   └── tailoring.md            tailoring to one job, cover letters
├── scripts/                    build the PDF/Word/LaTeX, check the rules, keyword gap
└── assets/                     templates and the resume.json example
```

Requires Python 3.9+. Optional: `pip install python-docx pdfplumber` for Word output and PDF checks, and a LaTeX install (MiKTeX, MacTeX or TeX Live) for one-step PDFs. Without LaTeX, upload the `.tex` to [Overleaf](https://www.overleaf.com).

## Thanks

Thanks to the moderators and members of **[r/EngineeringResumes](https://www.reddit.com/r/EngineeringResumes/)**. The [wiki](https://www.reddit.com/r/EngineeringResumes/wiki/index/), its [checklist](https://www.reddit.com/r/EngineeringResumes/wiki/checklist/) and the success stories people share there are the foundation of this skill. r3sume isn't affiliated with the subreddit.

Also drawn on: [The Tech Resume](https://thetechresume.com/samples/ats-myths-busted), [Stack Overflow's guide to developer resumes](https://stackoverflow.blog/2020/11/25/how-to-write-an-effective-developer-resume-advice-from-a-hiring-manager/), [Nick Singh's resume rules](https://www.nicksingh.com/posts/36-resume-rules-for-software-engineers) and Google's XYZ bullet formula.

## License

MIT
