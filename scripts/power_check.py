"""Discriminating-power check on the development slice (StorySumm) before the seal."""
import json
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import analysis  # noqa: E402
import relabel  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "..", "results", "dev", "power_check.json")

# Totals already exposed by the baseline recount (results/baseline/recount.json): false-negative revisions.
EVAL_EVENTS = {"verigray": 34, "farebio": 50}


def main():
    strata, _ = analysis.strata_for({"storysumm": relabel.storysumm()})
    rr, lo, hi = analysis.mantel_haenszel_rr(list(strata.values()))
    events = sum(EVAL_EVENTS.values())
    hw = analysis.projected_halfwidth(events)
    out = {
        "dev_slice": "storysumm",
        "dev_strata_low_vs_high": strata,
        "dev_rr": rr, "dev_lo95": lo, "dev_hi95": hi,
        "eval_events_false_negative": events,
        "eval_projected_log_halfwidth": hw,
        "eval_projected_ci_at_rr1": [math.exp(-hw), math.exp(hw)],
        "eval_mde_rr_80pct_power": math.exp((1.96 + 0.84) * hw / 1.96),
        "eval_projected_ci_halves_thirds": {
            "halves": [math.exp(-hw), math.exp(hw)],
            "thirds_low_vs_high": [math.exp(-1.96 * math.sqrt(2 / (events / 3))), math.exp(1.96 * math.sqrt(2 / (events / 3)))],
        },
    }
    from prt.integrity import open_new
    with open_new(OUT) as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
