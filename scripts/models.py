"""Resource model v1. Nonnegative quantities in one unit per calculation."""

import math as m
from statistics import NormalDist


def require(test):
    if not test:
        raise ValueError("domain or contract")


def pos(*xs):
    require(all(type(x) in (float, int) and m.isfinite(x) and x >= 0 for x in xs))


def prob(*xs):
    pos(*xs)
    require(all(x <= 1 for x in xs))


def ratio(x, y):
    return x / y if y else None


def placement(t, r, h, p):
    pos(t, r, h)
    prob(p)
    return dict(delta=t - r - p * (t + h), threshold=ratio(t - r, t + h))


def granularity(B, R, r, h, k, limit, allowed=None):
    pos(B, R, r, h)
    require(type(limit) is int and 0 <= limit <= 100000)
    fixed = not isinstance(k, list)
    if fixed:
        pos(k)
    else:
        require(len(k) == limit)
    costs = {}
    for n in range(limit + 1):
        if allowed is not None and n not in allowed:
            continue
        if n == 0:
            costs[n] = B + R
            continue
        a = k if fixed else k[n - 1]
        pos(a)
        if a <= n:
            costs[n] = B + n * r + a * (R / n + h)
    x = m.sqrt(k * R / r) if fixed and r and k * R else None
    y = B + 2 * r * x + k * h if x else None
    best = min(costs, key=costs.get) if costs else None
    ref = min((v for n, v in costs.items() if n), default=None)
    return dict(
        best=best,
        cost=costs.get(best),
        mono=costs.get(0),
        continuous=x,
        avg=R / x if x else None,
        main=B + r * x if x else None,
        lower_ref=y,
        gap=ref - y if ref is not None and y is not None else None,
    )


def merge(a, b, j, A, B, r, h):
    prob(a, b, j)
    pos(A, B, r, h)
    require(j <= min(a, b) and a + b - j <= 1 + 1e-14)
    u = a + b - j
    return dict(
        union=u,
        jaccard=ratio(j, u),
        a_given_b=ratio(j, b),
        b_given_a=ratio(j, a),
        saving=r + h * j - (a - j) * B - (b - j) * A,
    )


def read(q, c, f, miss, critical=False):
    prob(q)
    pos(c, f, miss)
    return critical or q * miss > c + (1 - q) * f


def routing(gold, actual, size, importance, beta):
    g, a = set(gold), set(actual)
    tp = len(a & g)
    pos(beta, *size.values(), *importance.values())
    require(beta > 0)

    def mass(s, d):
        return sum(d[i] for i in s)

    return dict(
        tp=tp,
        fp=len(a - g),
        fn=len(g - a),
        precision=ratio(tp, len(a)),
        recall=ratio(tp, len(g)),
        fbeta=ratio((1 + beta**2) * tp, beta**2 * len(g) + len(a)),
        excess=ratio(mass(a - g, size), mass(a, size)),
        missing=ratio(mass(g - a, importance), mass(g, importance)),
    )


def partition(sizes, core, deps, tasks, r, h, batch=False):
    """Enumerate core plus unlabeled direct groups. Ideal routing."""
    keys = sorted(sizes)
    pos(*sizes.values(), r, h)
    require(set(core) <= set(keys) and len(set(keys) - set(core)) <= 8 and tasks)

    def closure(s):
        s = set(s)
        while True:
            require(s <= set(keys))
            t = s.union(*(deps.get(x, []) for x in s))
            if s == t:
                return s
            s = t

    main = closure(core)
    needs = [(closure(d), w) for d, w in tasks]
    prob(*(w for d, w in needs))
    require(m.isclose(sum(w for d, w in needs), 1, rel_tol=1e-12))

    def groups(todo, p):
        if not todo:
            yield p
            return
        for i in range(len(p) + 1):
            q = [x[:] for x in p] + ([[]] if i == len(p) else [])
            q[i].append(todo[0])
            yield from groups(todo[1:], q)

    best = None
    count = 0
    for p in groups(sorted(set(keys) - main), [sorted(main)]):
        count += 1
        z = [sum(sizes[x] for x in g) for g in p]
        cost = z[0] + r * (len(p) - 1)
        for d, w in needs:
            hits = [z[i] for i in range(1, len(p)) if d.intersection(p[i])]
            cost += w * (sum(hits) + h * (bool(hits) if batch else len(hits)))
        if best is None or cost < best[0]:
            best = cost, p
    return dict(cost=best[0], groups=best[1], enumerated=count)


