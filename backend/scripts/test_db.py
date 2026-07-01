"""Live MongoDB round-trip: sample insert -> list -> get -> analysis -> delete.

Run from backend/ with MONGODB_URI set (loaded from .env by app.config).
"""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import analysis, db  # noqa: E402
from app import main as api  # noqa: E402
from app import sample  # noqa: E402

checks = 0


def ok(cond, label):
    global checks
    checks += 1
    if not cond:
        raise AssertionError(f"FAIL: {label}")
    print(f"  ok  {label}")


print("== ping ==")
ok(db.ping(), "MongoDB Atlas reachable")

print("== insert sample ==")
df = pd.DataFrame(sample.generate())
stored = api._store_and_profile("TEST sample (delete me)", df, source="sample")
ds_id = stored["id"]
ok(bool(ds_id), f"dataset stored ({ds_id})")

print("== list ==")
listed = api.list_datasets()
ok(any(d["id"] == ds_id for d in listed), "dataset appears in list")

print("== get ==")
one = api.get_dataset(ds_id)
ok(len(one["sampleRows"]) == 10, "sample rows returned")

print("== analysis from db ==")
doc = api._find(ds_id)
frame = analysis.build_frame(doc["rows"])
res = analysis.analyze(frame, metric="amount", date="date", dimension="category", customer="customer")
ok(len(res["byDimension"]) == 5, "analysis over stored rows works")

print("== delete ==")
out = api.delete_dataset(ds_id)
ok(out.get("ok"), "dataset deleted")
ok(db.datasets().find_one({"_id": api._oid(ds_id)}) is None, "dataset gone after delete")

print(f"\nPASSED {checks}/{checks} checks")
