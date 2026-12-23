"""Liste les vidéos des chaînes de karaoké dans videos.json : {identifiant: [titre, rang de la chaîne]}.

Première fois et le 1er du mois : liste entière. Les autres jours : seulement les dernières vidéos.
En cas d'échec, l'ancienne liste est gardée.
"""
import datetime, json, os, re, subprocess

CHAINES = ["https://www.youtube.com/@karafunfr", "https://www.youtube.com/@karafun"] + ["https://www.youtube.com/channel/" + c for c in '''
UCVZDUFDg60Mh1xKrbFpBdLA UCjPVubo1WPBh41Md2m9a1uw UCdXLIGdRHWAdY-8L0tRqy6Q UCYi9TC1HC_U2kaRAK6I4FSQ UCgXmoMp26y1NESBa3jPUoDA
UCrzAPzaw4MkA4rf8NIUS3kA UC4P5jo8_BwBzS6YzT_10z_A UCkAcSScHVfRBkNL0YyojTZg UCK6HUvWsjICFvMnuXNCcKRQ UCf_41HruqvKNWQ4NCXnuppQ
UCHLik-CBHEWxNdacvKP1OYg UCh2Fs3RMFhd6fr0V23-ZfGw UCD8lJ_AYm4KNwatQ7nzonBA UCBowjDzKoTGykglhGTeBQ8A UCNfsYiFh2g7LuhTWu6oguTQ
UCaRkkETPJfqb7mMjticzQmw UCIMeNbz7oVwhNaQvYjbavpQ UCcKYCZsZWoGZkBgUQWyzL6w UChWJDi_Hzn5TGSbtZYAtiGQ UCqDB2GyagUPmwUjYN5MXGAQ
UCObchMolWdiUqpdjUGRPUcA UCpqXota53OHGvFE2tgAxDBA UCn475hGXbdixVL_1l3QvAZA UCRIr7ipW6Aog29GZ6Y3Ppzg UC_7HtE9H2MywhqQfGWFTtkQ
UCshWkYG1QJ7shD9vYUtDcHg UCzRuYJslA5c2WCbJm1UQ_OA UCHruPWipDnlPxX__3WrsISg UCV2ikYwoNoXXsxLoHumQAhg UCJMM9YwXy3CEOxZgOZ1qCYQ
UCYr4DRKdLU8tMGMSCY61khw UCUznn_ae3WfaZTHZMNlnYRg
'''.split()]
try:
    videos = json.load(open("videos.json", encoding="utf-8"))
except (OSError, ValueError):
    videos = {}
complet = not videos or datetime.date.today().day == 1 or os.environ.get("COMPLET") == "1"
nouvelles, vues = {}, set()
for rang, c in enumerate(CHAINES):
    cmd = ["yt-dlp", "--flat-playlist", "--print", "%(id)s\t%(title)s", c + "/videos"]
    if not complet:
        cmd[1:1] = ["--playlist-end", "60"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    lignes = [l.split("\t", 1) for l in r.stdout.splitlines() if "\t" in l]
    print(rang, c, len(lignes), "vidéos", r.stderr[-200:].strip())
    if lignes and not r.returncode:
        vues.add(rang)
    for vid, titre in lignes:
        if rang < 2 or re.search(r"kara|instru|sous.?titre", titre, re.I):
            nouvelles.setdefault(vid, [titre, rang])
# Liste entière : on oublie les vidéos disparues, mais seulement pour les chaînes bien lues
if complet:
    videos = {k: v for k, v in videos.items() if v[1] not in vues}
videos = {**videos, **nouvelles}
with open("videos.json", "w", encoding="utf-8") as f:
    f.write("{\n" + ",\n".join(f"{json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in sorted(videos.items())) + "\n}\n")
print(len(videos), "vidéos en tout")
