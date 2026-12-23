"""Associe chaque chanson à sa vidéo YouTube : même titre et même artiste, sinon rien."""
import re, unicodedata


def norm(s):
    s = unicodedata.normalize("NFD", s.lower().replace("œ", "oe"))
    return re.sub(r"[^a-z0-9]+", " ", re.sub(r"[\u0300-\u036f]", "", s)).strip()


def cle(t):
    return norm(t).replace(" ", "")


def sans_par(s):
    return re.sub(r"\s*[(\[].*?[)\]]", "", s).strip() or s


VIDES = set("the les le la de du des et feat ft and film".split())
# Mots des titres de vidéos qui ne disent rien de la chanson
BRUIT = VIDES | set("""karaoke karaokes version instrumental instrumentale instru instrus paroles parole lyrics lyric avec with without sans voix
vocal vocals no hd hq uhd 4k audio cover piano francais french officiel official original originale key tonalite video clip sous titres titre
karaok jj fka creation jp i g en by sing now ultrahd stingray bdfab choeur choeurs bv kara conceptkaraoke mespetitskaraokes devocalise live mespetits petits gratuit duo x guide melody music musique texte a l d""".split())


def index(videos):
    """(titres KaraFun, autres vidéos rangées par mot)"""
    par, mots = {}, {}
    for vid, (brut, rang) in videos.items():
        if rang > 1:
            # Second texte : les séparateurs (tirets, parenthèses, « feat »…) deviennent un « 0sep0 »
            coupe = re.sub(r"\s[-–—:/]+\s|[|()\[\]{}#*_&♦♫–]|\s{2,}|\b(feat|ft)\b", " 0sep0 ", brut, flags=re.I)
            v = (f" {norm(brut)} ", rang, vid, f" {norm(coupe)} ")
            for m in set(v[0].split()):
                mots.setdefault(m, []).append(v)
            continue
        s = re.split(r"\s*[|｜]", brut)[0]
        s = re.sub(r"^\s*karaok[eé]\s*[-:]?\s+", "", s, flags=re.I).rstrip(" *")
        morceaux = s.split(" - ")
        # Le titre ou l'artiste peuvent contenir « - » : on garde toutes les coupes possibles
        for i in range(1, len(morceaux)):
            t, a = " - ".join(morceaux[:i]), " - ".join(morceaux[i:])
            par.setdefault(cle(t), []).append((norm(a), vid))
    return par, mots


def meme_artiste(a, b):
    x, y = set(a.split()), set(b.split())
    x, y = x - VIDES or x, y - VIDES or y
    return bool(x) and bool(y) and (x <= y or y <= x)


def trouve(idx, titre, artiste):
    par, mots = idx
    na, ns = norm(artiste), norm(sans_par(artiste))
    titres = list(dict.fromkeys([titre, sans_par(titre)]))
    for t in titres:
        c = [v for v in par.get(cle(t), []) if meme_artiste(ns, v[0]) or meme_artiste(na, v[0])]
        if c:
            return max(c, key=lambda v: v[0] == na)[1]
    # Autres chaînes : le titre exact, tous les mots de l'artiste, et presque rien d'autre
    art = [m for m in ns.split() if m not in VIDES] or ns.split()
    for t in titres:
        nt, c = norm(t), []
        if not nt or not art:
            continue
        for brut, rang, vid, marque in mots.get(max(art, key=len), []):
            if f" {nt} " not in brut:
                continue
            reste = brut.replace(f" {nt} ", " ", 1).split()
            # Un mot inconnu collé au titre : c'est sans doute une autre chanson (« Je suis » / « Je suis là »)
            av, ap = (marque if f" {nt} " in marque else brut).split(f" {nt} ", 1)
            voisins = (av.split() or [""])[-1], (ap.split() or [""])[0]
            if any(m and m != "0sep0" and not m.isdigit() and m not in na.split() and (m in VIDES - {"feat", "ft", "film", "and", "et"} or m not in BRUIT) for m in voisins):
                continue
            if not all(m in reste for m in art):
                continue
            # Après « feat », ce sont les invités
            coupe = next((i for i, m in enumerate(reste) if m in ("feat", "ft")), len(reste))
            bruit = [m for m in reste[:coupe] if m not in BRUIT and m not in art and not m.isdigit()]
            if len(bruit) <= 1:
                c.append((len(bruit), rang, vid))
        if c:
            return min(c)[2]
    return ""
