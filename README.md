# Buying a spanning tree one edge at a time

**How much should we pay for an edge today if we have to finish the network and can't go back to an offer we rejected?**

We want to connect $n$ vertices by buying edges. Every pair of vertices is offered once, in random order, at an independent uniform price between 0 and 1. We know which pairs will be offered, but we only see a price when its offer arrives, and we have to accept or reject it on the spot.

**Main result:** the best fixed price cap is about $\ln n/n$. This is also the point where a random graph becomes connected.

![Selected caps relative to ln n / n, and their costs on new graphs with 95% intervals](figures/05_scaling.png)

## The policy

We buy an edge if it joins two separate trees and one of these holds:

- its price is at most the cap $t$, or
- rejecting it would make it impossible to finish the network.

The second rule guarantees a spanning tree for every arrival order. Without it, our capped policy finished only 445 of 500 new graphs on 50 vertices.

## What we proved

Let $t_n^*$ be the fixed cap with the lowest expected cost. As $n$ grows,

$$
t_n^* \sim \frac{\ln n}{n}
\qquad\text{and}\qquad
\text{expected cost at } t_n^* \sim \frac{\ln n}{2}.
$$

Two other costs help put this in context:

- **Greedy**, which buys every edge that joins two trees, costs $(n-1)/2$ on average.
- **Seeing all prices in advance** brings the expected cost down to about 1.202 for large $n$, a theorem of Frieze.

### Why connectivity matters

Take only the edges that cost at most $t$. They form a random graph, usually with several separate components. If there are $k$ components, any spanning tree needs at least $k-1$ edges above the cap to join them. **Our policy buys exactly that many.**

Choosing a cap is therefore a trade-off:

- **Too low:** many vertices have no cheap edges, so we are forced into many expensive purchases.
- **Too high:** we rarely have to exceed the cap, but we pay more for ordinary purchases.

The balance is near $\ln n/n$, where we expect about one expensive purchase. The full proof is in [notebook 5](notebooks/05_fixed_threshold_scaling.ipynb).

## What we found in simulations

### Testing the best fixed cap

For each size we compared 81 caps on 900 graphs, then tested the winner on 100 new graphs. The new graphs matter because the lowest of 81 noisy averages tends to be too low.

At 200 vertices the selected cap was 0.0265, which matches $\ln(200)/200$. Its average cost was **3.106** (95% interval 3.008 to 3.204), still 17% above $\frac12\ln n$. The cap settles quickly, but the cost approaches its limit slowly.

### Fixed cap or rising cap?

We also tried a cap that rises as offers run out. We chose the starting caps on 100 graphs per size, then compared both policies on the same 500 new graphs.

| Vertices | Fixed cap | Rising cap |
|---:|---:|---:|
| 10 | 1.559 | 1.750 |
| 20 | 1.989 | 2.001 |
| 30 | 2.253 | 2.075 |
| 50 | 2.567 | 2.212 |

The fixed cap was cheaper at 10 vertices and the rising cap at 30 and 50. At 50 it saved 13.8%. At 20 vertices the difference is too small to tell which is better. This comparison used a coarser set of caps than the study above. Details are in [notebook 4](notebooks/04_adaptive_online_algorithms.ipynb).

## How the code works

- **Would this edge close a cycle?** A [disjoint-set structure](src/dsu.py) keeps track of which vertices are already connected.
- **Can we safely reject it?** A [breadth-first search](src/online.py) looks for another route through edges we have bought or not yet seen. If there is none, we have to buy the edge.
- **How do we test many caps quickly?** The expected cost depends only on the number of components $k$, and equals $\frac12[(n-1)t+k-1]$. The [component sweep](src/experiments.py) sorts the edges once and counts components as the cap rises, so we don't have to rerun the policy for each cap. For $q$ caps on one graph, the worst-case time drops from $O(qn^4)$ to $O(n^2\log n+q)$.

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

We used Python 3.12. From the project folder, in a fresh environment:

```bash
python -m pip install -r requirements.txt
python -m unittest discover -v
```

Then open the notebooks in VS Code or Jupyter with that environment as the kernel. The [tests](tests/) cover the graph generators, the disjoint-set structure, Kruskal's algorithm and the basic price cap. They don't yet cover the rule that guarantees completion or the component sweep.

## Limitations and next steps

- We assume independent uniform prices and random arrival order. The completion guarantee holds for any prices and order, but the cost results don't.
- The buyer has to know in advance which pairs will be offered.
- At 30 and 50 vertices the best rising cap started at the smallest positive value we tried. A finer grid is needed before we can say where the rising cap starts to win.
- **Open question:** can a rising cap keep the expected cost bounded as the graph grows?

## References

- [Connectivity in random graphs, chapter 4](https://www.math.cmu.edu/users/af1p/Teaching/RandomGraphs/Undergraduate/BOOK.pdf#page=81)
- [Frieze (1985), On the value of a random minimum spanning tree problem](https://www.math.cmu.edu/~af1p/Texfiles/MST.pdf)
- [Addendum on the limiting variance of the minimum spanning tree weight](https://www.math.chalmers.se/~wastlund/sj110add.pdf)
