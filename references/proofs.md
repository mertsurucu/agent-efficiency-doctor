# Derivations and boundary cases

These results are conditional on the [model assumptions](models.md). Check the workload before transferring them.

## Expected load and placement

Write load as a fixed entry plus a sum of read indicators times payload and overhead. Linearity gives $E[S]+\sum_i p_i(R_i+h_i)$ even for correlated indicators. Replace probabilities by expected counts for repeated fixed-cost reads. For variable costs average realized sums, since frequency and cost can covary. Charge a shared wrapper once. Cumulative differences telescope only within ordered streams with known origins. Their sum cannot identify peak occupancy.

Deferral saves $t-r-p(t+h)$. For $t+h>0$, strict improvement requires $p<(t-r)/(t+h)$. If the denominator vanishes the gain is $-r$. If $r\ge t$, no strict gain is possible. This test assumes other costs stay fixed.

## How many references?

With fixed expected reads $k$ and $N>0$, the cost is $B+Nr+kR/N+kh$. Its first two derivatives are $r-kR/N^2$ and $2kR/N^3$. For positive $kR$ and $r$, strict convexity gives a unique continuous minimum at $\sqrt{kR/r}$. Independently,

$$Nr+kR/N-2\sqrt{krR}=(\sqrt{Nr}-\sqrt{kR/N})^2\ge0.$$

Equality gives average file size $\sqrt{Rr/k}$ and entry size $B+\sqrt{krR}$. Compare feasible neighbors on both sides, respecting $k\le N$, and separately compare the unsplit option. If $kR=0$, routing dominates among positive counts. If $r=0$ and $kR>0$, cost decreases without a finite unconstrained minimum.

Variable $k(N)$ adds $k'(N)(R/N+h)$ to the derivative with $k$ evaluated at $N$. Reading a constant fraction $a$ gives $B+aR+N(r+ah)$, increasing for positive combined overhead. Enumerate discontinuous cases directly.

For unequal blocks, each next block joins the core, an existing group or one new group. Ordering groups by first appearance covers every unlabeled partition by induction. Dependency closure terminates because a finite set can only grow finitely often. Optimality applies only within this search space and the assumed routing policy.

## Joint demand and routing

The probability of either read is $a+b-j$ by inclusion-exclusion. Subtract the merged expectation from the separate one.

$$2r+a(A+h)+b(B+h)-r-(a+b-j)(A+B+h)=r+jh-(a-j)B-(b-j)A.$$

Even equal 50% marginals permit disjoint or identical reads. Divide the intersection by a positive marginal for conditional demand. For required set $G$ and actual set $D$, substituting precision and recall gives $F_\beta=(1+\beta^2)|G\cap D|/(\beta^2|G|+|D|)$, undefined when both sets are empty.

With demand probability $q$, miss loss $m$, read cost $c$ and false-positive penalty $f$, read when $qm>c+(1-q)f$. For $m+f>0$ this means $q>(c+f)/(m+f)$. Otherwise there is no strict gain. Joint costs require joint decisions. Always read critical material.

## Investment and quality

Conditional expectation gives the activation and escalation mixtures. Information has nonnegative expected value before acquisition cost because an observer can retain the original action. With fixed investment $F$, saving $d$ and maintenance $v$, net return after $H$ tasks is $H(d-v)-F$. For $d>v$, the first nonnegative return occurs at $\lceil F/(d-v)\rceil$. Otherwise positive return is impossible. ROI divides net return by investment and is undefined at zero investment.

A weighted mean with nonnegative weights summing to one stays in [0, 1]. Assign missing mass zero and one for deterministic endpoints. With fixed weights, subtraction distributes over criteria. A change of $\Delta Q$ equals $100\Delta Q$ percentage points. Relative change requires a positive baseline. Dividing aggregate verified quality by aggregate cost weights individual ratios by cost when all costs are positive.

## Uncertainty

Inverting $n(\hat p-p)^2\le z^2p(1-p)$ gives the approximate Wilson interval with endpoints $(x+z^2/2\pm z\sqrt{n\hat p(1-\hat p)+z^2/4})/(n+z^2)$. Zero errors in independent Bernoulli trials has probability $(1-p)^n$, giving the exact one-sided upper bound $1-\alpha^{1/n}$. A beta prior updates by adding successes and failures to its shape parameters. Credible intervals depend on that prior.

For independent paired differences in a fixed range of width $w$, solve Hoeffding's one-tail bound $\exp(-2nh^2/w^2)=a$ to obtain $h=w\sqrt{-\log(a)/(2n)}$. A union bound across four lower tests per candidate needs no independence between endpoints. Requiring separation $d$ greater than the sum of radii at error levels $a,b$ yields the [planning rule](validation.md).

Normal planning instead gives approximately $((z_{1-a}+z_{1-b})\sigma/d)^2$ pairs, rounded up. This approximation cannot certify power for the bounded test. For noninferiority, separation equals the expected difference plus the allowed loss. Equivalence by two one-sided tests requires the matching central $1-2a$ interval strictly inside both margins. A nonsignificant difference is insufficient. Standardized paired effects are undefined at zero variance.
