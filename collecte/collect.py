"""
Veille alternance Finistère – collecte automatique des offres.

Lancé chaque matin par GitHub Actions (voir .github/workflows/collecte.yml).
Sources :
  - API La bonne alternance (api.apprentissage.beta.gouv.fr) : toutes les offres d'alternance
    collectées par La bonne alternance et ses partenaires (France Travail, Hellowork, etc.).
  - API « Offres d'emploi » de France Travail (facultative) : CDI et CDD, si l'accès est ouvert
    et que les identifiants FT_CLIENT_ID / FT_CLIENT_SECRET sont renseignés.

Variables d'environnement (secrets GitHub) :
  LBA_API_KEY                      jeton de l'API La bonne alternance
  FT_CLIENT_ID, FT_CLIENT_SECRET   identifiants francetravail.io (facultatifs)
  SUPABASE_URL, SUPABASE_SERVICE_KEY   projet Supabase (clé « secret » ou ancienne clé « service_role »)
  JOURS (facultatif)               ancienneté maximale des offres : 1, 3, 7, 14 ou 31 (défaut 3)
  SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASS, MAIL_TO (facultatifs) : e-mail récapitulatif
"""
import datetime as dt
import os
import re
import smtplib
import sys
import time
from email.mime.text import MIMEText

import requests

TOKEN_URL = "https://entreprise.francetravail.fr/connexion/oauth2/access_token?realm=%2Fpartenaire"
SEARCH_URL = "https://api.francetravail.io/partenaire/offresdemploi/v2/offres/search"
DEPARTEMENT = "29"

# Métiers des formations Skilzh (codes ROME) pour les CDI et CDD
ROME_SKILZH = [
    "D1401", "D1402", "D1403", "D1404", "D1406", "D1407", "D1408",   # commerce, vente, relation client
    "D1501", "D1502", "D1503", "D1505", "D1214", "D1211",            # vente en magasin, management de rayon
    "M1701", "M1702", "M1703", "M1705", "M1706", "M1707",            # marketing, communication
    "E1103", "E1101",                                                # communication, web
    "M1501", "M1502", "M1503",                                       # ressources humaines, paie
    "M1203", "M1202", "M1204", "M1206", "M1101",                     # comptabilité, gestion, achats
    "M1602", "M1604", "M1605", "M1607", "M1608",                     # assistanat, secrétariat
    "C1102", "C1103", "C1104", "C1105", "C1107", "C1108", "C1109",   # assurance
    "C1201", "C1202", "C1203", "C1204", "C1205", "C1206", "C1207",   # banque
    "C1401", "C1501", "C1502", "C1503", "C1504",                     # gestion banque-assurance, immobilier
]


def log(*a):
    print(*a, flush=True)


def env(name, default=None, required=True):
    v = os.environ.get(name, default)
    if required and not v:
        sys.exit(f"Secret manquant : {name}. Ajoute-le dans GitHub > Settings > Secrets and variables > Actions.")
    return v


# ---------------------------------------------------------------- France Travail
def ft_token(cid, secret):
    r = requests.post(
        TOKEN_URL,
        data={"grant_type": "client_credentials", "client_id": cid,
              "client_secret": secret, "scope": "api_offresdemploiv2 o2dsoffre"},
        headers={"Content-Type": "application/x-www-form-urlencoded"}, timeout=30)
    if r.status_code != 200:
        sys.exit(f"Connexion à France Travail refusée ({r.status_code}). Vérifie FT_CLIENT_ID / FT_CLIENT_SECRET "
                 f"et que l'application est abonnée à l'API « Offres d'emploi v2 ». Réponse : {r.text[:300]}")
    return r.json()["access_token"]


def ft_search(token, params):
    """Toutes les pages d'une recherche (150 offres par page, 1 150 au maximum)."""
    out, start = [], 0
    while start <= 1000:
        p = dict(params, range=f"{start}-{start + 149}")
        for essai in range(4):
            r = requests.get(SEARCH_URL, params=p, headers={"Authorization": f"Bearer {token}",
                             "Accept": "application/json"}, timeout=60)
            if r.status_code == 429:
                time.sleep(2 + essai * 2)
                continue
            break
        if r.status_code == 204:
            break
        if r.status_code not in (200, 206):
            log(f"  ! recherche {params} : {r.status_code} {r.text[:200]}")
            break
        res = (r.json() or {}).get("resultats") or []
        out += res
        if len(res) < 150 or r.status_code == 200:
            break
        start += 150
        time.sleep(0.2)
    return out


