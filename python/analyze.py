"""Combine AI scores with the MATLAB trial log and pick the optimal radius.

    python analyze.py --digits results/results_digits.csv --log trial_log.csv \
                      --human human_log.csv --out results

human_log.csv (fill in by hand during the human session):
    photo,writer,time_s          time_s = total time to write 0-9
    H_Dogyun_1,Dogyun,21.4

Decision rule (fixed BEFORE the main runs - edit only before testing):
    a radius PASSES if EVERY valid trial reads all 10 digits correctly AND
    has mean p_true >= P_THRESHOLD. Optimal = passing radius with the lowest
    mean time per digit (not assumed to be the largest radius).
"""
import argparse
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

P_THRESHOLD = 0.90
DEFAULT_RADIUS = 2
N_DIGITS = 10


def trial_table(digits, log):
    robot = digits[digits["source"] == "robot"]
    per = (robot.groupby("photo")
           .agg(radius_mm=("radius_mm", "first"), accuracy=("correct", "mean"),
                mean_p_true=("p_true", "mean"), min_p_true=("p_true", "min"))
           .reset_index())
    log = log.copy()
    log["photo"] = log["photo"].astype(str)
    t = per.merge(log[["photo", "totalTime_s", "inkTime_s", "valid"]],
                  on="photo", how="left")
    missing = t[t["totalTime_s"].isna()]["photo"].tolist()
    if missing:
        print("WARNING: photos with no row in the trial log (excluded):", missing)
    t = t.dropna(subset=["totalTime_s"])
    invalid = t[t["valid"] != 1]["photo"].tolist()
    if invalid:
        print("Excluded as invalid (logged in trial_log.csv):", invalid)
    t = t[t["valid"] == 1].copy()
    t["time_per_digit_s"] = t["totalTime_s"] / N_DIGITS
    return t


def radius_table(t):
    g = t.groupby("radius_mm")
    r = g.agg(n_trials=("photo", "count"),
              time_mean=("time_per_digit_s", "mean"), time_std=("time_per_digit_s", "std"),
              acc_mean=("accuracy", "mean"), acc_min=("accuracy", "min"),
              p_mean=("mean_p_true", "mean"), p_std=("mean_p_true", "std"),
              p_trial_min=("mean_p_true", "min")).reset_index()
    r["passes"] = (r["acc_min"] >= 1.0) & (r["p_trial_min"] >= P_THRESHOLD)
    return r


def human_table(digits, human_log):
    h = digits[digits["source"] == "human"]
    if h.empty:
        return pd.DataFrame()
    per = (h.groupby("photo").agg(writer=("writer", "first"), accuracy=("correct", "mean"),
                                  mean_p_true=("p_true", "mean")).reset_index())
    if human_log is not None:
        per = per.merge(human_log[["photo", "time_s"]], on="photo", how="left")
        per["time_per_digit_s"] = per["time_s"] / N_DIGITS
    return per


def plot(r, t, hum, out_png):
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
    ax = axes[0]
    ax.errorbar(r["time_mean"], r["p_mean"], xerr=r["time_std"].fillna(0),
                yerr=r["p_std"].fillna(0), fmt="o-", capsize=4, label="Robot (mean ± SD)")
    for _, row in r.iterrows():
        ax.annotate(f"{int(row.radius_mm)} mm", (row.time_mean, row.p_mean),
                    textcoords="offset points", xytext=(6, 6))
    if not hum.empty and "time_per_digit_s" in hum:
        ax.scatter(hum["time_per_digit_s"], hum["mean_p_true"], marker="s", s=60,
                   color="tab:orange", label="Human (each sample)")
    ax.axhline(P_THRESHOLD, ls="--", color="gray", lw=1, label=f"Threshold p_true = {P_THRESHOLD}")
    ax.margins(x=0.12, y=0.1)
    ax.set_xlabel("Time per digit (s)")
    ax.set_ylabel("Mean AI confidence in the correct digit (p_true)")
    ax.set_title("Readability vs. writing speed")
    ax.legend(loc="lower left")

    ax = axes[1]
    ax.bar([f"{int(x)} mm" for x in r["radius_mm"]], 100 * r["acc_mean"], color="tab:blue")
    if not hum.empty:
        ax.axhline(100 * hum["accuracy"].mean(), ls="--", color="tab:orange",
                   label="Human mean")
        ax.legend()
    ax.set_ylim(0, 105)
    ax.set_xlabel("Path simplification radius")
    ax.set_ylabel("AI accuracy (% of digits read correctly)")
    ax.set_title("Digits read correctly")
    fig.tight_layout()
    fig.savefig(out_png, dpi=200)
    print("Saved", out_png)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--digits", default="results/results_digits.csv")
    ap.add_argument("--log", default="trial_log.csv")
    ap.add_argument("--human", default="human_log.csv")
    ap.add_argument("--out", default="results")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    digits = pd.read_csv(args.digits)
    log = pd.read_csv(args.log)
    human_log = pd.read_csv(args.human) if os.path.exists(args.human) else None

    t = trial_table(digits, log)
    r = radius_table(t)
    hum = human_table(digits, human_log)
    t.to_csv(os.path.join(args.out, "results_trials.csv"), index=False)
    r.to_csv(os.path.join(args.out, "results_by_radius.csv"), index=False)
    if not hum.empty:
        hum.to_csv(os.path.join(args.out, "results_human.csv"), index=False)

    pd.set_option("display.width", 140)
    print("\nBy radius:\n", r.round(3).to_string(index=False))
    if not hum.empty:
        print("\nHuman baseline:\n", hum.round(3).to_string(index=False))

    passing = r[r["passes"]]
    if passing.empty:
        print("\nNo radius passed the rule.")
    else:
        best = passing.loc[passing["time_mean"].idxmin()]
        print(f"\nOPTIMAL radius: {int(best.radius_mm)} mm "
              f"({best.time_mean:.2f} s per digit, mean p_true {best.p_mean:.3f})")
        base = r[r["radius_mm"] == DEFAULT_RADIUS]
        if not base.empty:
            saving = 1 - best.time_mean / base["time_mean"].iloc[0]
            print(f"Time saved vs default {DEFAULT_RADIUS} mm: {saving:.0%}")

    wrong = digits[(digits["source"] == "robot") & (digits["correct"] == 0)]
    if not wrong.empty:
        pairs = (wrong.groupby(["radius_mm", "digit", "pred"]).size()
                 .reset_index(name="count").sort_values("count", ascending=False))
        print("\nMisread digits (radius, true -> read as):\n", pairs.head(10).to_string(index=False))

    plot(r, t, hum, os.path.join(args.out, "readability_vs_time.png"))

