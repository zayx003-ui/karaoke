"""Liste les vidéos des chaînes KaraFun (identifiant et titre) dans videos.json.

Première fois et le 1er du mois : liste entière. Les autres jours : seulement les dernières vidéos.
En cas d'échec, l'ancienne liste est gardée.
"""
import datetime, json, os, subprocess

CHAINES = ["https://www.youtube.com/@karafunfr/videos", "https://www.youtube.com/@karafun/videos"]
try:
    videos = json.load(open("videos.json", encoding="utf-8"))
except (OSError, ValueError):
    videos = {}
complet = not videos or datetime.date.today().day == 1 or os.environ.get("COMPLET") == "1"
nouvelles, ok = {}, True
for c in CHAINES:
    cmd = ["yt-dlp", "--flat-playlist", "--print", "%(id)s\t%(title)s", c]
    if not complet:
        cmd[1:1] = ["--playlist-end", "150"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    lignes = [l.split("\t", 1) for l in r.stdout.splitlines() if "\t" in l]
    print(c, len(lignes), "vidéos", r.stderr[-400:])
    ok = ok and len(lignes) > 100
    nouvelles.update(lignes)
videos = nouvelles if complet and ok else {**videos, **nouvelles}
with open("videos.json", "w", encoding="utf-8") as f:
    f.write("{\n" + ",\n".join(f"{json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in sorted(videos.items())) + "\n}\n")
print(len(videos), "vidéos en tout")
