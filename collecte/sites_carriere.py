"""
Lecture directe des sites carrière des entreprises (offres d'alternance en Bretagne).

Plateformes prises en charge :
  - werecruit (careers.werecruit.io et domaines personnalisés) : liste complète dans window.allOffers
  - Cegid / DigitalRecruiters (pages « /fr/annonces ») : fiches HTML paginées
  - Talentsoft (flux RSS /handlers/offerRss.ashx)
Chaque source est indépendante : si un site change ou ne répond pas, il est ignoré.
"""
import datetime as dt
import hashlib
import html
import json
import re
import xml.etree.ElementTree as ET

import requests

UA = {"User-Agent": "Mozilla/5.0 (veille alternance Skilzh)", "Accept-Language": "fr-FR,fr;q=0.9"}
BRETAGNE = {"22", "29", "35", "56"}
ALT = re.compile(r"alternan|apprenti|contrat pro|professionnalisation|work.?study", re.I)

WERECRUIT = {
    "Piriou": "https://careers.werecruit.io/fr/piriou",
    "Sill Entreprises": "https://careers.werecruit.io/fr/groupe-sill",
    "Maison Chancerelle": "https://careers.werecruit.io/fr/conserverie-chancerelle",
    "Petit Navire": "https://careers.werecruit.io/fr/petit-navire",
    "Armor-Lux": "https://careers.werecruit.io/fr/armor-lux",
    "Savéol": "https://careers.werecruit.io/fr/saveol",
    "Réseau Le Saint": "https://careers.werecruit.io/fr/reseau-le-saint",
    "Maison Cadiou": "https://recrutement.cadiou.bzh/",
}
CEGID = {
    "Groupe Bolloré": "https://jobs.bollore.com/fr/annonces",
    "Blue Solutions": "https://jobs.blue-solutions.com/fr/annonces",
    "Groupe Even": "https://recrutement.even.fr/fr/annonces",
    "Cooperl": "https://recrutement.cooperl.com/fr/annonces",
    "Samsic": "https://jobs.samsic.com/fr/annonces",
}
TALENTSOFT = {
    "Crédit Mutuel Arkéa": "https://recrutement.arkea.com",
    "Verlingue": "https://verlingue-recrute.talent-soft.com",
    "Génération": "https://generation-recrute.talent-soft.com",
}

_dep_cache = {}


def _get(url, **kw):
    r = requests.get(url, headers=UA, timeout=30, **kw)
    r.raise_for_status()
    return r


def departement(ville):
    """Code département d'une commune (API officielle geo.api.gouv.fr), mis en cache."""
    v = re.sub(r"\s*\(.*?\)\s*", " ", ville or "").strip()
    v = re.split(r"[,/;]| - ", v)[0].strip()
    if not v:
        return None
    m = re.search(r"\b(\d{2})\d{3}\b", ville or "")
    if m:
        return m.group(1)
    if v.lower() in _dep_cache:
        return _dep_cache[v.lower()]
    dep = None
    try:
        r = requests.get("https://geo.api.gouv.fr/communes",
                         params={"nom": v, "fields": "codeDepartement", "boost": "population", "limit": 1},
                         timeout=15)
        js = r.json() if r.ok else []
        dep = js[0]["codeDepartement"] if js else None
    except Exception:
        dep = None
    _dep_cache[v.lower()] = dep
    return dep


def _id(*parts):
    return "sc-" + hashlib.sha1("|".join(p or "" for p in parts).encode()).hexdigest()[:16]


def _offre(entreprise, titre, ville, url, date, source, duree=""):
    titre = re.sub(r"\s+", " ", html.unescape(titre or "")).strip()
    ville = re.sub(r"\s+", " ", html.unescape(ville or "")).strip().title()
    return {
        "id": _id(url, titre, ville),
        "t": titre[:200] or "Offre sans titre",
        "e": entreprise[:120],
        "v": ville[:80] or "Bretagne",
        "d": date or dt.date.today().isoformat(),
        "url": url[:500],
        "src": ("Site carrière " + source)[:80],
        "ct": "alt",
        "dur": (duree or "")[:60],
        "ap": not bool(date),
    }


