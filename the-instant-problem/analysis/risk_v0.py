"""The Instant Problem - risk triage v0.

Question: a payments network cannot review everything. Given a fixed
daily analyst capacity, which transfers should be held for review so
the queue catches the most laundering per legitimate customer frozen?

Method (same discipline as the On-Shelf study): bucketed empirical
laundering rates with hierarchical shrinkage, features computed
causally from the stream up to each transaction (no future leakage),
graded on a time-split holdout, then a capacity-constrained queue
simulation against two baselines: a naive rules queue and random
review at the same capacity.

Data: IBM Transactions for AML (HI-Small), HF mirror
eexzzm/IBM-Transactions-for-Anti-Money-Laundering-HI-Small-Trans,
verified by row count (5,078,345) against the canonical release.
"""
import json
import numpy as np
import pandas as pd

RNG = np.random.default_rng(7)
DAY = pd.Timedelta(days=1)

# ---------------------------------------------------------------- load
cols = ["Timestamp", "From Bank", "Account", "To Bank", "Account.1",
        "Amount Paid", "Payment Currency", "Amount Received",
        "Receiving Currency", "Payment Format", "Is Laundering"]
df = pd.read_csv("data/HI-Small_Trans.csv", usecols=cols)
df.columns = ["ts", "from_bank", "from_acct", "to_bank", "to_acct",
              "amt_paid", "cur_paid", "amt_recv", "cur_recv",
              "format", "y"]
df["ts"] = pd.to_datetime(df["ts"])
df = df.sort_values("ts", kind="mergesort").reset_index(drop=True)
print(f"rows {len(df):,}  laundering {int(df.y.sum()):,} "
      f"({df.y.mean()*100:.3f}%)  {df.ts.min()} -> {df.ts.max()}",
      flush=True)

# ------------------------------------------------------- causal features
# All features use only transactions strictly before the current one.
ts_ns = df["ts"].to_numpy(dtype="datetime64[ns]").astype("int64")
DAY_NS = int(DAY.value)

def window_counts(keys, times):
    """For each row: # prior rows with same key in the previous 24h."""
    out = np.zeros(len(df), dtype=np.int32)
    order = np.lexsort((times, keys))
    k_sorted, t_sorted = keys[order], times[order]
    starts = np.flatnonzero(np.r_[True, k_sorted[1:] != k_sorted[:-1]])
    ends = np.r_[starts[1:], len(df)]
    for s, e in zip(starts, ends):
        tt = t_sorted[s:e]
        lo = np.searchsorted(tt, tt - DAY_NS, side="left")
        out[order[s:e]] = np.arange(e - s) - lo
    return out

from_key = pd.factorize(df["from_acct"])[0]
to_key = pd.factorize(df["to_acct"])[0]
pair_key = pd.factorize(df["from_acct"] + ">" + df["to_acct"])[0]

df["sender_n_24h"] = window_counts(from_key, ts_ns)
df["receiver_n_24h"] = window_counts(to_key, ts_ns)
df["pair_n_24h"] = window_counts(pair_key, ts_ns)
print("velocity features done", flush=True)

df["cross_bank"] = (df["from_bank"] != df["to_bank"]).astype(int)
df["fx"] = (df["cur_paid"] != df["cur_recv"]).astype(int)
df["round_amt"] = ((df["amt_paid"] % 100) == 0).astype(int)
df["new_sender"] = (df["sender_n_24h"] == 0).astype(int)
df["amt_band"] = pd.cut(np.log10(df["amt_paid"].clip(lower=0.01)),
                        bins=[-3, 1, 2, 3, 4, 5, 6, 13],
                        labels=["<10", "10-100", "100-1k", "1k-10k",
                                "10k-100k", "100k-1M", ">1M"]).astype(str)
df["vel_band"] = pd.cut(df["sender_n_24h"], bins=[-1, 0, 1, 3, 7, 15, 10**9],
                        labels=["0", "1", "2-3", "4-7", "8-15", "16+"]).astype(str)
df["fanin_band"] = pd.cut(df["receiver_n_24h"], bins=[-1, 0, 1, 3, 7, 15, 10**9],
                          labels=["0", "1", "2-3", "4-7", "8-15", "16+"]).astype(str)

# ------------------------------------------------------------ time split
cut = df["ts"].quantile(0.6)
train = df[df["ts"] <= cut]
test = df[df["ts"] > cut].copy()
print(f"train {len(train):,} (laundering {int(train.y.sum())})  "
      f"test {len(test):,} (laundering {int(test.y.sum())})", flush=True)

# ------------------------------------------- empirical table + shrinkage
KEYS = ["format", "amt_band", "vel_band", "fanin_band"]
M = 200.0  # shrinkage strength toward the parent (format) rate

def rate_table(d, keys, parent_rate):
    g = d.groupby(keys)["y"].agg(["sum", "count"])
    return (g["sum"] + M * parent_rate) / (g["count"] + M)

fmt_rate = train.groupby("format")["y"].mean()
global_rate = train["y"].mean()
table = rate_table(train, KEYS, global_rate)
fmt_table = (train.groupby("format")["y"].sum() + M * global_rate) / \
            (train.groupby("format")["y"].count() + M)

