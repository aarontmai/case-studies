# Figma Design Spec — The On-Shelf Problem (Case Study Prototype)

*Everything needed to rebuild the case study page as a native Figma
wireframe: tokens first, then text styles, then components, then the
section-by-section assembly map. Build in that order — styles →
components → pages — and the file stays clean.*

---

## 1. Color tokens

Create these as Figma **color styles**, named by role (never use raw
hex in frames — always apply the style).

### Brand (DoorDash palette, as shipped on the page)

| Style name | Hex | Used for |
|---|---|---|
| `Brand/Primary` | #EB1700 | Primary accent: hero rule, section pills, key highlights, active states |
| `Brand/Bright` | #FF3008 | Accent on dark surfaces only: the policy slider, markers on the black explorer panel |
| `Brand/Deep` | #C21300 | Small red text and links on light backgrounds (contrast-safe) |
| `Brand/OnDark` | #FF5C4D | Primary red in dark mode |
| `Brand/OnDarkSoft` | #FF8A7A | Secondary red text in dark mode |

### Neutrals — light mode (warm)

| Style name | Hex | Used for |
|---|---|---|
| `Ink/Primary` | #191919 | Headings, body text, the explorer panel background |
| `Ink/Secondary` | #494949 | Secondary text, captions |
| `Ink/Muted` | #767676 | Meta text, axis labels, footnotes |
| `Surface/Page` | #FFFFFF | Page background |
| `Surface/Warm` | #FAF6F3 | Alternate section background, hero wash |
| `Surface/Card` | #FFFFFF | Cards (with border) |
| `Surface/Muted` | #F3EDE9 | Chips, table stripes, code/stat wells |
| `Line/Default` | #E7DDD7 | Card borders, rules, table lines |
| `Line/Strong` | #CFC2BA | Emphasis borders, chart axes |

### Neutrals — dark mode (warm charcoal)

| Style name | Hex | Used for |
|---|---|---|
| `Dark/Page` | #1E1A18 | Page background |
| `Dark/Card` | #2A2421 | Cards |
| `Dark/Muted` | #3A332E | Chips, wells |
| `Dark/Ink` | #F5EFEA | Primary text |
| `Dark/InkSecondary` | #C9BBAF | Secondary text |
| `Dark/Line` | #4A4038 | Borders, rules |

### Data colors (charts you draw yourself)

| Style name | Hex | Used for |
|---|---|---|
| `Data/Model` | #EB1700 | The model's line/bars |
| `Data/Baseline` | #9A8F88 | Baseline bars (feed-as-truth, base rate) |
| `Data/Grid` | #E7DDD7 | Chart gridlines, the reliability diagonal |

**Evidence rule:** the reliability chart PNG is the model's actual run
output. Place it as an image; never redraw or recolor it. Anything
else chart-like (score bars, policy anchors) is presentation and uses
the data colors above.

---

## 2. Typography

DoorDash's brand face is TT Norms (licensed). Working substitute in
Figma: **Inter** (ships with Figma, near-identical geometry). Numbers
and stats use a mono face — **IBM Plex Mono** or Roboto Mono — because
tabular figures read as "operator data," not decoration.

Create as **text styles**:

| Style name | Font | Size / Line height | Weight | Notes |
|---|---|---|---|---|
| `Type/Display` | Inter | 40 / 46 | Bold | Hero headline only; tracking −1% |
| `Type/H1` | Inter | 28 / 34 | Bold | Section titles |
| `Type/H2` | Inter | 20 / 26 | SemiBold | Card and sub-section titles |
| `Type/H3` | Inter | 16 / 22 | SemiBold | Component headings |
| `Type/Body` | Inter | 16 / 25 | Regular | Default reading text |
| `Type/BodySmall` | Inter | 14 / 21 | Regular | Dense panels, table cells |
| `Type/Caption` | Inter | 12.5 / 17 | Regular | Meta, footnotes; `Ink/Muted` |
| `Type/Stat` | IBM Plex Mono | 24 / 28 | Medium | KPI numbers |
| `Type/StatSmall` | IBM Plex Mono | 14 / 18 | Medium | Inline figures, table numbers |
| `Type/Pill` | Inter | 12 / 16 | SemiBold | Section numbers, chips; uppercase, tracking +6% |

---

## 3. Layout & spacing

- **Frames:** Desktop `1440 × auto`, Mobile `390 × auto`.
- **Content column:** max-width **1120**, centered; page margins 160
  (desktop) / 20 (mobile).
- **Grid:** 12 columns, 24 gutter, on the 1120 column. Most content
  spans 12; the reliability block spans 7 + 5 (chart / table).
- **Spacing scale (4-pt):** 4 · 8 · 12 · 16 · 24 · 32 · 48 · 64 · 96.
  Section-to-section: 96 desktop / 64 mobile. Card padding: 24.
  Card-to-card gap: 16–24.
- **Radius:** cards 16, chips/pills 999, inner wells 10, buttons 10.
- **Shadows:** one level only — `0 1px 2px rgba(25,25,25,.05),
  0 8px 24px rgba(25,25,25,.06)`. Borders do most of the work;
  shadows are a whisper.
