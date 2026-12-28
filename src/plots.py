import matplotlib.pyplot as plt
import numpy as np


def plot_policy_sweep(offsets, sweep):
    grid = np.linspace(min(offsets), max(offsets), 200)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")

    ax1.plot(grid, np.exp(-np.exp(-grid)), "--", color="#646e80", label="Large-n limit")
    ax1.plot(offsets, sweep.success, "o-", color="#096879", label="Completed fraction")
    ax1.set(title="How often does the policy finish?", ylabel="Probability", ylim=(-0.04, 1.04))

    ax2.plot(offsets, sweep.prediction, "--", color="#646e80", label="Exact conditional mean")
    ax2.errorbar(offsets, sweep.cost, yerr=1.96 * sweep.se, fmt="o", capsize=3,
                 color="#a74916", label="Mean on successful runs")
    ax2.set(title="What does a finished tree cost?", ylabel="Mean total weight")

    for ax in (ax1, ax2):
        ax.set_xlabel("Offset a")
        ax.grid(axis="y", alpha=0.18)
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(fontsize=9)
    return fig


def plot_connectivity(data):
    sizes = data.n.unique()
    grid = np.linspace(data.a.min(), data.a.max(), 200)
    fig, axes = plt.subplots(2, len(sizes), figsize=(11, 5.1), height_ratios=[3, 1],
                             sharex=True, sharey="row", layout="constrained")

    for j, n in enumerate(sizes):
        d = data[data.n == n]
        top, bottom = axes[:, j]
        top.plot(grid, np.exp(-np.exp(-grid)), "--", color="#697786", label="Limit")
        top.plot(d.a, d.no_isolated, "o-", color="#c96b28", label="No isolated vertices")
        top.plot(d.a, d.connectivity, ".-", color="#08657b", label="Connected")
        top.set(title=f"n = {n}", ylim=(-0.04, 1.04))
        bottom.bar(d.a, 100 * d.gap, width=0.32, color="#655197")
        bottom.set(xlabel="Offset a", xticks=range(-2, 3))

    for ax in axes.flat:
        ax.grid(axis="y", alpha=0.18)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0, 0].legend(fontsize=8)
    axes[0, 0].set_ylabel("Probability")
    axes[1, 0].set_ylabel("Gap (pp)")
    return fig


def plot_mst(df, mean_limit, sd_limit):
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(12, 3.8), layout="constrained")

    ax1.errorbar(df.n, df.mean_mst, yerr=1.96 * df.se_mst, fmt="o-", capsize=3,
                 color="#08687c", label="MST, 95% intervals")
    ax1.plot(df.n, df.mean_lower_bound, "s-", color="#b66720", label="Cheapest n − 1 edges")
    ax1.axhline(mean_limit, ls="--", color="#677386")
    ax1.set_title("Mean total weight")
    ax1.legend(fontsize=8, loc="lower right")

    ax2.plot(df.n, df.premium, "o-", color="#7350a0")
    ax2.axhline(mean_limit - 1, ls="--", color="#677386")
    ax2.set_title("Mean extra cost")

    ax3.plot(df.n, df.scaled_sd, "o-", color="#08687c")
    ax3.axhline(sd_limit, ls="--", color="#677386")
    ax3.set_title("SD × √n")

    for ax in (ax1, ax2, ax3):
        ax.set_xscale("log")
        ax.set_xticks(df.n, labels=df.n)
        ax.set_xlabel("Vertices (log scale)")
        ax.grid(axis="y", alpha=0.18)
        ax.spines[["top", "right"]].set_visible(False)
    return fig


def plot_bridge_sweep(sweep):
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(12, 3.8), layout="constrained")

    for strategy, label, color in [("Constant", "Fixed cap", "#096879"),
                                   ("Adaptive", "Rising cap", "#a74916")]:
        d = sweep[sweep.strategy == strategy]
        ax1.plot(d.t0, d.prediction, "--", color=color, alpha=0.7)
        ax1.errorbar(d.t0, d.mean_cost, yerr=1.96 * d.se, fmt="o", ms=4, capsize=3,
                     color=color, label=label)
        ax2.plot(d.t0, d.forced, "o-", ms=4, color=color, label=label)
        ax3.plot(d.t0, d.forced_spend, "o-", ms=4, color=color, label=label)

    ax1.set(title="What does the tree cost?", ylabel="Mean total weight")
    ax2.set(title="How many purchases are forced?", ylabel="Mean number of edges")
    ax3.set(title="What do forced purchases cost?", ylabel="Mean weight")

    for ax in (ax1, ax2, ax3):
        ax.set_xlabel("Starting cap")
        ax.set_ylim(bottom=0)
        ax.grid(axis="y", alpha=0.18)
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(fontsize=9)
    return fig


def plot_threshold_scaling(df):
    grid = np.geomspace(df.n.min(), df.n.max(), 200)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")

    ax1.plot(df.n, df.threshold_ratio, "o-", color="#096879", label="Selected cap")
    ax1.set(title="Where is the best cap?", ylabel="Cap / (ln n / n)", ylim=(0.9, 1.3))

    ax2.plot(grid, 1 + 1 / np.log(grid), "--", color="#a74916", label="1 + 1 / ln n")
    ax2.errorbar(df.n, df.cost_ratio, yerr=1.96 * 2 * df.test_se / np.log(df.n), fmt="o",
                 capsize=3, color="#096879", label="New graphs, 95% intervals")
    ax2.set(title="What does it cost?", ylabel="Mean cost / (ln n / 2)", ylim=(0.95, 1.5))

    for ax in (ax1, ax2):
        ax.axhline(1, ls=":", color="#646e80", label="Limit")
        ax.set_xscale("log")
        ax.set_xticks(df.n, labels=df.n)
        ax.minorticks_off()
        ax.set_xlabel("Vertices (log scale)")
        ax.grid(axis="y", alpha=0.18)
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(fontsize=9)
    return fig
