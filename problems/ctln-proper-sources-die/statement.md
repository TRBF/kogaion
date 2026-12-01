# ctln-proper-sources-die

**Source:** C. Lienkaemper, PhD thesis (arXiv:2209.07583, 2022), Conjecture 10.2; C. Curto, K. Morrison (arXiv:2301.12638), Open Question 13; K. Morrison, C. Curto (arXiv:1804.01487), Conjecture 2.

## Verbatim
- Open Question 13: "A proper source of a graph $G$ is a source node $j$ that has at least one outgoing edge, $j\to k$ for $k\neq j$. In numerical experiments, we have observed that proper sources of CTLNs always seem to "die" – that is, their activity $x_{j}(t)$ tends to zero as $t\to\infty$, regardless of initial conditions. Can we prove this? Some progress on this question was made in [33], but the general conjecture remains open."
- Thesis: "We conjecture that proper sources die in general: Conjecture 10.2. Let j be a source in a graph G. Then lim_{t→∞} x_j(t) = 0."

**Fidelity note:** the displayed Conjecture 10.2 omits "proper" although its lead-in says "proper sources". Read literally it fails for an isolated vertex, which supports a stable fixed point. The target is the proper-source version.

CTLN: $\dot x_i=-x_i+[\theta+\sum_jW_{ij}x_j]_+$, $W_{ii}=0$, $W_{ij}=-1+\varepsilon$ if $j\to i$, $-1-\delta$ if $j\not\to i$ ($i\ne j$); $\theta,\delta>0$, $0<\varepsilon<\delta/(1+\delta)$; $x(0)\ge0$.