def ville(lieu):
    lib = (lieu or {}).get("libelle") or ""
    lib = re.sub(r"^\s*\d{2,3}\s*-\s*", "", lib).strip()
    if not lib:
        return "Finistère"
    petits = {"de", "du", "des", "la", "le", "les", "sur", "en", "l", "d"}
    morceaux = re.split(r"([\s\-'])", lib.lower())
    out = []
    for i, m in enumerate(morceaux):
        out.append(m if (i > 0 and m in petits) else m[:1].upper() + m[1:])
    return "".join(out)


def type_contrat(o):
    nature = (o.get("natureContrat") or "").lower()
    if "apprentissage" in nature or "professionnalisation" in nature:
        return "alt"
    tc = (o.get("typeContrat") or "").upper()
    if tc == "CDI":
        return "cdi"
    if tc == "CDD":
        return "cdd"
    return None  # intérim, saisonnier, libéral… : écarté


def nettoie_titre(t):
    t = re.sub(r"\s*\(?\b[HF]\s*/\s*[FH]\b\)?", "", t or "", flags=re.I)
    t = re.sub(r"^(alternance|apprentissage|apprenti\(e\))\s*[-:–]\s*", "", t, flags=re.I)
    return re.sub(r"\s{2,}", " ", t).strip(" -–")


def convertit(o):
    ct = type_contrat(o)
    if not ct:
        return None
    ent = ((o.get("entreprise") or {}).get("nom") or "").strip() or "Entreprise non communiquée"
    origine = o.get("origineOffre") or {}
    partenaires = origine.get("partenaires") or []
    src = "France Travail" + (f" ({partenaires[0].get('nom')})" if partenaires and partenaires[0].get("nom") else "")
    oid = str(o.get("id"))
    return {
        "id": "ft-" + oid,
        "t": nettoie_titre(o.get("intitule")) or "Offre sans titre",
        "e": ent[:120],
        "v": ville(o.get("lieuTravail")),
        "d": (o.get("dateCreation") or "")[:10] or None,
        "url": f"https://candidat.francetravail.fr/offres/recherche/detail/{oid}",
        "src": src[:80],
        "ct": ct,
        "dur": (o.get("typeContratLibelle") or "")[:60],
        "ap": False,
    }


# ---------------------------------------------------------------- La bonne alternance
LBA_URL = "https://api.apprentissage.beta.gouv.fr/api/job/v1/search"
POINTS = {"Quimper": (47.9966, -4.0973), "Brest": (48.3904, -4.4861), "Morlaix": (48.5777, -3.8280),
          "Quimperlé": (47.8728, -3.5490), "Carhaix": (48.2760, -3.5730)}
CP29 = re.compile(r"\b(29\d{3})\s+([^,\d]+?)\s*(?:,|$)")


def lba_search(key, params):
    for essai in range(4):
        r = requests.get(LBA_URL, params=params, headers={"Authorization": f"Bearer {key}",
                         "Accept": "application/json"}, timeout=90)
        if r.status_code == 429:
            time.sleep(3 + essai * 3)
            continue
        break
    if r.status_code in (401, 403):
        sys.exit(f"Jeton La bonne alternance refusé ({r.status_code}). Vérifie le secret LBA_API_KEY.")
    if r.status_code != 200:
        log(f"  ! La bonne alternance {params} : {r.status_code} {r.text[:200]}")
        return []
    return (r.json() or {}).get("jobs") or []


