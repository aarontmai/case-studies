# Strategy & Operations — Case Study Portfolio

**Aaron Mai** · Strategy & Operations / General Manager candidate
Background: Electrical Systems Engineer; previously Data Intelligence (software) at Samsung.

This repo holds complete, self-directed operations case studies, each
run the way an S&O team runs a program: the decision stated up front,
a diagnosis, the analysis commissioned to test it, a costed
recommendation, and a pre-committed kill criterion. The structure is
deliberate and reused across studies — see
`docs/case-study-structure.md`.

---

## Featured: The On-Shelf Problem

*Why grocery delivery promises what the shelf can't keep — and what an
operator should do about it.*

Partner-store grocery fulfillment runs in the low 90s while first-party
stores hit 99%+. The root cause is not logistics; it is truth about a
physical shelf. Store inventory feeds are arithmetic in/out — blind to
shrinkage, mis-scans, planogram drift, and unbooked deliveries.

**The decision:** stop treating the store feed as truth. Run
availability as probabilities instead of yes/no, hide only the tranche
the evidence says is truly gone, manage the uncertain middle with the
substitution flow instead of deletion, and pre-commit to the number
that kills the program if it doesn't work.

**The recommendation:** hide below a 0.40 pick-probability (kept-promise
58.9% → 74.4% at 70% catalog coverage) — and *not* the aggressive 0.60
threshold, whose prettier ratio is bought with 56% of the catalog,
including items that are present more often than not.

### The analysis behind it

Decisions this size get pressure-tested, not asserted. The supporting
analysis models item availability over the Instacart open dataset
(3,214,874 orders, 32,434,489 line items, 49,677 products): for every
product, a calibrated probability it can actually be picked, graded on
a time-split holdout against two baselines — the store feed taken as
truth, and the base rate.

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
| [`analysis/`](analysis/) | The supporting model (`availability_v0.py`), its calibration table, the reliability chart (the model's actual output, unaltered), and the full run log. |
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
