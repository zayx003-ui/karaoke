import collections, json, re, subprocess, sys, time
sys.path.insert(0, "scripts")
import associe
src = open("scripts/videos.py", encoding="utf-8").read()
deja = set(re.findall(r"UC[\w-]{22}", src)) | {"UCjeBqom8xr67BRXP-mERkog", "UCbqcG1rdt9LMwOJN4PyGTKg"}
cat = json.load(open("catalogue.json", encoding="utf-8"))["chansons"]
manque = [c for c in cat if not c[5]]
Q = ["karaoké variété française", "karaoké rap français", "karaoké Jul", "karaoké Booba", "karaoké Sexion d'Assaut", "karaoké GIMS", "karaoké années 80 français", "karaoké années 60 yéyé", "karaoké Noël chansons françaises", "karaoké Brassens", "karaoké Jacques Brel", "karaoké Jean Ferrat", "karaoké Serge Lama", "karaoké zouk", "karaoké Disney français", "karaoké comptines enfants", "karaoké comédie musicale française", "karaoké québécois", "karaoké Patrick Sébastien", "karaoké Fatal Bazooka", "karaoké Vitaa Slimane", "karaoké Mylène Farmer", "karaoké Ninho PNL", "karaoké Édith Piaf", "instrumental paroles rap français 2025"]
def yt(url, champs):
    r = subprocess.run(["yt-dlp", "--flat-playlist", "--print", champs, url], capture_output=True, text=True)
    return [l.split("\t") for l in r.stdout.splitlines() if "\t" in l]
n, nom = collections.Counter(), {}
for q in Q:
    for cid, c, t in (x for x in yt("ytsearch60:" + q, "%(channel_id)s\t%(channel)s\t%(title)s") if len(x) == 3):
        if cid not in deja and re.search(r"kara|instru", t, re.I):
            n[cid] += 1; nom[cid] = c
    time.sleep(2)
res = {}
for cid, k in n.most_common(75):
    v = {x[0]: ["\t".join(x[1:]), 2] for x in yt(f"https://www.youtube.com/channel/{cid}/videos", "%(id)s\t%(title)s") if re.search(r"kara|instru|sous.?titre", "\t".join(x[1:]), re.I)}
    idx = associe.index(v)
    tr = [(c[0], c[1], v[w][0]) for c in manque if (w := associe.trouve(idx, c[0], c[1]))]
    res[cid] = {"nom": nom[cid], "videos": len(v), "trouve": tr}
    print(cid, nom[cid], len(v), len(tr), flush=True)
json.dump(res, open("candidats.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
