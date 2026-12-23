"""Télécharge le catalogue public KaraFun et garde les chansons en français dans songs.json."""
import csv, io, json, sys, urllib.request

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
    chansons.append([l["Title"].strip(), l["Artist"].strip()])
print(f"{total} chansons au catalogue, {len(chansons)} en français")
if len(chansons) < MINIMUM:
    sys.exit(f"Moins de {MINIMUM} chansons : songs.json n'est pas modifié.")
with open("songs.json", "w", encoding="utf-8") as f:
    f.write("[\n" + ",\n".join(json.dumps(c, ensure_ascii=False) for c in chansons) + "\n]\n")
