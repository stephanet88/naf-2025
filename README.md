# NAF 2025 : les codes, les noms et la correspondance avec la NAF rév. 2

Entre le 5 et le 6 janvier 2027, l'Insee remplace les codes NAF (APE) des entreprises actives par ceux de la NAF 2025, **dans les mêmes champs Sirene**. Aucun des 732 anciens codes n'existe dans la nouvelle liste. `62.01Z` devient `62.10Y`, et `56.10C` se divise en deux.

Ce dépôt contient les tables officielles de l'Insee dans des formats faciles à utiliser.

| Fichier | Contenu |
| --- | --- |
| [`naf-2025.json`](naf-2025.json) | Les 747 nouveaux codes : `id`, `label`, et les anciens codes liés (aucun pour `46.89Y`, absent de la table de correspondance) |
| [`niveaux.csv`](niveaux.csv) | Les cinq niveaux de chaque nouveau code, avec leurs noms : sous-classe, classe, groupe, division, section |
| [`naf-rev2.json`](naf-rev2.json) | Les 732 anciens codes : `id`, `label`, et les nouveaux codes liés |
| [`frequences.csv`](frequences.csv) | Le nouveau code que l'Insee a **vraiment** donné aux entreprises actives, compté pour chaque ancien code |
| [`recentes.csv`](recentes.csv) | Combien d'entreprises ont reçu un code que la table ne prévoit pas, selon qu'elles sont nées avant ou depuis septembre 2025 |
| [`correspondance.csv`](correspondance.csv) | Les 1 243 liens, avec le texte de l'Insee qui dit quelle partie de l'ancien code va où |

```js
const naf = require("./naf-rev2.json");
naf.find((c) => c.id === "56.10C").naf2025; // ["56.11J", "56.12Y"]
```

## À savoir avant de convertir

- **La table officielle ne suffit pas.** Sur 15 328 928 entreprises actives qui ont les deux codes au 1er décembre 2026, 408 051 (2,7 %) ont reçu un code que la table ne prévoit pas. Même pour les 516 anciens codes qui n'ont qu'une destination, c'est 2,8 %. Les copropriétés (`81.10Z`) font l'essentiel de l'écart : la table dit `81.10Y`, mais 158 651 sur 161 513 passent en `94.99Y`. Sans elles, il reste 1,6 % d'écart. [Étude Locale](https://www.data.gouv.fr/datasets/nouveaux-codes-ape-2027-etablissements-par-ancien-et-nouveau-code-naf-rev-2-et-naf-2025) a fait le même calcul par établissement début décembre et trouve 2,6 %.
- **Les entreprises récentes sont les plus touchées.** Sans les copropriétés, 0,8 % des entreprises nées avant septembre 2025 ont un code que la table ne prévoit pas. Pour celles nées depuis, c'est 8,9 %, et 27,9 % pour les restaurants en `56.10A`. Le détail est dans [`recentes.csv`](recentes.csv).
- **216 anciens codes se divisent.** Ne choisissez pas au hasard : l'Insee donne le nouveau code de chaque entreprise. [`frequences.csv`](frequences.csv) montre lequel est le plus fréquent. Les fichiers stock Sirene du 1er janvier 2027 sont les derniers à contenir les deux codes. Gardez-en une copie.
- **La dernière lettre suffit pour reconnaître la liste.** A à F ou Z : NAF rév. 2. G, H, J, K, L ou Y : NAF 2025 ([Insee](https://www.insee.fr/fr/information/9002028)).
- Les périodes passées et les entreprises en sommeil gardent leur ancien code. Les deux listes vont donc cohabiter.
- Les champs provisoires `activitePrincipaleNAF25UniteLegale`, `activitePrincipaleNAF25Etablissement` et `activite_principale_naf25` disparaissent. Dans les fichiers stock, c'est la dernière colonne : un import avec une liste fixe de colonnes s'arrête (`missing data for column` dans PostgreSQL). Le fichier du 1er janvier la contient encore, celui du 5 ou 6 janvier non.

Trouver ce qui dépend des anciens codes dans un dépôt Git :

```sh
git grep -nIiE 'activite_?principale|code_?(naf|ape)|(naf|ape)_?code'
git grep -nIwE '[0-9]{2}\.?[0-9]{2}[A-FZ]'
```

Une page explique ce qui casse, avec une recherche par code : [ackly.app/naf-2025](https://ackly.app/naf-2025/). Je fais aussi la réparation dans une base de code existante, à prix fixe. Écrivez à hello@ackly.app.

## In English

France replaces its business activity codes (NAF Rev. 2, also called APE) with NAF 2025 inside the same Sirene fields on 5 to 6 January 2027. None of the 732 old codes exists in the new list of 747, so filters, labels and joins on old codes stop matching without an error. This repo has both lists and the official mapping as JSON and CSV. It also counts the code INSEE really gave to 15.3 million active companies: 408,051 of them (2.7%) got one that the official mapping does not list, mostly condominium associations (`81.10Z`, 98% move to `94.99Y`, not `81.10Y`).

## Source et licence

Données : **Source : Insee**, [tables de correspondance NAF rév. 2 et NAF 2025](https://www.insee.fr/fr/information/8617910), fichier téléchargé le 22 décembre 2026, sous Licence Ouverte 2.0 (Etalab). Mise en forme par `build.py`, contrôlée par `test.py`. Comptage : fichier StockUniteLegale du 1er décembre 2026, unités légales actives, par `frequences.py` (couples de moins de 10 entreprises non listés). Projet indépendant, sans lien avec l'Insee.

Code : MIT.
