#!/usr/bin/env python3
"""Build niveaux.csv: every NAF 2025 code with its class, group, division and section.

Download "Structure NAF 2025 Maj 2026-10.xlsx" from https://www.insee.fr/fr/information/8617910, then:
uv run --with openpyxl python niveaux.py structure.xlsx
"""
import csv
import re
import sys

import openpyxl

book = openpyxl.load_workbook(sys.argv[1], read_only=True)
label = {}
for sheet in ("Sections", "Divisions", "Groupes", "Classes", "Sous-classes"):
    for code, text in list(book[sheet].iter_rows(values_only=True))[1:]:
        if code:
            label[str(code).strip()] = " ".join(text.split())
section, current = {}, None
for row in list(book["NAF 2025"].iter_rows(values_only=True))[1:]:
    code = str(row[0] or "").strip()
    if re.fullmatch("[A-Z]", code):
        current = code
    elif re.fullmatch(r"\d\d", code):
        section[code] = current
with open("niveaux.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow([x for n in range(5, 0, -1) for x in (f"NIV{n}", f"Libelle-NIV{n}")])
    for code in sorted(c for c in label if re.fullmatch(r"\d\d\.\d\d[A-Z]", c)):
        w.writerow([x for level in (code, code[:5], code[:4], code[:2], section[code[:2]]) for x in (level, label[level])])
