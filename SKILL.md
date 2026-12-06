---
name: build-nz-learning-pack
description: Build all-English New Zealand Year 4–5 learning packs as A4 printable HTML and PDF, with five worksheet pages per subject, a separate answer key, question-bank deduplication, NZ curriculum Levels 2–3 content, and automated page-count/CJK/overflow verification. Use when asked to create, extend, or regenerate NZ Year 4/Year 5 worksheets, learning packs, homework packs, or answer keys.
---

# Build NZ Year 4–5 Learning Pack

## Overview

Generate a print-ready learning pack for New Zealand Year 4 and Year 5: cover, 5 worksheet pages per subject (English, Mathematics, Science, Social Studies, Te Reo Māori), a separate answer key, and an appendix. Output is a self-contained A4 HTML file plus a Chrome-rendered PDF. Every question is checked against a persistent question bank before generation.

## Non-negotiables

1. **English only.** No Chinese/CJK characters anywhere in the output. Te reo Māori vocabulary is allowed only as Te Reo Māori subject content.
2. **Questions and answers never share a page.** All answers, samples and marking notes go in the answer key (worksheet pages contain questions only).
3. **Check the question bank first.** No question, passage topic, scenario or data set may repeat an earlier pack.
4. **About 5 pages per subject** (slightly more or fewer is acceptable).
5. **A4 print layout.** Every sheet must fit exactly one page at 297mm.

## Workflow

### 1. Set up the workspace

```bash
SKILL=~/.qoder-cn/skills/build-nz-learning-pack
cp "$SKILL/assets/pack-template.html" ./nz-year4-5-learning-pack-edition3.html
python3 "$SKILL/scripts/check_questions.py" init --bank ./question-bank.json
```

- Read `references/content-plan.md` for the page map and question rules.
- Read `references/nz-resources.md` and verify links before using them.
- Choose the edition number (e.g. 3) and page ranges. Default: 34 pages — cover + 25 worksheets + 6 answer pages + 2 appendix pages.

### 2. Draft and check every question before authoring

Create `/tmp/candidates.json`:

```json
[
  {"prompt": "Full question text ...", "skill": "Reading A: Narrative Text", "level": "2-3"},
  {"prompt": "Another question ...", "skill": "Fractions", "level": "2-3"}
]
```

Check each subject batch:

```bash
python3 "$SKILL/scripts/check_questions.py" check --bank ./question-bank.json \
  --subject English --candidates /tmp/candidates-english.json
```

- Exit code 1 means at least one duplicate. Rewrite those prompts.
- Also review topic overlap manually: a new gecko passage still overlaps the old gecko passage even with different questions.
- Only start authoring after every batch prints `0 duplicate(s)`.

### 3. Author the HTML in chunks

- Follow `references/html-patterns.md`; the template already contains the full CSS.
- Write the cover and first sheets, ending the file with `<!-- INSERT-NEXT -->`.
- For each later chunk, Edit the file: replace `<!-- INSERT-NEXT -->` with the new sheets plus `<!-- INSERT-NEXT -->` again.
- On the final chunk, remove the marker and close `</body></html>`. Check there is exactly one `</html>`.
- Every worksheet sheet needs: subject accent, `.subj-head`, content, `.grow`, and a footer `Subject · Worksheet N of 5 · Topic` + page number.
- Page numbers are manual: update the cover contents, footers and answer-key references whenever the structure changes.
- Do not write answer text on worksheet pages.

### 4. Write the answer key

- One page per subject (Mathematics may take two), using `.akah` + `.answers.compact`.
- Match worksheet numbering exactly, including (a)/(b) sub-parts.
- Writing and investigation answers are samples plus marking notes tied to the success criteria.
- State which answers vary (own pepeha, today's weather, student data).

### 5. Finish the appendix

- Page 1: master resource table (8pt) + dated resource update notes.
- Page 2: printing guide, pack checklist, tips for parents/tutors, question-bank note, copyright.

### 6. Render the PDF

```bash
bash "$SKILL/scripts/render_pdf.sh" ./nz-year4-5-learning-pack-edition3.html
```

### 7. Verify before delivering

```bash
python3 "$SKILL/scripts/verify_pack.py" \
  --html ./nz-year4-5-learning-pack-edition3.html \
  --pdf ./nz-year4-5-learning-pack-edition3.pdf \
  --expected-pages 34
```

- PASS requires: sheet count = PDF pages = expected pages, and 0 CJK characters.
- On FAIL, the script lists sheets above A4 height. Trim 1–3 lines, tighten only the offending page, re-render and re-verify.
- Visual spot-check the cover, two worksheet pages and one answer page with headless screenshots (optional but recommended).

### 8. Record the new questions in the bank

```bash
python3 "$SKILL/scripts/check_questions.py" add --bank ./question-bank.json \
  --subject English --pack-id edition-3 --edition 3 --answer-ref P.27 \
  --pack-file nz-year4-5-learning-pack-edition3.html \
  --pdf nz-year4-5-learning-pack-edition3.pdf \
  --candidates /tmp/approved-english.json
```

Repeat per subject with the correct answer page. Then run:

```bash
python3 "$SKILL/scripts/check_questions.py" stats --bank ./question-bank.json
```

The bank must show 0 duplicates inside itself.

## Question bank details

- Bank file: `question-bank.json` in the workspace, seeded from `assets/question-bank.json` (239 items from editions 1–2).
- Normalisation: lowercase → fold macrons/accents → replace non-alphanumerics with spaces → collapse whitespace.
- ID format: `<EN|MA|SC|SS|TR><edition>-<nn>`, e.g. `EN3-01`.
- Every item stores: id, subject, level, skill, prompt, normalized, answerRef, pack.
- The seed bank is the shared history. Never delete items; only append. Keep `lastUpdated` current (the script handles it).

## Deliverables

- `nz-year4-5-learning-pack-edition<N>.html`
- `nz-year4-5-learning-pack-edition<N>.pdf`
- `question-bank.json` (updated)

## Bundled resources

- `assets/pack-template.html` — A4 print CSS, ready to fill.
- `assets/question-bank.json` — seed bank, 239 items.
- `assets/example-pack.pdf` — 34-page reference produced with this skill.
- `references/content-plan.md` — page map, question rules, answer-key rules.
- `references/html-patterns.md` — sheet, cover, answer-page and appendix snippets.
- `references/nz-resources.md` — verified NZ resource list and 2026 service notes.
- `scripts/check_questions.py` — init/check/add/stats for the bank.
- `scripts/render_pdf.sh` — Chrome headless render.
- `scripts/verify_pack.py` — page count, CJK scan, overflow detection.
