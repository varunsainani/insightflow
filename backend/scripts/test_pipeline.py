"""Pipeline test with no database: sample -> profile -> analyze -> PDF."""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import analysis, pdf, profiling, sample  # noqa: E402

checks = 0


def ok(cond, label):
    global checks
    checks += 1
    if not cond:
        raise AssertionError(f"FAIL: {label}")
    print(f"  ok  {label}")


print("== sample + profiling ==")
rows = sample.generate()
df = pd.DataFrame(rows)
ok(len(df) == 1400, "sample has 1400 rows")
prof = profiling.profile(df)
inf = prof["inferred"]
ok(inf["dateCol"] == "date", f"date column detected ({inf['dateCol']})")
ok(inf["metricCol"] == "amount", f"metric column detected ({inf['metricCol']})")
ok(inf["customerCol"] == "customer", f"customer column detected ({inf['customerCol']})")
ok(inf["defaultDimension"] in ("category", "region", "channel", "product"),
   f"dimension detected ({inf['defaultDimension']})")

print("== analysis ==")
res = analysis.analyze(
    df, metric=inf["metricCol"], date=inf["dateCol"],
    dimension="category", customer=inf["customerCol"],
)
ok(len(res["kpis"]) >= 4, f"kpis present ({len(res['kpis'])})")
ok(len(res["trend"]) >= 10, f"monthly trend has points ({len(res['trend'])})")
ok(len(res["byDimension"]) == 5, f"5 categories in breakdown ({len(res['byDimension'])})")
ok(abs(sum(d["value"] for d in res["byDimension"]) - df["amount"].sum()) < 1.0,
   "breakdown totals match the raw sum")
ok(res["dateRange"] is not None, "date range computed")
ok(len(res["dimensionValues"]) == 5, "5 dimension values for the filter")

print("== filters ==")
filtered = analysis.analyze(df, metric="amount", date="date", dimension="category", filter_value="Electronics")
ok(all(d["label"] == "Electronics" for d in filtered["byDimension"]), "category filter narrows to one value")

print("== date range filter ==")
sub = analysis.analyze(df, metric="amount", date="date", dimension="region",
                       date_from="2026-01-01", date_to="2026-06-30")
recs = next((k["value"] for k in sub["kpis"] if k["key"] == "records"), None)
ok(recs and recs < len(df), f"date filter reduces record count ({recs} < {len(df)})")

print("== pdf ==")
data = pdf.build_report("Sample sales dataset", res, meta={"rowCount": len(df)})
ok(data[:5] == b"%PDF-", "output is a PDF")
ok(len(data) > 3000, f"pdf is non-trivial ({len(data)} bytes)")
out = Path(__file__).resolve().parent / "sample-report.pdf"
out.write_bytes(data)
print(f"  wrote {out}")

print("== json-safety ==")
import json  # noqa: E402
json.dumps(res)
ok(True, "analysis result is JSON-serializable")

print(f"\nPASSED {checks}/{checks} checks")
