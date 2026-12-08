import json
import os
import subprocess
import sys

import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLKIT = os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit")
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, TOOLKIT)
import analysis  # noqa: E402
import relabel  # noqa: E402


def test_unigram_precision():
    assert relabel.unigram_precision("The cat sat", "a cat sat down") == pytest.approx(2 / 3)
    assert relabel.unigram_precision("", "x") is None


def test_mh_single_stratum_equals_crude_rr():
    rr, lo, hi = analysis.mantel_haenszel_rr([(10, 100, 5, 100)])
    assert rr == pytest.approx(2.0)
    assert lo < 2.0 < hi


def test_mh_no_events_is_none():
    assert analysis.mantel_haenszel_rr([(0, 50, 0, 50)]) == (None, None, None)


def test_verdict_bands():
    assert analysis.verdict(2.0, 1.2, 3.0) == "supported"
    assert analysis.verdict(0.5, 0.3, 0.9) == "reversed"
    assert analysis.verdict(1.0, 0.7, 1.4) == "tie"
    assert analysis.verdict(1.3, 0.5, 3.0) == "inconclusive"


def test_split_halves_sizes_and_order():
    rows = [{"overlap": v, "doc": 0, "idx": i} for i, v in enumerate([0.9, 0.1, 0.5, 0.3, 0.7])]
    low, high = analysis.split_halves(rows)
    assert len(low) == 2 and len(high) == 3
    assert max(r["overlap"] for r in low) <= min(r["overlap"] for r in high)


def test_released_totals():
    assert len(relabel.storysumm()) == 580
    assert len(relabel.verigray()) == 2044
    assert len(relabel.farebio()) == 1458


def _run(out_dir):
    env = dict(os.environ, PYTHONPATH=TOOLKIT)
    return subprocess.run([sys.executable, os.path.join(PKG, "scripts", "run_primary.py"), out_dir],
                          capture_output=True, text=True, env=env)


def test_runner_refuses_without_valid_seal(tmp_path):
    seal = os.path.join(PKG, "results", "freeze.json")
    if not os.path.exists(seal):
        pytest.skip("not sealed yet")
    from prt.integrity import check_seal
    if check_seal(PKG):
        assert _run(str(tmp_path / "out")).returncode != 0


def test_runner_refuses_overwrite(tmp_path):
    from prt.integrity import check_seal
    seal = os.path.join(PKG, "results", "freeze.json")
    if not os.path.exists(seal) or check_seal(PKG):
        pytest.skip("needs an intact seal")
    out = tmp_path / "out"
    out.mkdir()
    (out / "primary.json").write_text(json.dumps({"existing": True}))
    proc = _run(str(out))
    assert proc.returncode != 0
    assert json.loads((out / "primary.json").read_text()) == {"existing": True}


def test_category_pattern_reads_invalid_json():
    sys.path.insert(0, os.path.join(PKG, "scripts"))
    import run_primary
    m = run_primary.CATEGORY.search('{\n  "primary_category": "Hedging Removal",\n  "cues": [broken')
    assert m.group(1).lower() in analysis.REFRAMING
