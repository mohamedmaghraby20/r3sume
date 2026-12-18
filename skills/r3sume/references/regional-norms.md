# Regional norms

Adapt to the **target market** (where the job is), not the user's home country. For a remote job, use the employer's home market; with no employer yet ("remote EU"), use the defaults in §1. When unsure, the plain one-column, 1-page international style works almost everywhere: it got HR calls "almost always" across 6 EU countries in one public success story.

Contents: 1. Defaults · 2. Market table · 3. Photo, DOB and personal data · 4. Grades · 5. Arabic and other RTL resumes · 6. Cover letters

---

## 1. Defaults

- **Paper:** A4 everywhere except US/CA (Letter). Public resumes from engineers in Europe and MENA split 6 A4 / 6 Letter (Letter came from US templates), and nobody commented on it, so don't flag Letter as an error; just export A4 by default.
- **Length:** 1 page under ~7 YoE in every market observed (13/13 success resumes, 9/12 European/MENA resumes). 2 pages for seniors.
- **Summary:** none by default; optional outside US/CA when it is specific (see `writing.md` §1).
- **Spoken languages:** one line for every non-US/CA market (7/12 European/MENA resumes had one). In US/CA, add it only if the job uses the language.
- **Photo / DOB:** no, unless the target market expects it **and** the user wants it.

## 2. Market table

Evidence labels: "(sample)" = seen in the public resumes studied; "(general practice)" = common guidance, not measured here.

| Market | Paper | Length | Summary | Languages line | Photo / DOB | Grades | Cover letter |
|---|---|---|---|---|---|---|---|
| **US** | Letter | 1 page; 2 only senior | Optional ("Summary"), senior/changer | Only if job-relevant | Never (bias rules) | GPA /4.0 if ≥3.5–3.75 | Small companies; often skipped at large ones |
| **Canada** | Letter | 1; 2 senior | Optional | Bilingual EN/FR worth listing | Never | GPA or % | As US |
| **UK / Ireland** | A4 | 1–2 (2 common for experienced, general practice) | Common ("Summary" or "Profile") | Yes if any | No | 1st / 2:1, or GPA for overseas degree | Often requested; short |
| **DACH** | A4 | 1–2 | Common | Yes, CEFR; German level matters | Photo traditional but optional; don't add by default (sample: 0 photos in success resumes) | German 1.0–4.0 (lower is better), state scale | Anschreiben still asked by some, declining |
| **France** | A4 | 1 for juniors | Common, a short title line | Yes | Optional, fading in tech | Mention (Bien, Très bien) or /20 | Lettre de motivation sometimes required |
| **Spain / Portugal / Italy** | A4 | 1–2 | Common | Yes | Photo still seen; optional | 110/110, /10 | Sometimes |
| **Poland / CEE** | A4 | 1–2 | Common | Yes, CEFR | Optional (1 photo in sample, with a no-photo copy for portals) | /5 scale | Rare in tech; GDPR consent clause often expected at the foot (general practice) |
| **Nordics** | A4 | 1–2 | Short, often first person | Yes; local language often required even for English teams (sample) | No | Local scale | Common, short |
| **Netherlands / Belgium** | A4 | 1–2 | Short | Yes | No | /10 | Often |
| **MENA / Gulf** | A4 | 1 at ≤6 YoE in sample, 2 common for experienced (general practice) | Common | Yes (Arabic, English, French) | Expected by some local employers (general practice); 0/12 DOB and 1/12 photo in sample | % or GPA; secondary-school result sometimes listed | Sometimes; email body often serves |
| **Egypt / Levant** | A4 | 1–2 | Common | Yes | Usually omitted in tech resumes studied | GPA or grade (Very Good, Excellent), graduation project | Rare |
| **India** | A4 | 1 fresher, 2 experienced | Common | Optional | Rare in tech; DOB fading | CGPA /10 or %; campus cut-offs | Rare |
| **AU / NZ** | A4 | 2–3 accepted locally; 1–2 for tech | Common ("Summary" or "Profile") | If relevant | No | WAM/GPA /7 | Common |
| **Singapore** | A4 | 1–2 | Common | Yes | Fading; omit unless asked | GPA /5 or honours class | Sometimes |

Also in the European/MENA sample, not in the US one: Certifications, Publications, Open Source/Talks sections; tech-stack lines per role; local grade scales kept as is. Add these when they are real.

## 3. Photo, DOB and personal data

- In the sample, photos and DOB were rare even where they are said to be "expected": photo 1/12, DOB 0/12, marital status 0/12, visa type 0/12 among engineers in Europe and MENA (including two employed in the Gulf). Removing a photo and personal-data table preceded interviews in one European success story.
- **So:** don't add by default. If the user wants a photo or DOB for a specific employer that expects it, make a second variant and keep the clean one for portals.
- **Never** include religion, marital status, children, health, national ID numbers or full street address unless legally required for that application.
- **Work authorization:** a short line helps when the name or location raises a sponsorship question ("EU Citizen", "Right to work in the UK"). 2/12 European resumes had one. Never invented.
- **Location:** city and country. For relocation, "Cairo, Egypt (relocating to Berlin, May 2027)" or "Open to relocation" is clearer than hiding it.
- **Phone:** with country code outside the US.

## 4. Grades

- Keep the local scale and state it: "GPA 3.4/4.0", "CGPA 8.2/10", "110/110", "Very Good (82%)". Don't convert unless the job asks; a wrong conversion is worse than none.
- Include when it is strong for that system or the employer screens on it (India campus hiring, some MENA and German employers). Drop it once experience speaks for itself.

## 5. Arabic and other RTL resumes

- Write an Arabic (or other RTL) resume for human readers: local government, family businesses, roles that ask for it.
- **Always also produce an English copy for application portals.** Arabic text often extracts from PDFs in broken order or as presentation forms; a portal may store garbled text (tested here with a XeLaTeX build: Latin runs extracted fine, Arabic did not).
- Keep Latin items (emails, URLs, tech names, dates) left-to-right inside the Arabic document.
- Same rules otherwise: one column, no icons, consistent dates (choose Western or Arabic-Indic digits and stick to it).

## 6. Cover letters

Short rule (details in `tailoring.md` §9): expected or common in the UK, much of the EU, AU/NZ and public sector anywhere; worth it at small companies and for career changers; often skipped at large US tech companies (a "coin toss" per a wiki-linked hiring manager). If the portal has an optional field and the role matters, write one.
