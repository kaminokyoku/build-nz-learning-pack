# HTML patterns

The template (`assets/pack-template.html`) already contains the full CSS. Copy it to the workspace and add sheets where `<!-- INSERT-NEXT -->` is. Each sheet is one A4 page.

## Worksheet sheet

```html
<section class="sheet" style="--accent:var(--blue);">
  <div class="subj-head">
    <div class="subj-no">Subject 01 · English</div>
    <div class="subj-title">English <span class="chip level">NZC Level 2–3</span></div>
    <div class="subj-sub">Worksheet 1 of 5 · Reading A: Narrative Text &nbsp;|&nbsp; Difficulty: <span class="stars">★</span> / <span class="stars">★★</span></div>
  </div>

  <div class="resbox"><b>Useful resources:</b> Tāhūrangi (tahurangi.education.govt.nz) · The Literacy Place (theliteracyplace.com/resources)</div>

  <h2>Reading A: Passage title</h2>
  <div class="passage">
    <div class="ptitle">Passage title</div>
    Passage text, 120–200 words. Use <i>italic</i> for target vocabulary.
  </div>

  <h2>Questions</h2>
  <ol class="qlist">
    <li><span class="stars">★</span> Literal question.</li>
    <li><span class="stars">★★</span> Inference question.</li>
  </ol>

  <div class="grow"></div>
  <div class="footer"><span>English · Worksheet 1 of 5 · Reading A</span><span>P.2</span></div>
</section>
```

## Accent colours by subject

| Subject | Style |
|---|---|
| English | `style="--accent:var(--blue);"` |
| Mathematics | `style="--accent:var(--green);"` |
| Science | `style="--accent:var(--purple);"` |
| Social Studies | `style="--accent:var(--orange);"` |
| Te Reo Māori | `style="--accent:var(--red);"` |

## Question lists and layouts

```html
<ol class="qlist">
  <li><span class="stars">★</span> Question text with a blank: ________</li>
</ol>

<ol class="qlist tight">...</ol>          <!-- tighter spacing -->
<div class="cols2"><ol class="qlist tight">...</ol></div>  <!-- two columns -->

<p class="smallbox">Pattern box: Kei te + verb + ahau.</p>
<div class="box"></div>                   <!-- 32mm drawing/working box -->

<div class="task">
  <p class="small"><b>1. Predict:</b> I think ...</p>
  <table>...</table>
</div>
```

Tables use a header row with `<th>`; put fixed heights (`style="height:6mm;"`) on empty answer cells.

## Answer-key sheet

```html
<section class="sheet">
  <div class="akah">
    <div class="subj-no" style="color:#334155;">Answer Key · English</div>
    <div class="subj-title">English — Answers &amp; Marking Notes</div>
    <div class="subj-sub">Worksheets 1–5 · Pages 2–6</div>
  </div>

  <div class="answers compact">
    <h3>Worksheet 1 · The Gecko in Room 5</h3>
    <ol class="qlist tight">
      <li>Answer one.</li>
      <li>Answer two.</li>
    </ol>
    <p><b>Writing:</b> answers vary. Sample: ... Check: ...</p>
  </div>

  <div class="grow"></div>
  <div class="footer"><span>Answer Key · English</span><span>P.27</span></div>
</section>
```

`.answers.compact` is 8.1pt and is required to fit a full subject's answers on one page. Never put answer text on a worksheet sheet.

## Cover sheet

```html
<section class="sheet">
  <div class="cover-top">
    <div class="kicker">Learning Pack · Edition 3</div>
    <h1>New Zealand<br>Year 4–5 Learning Pack</h1>
    <p class="sub">Worksheets &amp; Answer Key</p>
    <p class="meta">Year 4 (ages 8–9) · Year 5 (ages 9–10) &nbsp;|&nbsp; Aligned to NZ Curriculum Levels 2–3 &nbsp;|&nbsp; Month Year</p>
  </div>
  <div class="accent-line"></div>
  <p class="small">Short pack description in English only.</p>
  <h2>Contents</h2>
  <table class="toc">...</table>
  <h2>How to use</h2>
  <div class="cards">...</div>
  <h3>Guide to resource tags</h3>
  <div class="legend">...</div>
  <div class="tip">...</div>
  <div class="grow"></div>
  <div class="footer"><span>NZ Year 4–5 Learning Pack · Edition 3</span><span>P.1 · Cover</span></div>
</section>
```

## Appendix (2 pages)

Page 1: resource table (`<table style="font-size:8pt;">`), then 2026 update notes.
Page 2: printing guide, pack checklist, tips for parents/tutors, question bank, copyright.

## Chunked authoring

Writing the whole file in one tool call can exceed output limits. Build in chunks:

1. Write the template with all content up to the first unfinished sheet, ending with `<!-- INSERT-NEXT -->`.
2. For each later chunk, Edit: replace `<!-- INSERT-NEXT -->` with the next sheets **plus** `<!-- INSERT-NEXT -->` again.
3. On the final chunk, remove the marker and close `</body></html>`.
4. Verify there is exactly one `</html>` at the end.

## Fit rules

- One sheet must fit 297mm. Screen height above ~1123px at 96 dpi means the sheet will spill in print; trim 1–3 lines or tighten spacing.
- Never use U+3000 (ideographic space) as a separator; it fails the CJK scan. Use normal spaces.
- Shrink only the answer pages (`.answers.compact`); keep worksheet text at its designed size.
- If an answer key overflows, shorten sample responses before reducing font size further.
- Keep footers consistent: `Subject · Worksheet N of 5 · Topic` + `P.n`.
