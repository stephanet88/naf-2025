#!/usr/bin/env python3
"""Count the NAF 2025 code INSEE really gave to each active company, per old code.

pip install duckdb, then: python3 frequences.py [StockUniteLegale parquet file or URL]
Also writes recentes.csv: companies created since September 2025, where codes outside INSEE's table are ten times more common.
Reads five columns of the 700 MB Sirene stock file remotely, about 15 seconds. The files of 1 December 2026
and 1 January 2027 are the last ones with both codes.
"""
import csv
import json
import sys

STOCK = ("https://static.data.gouv.fr/resources/base-sirene-des-entreprises-et-de-leurs-etablissements-siren-siret/"
         "20261201-075253/stock-stockunitelegale-parquet.parquet")
FLOOR = 10  # rarer pairs are counted in the total but not listed
SINCE, UNTIL = "2025-09-01", "2026-12-01"  # the share outside the table jumps from 2 % to 13 % between June and September 2025


def main(stock=STOCK):
    import duckdb
    db = duckdb.connect()
    db.execute("install httpfs; load httpfs; set memory_limit = '2GB'")
    cols = [r[0] for r in db.execute("describe select * from read_parquet(?)", [stock]).fetchall()]
    if "activitePrincipaleNAF25UniteLegale" not in cols:
        sys.exit("Ce fichier n'a plus que les codes NAF 2025 : il faut un fichier du 1er janvier 2027 ou d'avant.")
    counts = db.execute("""select activitePrincipaleUniteLegale, activitePrincipaleNAF25UniteLegale, count(*) from read_parquet(?)
        where etatAdministratifUniteLegale = 'A' and nomenclatureActivitePrincipaleUniteLegale = 'NAFRev2'
          and activitePrincipaleNAF25UniteLegale is not null group by 1, 2 order by 1, 3 desc, 2""", [stock]).fetchall()
    table = {x["id"]: x["naf2025"] for x in json.load(open("naf-rev2.json"))}
    new = {x["id"] for x in json.load(open("naf-2025.json"))}
    counts = [x for x in counts if x[0] in table and x[1] in new]  # leaves out placeholders such as 00.00Z
    totals = {}
    for old, _, n in counts:
        totals[old] = totals.get(old, 0) + n
    with open("frequences.csv", "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["naf_rev2", "naf_2025", "entreprises", "total_ancien_code", "part_pourcent", "dans_la_table_insee"])
        for old, to, n in counts:
            if n >= FLOOR:
                out.writerow([old, to, n, totals[old], f"{100 * n / totals[old]:.1f}", "oui" if to in table[old] else "non"])
    recent = db.execute("""select activitePrincipaleUniteLegale, activitePrincipaleNAF25UniteLegale, dateCreationUniteLegale >= ?::date, count(*) from read_parquet(?)
        where etatAdministratifUniteLegale = 'A' and nomenclatureActivitePrincipaleUniteLegale = 'NAFRev2' and activitePrincipaleNAF25UniteLegale is not null
          and dateCreationUniteLegale <= ?::date group by 1, 2, 3""", [SINCE, stock, UNTIL]).fetchall()
    ages = {}  # old code -> [created before, of which outside, created since, of which outside]
    for old, to, young, n in recent:
        if old in table and to in new:
            row = ages.setdefault(old, [0, 0, 0, 0])
            row[2 * young] += n
            row[2 * young + 1] += n * (to not in table[old])
    with open("recentes.csv", "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["naf_rev2", "creees_avant", "hors_table_avant", "creees_depuis_sept_2025", "hors_table_depuis_sept_2025"])
        out.writerows([old, *ages[old]] for old in sorted(ages))
    b, bo, y, yo = (sum(r[i] for old, r in ages.items() if old != "81.10Z") for i in range(4))
    print(f"without 81.10Z: before {bo}/{b} ({100 * bo / b:.1f} %), since September 2025 {yo}/{y} ({100 * yo / y:.1f} %)")
    off = sum(n for old, to, n in counts if to not in table[old])
    one = [x for x in counts if len(table[x[0]]) == 1]
    off_one = sum(n for old, to, n in one if to not in table[old])
    print(f"{sum(totals.values())} companies, {off} outside the table ({100 * off / sum(totals.values()):.2f} %)")
    print(f"codes with one target: {sum(x[2] for x in one)} companies, {off_one} outside ({100 * off_one / sum(x[2] for x in one):.2f} %)")


if __name__ == "__main__":
    main(*sys.argv[1:])
