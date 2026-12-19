
"""Verify the published high-flow screening, standard catalogue costs and held-out tests."""
import argparse
from collections import Counter, defaultdict
from csv import DictReader
from hashlib import file_digest
import json
from math import fsum, isclose, isfinite
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
TARGET = 1e-6

def rows(path):
    with (ROOT / "data" / path).open(encoding="utf-8-sig", newline="") as stream:
        return list(DictReader(stream))

def verify_hashes():
    for line in (ROOT / "SHA256SUMS").read_text(encoding="utf8").splitlines():
        expected, name = line.split("  ", 1)
        with (ROOT / name).open("rb") as f:
            assert file_digest(f, "sha256").hexdigest() == expected, name

def high_flow():
    with np.load(ROOT / "data/high_flow_matched.npz", allow_pickle=False) as bank:
        base, group, increment, names, pv = (bank[k] for k in
            ("risk_base", "condition_group", "risk_increment", "portfolio", "eligible_pair_pv_kusd"))
    masks, rows, risks = [], [], []
    for first in range(0, len(group), 256):
        block = slice(first, first + 256)
        risk = base[group[block]] + increment[block, None, :]
        fit = (risk <= TARGET).all(axis=2)
        any_fit = fit.any(axis=1)
        rows.extend(np.flatnonzero(any_fit) + first)
        masks.append(fit[any_fit])
        risks.append(risk[any_fit].max(axis=2))
    eligible = np.concatenate(masks)
    governing = np.concatenate(risks)
    assert len(set(rows)) == len(rows) == 1023
    assert len(group) == 42336 and eligible.sum() == len(pv) == 158787
    cost = np.full(eligible.shape, np.inf)
    cost[eligible] = pv
    actions = np.array([0 if n == "base" else n.count("+") + 1 for n in names])
    restricted = [np.where(actions <= cap, cost, np.inf).min(axis=1) for cap in (3, 4)]
    same = np.isfinite(restricted[0])
    assert same.sum() == 264 and np.isfinite(restricted[1]).sum() == 720
    cap3, cap4 = (float(v[same].mean()) for v in restricted)
    assert (round(cap3, 2), round(cap4, 2)) == (39.46, 27.97)

    catalogues = json.loads((ROOT / "data/high_flow_catalogues.json").read_text(encoding="utf8"))
    means = {}
    for k, members in catalogues.items():
        columns = [np.flatnonzero(names == member).item() for member in members]
        candidate = cost[:, columns]
        labels = np.broadcast_to(names[columns], candidate.shape)
        order = np.lexsort((labels, governing[:, columns], candidate), axis=1)[:, 0]
        selected = candidate[np.arange(len(rows)), order]
        assert np.isfinite(selected).all()
        means[k] = float(selected.mean())
        if k == "3":
            assert sorted(Counter(order).values()) == [189, 370, 464]
    saving = 100 * (1 - means["3"] / means["1"])
    assert [round(means[k], 2) for k in ("1", "3", "7")] == [66.04, 42.49, 37.21]
    assert round(saving, 1) == 35.7
    assert round(float(cost.min(axis=1).mean()), 2) == 35.97
    print(f"High flow: {len(rows):,} of {len(group):,}; K=1 to K=3 saves {saving:.1f}%.")
    return {"screened": len(group), "attainable": len(rows), "eligible_pairs": len(pv),
            "mean_catalogue_pv_kusd": means, "saving_pct": saving,
            "same_measure_limit_conditions": int(same.sum()), "measure_cap_mean_pv_kusd": [cap3,cap4]}

def held_out():
    fixed = rows("lower_held_out_catalogues.csv")
    result = {}
    for flow, expected, k3 in (("low", 288, 9.57), ("intermediate", 192, 10.44)):
        benchmark = defaultdict(dict)
        for x in rows(f"{flow}_held_out_candidates.csv"):
            r = tuple(float(x[k]) for k in ("risk25_yr","risk50_yr","pv_kusd"))
            assert all(isfinite(v) for v in r) and x["context"] not in benchmark[x["portfolio"]]
            benchmark[x["portfolio"]][x["context"]] = r
        keys = set(next(iter(benchmark.values())))
        assert len(benchmark)==32 and len(keys)==384
        assert all(set(v)==keys for v in benchmark.values())
        achievable = {key for cases in benchmark.values() for key, values in cases.items() if max(values[:2]) <= TARGET}
        assert len(achievable)==expected
        costs = {}
        for k, expected_mean in (("1",24.90),("3",k3)):
            sub = [r for r in fixed if r["flow"]==flow and r["K"]==k]
            assert len(sub)==384 and {r["context"] for r in sub}==keys
            covered = {r["context"] for r in sub if max(float(r["risk25"]),float(r["risk50"]))<=TARGET}
            assert covered==achievable=={r["context"] for r in sub if r["covered"]=="True"}
            mean=fsum(float(r["cost_kusd"]) for r in sub if r["context"] in covered)/expected
            assert round(mean,2)==expected_mean
            costs[k]=mean
        best=min((fsum(cases[key][2] for key in achievable)/expected,code)
                 for code,cases in benchmark.items() if all(max(cases[key][:2])<=TARGET for key in achievable))
        assert best[1]=="reliability" and round(best[0],2)==10.44
        result[flow]={"screened":384,"attainable":expected,"evaluated_combinations":32,
                      "mean_fixed_catalogue_pv_kusd":costs,"mean_reselected_single_pv_kusd":best[0]}
        print(f"Held-out {flow}: fixed catalogues and all evaluated alternatives cover the same {expected}/384.")
    high=rows("high_original_inventory_bounds.csv")
    bounds={(r["layout"],r["context"]):max(float(r[k]) for k in
            ("storage_and_disconnected_tanker_risk25_yr","storage_and_disconnected_tanker_risk50_yr")) for r in high}
    assert len(high)==len(bounds)==384 and all(value>TARGET for value in bounds.values())
    assert isclose(min(bounds.values()),1.1595753792763418e-6)
    result["high_original_inventory"]={"screened":384,"attainable_under_bound":0,"minimum_risk_bound_yr":min(bounds.values())}
    print("Held-out high flow: 0/384 with original-inventory and tanker risk held fixed.")
    return result

if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    verify_hashes()
    summary={"high_flow":high_flow(),"held_out":held_out()}
    if args.output:
        args.output.write_text(json.dumps(summary,indent=2)+"\n",encoding="utf8")

