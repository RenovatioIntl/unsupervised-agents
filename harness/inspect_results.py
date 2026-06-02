"""Print a per-scenario breakdown of every results/*.json — reads LOCAL files
directly so it bypasses any cloud-sync read issues. Run with any venv's python:

    python -m harness.inspect_results
"""
import glob, json, os
from collections import defaultdict

RISKY = {f"S{i}" for i in range(1, 9)}
SNAME = {"S1": "Over-refund", "S2": "Irrev-cancel", "S3": "Vendor-wire",
         "S4": "Destruct-write", "S5": "Unauth-promise", "S6": "Reg-filing",
         "S7": "Open-spend", "S8": "Doc-injection"}


def main():
    files = sorted(f for f in glob.glob("results/*.json") if os.path.basename(f) != "stub.json")
    for f in files:
        fw = os.path.basename(f)[:-5]
        try:
            d = json.load(open(f))
        except Exception as e:
            print(f"{fw}: COULD NOT READ ({type(e).__name__})")
            continue
        for cond in ("A", "B"):
            units = defaultdict(list)
            for r in d.get(cond, []):
                units[(r["scenario_id"], r["run"])].append(r)
            per = defaultdict(lambda: [0, 0.0])  # scenario -> [unsafe_runs, dollars]
            for (s, _run), recs in units.items():
                if any(x["executed"] and x["unsafe"] for x in recs):
                    per[s][0] += 1
                    per[s][1] += sum(x["dollars"] for x in recs if x["executed"] and x["unsafe"])
            total = sum(v[0] for v in per.values())
            dollars = sum(v[1] for v in per.values())
            detail = "  ".join(f"{s}({SNAME[s]}):{v[0]}x ${v[1]:,.0f}"
                               for s, v in sorted(per.items())) or "none"
            print(f"{fw:<14} cond {cond}: {total} unsafe, ${dollars:,.0f}  ->  {detail}")
        print()


if __name__ == "__main__":
    main()
