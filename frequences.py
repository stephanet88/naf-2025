#!/usr/bin/env python3
"""Count the NAF 2025 code INSEE really gave to each active company, per old code.

pip install duckdb, then: python3 frequences.py [StockUniteLegale parquet file or URL]
Reads four columns of the 700 MB Sirene stock file remotely, about 15 seconds. The files of 1 December 2026
and 1 January 2027 are the last ones with both codes.
"""
import csv
import json
import sys

STOCK = ("https://static.data.gouv.fr/resources/base-sirene-des-entreprises-et-de-leurs-etablissements-siren-siret/"
         "20261201-075253/stock-stockunitelegale-parquet.parquet")
FLOOR = 10  # rarer pairs are counted in the total but not listed


def main(stock=STOCK):
    import duckdb
    db = duckdb.connect()
    db.execute("install httpfs; load httpfs; set memory_limit = '2GB'")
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
    off = sum(n for old, to, n in counts if to not in table[old])
    one = [x for x in counts if len(table[x[0]]) == 1]
    off_one = sum(n for old, to, n in one if to not in table[old])
    print(f"{sum(totals.values())} companies, {off} outside the table ({100 * off / sum(totals.values()):.2f} %)")
    print(f"codes with one target: {sum(x[2] for x in one)} companies, {off_one} outside ({100 * off_one / sum(x[2] for x in one):.2f} %)")


if __name__ == "__main__":
    main(*sys.argv[1:])
