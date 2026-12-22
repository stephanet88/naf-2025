#!/usr/bin/env python3
"""Build the data files from INSEE's official table (Correspondances_NAFrev2-NAF2025.xlsx).

Download it from https://www.insee.fr/fr/information/8617910, then: python3 build.py table.xlsx
"""
import csv
import html
import json
import re
import sys
import zipfile

CODE = re.compile(r"^\d{2}\.\d{2}[A-Z]$")
SOURCE = "Source : Insee, correspondance NAF rév. 2 vers NAF 2025, https://www.insee.fr/fr/information/8617910"


def clean(text):
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def rows(path):
    z = zipfile.ZipFile(path)
    items = re.findall(r"(?s)<si>(.*?)</si>", z.read("xl/sharedStrings.xml").decode())
    strings = [clean("".join(re.findall(r"(?s)<t[^>]*>([^<]*)</t>", x))) for x in items]
    sheet = z.read("xl/worksheets/sheet1.xml").decode()
    for row in re.findall(r"(?s)<row [^>]*>(.*?)</row>", sheet):
        cells = {}
        for attrs, value in re.findall(r"(?s)<c ([^>]*?)(?:/>|>.*?<v>(.*?)</v>.*?</c>)", row):
            col = re.search(r'r="([A-Z]+)', attrs).group(1)
            cells[col] = strings[int(value)] if 't="s"' in attrs and value else value
        line = [cells.get(c, "") for c in "ABCDEF"]
        if CODE.match(line[0]) and CODE.match(line[3]):
            yield line


def dump(name, data):
    with open(name, "w") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")


def main():
    table = sorted(rows(sys.argv[1]), key=lambda r: (r[0], r[3]))
    old, new = {}, {}
    for a, a_label, _, b, b_label, _ in table:
        old.setdefault(a, {"id": a, "label": a_label, "naf2025": []})["naf2025"].append(b)
        new.setdefault(b, {"id": b, "label": b_label, "nafRev2": []})["nafRev2"].append(a)
    # In INSEE's full list (Structure NAF 2025 Maj 2026-10.xlsx) but no old code leads to it, so the table omits it.
    new.setdefault("46.89Y", {"id": "46.89Y", "label": "Autre commerce de gros spécialisé n.c.a.", "nafRev2": []})
    dump("naf-rev2.json", [old[k] for k in sorted(old)])
    dump("naf-2025.json", [new[k] for k in sorted(new)])
    with open("correspondance.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["naf_rev2", "intitule_rev2", "contenu_commun", "naf_2025", "intitule_2025", "type"])
        w.writerows(table)


if __name__ == "__main__":
    main()
