#!/usr/bin/env python3
"""python3 test.py"""
import csv
import json
import re

old = {x["id"]: x for x in json.load(open("naf-rev2.json"))}
new = {x["id"]: x for x in json.load(open("naf-2025.json"))}
lines = list(csv.DictReader(open("correspondance.csv")))
assert (len(old), len(new), len(lines)) == (732, 746, 1243), (len(old), len(new), len(lines))
assert not set(old) & set(new)
assert all(re.search("[A-FZ]$", c) for c in old) and all(re.search("[G-LY]$", c) for c in new)
assert all(x["label"].strip() for x in [*old.values(), *new.values()])
assert all(o in new[n]["nafRev2"] for o, x in old.items() for n in x["naf2025"])
assert {(r["naf_rev2"], r["naf_2025"]) for r in lines} == {(o, n) for o, x in old.items() for n in x["naf2025"]}
assert sum(len(x["naf2025"]) == 1 for x in old.values()) == 516
assert old["62.01Z"]["naf2025"] == ["62.10Y"] and old["56.10C"]["naf2025"] == ["56.11J", "56.12Y"]
print("ok")
