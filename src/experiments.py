import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from .graphs import generate_graph, generate_weighted_graph, batched_graph
from .connectivity import observe
from .mst import kruskal
from .online import online_threshold, online_bridge
from .dsu import DSU

def run_experiment(n, p, trials, rng, generator=generate_graph):
    if n < 2 or not 0 <= p <= 1 or trials < 1:
        raise ValueError("Use n at least 2, a valid p value or positive trials.")
    connected_count = no_isolated_count = 0
    for _ in range(trials):
        graph = generator(n, p, rng)
        x, y = observe(graph)
        connected_count += x
        no_isolated_count += y
    count = no_isolated_count - connected_count
    return dict(
        n=n,
        p=float(p),
        trials=trials,
        connectivity=connected_count / trials,
        no_isolated=no_isolated_count / trials,
        exceptions=count,
        gap=count / trials,
    )


def wilson(count, trials):
    z = 1.96
    rate = count / trials
    denom = 1 + z**2 / trials
    center = (rate + z**2 / (2 * trials)) / denom
    half = z * np.sqrt(rate * (1 - rate) / trials + z**2 / (4 * trials**2)) / denom
    return max(0, center - half), min(1, center + half)


def sweep_experiment(n_values, a_values, trials, rng):
    offsets = tuple(a_values)
    rows = []
    for n in n_values:
        for a in offsets:
            p = (np.log(n) + a) / n
            row = run_experiment(n, p, trials, rng, batched_graph)
            rows.append(dict(row, a=float(a)))
    return rows


def mst_experiment(n, trials, rng):
    weights, bounds = [], []
    for _ in range(trials):
        edges = sorted(generate_weighted_graph(n, rng))
        tree, cost = kruskal(n, edges)
        bound = sum(w for w, u, v in edges[: n - 1])
        assert len(tree) == n - 1 and bound <= cost + 1e-10
        weights.append(cost)
        bounds.append(bound)
    sd = np.std(weights, ddof=1)
    return dict(
        n=n,
        mean_mst=np.mean(weights),
        mean_lower_bound=np.mean(bounds),
        std_mst=sd,
        se_mst=sd / np.sqrt(trials),
        premium=np.mean(np.subtract(weights, bounds)),
    )


def compare_policies(n, trials, offsets, seed=42):
    rng = np.random.default_rng(seed)
    caps = [(f"{a:+g}", (np.log(n) + a) / n) for a in offsets]
    if n < 2 or trials < 1 or not all(0 < t <= 1 for _, t in caps):
        raise ValueError("Invalid trial parameters")
    records = []
    for trial in range(trials):
        edges = generate_weighted_graph(n, rng)
        rng.shuffle(edges)
        _, optimum = kruskal(n, edges)
        for label, t in caps + [("greedy", 1.0)]:
            run = online_threshold(n, edges, t)
            ok = run["success"]
            assert len(run["accepted"]) == n - run["components"]
            assert all(w <= t for w, u, v in run["accepted"])
            if ok:
                assert run["total_weight"] >= optimum - 1e-10
            records.append(
                dict(
                    trial=trial,
                    offset=label,
                    cap=t,
                    success=ok,
                    spent=run["total_weight"],
                    offline=optimum,
                )
            )
    raw = pd.DataFrame(records)
    raw["tree_cost"] = raw.spent.where(raw.success)
    raw["excess"] = raw.tree_cost - raw.offline
    table = raw.groupby("offset", sort=False).agg(
        cap=("cap", "first"),
        completed=("success", "sum"),
        success=("success", "mean"),
        cost=("tree_cost", "mean"),
        excess=("excess", "mean"),
        se=("tree_cost", "sem"),
    )
    table["prediction"] = (n - 1) * table.cap / 2
    return raw, table



def bridge_sweep(n, thresholds, trials, rng):
    records = []

    for trial in range(trials):
        edges = generate_weighted_graph(n, rng)
        rng.shuffle(edges)

        for t0 in thresholds:
            for adaptive in [False, True]:

                result = online_bridge(
                    n, edges, t0, adaptive=adaptive
                )

                records.append({
                    "n": n,
                    "trial": trial,
                    "t0": t0,
                    "strategy": "Adaptive" if adaptive else "Constant",
                    "cost": result["total_weight"],
                    "forced_count": result["forced_count"],
                    "voluntary_count": result["voluntary_count"],
                    "forced_cost": result["forced_cost"],
                    "voluntary_cost": result["voluntary_cost"],
                    "saving": result["saving"]
                })

    return pd.DataFrame(records)


