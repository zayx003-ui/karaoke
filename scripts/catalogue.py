"""Télécharge le catalogue public KaraFun et garde les chansons en français dans catalogue.json.

Chaque ligne : [titre, artiste, année, duo (0/1), styles, identifiant YouTube ou ""]. Ordre du catalogue : les plus populaires d'abord."""
import associe, csv, datetime, io, json, sys, urllib.request

URL = "https://www.karafun.com/fr-ca/catalog.csv"
MINIMUM = 5000

req = urllib.request.Request(URL, headers={"User-Agent": "karaoke-francais (GitHub Actions)"})
texte = urllib.request.urlopen(req, timeout=120).read().decode("utf-8-sig")
lignes = csv.DictReader(io.StringIO(texte), delimiter=";")
vus, chansons, total = set(), [], 0
for l in lignes:
    total += 1
    langues = [x.strip().lower() for x in (l["Languages"] or "").split(",")]
    cle = (l["Title"].strip().lower(), l["Artist"].strip().lower())
    # Le français doit être la première langue de la chanson
    if langues[0] not in ("french", "français") or cle in vus:
        continue
    vus.add(cle)
    chansons.append([l["Title"].strip(), l["Artist"].strip(), int(l["Year"] or 0), int(l["Duo"] or 0), l["Styles"].strip()])
print(f"{total} chansons au catalogue, {len(chansons)} en français")
if len(chansons) < MINIMUM:
    sys.exit(f"Moins de {MINIMUM} chansons : catalogue.json n'est pas modifié.")
try:
    with open("videos.json", encoding="utf-8") as f:
        idx = associe.index(json.load(f))
    for c in chansons:
        c.append(associe.trouve(idx, c[0], c[1]))
except (OSError, ValueError):
    sys.exit("videos.json est illisible : catalogue.json n'est pas modifié.")
print(sum(bool(c[5]) for c in chansons), "chansons avec une vidéo directe")
try:
    with open("catalogue.json", encoding="utf-8") as f:
        ancien = json.load(f)["chansons"]
except (OSError, ValueError, KeyError, TypeError):
    ancien = None
# On compare sans l'ordre : le classement bouge souvent, inutile de tout republier pour ça
if ancien is not None and sorted(ancien) == sorted(chansons):
    sys.exit(print("Aucun changement."))
with open("catalogue.json", "w", encoding="utf-8") as f:
    f.write('{"maj": "%s", "chansons": [\n' % datetime.date.today().isoformat())
    f.write(",\n".join(json.dumps(c, ensure_ascii=False) for c in chansons) + "\n]}\n")
