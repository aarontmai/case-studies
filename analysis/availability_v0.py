#!/usr/bin/env python3
"""
availability_v0.py — calibrated availability, v0.

For each product, at a series of snapshot times, predict a CALIBRATED
probability that the product is orderable — sighted (purchased) within
the next W orders. Never a boolean.

    python3 availability_v0.py --sample 20    # smoke: 1/20 of users
    python3 availability_v0.py                # full run

Method (deliberately the empirical-table pattern, not a formula):
bucketed realized rates over (recency bucket x velocity bucket) with
hierarchical shrinkage — department rate as prior, global rate behind
that, backoff strength m=20.

PROXY LABEL, stated plainly: the open dataset records only successful
picks, so "sighted within the next W orders" stands in for shelf
availability. The production label is the shopper's found / not-found
event. The machinery — features, calibration, policy bands, holdout —
is the deliverable; the label is the known gap.

Outputs: output/calibration_v0.csv, output/reliability_v0.png
"""

import argparse
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
OUT = os.path.join(HERE, "output")

W = 50_000            # forward window (orders) for the sighting label
TRAIL = 50_000        # trailing window (orders) for velocity features
N_SNAPSHOTS = 40      # prediction points across the timeline
M_BACKOFF = 20.0      # hierarchical shrinkage strength


def load_sightings(sample_mod):
    orders = pd.read_csv(
        os.path.join(DATA, "orders.csv"),
        usecols=["order_id", "user_id", "eval_set"],
        dtype={"order_id": np.int32, "user_id": np.int32},
    )
    orders = orders[orders.eval_set == "prior"]
    if sample_mod > 1:
        orders = orders[orders.user_id % sample_mod == 0]
    orders = orders.sort_values("order_id").reset_index(drop=True)
    orders["t"] = np.arange(len(orders), dtype=np.int32)  # sequence time
    t_of_order = orders.set_index("order_id")["t"]

    op = pd.read_csv(
        os.path.join(DATA, "order_products__prior.csv"),
        usecols=["order_id", "product_id"],
        dtype={"order_id": np.int32, "product_id": np.int32},
    )
    op = op[op.order_id.isin(t_of_order.index)]
    op["t"] = op.order_id.map(t_of_order).astype(np.int32)
    total_orders = int(orders["t"].max()) + 1
    print(f"orders={len(orders):,}  line_items={len(op):,}  "
          f"products={op.product_id.nunique():,}")
    return op[["product_id", "t"]].sort_values(["product_id", "t"]), total_orders


def build_snapshots(sightings, total_orders):
    """Feature + label rows for every product at each snapshot time."""
    products = pd.read_csv(os.path.join(DATA, "products.csv"),
                           usecols=["product_id", "department_id"])
    dept_of = products.set_index("product_id")["department_id"].to_dict()

    snap_times = np.linspace(total_orders * 0.30, total_orders * 0.97,
                             N_SNAPSHOTS).astype(int)
    rows = []
    for pid, grp in sightings.groupby("product_id"):
        ts = grp["t"].to_numpy()
        for t in snap_times:
            i = np.searchsorted(ts, t, side="left")
            if i == 0:
                continue  # never sighted yet: not in the catalog for us
            last = ts[i - 1]
            lo = np.searchsorted(ts, t - TRAIL, side="left")
            vel = i - lo                       # sightings in trailing window
            rate = i / max(t, 1)               # lifetime sightings per order
            fwd = np.searchsorted(ts, t + W, side="left")
            label = 1 if fwd > i else 0        # sighted in next W orders?
            rows.append((pid, dept_of.get(pid, -1), t, t - last, vel,
                         rate, label))
    df = pd.DataFrame(rows, columns=["product_id", "dept", "t",
                                     "recency", "velocity", "rate",
                                     "label"])
    print(f"snapshot rows={len(df):,}  base rate={df.label.mean():.3f}")
    return df


RECENCY_BINS = [0, 1_000, 5_000, 20_000, 60_000, 150_000, np.inf]
VELOCITY_BINS = [-1, 0, 2, 8, 30, 100, np.inf]