def bridge_summary(raw):
    table = raw.groupby(["n", "t0", "strategy"], as_index=False).agg(
        mean_cost=("cost", "mean"),
        se=("cost", "sem"),
        forced=("forced_count", "mean"),
        forced_spend=("forced_cost", "mean"),
        saving=("saving", "mean"),
    )
    table["prediction"] = (table.n - 1 - table.saving) / 2
    return table.drop(columns="saving")


def evaluate_bridge(n, constant, adaptive, trials, rng):
    records = []
    for trial in range(trials):
        edges = generate_weighted_graph(n, rng)
        rng.shuffle(edges)
        _, optimum = kruskal(n, edges)
        runs = {
            "Constant": online_bridge(n, edges, constant, adaptive=False),
            "Adaptive": online_bridge(n, edges, adaptive),
            "Bridge only": online_bridge(n, edges, 0, adaptive=False),
            "Greedy": online_threshold(n, edges, 1.0),
        }
        for strategy, run in runs.items():
            assert run["success"] and run["total_weight"] >= optimum - 1e-10
            records.append(
                dict(
                    n=n,
                    trial=trial,
                    strategy=strategy,
                    cost=run["total_weight"],
                    offline=optimum,
                )
            )
    return pd.DataFrame(records)

def component_sweep(n, thresholds, rng):
    edges = sorted(generate_weighted_graph(n, rng))
    dsu = DSU(n)

    counts = []
    j = 0

    for t in thresholds:
        while j < len(edges) and edges[j][0] <= t:
            dsu.union(edges[j][1], edges[j][2])
            j += 1
        counts.append(dsu.components)

    return np.array(counts)

def threshold_scaling(n, train_trials, test_trials, rng):
    tc = np.log(n) / n
    thresholds = np.linspace(0.4 * tc, 2 * tc, 81)

    #we split into training and testing stage to avoid downwards selection
    train_counts = np.array([
        component_sweep(n, thresholds, rng)
        for _ in range(train_trials)
    ])

    train_costs = (
        (n - 1) * thresholds / 2
        + (train_counts.mean(axis=0) - 1) / 2
    )

    idx = np.argmin(train_costs)
    optimal_threshold = thresholds[idx]

    test_counts = np.array([
        component_sweep(n, [optimal_threshold], rng)[0]
        for _ in range(test_trials)
    ])

    test_costs = (
        (n - 1) * optimal_threshold / 2
        + (test_counts - 1) / 2
    )

    return {
        "n": n,
        "optimal_threshold": optimal_threshold,
        "train_cost": train_costs[idx],
        "test_cost": test_costs.mean(),
        "test_se": test_costs.std(ddof=1) / np.sqrt(test_trials),
        "threshold_ratio": optimal_threshold / tc,
        "cost_ratio": 2 * test_costs.mean() / np.log(n)
    }

if __name__ == "__main__":
    rng = np.random.default_rng(42)

    sizes = [10, 20, 50, 100, 200]

    results = [
        threshold_scaling(n, 900, 100, rng)
        for n in sizes
    ]

    df = pd.DataFrame(results)
    print(df.round(5).to_string(index=False))

    
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))

    n_values = df["n"]
    n_curve = np.geomspace(10, 200, 300)

    axes[0].plot(
        n_values, df["threshold_ratio"],
        "o-", label="Empirical"
    )
    axes[0].axhline(
        1, color="black", linestyle="--",
        label="Asymptotic limit"
    )

    axes[0].set_xscale("log")
    axes[0].set_xlabel("Number of vertices")
    axes[0].set_ylabel(r"$nt^*/\ln n$")
    axes[0].set_title("Optimal threshold scaling")
    axes[0].legend()
    axes[0].grid(alpha=0.3)

    axes[1].plot(
        n_values, df["cost_ratio"],
        "o-", label="Empirical"
    )
    axes[1].plot(
        n_curve, 1 + 1 / np.log(n_curve),
        "--", color="orange",
        label="Finite-size approximation"
    )
    axes[1].axhline(
        1, color="black", linestyle="--",
        label="Asymptotic limit"
    )

    axes[1].set_xscale("log")
    axes[1].set_xlabel("Number of vertices")
    axes[1].set_ylabel(r"$2F(t^*)/\ln n$")
    axes[1].set_title("Optimal expected cost scaling")
    axes[1].legend()
    axes[1].grid(alpha=0.3)

    plt.tight_layout()
    plt.show()