# Take-Home Assignment — Strategy & Operations

## The Instant Problem

You are the operations lead for risk at a large peer-to-peer payments
platform. The product promise is speed: money between friends, settled
in seconds. The legal reality is that the platform is a money
transmitter, and illicit funds — laundering proceeds, fraud cash-outs,
mule networks — move through it precisely because it is fast.

Your review operation employs a fixed team of analysts. On a typical
day the platform processes several hundred thousand transfers; your
team can carefully review a few hundred. Everything else either moves
instantly or waits behind them.

Regulators have fined platforms in this category hundreds of millions
of dollars in a single year for anti-money-laundering failures — and,
in the same actions, for the opposite failure: mishandling fraud
disputes and leaving legitimate customers frozen without recourse.

**Your task:** design the review operation.

1. **Diagnose.** Why can't the platform simply "check everything"?
   Where does illicit value actually enter, move, and exit — and where
   is it cheapest to see?
2. **Design the triage.** With capacity for only a few hundred careful
   reviews a day, which transfers wait, which get light friction, and
   which move instantly? What information decides, and what does each
   tier cost a legitimate customer caught in it?
3. **Price the errors.** A missed laundering flow and a frozen
   legitimate customer are both failures. How do you weigh them, and
   how does the weighing change as you add analyst capacity?
4. **Run it.** What are the operating metrics, the guardrails, and the
   pre-committed criterion under which you would roll the design back?

You may use the published IBM anti-money-laundering research dataset
(5.08M transactions, labeled) to test any triage design you propose.
Your answer should lead with a recommendation, show its arithmetic,
and state honestly what the evidence does not prove.

*Independent case study. Not affiliated with any payments company.*