def lba_convertit(j):
    wp = j.get("workplace") or {}
    adr = ((wp.get("location") or {}).get("address") or "").strip()
    m = CP29.search(adr)
    if not m:
        return None  # hors Finistère
    ville_txt = ville({"libelle": m.group(2)})
    offre = j.get("offer") or {}
    pub = offre.get("publication") or j.get("publication") or {}
    if (offre.get("status") or "Active") != "Active":
        return None
    ident = j.get("identifier") or {}
    oid = ident.get("id") or ident.get("partner_job_id")
    if not oid or not offre.get("title"):
        return None
    contrat = j.get("contract") or {}
    duree = contrat.get("duration")
    partenaire = ident.get("partner_label") or "La bonne alternance"
    src = "La bonne alternance" + ("" if partenaire in ("La bonne alternance", "LBA") else f" ({partenaire})")
    ent = (wp.get("brand") or wp.get("name") or wp.get("legal_name") or "").strip() or "Entreprise non communiquée"
    url = (j.get("apply") or {}).get("url") or ""
    if not url.startswith("https://"):
        url = f"https://labonnealternance.apprentissage.beta.gouv.fr/emploi/{oid}"
    return {
        "id": "lba-" + str(oid)[:80],
        "t": nettoie_titre(offre.get("title")) or "Offre sans titre",
        "e": ent[:120],
        "v": ville_txt,
        "d": str(pub.get("creation") or "")[:10] or None,
        "url": url[:500],
        "src": src[:80],
        "ct": "alt",
        "dur": (f"{duree} mois" if duree else ", ".join(contrat.get("type") or []))[:60],
        "ap": False,
    }


def collecte_lba(key):
    brutes = {}
    lots = [{"departements": "29"}] + [{"latitude": la, "longitude": lo, "radius": 30} for la, lo in POINTS.values()]
    for p in lots:
        res = lba_search(key, p)
        log(f"La bonne alternance {p} : {len(res)} offres")
        for j in res:
            o = lba_convertit(j)
            if o:
                brutes[o["id"]] = o
        time.sleep(0.5)
    jours = int(os.environ.get("JOURS") or "3")
    limite = (dt.date.today() - dt.timedelta(days=max(jours, 31))).isoformat()
    return [o for o in brutes.values() if (o["d"] or "") >= limite]


# ---------------------------------------------------------------- Supabase
def supabase_insert(url, key, rows):
    """Ajoute les nouvelles offres ; celles déjà connues sont ignorées. Renvoie les lignes réellement ajoutées."""
    ajoutees = []
    entetes = {"apikey": key, "Content-Type": "application/json",
               "Prefer": "resolution=ignore-duplicates,return=representation"}
    if key.startswith("eyJ"):  # ancienne clé « service_role » (format JWT)
        entetes["Authorization"] = f"Bearer {key}"
    for i in range(0, len(rows), 200):
        r = requests.post(
            f"{url.rstrip('/')}/rest/v1/offres?on_conflict=id",
            json=rows[i:i + 200],
            headers=entetes, timeout=60)
        if r.status_code >= 300:
            sys.exit(f"Écriture dans Supabase refusée ({r.status_code}) : {r.text[:300]}")
        ajoutees += r.json()
    return ajoutees


# ---------------------------------------------------------------- e-mail
ECOLES = re.compile(r"ipac|escam|sup'?ifac|lodima|esli|acad[ée]mie du tourisme|studi|icademie|ihecf|iscod|"
                    r"walter learning|afpa|aftec|ibp|skillie|cfa|[ée]cole|campus|formation", re.I)


def envoie_mail(ajoutees):
    host, to = os.environ.get("SMTP_HOST"), os.environ.get("MAIL_TO")
    if not host or not to:
        return
    lab = {"alt": "Alternance", "cdi": "CDI", "cdd": "CDD"}
    lignes = [f"{len(ajoutees)} nouvelle(s) offre(s) dans le Finistère :", ""]
    for ct in ("alt", "cdi", "cdd"):
        sel = [o for o in ajoutees if o["ct"] == ct]
        if not sel:
            continue
        ent = [o for o in sel if not ECOLES.search(o["e"] or "")]
        lignes.append(f"— {lab[ct]} : {len(sel)} (dont {len(ent)} publiées par des entreprises)")
        for o in ent[:40]:
            lignes.append(f"   • {o['e']} – {o['t']} – {o['v']}  {o['url']}")
        lignes.append("")
    site = os.environ.get("SITE_URL")
    if site:
        lignes.append(f"Ouvrir l'application : {site}")
    msg = MIMEText("\n".join(lignes), "plain", "utf-8")
    msg["Subject"] = f"Veille alternance Finistère : {len(ajoutees)} nouvelle(s) offre(s)"
    msg["From"] = os.environ.get("SMTP_USER")
    msg["To"] = to
    with smtplib.SMTP(host, int(os.environ.get("SMTP_PORT", "587")), timeout=30) as s:
        s.starttls()
        s.login(os.environ["SMTP_USER"], os.environ["SMTP_PASS"])
        s.sendmail(msg["From"], [a.strip() for a in to.split(",")], msg.as_string())
    log("E-mail récapitulatif envoyé.")


