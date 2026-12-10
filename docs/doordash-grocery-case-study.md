# Case Study: DoorDash's Grocery Problem

*The stated problem is logistics. The real problem is truth — a physical
shelf that no database describes correctly. A case study of the grocery
vertical, what DoorDash's own engineering writing says about it, what it
leaves unsaid, and what I would build.*

---

## 1. The setting

Grocery is no longer DoorDash's side experiment; it is the growth
center. Non-restaurant assortment grew from ~500,000 items in early
2025 to more than 11 million by April 2026. Grocery and retail volume
is growing at roughly twice the restaurant pace, the segment is
expected to turn unit-economic positive in the second half of 2026,
and the company has agreed to acquire Instacart — the category's
defining platform — outright. Whatever DoorDash becomes next, it
becomes it through grocery.

## 2. The stated problem vs. the real problem

The stated problem sounds like the restaurant problem with bigger
baskets: get items from a store to a door, fast. It is not the same
problem at all.

A restaurant order manufactures its own inventory: the dish doesn't
exist until someone orders it, so the catalog is true by construction.
A grocery order makes a claim about the physical world — *this store
has oat milk on a shelf right now* — and that claim is usually based on
feeds that are stale, partial, or wrong. The Dasher discovers the
truth by walking the aisle, which is the most expensive possible time
to learn it.

So the grocery vertical is not, at its core, a routing problem. It is
an epistemology problem with a delivery attached: **how do you make a
promise to a customer based on data you know is lying, and how do you
keep the promise anyway?**

## 3. Case part one: inventory truth

DoorDash's own engineering blog ("Building a Source of Truth for an
Inventory with Disparate Data Sources") names the structure honestly.
Inventory accuracy "usually falls well below 100%" because of stockouts,
discontinuations, and supply-chain noise, and the work decomposes into
four hurdles: collecting the right signals from merchants of wildly
varying sophistication; cleaning and ranking conflicting data;
*predicting and propagating* inventory state where real-time levels
don't exist; and presenting the result so a customer can order with
confidence.

The gap is quoted at the executive level, which tells you it's a
boardroom metric, not an engineering vanity metric: DashMart — the
stores DoorDash owns and stocks itself — achieves 99%+ fulfillment
accuracy, against the low 90s in third-party stores. Same app, same
Dashers, same customers. The entire difference is who owns the truth
about the shelf.

Why the feeds lie is worth enumerating, because each cause wants a
different signal: shrinkage and theft (the system says 4, the shelf
says 0), mis-scans at checkout, planogram drift (the item moved three
aisles away and the Dasher records "not found"), deliveries received
but never booked in, and small merchants whose "feed" is a spreadsheet
updated when someone remembers. Any model that treats "in stock" as a
fact instead of a probability is wrong before it starts.

## 4. Case part two: substitution — where the promise is kept

When the item isn't there, the order doesn't have to fail; it has to be
*repaired*, in the aisle, in seconds. DoorDash's published history of
its substitution model — unsupervised similarity, then classification,
then ranking — exists because the original process was a Dasher
standing in a store texting a stranger about yogurt.

The new Suggested Swaps feature is the same machinery with the sign
flipped: instead of repairing a broken promise after the fact, it
scans for cheaper equivalents before checkout and offers the swap
proactively. Substitution and savings are one system viewed from two
ends — both are the question *what is this item, really, and what else
is the same thing?*

## 5. The unsaid — a Hamming reading

Hamming's question — *is this an important problem, and is it
attackable?* — is what makes this case study worth writing, because
grocery passes both tests in ways that expose what usually goes unsaid
about it:

**1. The accuracy gap is quietly an argument against the marketplace
model.** If first-party inventory scores 99% and partner inventory
scores low-90s, the ceiling on the asset-light model is set by data
DoorDash does not control. DashMart and the Instacart acquisition are
the tell: when calibration against other people's data maxes out, the
endgame is owning the shelf. The growth story and the marketplace
story are in tension, and the accuracy number is where the tension
shows.

**2. Assortment growth is the vanity metric; truth density is the
real one.** Going from 500k to 11M items is easy to announce. But every
SKU added faster than it can be verified *degrades* the average promise
the app makes. The binding constraint on grocery growth isn't catalog
size or Dasher supply — it's how much verified truth per store per hour
the system can manufacture. Growth and accuracy are a tradeoff that has
to be managed, not a pair of independent wins.

**3. The metric that matters is a cooked dinner.** A substitution can
score as "accepted" and still fail the customer — wrong brand of the
one ingredient the recipe couldn't survive. Acceptance rate is
measurable; *the meal happened* is the truth. Systems that optimize
the measurable proxy will drift from the promise, which is exactly the
failure mode of every metrics program that forgets what the metric was
for.

**4. "Not found" is data, and most systems throw it away.** Every
Dasher aisle-visit is a ground-truth observation of the shelf — the
only reliable sensor network the problem has. Treating found/not-found
events as first-class training labels (with their own noise model,
because a hurried Dasher's "not found" is itself a claim, not a fact)
is the difference between a model that decays and one that compounds.

## 6. What I would build

An availability system, built calibration-first, in the open:

- **The model:** for each store–item pair, a probability that the item
  is physically present, from feed state, feed age, sales velocity,
  time since last confirmed sighting, and the store's historical
  reliability by category. Hierarchical shrinkage for the long tail —
  most store–item pairs are data-poor, so borrow strength from category
  and store priors. Output is a calibrated probability, never a boolean.
- **The policy layer:** three bands on that probability — *show*
  (order normally), *show with a pre-chosen substitute* (the customer
  picks their fallback at cart time, when they're calm, not via a
  Dasher's text mid-shop), and *don't show* (a promise we can't keep is
  worse than an absent item). Thresholds set by the cost asymmetry of
  each band, and re-derived as the model improves.
- **The label loop:** every Dasher found/not-found and every delivered
  substitute writes back a venue-final-style label. Refits use only
  confirmed outcomes. Disagreement between feed and shelf is tracked as
  a first-class metric — the label-hygiene audit, run continuously.
- **The evaluation, pre-registered:** on the Instacart open dataset
  with simulated feed decay — calibration curves by probability band
  (the headline chart), simulated fulfillment rate under each policy,
  and the counterfactual that matters: orders saved by the
  substitute-at-cart-time flow vs. the refund baseline. Kill criterion
  stated in advance: if calibrated availability doesn't beat the
  feed-as-truth baseline on fulfillment rate in simulation, the
  approach is wrong and gets documented as such.
- **The substitution ranker** plugs into the same frame: co-purchase
  and attribute similarity for candidates, ranked by predicted
  acceptance, evaluated offline against real reorder behavior — the
  second act, built on the first act's labels.

## 7. Why this problem

Because it is the rare problem that is simultaneously important
(millions of orders stand on it), attackable (the data and the failure
modes are enumerable), and honest about its own difficulty (the
incumbent's engineers publish the hurdles themselves). And because it
is, structurally, a familiar problem wearing new clothes: an
environment whose records lie, a ground truth that only reveals itself
late and at cost, and a decision that has to be made anyway, at a
stated confidence, with the receipts kept.

That is a problem worth a career's compound interest.

---

*Sources: DoorDash engineering blog — "Building a Source of Truth for
an Inventory with Disparate Data Sources"; "Evolving DoorDash's
Substitution Recommendations Algorithm"; DoorDash Q3 2026 earnings
materials (DashMart vs. third-party fulfillment accuracy); 2026
reporting on non-restaurant assortment growth and the Instacart
agreement.*