def fit_table(train):
    train = train.assign(
        rb=pd.cut(train.recency, RECENCY_BINS, labels=False),
        vb=pd.cut(train.velocity, VELOCITY_BINS, labels=False),
    )
    global_rate = train.label.mean()
    dept_rate = train.groupby("dept").label.agg(["sum", "count"])
    dept_prior = ((dept_rate["sum"] + M_BACKOFF * global_rate)
                  / (dept_rate["count"] + M_BACKOFF))
    cell = train.groupby(["dept", "rb", "vb"]).label.agg(["sum", "count"])
    table = {}
    for (dept, rb, vb), r in cell.iterrows():
        prior = dept_prior.get(dept, global_rate)
        table[(dept, rb, vb)] = (r["sum"] + M_BACKOFF * prior) / \
                                (r["count"] + M_BACKOFF)
    return table, dept_prior.to_dict(), global_rate


def predict(df, table, dept_prior, global_rate):
    rb = pd.cut(df.recency, RECENCY_BINS, labels=False)
    vb = pd.cut(df.velocity, VELOCITY_BINS, labels=False)
    out = np.empty(len(df))
    for i, (d, a, b) in enumerate(zip(df.dept, rb, vb)):
        out[i] = table.get((d, a, b), dept_prior.get(d, global_rate))
    return out


def score(name, p, y):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    brier = float(np.mean((p - y) ** 2))
    ll = float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))
    print(f"{name:22s} brier={brier:.4f}  logloss={ll:.4f}")
    return brier, ll


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample", type=int, default=1,
                    help="keep 1 in N users (smoke tests)")
    args = ap.parse_args()

    sightings, total = load_sightings(args.sample)
    df = build_snapshots(sightings, total)

    cut = df.t.quantile(0.70)
    train, test = df[df.t <= cut], df[df.t > cut]
    table, dept_prior, global_rate = fit_table(train)
    y = test.label.to_numpy(dtype=float)

    test = test.assign(p_model=predict(test, table, dept_prior,
                                       global_rate))
    # Baselines: feed-as-truth boolean (sighted in trailing window -> 1,
    # smoothed), and the constant global base rate.
    p_feed = np.where(test.velocity > 0, 0.97, global_rate)
    p_base = np.full(len(test), global_rate)

    score("empirical table (model)", test.p_model.to_numpy(), y)
    score("feed-as-truth boolean", p_feed, y)
    score("global base rate", p_base, y)

    # Reliability table — the headline exhibit.
    test = test.assign(bin=pd.cut(test.p_model,
                                  np.linspace(0, 1, 11), labels=False))
    rel = test.groupby("bin").agg(pred=("p_model", "mean"),
                                   obs=("label", "mean"),
                                   n=("label", "size")).reset_index()
    os.makedirs(OUT, exist_ok=True)
    rel.to_csv(os.path.join(OUT, "calibration_v0.csv"), index=False)
    print(rel.to_string(index=False))

    # Policy simulation on the model: show / show+substitute / hide.
    for name, lo in [("show everything", 0.0),
                     ("hide p<0.40", 0.40), ("hide p<0.60", 0.60)]:
        shown = test[test.p_model >= lo]
        kept = shown.label.mean() if len(shown) else float("nan")
        print(f"policy {name:16s} coverage={len(shown)/len(test):.2f}  "
              f"kept-rate={kept:.3f}  (baseline kept-rate "
              f"{test.label.mean():.3f} at coverage 1.00)")

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(5, 5))
        ax.plot([0, 1], [0, 1], "--", color="#7a858f", lw=1)
        ax.plot(rel.pred, rel.obs, "o-", color="#2f5d8a")
        ax.set_xlabel("predicted P(orderable)")
        ax.set_ylabel("observed sighting rate")
        ax.set_title("Availability v0 — reliability (holdout)")
        fig.tight_layout()
        fig.savefig(os.path.join(OUT, "reliability_v0.png"), dpi=150)
        print("wrote output/reliability_v0.png")
    except Exception as e:  # chart is nice-to-have; numbers are the point
        print(f"chart skipped: {e}")


if __name__ == "__main__":
    main()