def score(d):
    idx = pd.MultiIndex.from_frame(d[KEYS])
    s = table.reindex(idx).to_numpy()
    miss = np.isnan(s)
    if miss.any():
        s[miss] = fmt_table.reindex(d.loc[miss, "format"]).to_numpy()
    return s

test["score"] = score(test)

def brier(p, y):
    return float(np.mean((p - y) ** 2))

def logloss(p, y):
    p = np.clip(p, 1e-9, 1 - 1e-9)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))

feed = (test["format"] == "ACH").astype(float)  # naive: flag the risky rail
res = {
    "rows": int(len(df)), "laundering": int(df.y.sum()),
    "base_rate": float(df.y.mean()),
    "test_rows": int(len(test)), "test_laundering": int(test.y.sum()),
    "brier_model": brier(test["score"], test["y"]),
    "brier_base": brier(np.full(len(test), test.y.mean()), test["y"]),
    "logloss_model": logloss(test["score"], test["y"]),
    "logloss_base": logloss(np.full(len(test), test.y.mean()), test["y"]),
}
print(json.dumps(res, indent=1), flush=True)

# ------------------------------------------------- queue simulation
# Test spans ~7.3 days. Capacity = reviews per day, ranked by score.
days = (test["ts"].max() - test["ts"].min()).total_seconds() / 86400
test = test.assign(day=test["ts"].dt.date)
laundering_total = int(test.y.sum())
laundering_usd = float(test.loc[test.y == 1, "amt_paid"].sum())

def run_queue(rank_key, capacities, frame=None):
    out = {}
    for cap in capacities:
        caught = held_legit = 0
        reviewed_amt = caught_amt = 0.0
        for _, day_df in (frame if frame is not None else test).groupby("day"):
            top = day_df.nlargest(cap, rank_key)
            caught += int(top.y.sum())
            held_legit += int((top.y == 0).sum())
            caught_amt += float(top.loc[top.y == 1, "amt_paid"].sum())
        out[cap] = {
            "caught": caught, "caught_pct": caught / laundering_total,
            "caught_usd_pct": caught_amt / laundering_usd,
            "legit_held": held_legit,
            "legit_per_catch": held_legit / max(caught, 1),
            "precision": caught / (cap * test["day"].nunique()),
        }
    return out

caps = [250, 500, 1000, 2500]
res["queue_model"] = run_queue("score", caps)

# baseline 1: rules queue - ACH, >= $10k, first-time sender, biggest first
rules = test.copy()
rules["rule_hit"] = ((rules["format"] == "ACH") &
                     (rules["amt_paid"] >= 10_000) &
                     (rules["new_sender"] == 1)).astype(int)
rules["rule_rank"] = rules["rule_hit"] * rules["amt_paid"]
res["queue_rules"] = run_queue("rule_rank", caps, frame=rules)
res["rules_flagged_total"] = int(rules["rule_hit"].sum())

# baseline 2: random review at the same capacity (expected values)
n_days = test["day"].nunique()
res["queue_random"] = {
    cap: {"caught_pct": (cap * n_days) / len(test),
          "legit_per_catch": (1 - test.y.mean()) / test.y.mean()}
    for cap in caps}

# tiering at the recommended capacity: hold >= t2, step-up t1..t2
for t2 in [0.05, 0.10, 0.20]:
    held = test[test["score"] >= t2]
    res[f"tier_hold_{t2}"] = {
        "held_share": float(len(held) / len(test)),
        "caught_pct": float(held.y.sum() / laundering_total),
        "legit_held": int((held.y == 0).sum()),
    }


# --------------------------------------- expected-loss queue (p x $)
test["exp_loss"] = test["score"] * test["amt_paid"]
res["queue_exploss"] = run_queue("exp_loss", caps)

# rank-band contents (for tier design): catches inside rank bands/day
res["band_251_1000_caught"] = res["queue_model"][1000]["caught"] - res["queue_model"][250]["caught"]
res["band_1001_2500_caught"] = res["queue_model"][2500]["caught"] - res["queue_model"][1000]["caught"]

# reliability of the score itself: deciles of predicted vs observed
test["decile"] = pd.qcut(test["score"], 10, duplicates="drop")
rel = test.groupby("decile", observed=True).agg(pred=("score", "mean"), obs=("y", "mean"), n=("y", "size"))
res["reliability"] = {str(k): {"pred": float(v.pred), "obs": float(v.obs), "n": int(v.n)} for k, v in rel.iterrows()}
res["max_score"] = float(test["score"].max())
res["p99_score"] = float(test["score"].quantile(0.99))

with open("analysis/output/results_v0.json", "w") as f:
    json.dump(res, f, indent=1)
print(json.dumps(res["queue_exploss"], indent=1), flush=True)
print("max score", res["max_score"], "reliability top:", list(res["reliability"].items())[-1], flush=True)
print("DONE2", flush=True)

with open("analysis/output/results_v0.json", "w") as f:
    json.dump(res, f, indent=1)
print(json.dumps({k: res[k] for k in res if k.startswith("queue")}, indent=1),
      flush=True)
print("DONE", flush=True)
