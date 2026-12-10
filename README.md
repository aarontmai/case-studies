# Strategy & Operations — Case Study Portfolio

**Aaron Mai** · Strategy & Operations / General Manager candidate
Background: Electrical Systems Engineer; previously Data Intelligence (software) at Samsung.

This repo holds complete, self-directed operations case studies: a real
problem, a working analysis on real data, a costed recommendation, and a
pre-committed kill criterion. The structure is deliberate and reused
across studies — see `docs/case-study-structure.md`.

---

## Featured: The On-Shelf Problem

*Why grocery delivery promises what the shelf can't keep — and the
calibrated availability system that closes the gap.*

Partner-store grocery fulfillment runs in the low 90s while first-party
stores hit 99%+. The root cause is not logistics; it is truth about a
physical shelf. Store inventory feeds are arithmetic in/out — blind to
shrinkage, mis-scans, planogram drift, and unbooked deliveries.

**What was built:** a calibrated availability model over the Instacart
open dataset (3,214,874 orders, 32,434,489 line items, 49,677
products). For every product it outputs a probability the item can
actually be picked — never a yes/no — using bucketed empirical rates
with hierarchical shrinkage, graded on a time-split holdout.

**Results (actual run outputs):**

| | |
|---|---|
| Model Brier score | **0.152** (feed-as-truth: 0.235 · base rate: 0.242) |
| Calibration | within ~1.4 pts of observed in every populated bin |
| Policy simulation | kept-promise rate 58.9% → **74.4%** at 70% catalog coverage |
| Kill criterion | roll back if covered-category accuracy doesn't improve ≥1.5 pts in 8 weeks at constant conversion |

### The package

| Piece | What it is |
|---|---|
| [`memo/on-shelf-memo.pdf`](memo/on-shelf-memo.pdf) | The 4-page memo (+ appendix): recommendation first, diagnosis, proposal with arithmetic, measurement plan, risks, honest limitations. **Start here.** |
| [`case-study-page/on-shelf-case-study.html`](case-study-page/on-shelf-case-study.html) | The full case study as a self-contained page: interactive policy explorer, the operator's insight blocks, receipts, glossary. |
| [`analysis/`](analysis/) | The model (`availability_v0.py`), its calibration table, the reliability chart (the model's actual output, unaltered), and the full run log. |
| [`docs/on-shelf-takehome.md`](docs/on-shelf-takehome.md) | The assignment prompt the study answers (company-neutral by design). |
| [`docs/doordash-grocery-case-study.md`](docs/doordash-grocery-case-study.md) | The long-form written case study behind the memo. |
| [`docs/figma-design-spec.md`](docs/figma-design-spec.md) | The design system spec for the companion wireframe. |
| [Figma wireframe](https://www.figma.com/design/kjva8ek9k3XUtEG6HPhIkD) | The case study wireframed with the memo's design tokens (DoorDash palette). |

### Honest limits

The dataset records only successful picks, so the model's label is a
**proxy** (a product counts as orderable if purchased again within the
next 50,000 orders). In production, the label is the shopper's
found/not-found scan. Label quality is first on the verify-with-real-
data list, and the memo's Limitations section says so plainly.

### Data

The Instacart open dataset ("Instacart Market Basket Analysis," 2017
public release) is not redistributed here. It was pulled from a
Hugging Face mirror of the Kaggle original and verified identical by
row counts (orders 3,421,083 · order_products__prior 32,434,489 ·
products 49,688). To reproduce: download the dataset, place the CSVs
in `analysis/data/`, and run `availability_v0.py`.

---

*Independent case study. Not affiliated with DoorDash, Instacart, or
any company named; brand palettes are used for tailoring only.*