def diagnostic_cles(url, key):
    """Décrit les secrets Supabase sans jamais les afficher."""
    sorte = ("clé secrète" if key.startswith("sb_secret_") else "clé publique (pas la bonne)" if key.startswith("sb_publishable_")
             else "ancienne clé JWT" if key.startswith("eyJ") else "format inconnu")
    ok_url = url.rstrip("/") == "https://blgyqqoqbtrbpofgkwji.supabase.co"
    propre = key.isascii() and " " not in key
    return (f"Diagnostic : {sorte}, {len(key)} caractères, caractères {'normaux' if propre else 'suspects (… ou espace)'} ; "
            f"adresse Supabase {'correcte' if ok_url else 'différente de celle attendue'}.")


# ---------------------------------------------------------------- programme
def main():
    sb_url, sb_key = env("SUPABASE_URL"), env("SUPABASE_SERVICE_KEY")
    sb_key = "".join(sb_key.split())  # retire espaces et retours à la ligne collés par erreur
    print(diagnostic_cles(sb_url, sb_key))
    lba_key = os.environ.get("LBA_API_KEY")
    cid, secret = os.environ.get("FT_CLIENT_ID"), os.environ.get("FT_CLIENT_SECRET")
    if not lba_key and not (cid and secret):
        sys.exit("Aucune source configurée : ajoute le secret LBA_API_KEY (La bonne alternance).")
    jours = os.environ.get("JOURS") or "3"
    if jours not in {"1", "3", "7", "14", "31"}:
        jours = "3"
    rows = []

    if lba_key:
        rows += collecte_lba(lba_key)

    # Sites carrière des entreprises (alternance en Bretagne) : werecruit, Cegid, Talentsoft
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import sites_carriere
        rows += sites_carriere.collecte(log)
    except Exception as e:  # cette source est facultative
        log(f"Sites carrière ignorés : {type(e).__name__} {e}")

    if cid and secret:
        try:
            token = ft_token(cid, secret)
            base = {"departement": DEPARTEMENT, "publieeDepuis": jours, "sort": "1"}
            brutes = {}
            for nature in ("E2", "FS"):
                for o in ft_search(token, dict(base, natureContrat=nature)):
                    brutes[o.get("id")] = o
            for tc in ("CDI", "CDD"):
                for i in range(0, len(ROME_SKILZH), 10):
                    for o in ft_search(token, dict(base, typeContrat=tc, codeROME=",".join(ROME_SKILZH[i:i + 10]))):
                        brutes.setdefault(o.get("id"), o)
            rows += [r for r in (convertit(o) for o in brutes.values()) if r]
            log(f"France Travail : {len(brutes)} offres lues.")
        except SystemExit as e:
            log(f"France Travail ignoré : {e}")

    vus, uniques = set(), []
    for r in rows:
        k = (r["t"].lower(), r["e"].lower(), r["v"].lower())
        if k in vus:
            continue
        vus.add(k)
        r["lot"] = dt.date.today().isoformat()
        uniques.append(r)
    log(f"{len(uniques)} offres retenues (Finistère pour La bonne alternance, Bretagne pour les sites carrière).")
    ajoutees = supabase_insert(sb_url, sb_key, uniques) if uniques else []
    log(f"{len(ajoutees)} nouvelle(s) offre(s) ajoutée(s) à l'application.")
    if ajoutees:
        try:
            envoie_mail(ajoutees)
        except Exception as e:  # l'e-mail est facultatif : la collecte reste valide
            log(f"E-mail non envoyé : {e}")


if __name__ == "__main__":
    main()
