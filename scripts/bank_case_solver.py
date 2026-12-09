"""Ground truth for the bank processing-network case (docs/results/bank_case).

Brute force over every set of up to three new centres within budget, and every
assignment of regions to open centres within capacity. Annual cost = operating
cost of the new centres + daily volume x days in processing x 5.2 %.

usage: python scripts/bank_case_solver.py [--strict]   (--strict: load must stay below capacity)
"""
import argparse
import itertools

VOL = {"Noroeste": 2.4e6, "Suroeste": 3.1e6, "Medio Oeste": 4.2e6,
       "Noreste": 5.6e6, "Sureste": 3.8e6, "Centro-Sur": 2.9e6}
CENTRES = ["Seattle", "Los Ángeles", "Chicago", "Nueva York", "Atlanta", "Dallas"]
COST = {"Los Ángeles": 580e3, "Chicago": 850e3, "Nueva York": 760e3, "Atlanta": 490e3, "Dallas": 530e3}
CAP = {"Seattle": 25e6, "Los Ángeles": 7e6, "Chicago": 10e6, "Nueva York": 9e6, "Atlanta": 8e6, "Dallas": 8.5e6}
DAYS = {"Noroeste": [1, 2, 4, 5, 5, 3], "Suroeste": [4, 1, 4, 6, 5, 2], "Medio Oeste": [5, 4, 1, 3, 3, 2],
        "Noreste": [7, 6, 3, 1, 3, 5], "Sureste": [6, 6, 3, 4, 1, 3], "Centro-Sur": [5, 3, 3, 5, 3, 1]}
RATE, BUDGET, MAX_NEW = 0.052, 1.9e6, 3


def solve(strict=False, exclude=(), cap_factor=1.0):
    """cap_factor < 1 requires that much headroom (0.9 = load at most 90 % of capacity)."""
    out = []
    pool = [c for c in CENTRES[1:] if c not in exclude]
    for k in range(MAX_NEW + 1):
        for new in itertools.combinations(pool, k):
            op = sum(COST[c] for c in new)
            if op > BUDGET:
                continue
            open_ = ["Seattle", *new]
            best = None
            for assign in itertools.product(open_, repeat=len(VOL)):
                load = dict.fromkeys(open_, 0.0)
                for reg, c in zip(VOL, assign):
                    load[c] += VOL[reg]
                if any(load[c] >= CAP[c] * cap_factor if strict else load[c] > CAP[c] * cap_factor for c in open_):
                    continue
                lost = sum(VOL[r] * DAYS[r][CENTRES.index(c)] * RATE for r, c in zip(VOL, assign))
                if best is None or lost < best[0]:
                    best = (lost, dict(zip(VOL, assign)))
            if best:
                out.append((op + best[0], op, best[0], new, best[1]))
    return sorted(out, key=lambda x: x[0])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args()
    res = solve(a.strict)
    for total, op, lost, new, assign in res[:6]:
        print(f"{total:>12,.0f}  op {op:>10,.0f}  lost {lost:>10,.0f}  {' + '.join(new) or 'solo Seattle'}")
    best_chi = next(r for r in res if "Chicago" in r[3])
    best_no = next(r for r in res if "Chicago" not in r[3])
    print(f"best without Chicago {best_no[0]:,.0f}, best with Chicago {best_chi[0]:,.0f}, "
          f"gap {best_chi[0] - best_no[0]:,.0f} -> {'NO AUTORIZAR' if best_no[0] < best_chi[0] else 'AUTORIZAR'}")
