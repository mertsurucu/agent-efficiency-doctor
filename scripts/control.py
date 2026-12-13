"""Pure checks for externally managed artifacts. No writes."""

import math as m

from judge import digest
from models import pos, require


def restore(current, expected, backup, original):
    if digest(current) != expected or digest(backup) != original:
        raise ValueError("conflict")
    return backup


def tokenize(text, encoder=None, verified=False, chars_per_token=None):
    if encoder and verified:
        return dict(status="exact", value=len(encoder(text)))
    if not chars_per_token:
        return dict(status="NOT_MEASURED", value=None)
    a, b = chars_per_token
    require(0 < a <= b)
    return dict(status="estimated", value=[len(text) / b, len(text) / a])


def risk_upper(n, alpha=0.05):
    require(type(n) is int and n >= 0 and 0 < alpha < 1)
    return -m.expm1(m.log(alpha) / n) if n else None


def minimum(width, distance, alpha, beta):
    require(width > 0 and distance > 0 and 0 < alpha < 1 and 0 < beta < 1)
    return m.ceil(
        (width * (m.sqrt(-m.log(alpha)) + m.sqrt(-m.log(beta))) / distance) ** 2 / 2
    )


def monitor(old, new, threshold):
    pos(threshold, *old.values(), *new.values())
    require(set(old) == set(new))
    return sorted(k for k in old if abs(new[k] - old[k]) > threshold)
