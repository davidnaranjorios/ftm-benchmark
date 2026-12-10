"""Checks on the generated decision cases: exactness, margins, robustness and twins."""
import difflib
import json

import pytest

from ftm_cases import FAMILIES, MARGIN
from ftm_cases.build import build

PAIRS = [(fam, dom) for fam in FAMILIES.values() for dom in fam.domains]


@pytest.fixture(scope="module", params=PAIRS, ids=lambda x: f"{x[0].name}-{x[1]}")
def pair(request):
    fam, dom = request.param
    return fam, fam.generate(dom, 0)


def test_deterministic(pair):
    fam, (case, twin) = pair
    again, again_twin = fam.generate(case.domain, 0)
    assert json.dumps(case.to_dict(), default=list) == json.dumps(again.to_dict(), default=list)
    assert json.dumps(twin.to_dict(), default=list) == json.dumps(again_twin.to_dict(), default=list)


def test_expected_matches_recompute(pair):
    fam, cases = pair
    for c in cases:
        a = fam.analyze(c.params)
        assert a["decision"] == c.expected
        assert a["margin_abs"] == pytest.approx(c.margin_abs)
        best = c.best_yes if c.expected == c.labels[0] else c.best_no
        other = c.best_no if c.expected == c.labels[0] else c.best_yes
        assert fam.better(best["value"], other["value"])


def test_margin_in_band_and_readings_agree(pair):
    fam, cases = pair
    for c in cases:
        assert MARGIN[0] <= c.margin_rel <= MARGIN[1]
        assert set(c.readings) == set(fam.readings)
        for r in c.readings.values():
            assert r["decision"] == c.expected and r["margin_rel"] >= MARGIN[0]


def test_twin_flips_and_differs_in_one_number(pair):
    fam, (case, twin) = pair
    assert twin.twin_of == case.id and case.twin_of is None
    assert twin.expected != case.expected and twin.target == case.target
    changed = [l for l in difflib.ndiff(case.prompt.splitlines(), twin.prompt.splitlines()) if l[:1] in "+-"]
    assert len(changed) == 2, changed      # exactly one line replaced


def test_prompt_states_the_question_and_format(pair):
    fam, (case, _) = pair
    assert case.target in case.prompt
    for label in fam.labels:
        assert f"DECISIÓN: {label}" in case.prompt
    assert "VALOR_MEJOR_ALTERNATIVA" in case.prompt


def test_build_covers_every_family_and_domain():
    cases = build(1)
    assert len(cases) == 2 * len(PAIRS)
    assert {(c["family"], c["domain"]) for c in cases} == {(f.name, d) for f, d in PAIRS}