- **Brand rule:** 4 px `Brand/Primary` bar across the very top of the
  page — the single strongest DoorDash cue on the page. Keep it.

---

## 4. Component inventory

Build each as a Figma component with the listed variants; everything
on the page is assembled from these ~14 blocks.

1. **TopBar** — brand rule + wordmark row ("THE ON-SHELF PROBLEM" in
   `Type/Pill`, right-aligned meta: "Take-home case · Prototype").
2. **PromptCard** — black header band (`Ink/Primary` bg, white
   `Type/H2`, red rule under it), body with the four parts, two
   buttons (Copy prompt / Download). Variants: collapsed / expanded.
3. **Hero** — `Type/Display` headline, one-line sub, recommendation
   box (`Surface/Warm` bg, 3 px left border `Brand/Primary`), the
   99%+ vs low-90s contrast pair in `Type/Stat`.
4. **LensSwitcher** — segmented control, 3 options (Strategy &
   Operations / General Manager / Engineer–Analyst), selected =
   `Ink/Primary` bg + white text. Panel below swaps per lens: read
   first / three numbers / the decision you own.
5. **SectionHeader** — number pill (`Brand/Primary` bg, white
   `Type/Pill`) + `Type/H1` title + hairline rule. One component,
   number and title as text overrides. Used 10 times.
6. **StatCard** — `Type/Stat` number, `Type/Caption` label. Row of 4
   (orders / line items / products / snapshot rows).
7. **CauseRow** — diagnosis list item: cause name (`Type/H3`), one-line
   mechanism, tag chip (Platform can influence / Cannot).
8. **ScoreBars** — three horizontal bars (model / feed boolean / base
   rate), `Data/Model` vs `Data/Baseline`, values in `Type/StatSmall`.
9. **ReliabilityBlock** — placed chart image (evidence rule) + the
   reliability table (9 rows, mono numbers) + manager-language
   translation box (`Surface/Muted` bg).
10. **PolicyExplorer** — dark panel (`Ink/Primary` bg): slider
    (`Brand/Bright` thumb/track), three preset chips (Show all /
    Balanced < 0.40 / Aggressive < 0.60), readout trio (coverage /
    kept-promise / delta) in white `Type/Stat`.
11. **MemoTabs** — tab bar (Parts 1–4), panel per part; Part 3 panel
    contains the **KillCriterion callout** (dashed border
    `Brand/Deep`, `Type/BodySmall`).
12. **DecisionTable** — the GM staff-meeting table: rows = policy
    options, columns = kept-promise / coverage / who it hurts / the
    ask. Header row `Surface/Muted`.
13. **StatusBoard** — three columns (Built / Next / Queued), checklist
    rows with ✓ / → markers.
14. **GlossaryGrid** — 12 terms, two-column definition list,
    `Type/BodySmall`.

---

## 5. Assembly map (page order)

| # | Section | Components | Notes |
|---|---|---|---|
| — | TopBar | 1 | 4 px red rule above everything |
| — | Prompt + deliverable | 2 | The assignment, before the answer |
| — | Hero + lenses | 3, 4 | Recommendation first; lens picks the reader's path |
| 01 | The problem, in plain English | 5, prose | No jargon; three bills; copy of a guess |
| 02 | Diagnosis | 5, 7 ×5 | Five causes, tagged by controllability |
| 03 | What already exists | 5, prose | Substitution preferences today + why they underperform |
| 04 | The model, with receipts | 5, 6, 8, 9 | Scores, reliability, translation box |
| 05 | The policy | 5, 10 | Interactive explorer; the tradeoff made physical |
| 06 | The memo | 5, 11 | Parts 1–4; kill criterion in Part 3 |
| 07 | For GMs & operators | 5, 12 | Per-order economics, constants, dashboard, 8-week rhythm |
| 08 | The unsaid | 5, prose | Hamming section; pull-quote styling |
| 09 | Status | 5, 13 | Built / Next / Queued |
| 10 | Data & provenance | 5, 14 | Sources, proxy caveat, glossary |

---

## 6. Figma construction notes

- **Auto Layout on everything.** Cards vertical AL, padding 24, gap
  16. Rows horizontal AL. If a frame doesn't have Auto Layout, it's
  not finished.
- **Styles before components, components before pages.** Recoloring
  the whole file later = editing ~20 color styles, nothing else.
- **Two pages in the file:** `Prototype` (the assembly) and
  `Components` (the kit). Keep explorations on a third page,
  `Scratch`, so the prototype page stays presentable.
- **Dark mode:** build it as a second frame set using the `Dark/*`
  styles, or skip it — the live page has it, the wireframe doesn't
  need it to communicate.
- **Fast path:** the html.to.design plugin imports the live page as
  editable layers (~80% faithful). Import, then rebuild the imported
  mess into the components above using this spec as the target —
  the spec is the cleanup reference, not just a from-scratch recipe.
- **Export for decks:** sections export cleanly as individual frames
  (1440 × section height) → PNG/PDF for slides. §05 and §07 are the
  two frames a panel will want on a screen.