# ---------------------------------------------------------------- werecruit
def lit_werecruit(nom, url):
    h = _get(url).text
    i = h.find("window.allOffers")
    if i < 0:
        return []
    i = h.find("[", i)
    arr, _ = json.JSONDecoder().raw_decode(h[i:])
    out = []
    for o in arr:
        typ = str(o.get("TypeTranslated") or "")
        if o.get("Type") != 6 and not ALT.search(typ + " " + str(o.get("TitleTranslated") or "")):
            continue
        cp = str(o.get("Address_PostalCode") or "")
        dep = cp[:2] if len(cp) == 5 else departement(o.get("Address_City") or "")
        if dep not in BRETAGNE:
            continue
        ent = o.get("Subsidiary_Name") or o.get("Company_Name") or nom
        titre = o.get("TitleTranslated") or (o.get("Title") or {}).get("fr-fr") or ""
        date = str(o.get("PublicationStartDate") or "")[:10] or None
        duree = typ.split(" - ", 1)[1] if " - " in typ else ""
        out.append(_offre(ent, titre, o.get("Address_City"), o.get("Url") or url, date, nom, duree))
    return out


# ---------------------------------------------------------------- Cegid / DigitalRecruiters
CARTE = re.compile(r'class="job-ad-card-wrapper"(.*?)(?=class="job-ad-card-wrapper"|</main>|$)', re.S)


def lit_cegid(nom, url, pages=25):
    out, vus = [], set()
    for p in range(1, pages + 1):
        h = _get(url, params={"page": p} if p > 1 else None).text
        cartes = CARTE.findall(h)
        if not cartes:
            break
        neuves = 0
        for c in cartes:
            t = re.search(r'job-ad-card__description-title">(.*?)</h\d>', c, re.S)
            if not t:
                continue
            titre = re.sub(r"<[^>]+>", "", t.group(1))
            tags = dict(re.findall(r'dr-tag-(\w+) dr-tag"><span class="dr-tag__description">(.*?)</span>', c, re.S))
            lien = re.search(r'href="(https://[^"]+/annonce/[^"]+)"', c)
            cle = (lien.group(1) if lien else "") + titre + tags.get("location", "")
            if cle in vus:
                continue
            vus.add(cle)
            neuves += 1
            if not ALT.search(titre + " " + tags.get("contract", "")):
                continue
            ville = html.unescape(tags.get("location", ""))
            if departement(ville) not in BRETAGNE:
                continue
            logo = re.search(r'job-ad-card__sticky-logo.*?alt="([^"]+)"', c, re.S)
            ent = html.unescape(logo.group(1)) if logo else nom
            out.append(_offre(ent, titre, ville, lien.group(1) if lien else url, None, nom))
        if not neuves:
            break
    return out


# ---------------------------------------------------------------- Talentsoft (RSS)
def lit_talentsoft(nom, base):
    x = _get(base + "/handlers/offerRss.ashx", params={"LCID": "1036"}).content
    racine = ET.fromstring(x)
    out = []
    for it in racine.iter("item"):
        titre = it.findtext("title") or ""
        desc = html.unescape(re.sub(r"<[^>]+>", " ", it.findtext("description") or ""))
        if not ALT.search(titre + " " + desc):
            continue
        lieu = ""
        m = re.search(r"(?:Localisation|Lieu|Ville)[^:]*:\s*([^\n|]+)", desc, re.I)
        if m:
            lieu = m.group(1).strip()
        dep = None
        m2 = re.search(r"\b(\d{2})\d{3}\b|\((\d{2})\)", desc)
        if m2:
            dep = m2.group(1) or m2.group(2)
        elif lieu:
            dep = departement(lieu)
        if dep not in BRETAGNE:
            continue
        date = None
        pd = it.findtext("pubDate")
        if pd:
            try:
                date = dt.datetime.strptime(pd[:16], "%a, %d %b %Y").date().isoformat()
            except ValueError:
                date = None
        ville = re.sub(r"\s*\(\d+\)|\b\d{5}\b", "", lieu).strip() or "Bretagne"
        out.append(_offre(nom, titre, ville, it.findtext("link") or base, date, nom))
    return out


def collecte(log=print):
    tout = []
    for groupe, fonction in ((WERECRUIT, lit_werecruit), (CEGID, lit_cegid), (TALENTSOFT, lit_talentsoft)):
        for nom, url in groupe.items():
            try:
                r = fonction(nom, url)
                log(f"Site carrière {nom} : {len(r)} offre(s) d'alternance en Bretagne")
                tout += r
            except Exception as e:  # un site en panne ne bloque pas les autres
                log(f"Site carrière {nom} ignoré : {type(e).__name__} {str(e)[:120]}")
    return tout
