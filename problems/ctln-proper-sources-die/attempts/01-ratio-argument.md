# Proof (UNVERIFIED)
**Theorem.** In a CTLN with $\theta,\delta>0$, $0<\varepsilon<1$, if $j$ has no incoming edge and $j\to k$, then $x_j(t)\to0$ for every $x(0)\ge0$.

Write $y_i=\theta+\sum_lW_{il}x_l$, $S=\sum_ix_i$. Solutions stay nonnegative, are $C^1$, and $x_i\le M:=\max(\theta,\max_i x_i(0))$.

**Step 1 (threshold).** Each off-diagonal $W_{il}\ge-(1+\delta)$, so $[y_i]_+\ge y_i\ge\theta-(1+\delta)(S-x_i)$ and $S'\ge n(\theta-(1+\delta)S)+\delta S$. Hence $\liminf S\ge\theta/(1+\delta-\delta/n)>\theta/(1+\delta)$. Fix $\eta>0$, $T$ with $S\ge\theta/(1+\delta)+\eta$ for $t\ge T$. As $j$ has no incoming edge, $y_j=\theta-(1+\delta)(S-x_j)\le(1+\delta)(x_j-\eta)$ (*). If $x_j(t_0)\le\eta$ for some $t_0\ge T$, then $y_j\le0$, so $x_j'=-x_j$ from $t_0$ on, and $x_j\to0$. Suppose instead $x_j>\eta$ on $[T,\infty)$.

**Step 2 ($k$ catches up).** $y_k-y_j=\sum_{i\ne j,k}(W_{ki}+1+\delta)x_i+(1+\delta)x_k-(1-\varepsilon)x_j\ge(1+\delta)x_k-(1-\varepsilon)x_j$ (**). Let $d=x_k-x_j$. If $y_j>0$: $d'\ge-d+y_k-y_j\ge\delta x_k+\varepsilon x_j$. If $y_j\le0$: $d'\ge-d$. When $d<0$, $x_j\ge|d|$, so $d'\ge\varepsilon|d|$ in both cases. Hence $\liminf d\ge0$. With $x_j>\eta$: $x_k\ge\eta/2$ eventually and $r:=x_j/x_k$ has $\limsup r\le1$.

**Step 3 (ratio decays).** $(\log r)'=[y_j]_+/x_j-[y_k]_+/x_k$.
- $y_j\le0$: $(\log r)'\le0$.
- $y_j>0$: by (**), and $1/x_k=r/x_j$, $(\log r)'\le\frac{y_j}{x_j}(1-r)-(1+\delta)+(1-\varepsilon)r$. If $r\le1$, (*) gives $y_j/x_j\le(1+\delta)(1-\kappa)$, $\kappa=\eta/M$, so $(\log r)'\le-(\delta+\varepsilon)r-\kappa(1+\delta)(1-r)\le-\min(\delta+\varepsilon,\kappa(1+\delta))$. If $1<r\le1+\rho$, $(\log r)'\le-(1+\delta)+(1-\varepsilon)(1+\rho)\le-(\delta+\varepsilon)/2$ for small $\rho$.

So for large $t$, $(\log r)'\le-c<0$ whenever $y_j>0$, and $\le0$ otherwise.

**Step 4.** On an interval of length $L$ let $P$ be the time with $y_j>0$. Off it $x_j'=-x_j\le-\eta$; on it $x_j'\le(1+\delta)M$. Since $\eta<x_j\le M$: $|P|\ge(\eta L-M)/((1+\delta)M+\eta)\to\infty$. Thus $\log r\to-\infty$, but $r\ge\eta/M$. Contradiction. $\square$

The legal-range upper bound on $\varepsilon$ is not used, only $\varepsilon<1$.
