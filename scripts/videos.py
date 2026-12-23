"""Liste les vidéos des chaînes de karaoké dans videos.json : {identifiant: [titre, rang de la chaîne]}.

Première fois, nouvelle chaîne et 1er du mois : liste entière. Les autres jours : seulement les dernières vidéos.
En cas d'échec, l'ancienne liste est gardée.
"""
import datetime, json, os, re, subprocess

# L'ordre compte (priorité et rang enregistré) : ajouter les nouvelles chaînes à la fin
CHAINES = ["https://www.youtube.com/@karafunfr", "https://www.youtube.com/@karafun"] + ["https://www.youtube.com/channel/" + c for c in '''
UCVZDUFDg60Mh1xKrbFpBdLA UCjPVubo1WPBh41Md2m9a1uw UCdXLIGdRHWAdY-8L0tRqy6Q UCYi9TC1HC_U2kaRAK6I4FSQ UCgXmoMp26y1NESBa3jPUoDA
UCrzAPzaw4MkA4rf8NIUS3kA UC4P5jo8_BwBzS6YzT_10z_A UCkAcSScHVfRBkNL0YyojTZg UCK6HUvWsjICFvMnuXNCcKRQ UCf_41HruqvKNWQ4NCXnuppQ
UCHLik-CBHEWxNdacvKP1OYg UCh2Fs3RMFhd6fr0V23-ZfGw UCD8lJ_AYm4KNwatQ7nzonBA UCBowjDzKoTGykglhGTeBQ8A UCNfsYiFh2g7LuhTWu6oguTQ
UCaRkkETPJfqb7mMjticzQmw UCIMeNbz7oVwhNaQvYjbavpQ UCcKYCZsZWoGZkBgUQWyzL6w UChWJDi_Hzn5TGSbtZYAtiGQ UCqDB2GyagUPmwUjYN5MXGAQ
UCObchMolWdiUqpdjUGRPUcA UCpqXota53OHGvFE2tgAxDBA UCn475hGXbdixVL_1l3QvAZA UCRIr7ipW6Aog29GZ6Y3Ppzg UC_7HtE9H2MywhqQfGWFTtkQ
UCshWkYG1QJ7shD9vYUtDcHg UCzRuYJslA5c2WCbJm1UQ_OA UCHruPWipDnlPxX__3WrsISg UCV2ikYwoNoXXsxLoHumQAhg UCJMM9YwXy3CEOxZgOZ1qCYQ
UCYr4DRKdLU8tMGMSCY61khw UCUznn_ae3WfaZTHZMNlnYRg
UCzuWEq6aYFVO2go0Di5WoVQ UCbuEuSxDxYanwt2_ySGSiXQ UClQk4wSk7mtba5gtdVL1tBA UCy7kUJ3ieR3m463ygvPABlw UCyZ8kA4_PAMUrRFx98lMGjw
UC6kPgcA6hJEdXjalIOcrf5w UCZNML5PQBZUScjHE6_zIZHg UCv_aF_uIBF-0IPFbYL1XzfQ UCacyC2Fw_VocAEVpitoiJog UCc2jcS5L441-hAPpIR8IPog
UCSRwjBRJ-z793WVDfdGzibA UCYFk2UN_eMlqD2kL4Z9Gu-Q UCSSqOxTm025iuK9iIfnYZyQ UCLpXR1GGvr4-qV_ELIXlRQg UCVumGrjYqO9dEFqPo_Xrw9A
UC8ElxyMAysuzJzyGkJV1bcQ UCcE-Vk55D5biXod-3VcYOjA UCmFqV5KzrrMmnoar6s6i-mg UCv6vILXgm5xqx6ugpl2zTmg UC9-2c_3c1KIuvhVfksH_ruw
UCTxKb9vsOxyP0MY1pTIKlZQ UCgsd1y9tBAhu6YG4s79E4Ow UCE96CPNGukmYFzBoRapHAFA UC8Zx3f7d2TnhbCCTOhBwdWA UCLKDcCY7qf1hvp4dtimcw0Q
UChoQP9_GA1iLSnUktHRFI5Q UCtPrdQig71h69ND0_uyEiig UC35k-LTHUyxheV9n0wJOQCw UCSgOcOICbcarMo3kcaVxCMA UCNPiRTJ-3azSdC332ztms2w
UCTFpQYEdmrpTViHBihB2x-g UCJoQ1ltYeFcJ5-4jylO_mFQ UCMNRlAd_sNNiL5WPbvMWF7w UC8qqUZkYxf8CF6U3FfgLJ1Q UCb--GHASkL1hDaKJpb6p6lw
UCpu8tezRjqxbX6QcEY_Y7CA UCpTpN2LoWLgqK9pKNUD5ISA UC4N99Wy_3mIpeyVVu2Hb-iw
'''.split()]
try:
    videos = json.load(open("videos.json", encoding="utf-8"))
except (OSError, ValueError):
    videos = {}
complet = not videos or datetime.date.today().day == 1 or os.environ.get("COMPLET") == "1"
nouvelles, vues, connues = {}, set(), {v[1] for v in videos.values()}
for rang, c in enumerate(CHAINES):
    cmd = ["yt-dlp", "--flat-playlist", "--print", "%(id)s\t%(title)s", c + "/videos"]
    if not complet and rang in connues:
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
