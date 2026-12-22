#!/usr/bin/env python3
"""python3 test.py"""
import csv
import json
import re

old = {x["id"]: x for x in json.load(open("naf-rev2.json"))}
new = {x["id"]: x for x in json.load(open("naf-2025.json"))}
lines = list(csv.DictReader(open("correspondance.csv")))
assert (len(old), len(new), len(lines)) == (732, 747, 1243), (len(old), len(new), len(lines))
assert not set(old) & set(new)
assert all(re.search("[A-FZ]$", c) for c in old) and all(re.search("[GHJKLY]$", c) for c in new)
assert all(x["label"].strip() for x in [*old.values(), *new.values()])
assert all(o in new[n]["nafRev2"] for o, x in old.items() for n in x["naf2025"])
assert {(r["naf_rev2"], r["naf_2025"]) for r in lines} == {(o, n) for o, x in old.items() for n in x["naf2025"]}
assert sum(len(x["naf2025"]) == 1 for x in old.values()) == 516
assert [c for c, x in new.items() if not x["nafRev2"]] == ["46.89Y"]
assert old["62.01Z"]["naf2025"] == ["62.10Y"] and old["56.10C"]["naf2025"] == ["56.11J", "56.12Y"]
freq = list(csv.DictReader(open("frequences.csv")))
seen = {}
for r in freq:
    assert r["naf_2025"] in new and int(r["entreprises"]) >= 10, r
    assert (r["naf_2025"] in old[r["naf_rev2"]]["naf2025"]) == (r["dans_la_table_insee"] == "oui"), r
    seen[r["naf_rev2"]] = seen.get(r["naf_rev2"], 0) + int(r["entreprises"])
    assert seen[r["naf_rev2"]] <= int(r["total_ancien_code"]), r
top = next(r for r in freq if r["naf_rev2"] == "81.10Z")
assert (top["naf_2025"], top["entreprises"], top["total_ancien_code"]) == ("94.99Y", "158651", "161513")
young = {r["naf_rev2"]: [int(v) for k, v in r.items() if k != "naf_rev2"] for r in csv.DictReader(open("recentes.csv"))}
assert set(young) <= set(old) and all(b >= bo and y >= yo for b, bo, y, yo in young.values())
# INSEE refreshed the 1 December file on 22 December: a handful of companies more than in frequences.csv
assert all(sum(young[r["naf_rev2"]][::2]) <= int(r["total_ancien_code"]) + 10 for r in freq)
levels = list(csv.DictReader(open("niveaux.csv")))
assert [r["NIV5"] for r in levels] == sorted(new) and all(all(r.values()) for r in levels)
assert len({r["NIV1"] for r in levels}) == 22 and len({r["NIV4"] for r in levels}) == 651
assert all(r["NIV5"][:5] == r["NIV4"] and r["NIV4"][:4] == r["NIV3"] and r["NIV3"][:2] == r["NIV2"] for r in levels)
print("ok")
