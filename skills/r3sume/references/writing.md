# How to write each part

Sources: r/EngineeringResumes wiki (bullets, sample bullet points), Google's XYZ formula, Resume Worded summary examples, "Why AI is making resumes worse" (aicl.ghost.io), and real software-engineer resumes.

## 1. Summary

**Purpose:** say who this person is as a professional. It is not a skills list and not a copy of the bullets.

- **2–3 sentences, 25–45 words.** Write it last.
- Sentence 1: **role + years + kind of work**, with the **core languages/stack only** (TypeScript, React, Node.js, PostgreSQL; Python with TensorFlow for ML).
- Sentence 2: **what they can do**, judged from the whole resume: turn product requirements and UI designs into production features, build and integrate APIs, improve performance, debug, review code.
- **Never** in a summary: libraries or services (React Router, Redux, Zustand, Axios, Figma, Supabase), project names, single wins (hackathon place), team sizes, durations, "junior", "graduate", "entry-level", personality ("passionate", "quick learner", "likes learning").
- **Never** the "who" construction: "Engineer **who** turns…", "Developer **who** builds…". Use "Experienced in…", "Skilled in…", or a plain second sentence.
- Their role title is what they're applying as ("Software Engineer"), not a smaller label.
- If they already have a summary: keep what's true and strong, cut the filler, and don't make it thinner.

**Good (approved by a real user):**
> Software Engineer with 2+ years of hands-on experience building web and mobile applications. Experienced in full-stack development using TypeScript, React, Node.js, REST APIs and PostgreSQL, with practical skills in debugging, performance optimization and code review.

**Bad, and why:**
- "Full-stack engineer who turns product requirements into fast, reliable web apps from the interface users see to the services behind them. Cares about clean code and ships often." → "who", vague poetry, personality claims.
- "Frontend developer skilled in React, React Router, Redux, Tailwind, Figma and Supabase." → a tool list, not a person.
- "Motivated graduate seeking an opportunity to leverage my skills." → level label, objective, buzzword.

No summary for US/CA juniors unless they want one.

**Title line under the name:** the plain role only, e.g. "Software Engineer". Never a stack list after it ("Full-Stack Software Engineer | React, TypeScript, Node.js…" looks unprofessional and repeats the summary). No level labels.

## 2. Experience bullets: result first

**The one rule:** each bullet answers *what got better, for whom, and how*. Not *what tasks I did*.

**Formula (Google XYZ):** `Accomplished [X result] as measured by [Y number] by doing [Z work]`.
Start with a verb, put the result and metric early, and keep the how short.

| Task list (fails) | Result first |
|---|---|
| Built 3 team features and wrote 4 tests | Shipped team management features that let club admins run rosters and invites in-app, cutting manual coordination for ~200 users |
| Opened 20 PRs in 2 weeks | (cut: activity, not impact) |
| Developed the booking screen using React Native | Increased completed bookings by ~20% by redesigning the booking flow in React Native into 3 short steps |
| Worked on API performance | Reduced API response time from 900 ms to 250 ms by adding Redis caching and fixing N+1 queries |
| Converted Figma designs into components | Turned product designs into a shared React component library, speeding up new screen delivery across 4 apps |
| Responsible for testing | Cut production regressions by adding Playwright end-to-end tests to CI for checkout and login |

Rules:
- **Impact over activity.** Users, speed, reliability, revenue, time saved, errors reduced, adoption. A count of PRs, features, tests or tickets on its own is activity: pair it with a result or the practice it shows ("Shipped 15+ features…, contributing to a 30% rise in weekly users"), or cut it.
- **A context bullet first is fine** for an unknown product: what it is, the stack and the scale it serves ("Contribute to a cross-platform booking app in React Native and Firebase, serving 10,000+ patients"). Scale you didn't cause is context, not your result; say so if asked.
- **Numbers:** about a third to a half of the bullets should carry one. Credible kinds: before → after ("900 ms → 250 ms"), percentages with a base, users or scale ("~200 users", "4 apps"), time saved. No number? Write the concrete outcome ("used daily by the support team").
- **Estimated numbers** only with the person's yes, and only if they can defend them in an interview. Prefer modest and round, with "~".
- **No durations or team sizes as filler:** "in 2 weeks", "in an 8-engineer team". Include a team only if leadership is the point ("Led 3 engineers to…").
- **Length and count:** see `rules.md` §5. Order: a context bullet (if any) first, then the strongest results.
- **A metric that moved after a release** may have other causes. Use "contributing to" unless they know it was theirs alone, and prepare them for "how do you know?".
- A short company context line is fine for unknown employers: "Training company where engineers ship real products in teams."
- Projects: the same result-first rule. Say what it does, for whom, and the hardest technical part, plus traction (users, stars, deployed).

## 3. Skills

- 3–4 lines: `Languages:`, `Frontend:`/`Backend:` or `Frameworks:`, `Tools & Cloud:` (names may vary).
- Main stack first. What the target jobs ask for, if they really have it.
- Libraries go in project tech lines, unless they're major (React, pandas, PyTorch).
- Skills they're learning (flexible mode): only with their yes, and only if they'll learn it before the interview.

## 4. Slop list (check the WHOLE draft before showing it)

Delete or rewrite on sight:
- **Words:** passionate, results-driven, proven track record, dynamic, detail-oriented, cutting-edge, seamless, robust, comprehensive, innovative, pivotal, leverage, utilize, spearhead, orchestrate, foster, empower, synergy, fast-paced, "throughout the software development lifecycle", "high-quality solutions", "cross-functional teams" (as filler).
- **Shapes:**
  - "who + verb" summaries
  - ", ensuring / enhancing / enabling …" tails without a result
  - every bullet the same length and shape
  - verb chains ("designs, builds, tests and deploys")
  - social-media connectors: "plus …", "+" between ideas, "&", "w/"
  - "so (that) X could …" purpose tails: say how it was done instead ("directing AI agents through specs", not "writing specs so AI agents implemented…")
- **Numbers:** the same % reused, 30/40/50% everywhere, 99.9% uptime nobody measured, team results claimed as personal ones.
- **Filler:** team size, durations, PR counts, "various", "successfully", "multiple".

Then run the **swap test** on every line: could it sit unchanged on a stranger's resume? If yes, add the specific result, user or number.