def wilson(x, n, alpha=0.05):
    require(type(x) is type(n) is int and 0 <= x <= n and 0 < alpha < 1)
    if not n:
        return None
    z = NormalDist().inv_cdf(1 - alpha / 2)
    p = x / n
    a = x + z * z / 2
    b = z * m.sqrt(n * p * (1 - p) + z * z / 4)
    return [max(0, (a - b) / (n + z * z)), min(1, (a + b) / (n + z * z))]


def estimate(counts):
    require(all(type(i) is int and i >= 0 for i in counts))
    n = len(counts)
    x = sum(i > 0 for i in counts)
    return dict(p=ratio(x, n), mean_reads=ratio(sum(counts), n), wilson=wilson(x, n))


def amount(value):
    """Parse bounded base-10 inputs exactly. Strings preserve caller precision."""
    from decimal import Decimal
    from fractions import Fraction

    require(type(value) in (str, int, float) and len(str(value)) <= 64)
    number = Decimal(str(value))
    require(number.is_finite() and abs(number.as_tuple().exponent) <= 64)
    return Fraction(number)


def roi(horizon, saving, setup, fixed, per=0):
    # Allow one representation step at a recovery boundary for legacy floats.
    # Decimal strings and integers use strict arithmetic throughout.
    values = (horizon, saving, setup, fixed, per)
    H, d, F, f, v = map(amount, values)
    require(min(H, F, f, v) >= 0)
    investment = F + f + H * v
    net = H * d - investment
    margin = d - v
    recovery = None
    approximate = any(type(x) is float for x in values[1:]) and not any(
        isinstance(x, str) for x in values[1:]
    )
    if margin > 0:
        recovery = m.ceil((F + f) / margin)
        if approximate and recovery > 1:
            lower = (recovery - 1) * margin
            if F + f - lower <= m.ulp(float(F + f)):
                recovery -= 1
    if (
        approximate
        and margin > 0
        and H == recovery
        and abs(net) <= m.ulp(float(investment))
    ):
        net = 0
    return dict(
        net=float(net),
        roi=float(net / investment) if investment else None,
        break_even=recovery,
    )


def frontier(rows):
    # Supply feasible rows in minimization form after aggregating scenarios.
    require(rows and all(len(x) == len(rows[0]) and x for x in rows))
    for row in rows:
        pos(*row)
    return [
        i
        for i, x in enumerate(rows)
        if not any(all(a <= b for a, b in zip(y, x)) and y != x for y in rows)
    ]


def ecosystem(skills):
    d = c = a = 0
    for discovery, activation, body, refs in skills:
        pos(discovery, body)
        prob(activation)
        for k, r, h in refs:
            pos(k, r, h)
        d += discovery
        a += activation
        c += activation * (body + sum(k * (r + h) for k, r, h in refs))
    return dict(total=d + c, activation_mean=ratio(c, a))


def evsi(losses, weights):
    prob(*weights)
    require(
        losses
        and len(losses) == len(weights)
        and m.isclose(sum(weights), 1)
        and all(len(x) == len(losses[0]) and x for x in losses)
    )
    for x in losses:
        pos(*x)

    def avg(v):
        return sum(a * b for a, b in zip(v, weights))

    return min(map(avg, zip(*losses))) - avg(map(min, losses))


def counts(*values):
    """Exact nonnegative observations. Booleans are not counts."""
    require(all(type(v) is int and v >= 0 for v in values))


def key(value):
    require(type(value) is str and value.strip())
    return value


def recovery(rows):
    """Sum matched loads before taking means, including each rescue exactly once."""
    sums = dict(full=0, kept=0, lookup=0, rescue=0, retries=0, rescue_ms=0)
    rescued = reads = 0
    for row in rows:
        for name in sums:
            counts(row[name])
            sums[name] += row[name]
        counts(row["reads"], row["rescues"])
        require(row["rescues"] or not (row["rescue"] or row["rescue_ms"]))
        reads += row["reads"]
        rescued += row["rescues"]
    net = sums["full"] - sum(sums[k] for k in ("kept", "lookup", "rescue", "retries"))
    return dict(
        **sums,
        reads=reads,
        rescues=rescued,
        net=net,
        mean_net=ratio(net, len(rows)),
        reduction=ratio(net, sums["full"]),
    )
