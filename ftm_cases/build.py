"""Build the case corpus: every family x domain x seed gives a case and its twin.

usage: python -m ftm_cases.build [--seeds 1] [--out corpus/cases_v1.jsonl]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from . import FAMILIES


def build(seeds: int) -> list[dict]:
    out = []
    for fam in FAMILIES.values():
        for domain in fam.domains:
            for seed in range(seeds):
                for case in fam.generate(domain, seed):
                    out.append(case.to_dict())
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=1)
    ap.add_argument("--out", default="corpus/cases_v1.jsonl")
    a = ap.parse_args()
    cases = build(a.seeds)
    path = Path(a.out)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w") as f:
        for c in cases:
            f.write(json.dumps(c, ensure_ascii=False, default=list) + "\n")
    for c in cases:
        print(f"{c['id']:32s} {c['expected']:13s} target={c['target']:28s} margin={c['margin_rel']:6.1%} "
              f"({c['margin_abs']:>12,.0f})  readings={ {k: v['decision'] for k, v in c['readings'].items()} }")
    print(f"{len(cases)} cases -> {path}")


if __name__ == "__main__":
    main()
