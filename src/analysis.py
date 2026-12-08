"""Median-split risk of label revision by source overlap, pooled over datasets."""
import math

import relabel

# The released FaRE-Bio taxonomy has no "semantic reframing" label; hedging removal is the reframing-type category present.
REFRAMING = {"hedging removal"}


def split_halves(rows):
    """Low and high overlap halves within one dataset. Ties are broken by (doc, idx); an odd middle row goes high."""
    scored = [r for r in rows if r["overlap"] is not None]
    scored.sort(key=lambda r: (r["overlap"], str(r["doc"]), r["idx"]))
    k = len(scored) // 2
    return scored[:k], scored[k:]


def revised(r):
    return r["orig_faithful"] and not r["new_faithful"]


def mantel_haenszel_rr(strata):
    """strata: list of (a, n1, c, n0) with a events of n1 exposed, c events of n0 unexposed.
    Returns (rr, lo95, hi95) with the Greenland-Robins variance of log rr."""
    num = sum(a * n0 / (n1 + n0) for a, n1, c, n0 in strata)
    den = sum(c * n1 / (n1 + n0) for a, n1, c, n0 in strata)
    if num == 0 or den == 0:
        return None, None, None
    rr = num / den
    p = sum((n1 * n0 * (a + c) - a * c * (n1 + n0)) / (n1 + n0) ** 2 for a, n1, c, n0 in strata)
    var = p / (num * den)
    se = math.sqrt(var)
    return rr, rr * math.exp(-1.96 * se), rr * math.exp(1.96 * se)


def verdict(rr, lo, hi, margin=(0.6, 1.0 / 0.6)):
    if rr is None:
        return "inconclusive: no events in one arm"
    if lo > 1.0:
        return "supported"
    if hi < 1.0:
        return "reversed"
    if margin[0] <= lo and hi <= margin[1]:
        return "tie"
    return "inconclusive"


def faithful_rows(rows):
    out = []
    for r in rows:
        if r["orig_faithful"]:
            r = dict(r)
            r["overlap"] = relabel.unigram_precision(r["sentence"], r["source"])
            out.append(r)
    return out


def strata_for(datasets):
    """datasets: mapping name to sentence rows. Returns per-dataset (a, n1, c, n0) with low overlap as exposed."""
    strata, halves = {}, {}
    for name, rows in datasets.items():
        low, high = split_halves(faithful_rows(rows))
        strata[name] = (sum(map(revised, low)), len(low), sum(map(revised, high)), len(high))
        halves[name] = (low, high)
    return strata, halves


def projected_halfwidth(events_total):
    """Half-width of the 95% interval of log rr when events split evenly over two arms of equal size."""
    per_arm = events_total / 2
    return 1.96 * math.sqrt(2 / per_arm)
