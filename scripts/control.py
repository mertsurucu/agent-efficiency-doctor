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


def evidence_hashes(directory):
    """Hash fixed artifact names locally. Never interpret their contents."""
    import hashlib
    from pathlib import Path

    root = Path(directory)
    require(root.is_dir() and not root.is_symlink())

    def file_hash(p):
        require(not p.is_symlink() and p.is_file() and p.stat().st_size <= 64_000_000)
        with p.open("rb") as stream:
            return hashlib.file_digest(stream, "sha256").hexdigest()

    result = {
        name: file_hash(root / (name + ".bin"))
        for name in ("baseline", "candidate", "workload", "oracle", "rubric")
    }
    scripts = Path(__file__).resolve().parent
    result["evaluator"] = digest(
        {
            name: file_hash(scripts / name)
            for name in ("judge.py", "control.py", "models.py", "doctor.py")
        }
    )
    return result


def required_pairs(plan, alpha):
    """Conservative joint 80% power for the four existing lower tests per candidate."""
    from models import prob

    target = plan["review"]["expected"]
    prob(target["success_abs"])
    required = {}
    thresholds = {
        "quality": -plan["epsilon"],
        "success": -plan["success_margin"],
        "success_abs": plan["min_success"],
        "saving": plan["saving_min"],
    }
    cap = plan["cap"]
    for key, threshold in thresholds.items():
        value = target[key]
        limit = cap if key == "saving" else 1
        require(type(value) in (float, int) and -limit <= value <= limit)
        gap = value - threshold
        width = 1 if key == "success_abs" else 2 * limit
        # One extra cluster protects the strict threshold on equality.
        required[key] = (
            minimum(width, gap, alpha / (4 * plan["candidates"]), 0.20 / 4) + 1
        )
    require(0 <= target["success_abs"] - target["success"] <= 1)
    return max(required.values())


def verify_evidence(data, pin, public_key, directory):
    """Verify a detached custodian signature over the frozen plan and observations."""
    from cryptography.exceptions import InvalidSignature
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    from judge import POLICY

    plan = data["plan"]
    require(pin == digest([plan, POLICY]))
    review = plan["review"]
    require(type(review["version"]) is int and review["version"] == 1)
    message = bytes.fromhex(
        digest(["aed-review-v1", pin, data["pairs"], data["attestation"]])
    )
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(public_key)).verify(
            bytes.fromhex(data["signature"]), message
        )
    except InvalidSignature:
        return {"status": "INVALID_SIGNATURE"}
    require(
        all(
            data["attestation"][field] is True
            for field in ("sealed", "no_leakage", "independent_review")
        )
    )
    ids = plan["ids"]
    families = review["families"]
    require([p["id"] for p in data["pairs"]] == ids and len(ids) == len(set(ids)))
    require(
        isinstance(families, list) and isinstance(review["development_families"], list)
    )
    require(
        all(
            isinstance(f, str) and f.strip() == f and f
            for f in families + review["development_families"]
        )
    )
    require(all(type(i) in (str, int) for i in ids))
    require(len(ids) == len(families) == len(set(families)))
    require(not set(families).intersection(review["development_families"]))
    require(review["artifacts"] == evidence_hashes(directory))
    n = required_pairs(plan, POLICY["alpha"])
    return {"status": "PASS" if len(ids) >= n else "UNDERPOWERED", "required_pairs": n}
