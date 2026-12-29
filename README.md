# How can we get an online minimum spanning tree?

**How should we decide when to accept an edge as new edges come in and no previous edges can be revisited?**

Suppose we want to connect $n$ vertices by purchasing edges based on their weights (or its price). A higher weight means more expensive and we want to minimize the total weight while keeping it connected. Every edge is offered once, in random order, at an independent uniform price between 0 and 1. 

**Main result:** the best fixed threshold is about $\ln n/n$. This is also the point where a random graph becomes connected.

![Selected caps relative to ln n / n, and their costs on new graphs with 95% intervals](figures/05_scaling.png)

## The policy

The policy buys an edge if it joins two separate trees and one of these holds:

- its price is at most the cap $t$, or
- rejecting it would make it impossible to finish the network.

The second rule guarantees a spanning tree for every arrival order. Without it, a capped policy finished only 445 of 500 new graphs on 50 vertices.

## Theoretical results

Let $t_n^*$ be the fixed cap with the lowest expected cost. As $n$ grows,

$$
t_n^* \sim \frac{\ln n}{n}
\qquad\text{and}\qquad
\text{expected cost at } t_n^* \sim \frac{\ln n}{2}.
$$

Two other costs help put this in context:

- Greedy, which buys every edge that joins two trees, costs $(n-1)/2$ on average.
- Seeing all prices in advance brings the expected cost down to about 1.202 for large $n$, a theorem of Frieze.

### Why connectivity matters

Take only the edges that cost at most $t$. They form a random graph, usually with several separate components. If there are $k$ components, any spanning tree needs at least $k-1$ edges above the cap to join them. Our policy buys exactly $k-1$ edges.

Choosing a cap is therefore a trade-off:

- Too low: many vertices have no cheap edges, so the policy is forced to buy more expensive edges.
- Too high: the policy rarely has to exceed the cap, but it acepts weights more leniently.

The balance is near $\ln n/n$, where about one expensive purchase is expected. The full proof is in [notebook 5](notebooks/05_fixed_threshold_scaling.ipynb).

## Simulation results

### Testing the best fixed cap

For each size, 81 caps were compared on 900 graphs, and the winner was tested on 100 new graphs. The new graphs matter because the lowest of 81 noisy averages tends to be too low.

At 200 vertices the selected cap was 0.0265, which matches $\ln(200)/200$. Its average cost was 3.106 (with 95% interval 3.008 to 3.204), still 17% above $\frac12\ln n$. The cap settles quickly, but the cost approaches its limit slowly.

### Fixed cap or rising cap?

The second study tests a cap that rises as offers run out. The starting caps were chosen on 100 graphs per size, and both policies were then compared on the same 500 new graphs.

| Vertices | Fixed cap | Rising cap |
|---:|---:|---:|
| 10 | 1.559 | 1.750 |
| 20 | 1.989 | 2.001 |
| 30 | 2.253 | 2.075 |
| 50 | 2.567 | 2.212 |

The fixed cap was cheaper at 10 vertices and the rising cap at 30 and 50. At 50 it saved 13.8%. At 20 vertices the difference is too small to tell which is better. This comparison used a coarser set of caps than the study above. Details are in [notebook 4](notebooks/04_adaptive_online_algorithms.ipynb).

## How the code works

- **Would this edge close a cycle?** A [disjoint-set structure](src/dsu.py) keeps track of which vertices are already connected.
- **Can it be safely rejected?** A [breadth-first search](src/online.py) looks for another route through edges already bought or not yet seen. If there is none, the policy has to buy the edge.
- **How are many caps tested quickly?** The expected cost depends only on the number of components $k$, and equals $\frac12[(n-1)t+k-1]$. The [component sweep](src/experiments.py) sorts the edges once and counts components as the cap rises, so the policy doesn't have to be rerun for each cap. For $q$ caps on one graph, the worst-case time drops from $O(qn^4)$ to $O(n^2\log n+q)$.

## Notebooks

Each notebook runs on its own and includes saved results.

| Notebook | Question |
|---|---|
| [01 · Random graph connectivity](notebooks/01_random_graph_connectivity.ipynb) | How often is a graph disconnected even though no vertex is isolated? |
| [02 · Minimum spanning trees](notebooks/02_minimum_spanning_trees.ipynb) | How much does it cost to connect everything when all prices are visible? |
| [03 · Online decisions](notebooks/03_online_decisions.ipynb) | How often does a price cap leave the network unfinished? |
| [04 · Adaptive online algorithms](notebooks/04_adaptive_online_algorithms.ipynb) | When is an expensive edge worth buying? |
| [05 · Fixed threshold scaling](notebooks/05_fixed_threshold_scaling.ipynb) | How should a fixed cap scale with graph size? |

## Running the project

The project was tested with Python 3.12. From the project folder, in a fresh environment:

```bash
python -m pip install -r requirements.txt
python -m unittest discover -v
```

Then open the notebooks in VS Code or Jupyter with that environment as the kernel. The [tests](tests/) cover the graph generators, the disjoint-set structure, Kruskal's algorithm and the basic price cap. They also check the completion rule on all 720 arrival orders of a four-vertex graph, and compare the component sweep with a separate graph search.

## Limitations and next steps

- The analysis assumes independent uniform prices and random arrival order. The completion guarantee holds for any prices and order, but the cost results don't.
- We has to know in advance which pairs will be offered.
- At 30 and 50 vertices the best rising cap started at the smallest positive value tried. A finer grid is needed to find where the rising cap starts to win.
- Can a cap that depends only on how many offers have passed keep the expected cost bounded as the graph grows? Other online policies can, as described below.

## Related work

This problem has been studied before, and better policies than a fixed cap are known.

- **Remy, Souza and Steger (2007)** give an online algorithm whose expected cost stays within a constant factor of the offline optimum, even when an adversary chooses the arrival order without knowing the prices.
- **Aldous, Angel and Berestycki (2008 draft)** study the best possible online policy, whose cap depends on the current components and the time left. They show that its expected cost is at least about 1.368 for large $n$, and prove an upper bound of 4 in a closely related model.

This project looks at simpler policies. A fixed cap is easy to describe and analyze, but its expected cost grows like $\frac12\ln n$. It might not perform as good as more complicated (adaptive) caps on larger graphs.

## References

- [Connectivity in random graphs, chapter 4](https://www.math.cmu.edu/users/af1p/Teaching/RandomGraphs/Undergraduate/BOOK.pdf#page=81)
- [Frieze (1985), On the value of a random minimum spanning tree problem](https://www.math.cmu.edu/~af1p/Texfiles/MST.pdf)
- [Remy, Souza and Steger (2007), On an online spanning tree problem in randomly weighted graphs](https://www.cambridge.org/core/journals/combinatorics-probability-and-computing/article/on-an-online-spanning-tree-problem-in-randomly-weighted-graphs/8B080752B2AABEBB6D012D077A901DE7)
- [Aldous, Angel and Berestycki (2008 draft), Online random weight minimal spanning trees and a stochastic coalescent](https://www.stat.berkeley.edu/~aldous/Research/OP/Beres2008.pdf)
- [Addendum on the limiting variance of the minimum spanning tree weight](https://www.math.chalmers.se/~wastlund/sj110add.pdf)
