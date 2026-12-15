/* Onglet « Sites carrière » : liens directs vers les pages recrutement officielles
   des entreprises du Finistère, des grands groupes bretons et de groupes nationaux
   qui recrutent en Bretagne. Pour ajouter un site : une ligne dans SITES. */
(function () {
  const A = window.VAF;
  if (!A) return;
  const { V, render, esc, safeUrl, card } = A;
  const offres = () => (A.offres ? A.offres() : []);

  // cat : fin = Finistère, bzh = grand groupe breton, nat = groupe national ou international
  const SITES = [
    // ---------- Finistère
    { n: "Crédit Mutuel Arkéa (CMB, Suravenir)", k: "arkea|credit mutuel de bretagne|suravenir|\\bcmb\\b|federal finance", cat: "fin", g: "ban", z: "brest", s: "Banque, assurance", l: "Le Relecq-Kerhuon, Brest", u: "https://recrutement.arkea.com/offre-de-emploi/liste-offres.aspx" },
    { n: "Crédit Agricole du Finistère", k: "credit agricole.*finistere|ca finistere|crcam du finistere", cat: "fin", g: "ban", z: "quimper", s: "Banque, assurance", l: "Quimper", u: "https://recrutement.ca-finistere.fr/jobs" },
    { n: "Groupe Bigard (Socopa, Charal)", k: "bigard|socopa|charal", cat: "fin", g: "agro", z: "quimperle", s: "Agroalimentaire", l: "Quimperlé", u: "https://groupebigardrecrute.fr/offres-emploi/" },
    { n: "Brittany Ferries", k: "brittany ferries|bretagne angleterre irlande", cat: "fin", g: "tra", z: "morlaix", s: "Transport maritime, tourisme", l: "Roscoff", u: "https://recrutement.brittany-ferries.com/nos-offres-demploi/" },
    { n: "Eureden (d'aucy, Magasin Vert)", k: "eureden|d.aucy|magasin vert|capinov|triskalia|cecab", cat: "fin", g: "agro", z: "brest", s: "Coopérative agricole et agroalimentaire", l: "Landerneau, Mellac", u: "https://recrutement.eureden.com/offres-d-emploi" },
    { n: "Groupe Even (Laïta, Paysan Breton)", k: "groupe even|\\blaita\\b|paysan breton|even lait|even sante", cat: "fin", g: "agro", z: "brest", s: "Agroalimentaire, lait", l: "Ploudaniel, Brest", u: "https://recrutement.even.fr/fr/annonces" },
    { n: "Groupe Bolloré", k: "bollore", cat: "fin", g: "ind", z: "quimper", s: "Industrie, énergie, médias", l: "Ergué-Gabéric", u: "https://jobs.bollore.com/fr/annonces" },
    { n: "Blue Solutions", k: "blue solutions", cat: "fin", g: "ind", z: "quimper", s: "Batteries, industrie", l: "Ergué-Gabéric", u: "https://jobs.blue-solutions.com/fr/annonces" },
    { n: "Ifremer", k: "ifremer|genavir", cat: "fin", g: "san", z: "brest", s: "Recherche marine", l: "Plouzané", u: "https://www.ifremer.fr/fr/travailler-l-ifremer" },
    { n: "Naval Group", k: "naval group", cat: "fin", g: "ind", z: "brest", s: "Construction navale, défense", l: "Brest", u: "https://www.naval-group.com/fr/nous-rejoindre" },
    { n: "Thales", k: "\\bthales\\b", cat: "fin", g: "ind", z: "brest", s: "Défense, électronique", l: "Brest", u: "https://careers.thalesgroup.com/fr/fr/search-results" },
    { n: "CHU de Brest", k: "chu de brest|chru de brest|centre hospitalier universitaire de brest", cat: "fin", g: "san", z: "brest", s: "Santé", l: "Brest", u: "https://chu-brest.nous-recrutons.fr/" },
    { n: "B&B Hotels (siège)", k: "b ?& ?b hotel|b and b hotel|bb hotels", cat: "fin", g: "ser", z: "brest", s: "Hôtellerie", l: "Brest", u: "https://jobs.hotel-bb.com/fr/search" },
    { n: "E.Leclerc (Scarmor et magasins)", k: "leclerc|scarmor|kerbar|ardan|kervilly|landerneau dis|landi distribution|morlaix distribution|elledis|crozondis|plougadis|lrk dis", cat: "fin", g: "com", z: "fin", s: "Grande distribution", l: "Landerneau et tout le Finistère", u: "https://www.recrutement.leclerc/" },
    { n: "Advenn (ex-groupe Le Télégramme)", k: "advenn|telegramme", cat: "fin", g: "ser", z: "morlaix", s: "Médias, communication", l: "Morlaix", u: "https://recrutement.advenn.com/" },
    { n: "Groupe Quéguiner", k: "queguiner", cat: "fin", g: "btp", z: "morlaix", s: "Matériaux de construction", l: "Landivisiau", u: "https://www.groupe-queguiner.bzh/offres-d-emplois" },
    { n: "Verlingue", k: "verlingue", cat: "fin", g: "ban", z: "quimper", s: "Courtage en assurance", l: "Quimper", u: "https://verlingue-recrute.talent-soft.com/offre-de-emploi/liste-toutes-offres.aspx" },
    { n: "Génération", k: "^generation$|generation (assurance|courtage)", cat: "fin", g: "ban", z: "quimper", s: "Courtage en assurance santé", l: "Quimper", u: "https://generation-recrute.talent-soft.com/offre-de-emploi/liste-offres.aspx" },
    { n: "Cerfrance Finistère", k: "cerfrance", cat: "fin", g: "ban", z: "fin", s: "Expertise comptable, conseil", l: "Quimper, Brest", u: "https://finistere.cerfrance.fr/recrutement/" },
    { n: "Piriou", k: "piriou", cat: "fin", g: "ind", z: "quimper", s: "Construction navale", l: "Concarneau", u: "https://careers.werecruit.io/fr/piriou" },
    { n: "Sill Entreprises", k: "\\bsill\\b", cat: "fin", g: "agro", z: "brest", s: "Agroalimentaire", l: "Plouvien", u: "https://careers.werecruit.io/fr/groupe-sill" },
    { n: "Savéol", k: "saveol", cat: "fin", g: "agro", z: "brest", s: "Coopérative maraîchère", l: "Guipavas", u: "https://www.saveol.com/fr/nous-rejoindre/nos-offres-demploi" },
    { n: "Réseau Le Saint", k: "reseau le saint|le saint fruits|groupe le saint|etablissement le saint", cat: "fin", g: "com", z: "brest", s: "Distribution alimentaire", l: "Guipavas", u: "https://careers.werecruit.io/fr/reseau-le-saint" },
    { n: "Maison Chancerelle (Connétable)", k: "chancerelle|connetable", cat: "fin", g: "agro", z: "quimper", s: "Conserverie", l: "Douarnenez", u: "https://careers.werecruit.io/fr/conserverie-chancerelle" },
    { n: "Petit Navire", k: "petit navire", cat: "fin", g: "agro", z: "quimper", s: "Conserverie", l: "Douarnenez", u: "https://careers.werecruit.io/fr/petit-navire" },
    { n: "Groupe Jean Hénaff", k: "henaff", cat: "fin", g: "agro", z: "quimper", s: "Agroalimentaire", l: "Pouldreuzic", u: "https://nousrejoindre.groupe-jean-henaff.bzh/fr/jean-henaff/offers" },
    { n: "Armor-Lux", k: "armor.?lux|bonneterie d.armor", cat: "fin", g: "com", z: "quimper", s: "Textile, prêt-à-porter", l: "Quimper", u: "https://careers.werecruit.io/fr/armor-lux" },
    { n: "Le Comptoir Irlandais", k: "comptoir irlandais", cat: "fin", g: "com", z: "brest", s: "Commerce, distribution", l: "Plouédern", u: "https://www.comptoir-irlandais.com/fr/content/12-recrutement" },
    { n: "Groupe Trecobat", k: "trecobat", cat: "fin", g: "btp", z: "brest", s: "Construction de maisons", l: "Lannilis", u: "https://recrutement.trecobat-groupe.fr/" },
    { n: "Maison Cadiou", k: "cadiou", cat: "fin", g: "ind", z: "quimper", s: "Industrie, menuiserie", l: "Locronan", u: "https://recrutement.cadiou.bzh/" },
    { n: "Sermeta", k: "sermeta", cat: "fin", g: "ind", z: "morlaix", s: "Industrie thermique", l: "Morlaix", u: "https://sermeta.com/postuler" },
    { n: "Rehlko (ex-SDMO)", k: "rehlko|sdmo|kohler", cat: "fin", g: "ind", z: "brest", s: "Groupes électrogènes, industrie", l: "Guipavas", u: "https://www.powersystems.rehlko.com/emea/fr/Carrieres" },
    { n: "Transports JH Mesguen", k: "mesguen", cat: "fin", g: "tra", z: "morlaix", s: "Transport, logistique", l: "Saint-Pol-de-Léon", u: "https://www.mesguen.fr/recrutements/" },

    // ---------- Grands groupes bretons
    { n: "Groupe Roullier", k: "roullier|timac", cat: "bzh", g: "agro", z: "bzh", s: "Agro-industrie", l: "Saint-Malo", u: "https://rh.roullier.com/jobs/" },
    { n: "Groupe Rocher (Yves Rocher)", k: "yves rocher|groupe rocher|petit bateau", cat: "bzh", g: "gc", z: "bzh", s: "Cosmétique", l: "La Gacilly", u: "https://careers.groupe-rocher.com/" },
    { n: "Cooperl", k: "cooperl", cat: "bzh", g: "agro", z: "bzh", s: "Agroalimentaire", l: "Lamballe", u: "https://recrutement.cooperl.com/fr/annonces" },
    { n: "Groupe Beaumanoir (Cache Cache, Bonobo…)", k: "beaumanoir|cache cache|bonobo|caroll|vib.s", cat: "bzh", g: "com", z: "bzh", s: "Prêt-à-porter, commerce", l: "Saint-Malo", u: "https://recrutement.groupe-beaumanoir.com/" },
    { n: "Samsic", k: "samsic", cat: "bzh", g: "ser", z: "bzh", s: "Services aux entreprises", l: "Cesson-Sévigné", u: "https://jobs.samsic.com/fr/annonces" },
    { n: "Groupe Ouest-France", k: "ouest.france|groupe sipa", cat: "bzh", g: "ser", z: "bzh", s: "Médias", l: "Rennes", u: "https://recrutement.ouest-france.fr/offres-emploi/" },
    { n: "Loxam", k: "loxam", cat: "bzh", g: "ser", z: "bzh", s: "Location de matériel", l: "Lorient", u: "https://www.loxamtalent.com/postuler/" },
    { n: "Banque Populaire Grand Ouest", k: "banque populaire|bpgo", cat: "bzh", g: "ban", z: "bzh", s: "Banque", l: "Grand Ouest", u: "https://recrutement.bpce.fr/offres-emploi/?tax_brands=banque-populaire-grand-ouest&tax_country=france&external=false" },
    { n: "Groupama Loire Bretagne", k: "groupama", cat: "bzh", g: "ban", z: "bzh", s: "Assurance", l: "Bretagne, Pays de la Loire", u: "https://www.groupama-gan-recrute.com/" },

    // ---------- Groupes nationaux et internationaux qui recrutent en Bretagne
    { n: "Mars (M&M's, Royal Canin, Ben's Original)", k: "^mars\\b|mars (petcare|wrigley|france)|royal canin", cat: "nat", g: "gc", z: "fr", s: "Grande consommation", l: "France", u: "https://careers.mars.com/fr/fr" },
    { n: "Ferrero (Nutella, Kinder, Tic Tac)", k: "ferrero", cat: "nat", g: "gc", z: "fr", s: "Grande consommation", l: "France", u: "https://www.ferrerocareers.com/fr/fr/jobs?country[France]=France" },
    { n: "Nestlé", k: "nestle|purina|nespresso", cat: "nat", g: "gc", z: "fr", s: "Grande consommation", l: "France", u: "https://www.nestle.fr/emplois" },
    { n: "Danone", k: "danone|blédina|bledina", cat: "nat", g: "gc", z: "fr", s: "Grande consommation", l: "France", u: "https://careers.danone.com/en-global/jobs.html" },
    { n: "Unilever", k: "unilever", cat: "nat", g: "gc", z: "fr", s: "Grande consommation", l: "France", u: "https://careers.unilever.com/en/france" },
    { n: "Mondelez (LU, Milka, Oreo)", k: "mondelez", cat: "nat", g: "gc", z: "fr", s: "Grande consommation", l: "France", u: "https://www.mondelezinternational.com/careers/jobs/" },
    { n: "Coca-Cola Europacific Partners", k: "coca.cola", cat: "nat", g: "gc", z: "fr", s: "Boissons", l: "France", u: "https://www.ccep.jobs/en" },
    { n: "Groupe Bel (Babybel, Kiri)", k: "fromageries bel|groupe bel|^bel$", cat: "nat", g: "gc", z: "fr", s: "Grande consommation", l: "France", u: "https://jobs.groupe-bel.com/" },
    { n: "L'Oréal", k: "l.oreal", cat: "nat", g: "gc", z: "fr", s: "Cosmétique", l: "France", u: "https://careers.loreal.com/en" },
    { n: "Bonduelle", k: "bonduelle", cat: "nat", g: "agro", z: "quimper", s: "Agroalimentaire", l: "Rosporden (29) et France", u: "https://jobs.bonduelle.com/" },
    { n: "Sodiaal (Candia, Entremont)", k: "sodiaal|entremont|candia", cat: "nat", g: "agro", z: "fr", s: "Coopérative laitière", l: "France", u: "https://sodiaal.coop/rejoignez-nous/" },
    { n: "Carrefour", k: "carrefour", cat: "nat", g: "com", z: "fr", s: "Grande distribution", l: "France", u: "https://recrute.carrefour.fr/" },
    { n: "Intermarché (Mousquetaires)", k: "intermarche|mousquetaires|netto", cat: "nat", g: "com", z: "fr", s: "Grande distribution", l: "France", u: "https://www.carrieres-mousquetaires.com/nos-offres/" },
    { n: "Coopérative U (Super U, Hyper U)", k: "super u|hyper u|u express|systeme u|cooperative u", cat: "nat", g: "com", z: "fr", s: "Grande distribution", l: "France", u: "https://u-emploi.com/" },
    { n: "Lidl", k: "\\blidl\\b", cat: "nat", g: "com", z: "fr", s: "Grande distribution", l: "France", u: "https://emplois.lidl.fr/" },
    { n: "Decathlon", k: "decathlon", cat: "nat", g: "com", z: "fr", s: "Commerce, sport", l: "France", u: "https://recrutement.decathlon.fr/" }
  ];

  const CATS = [
    ["", "Tous les sites"],
    ["fin", "Entreprises du Finistère"],
    ["bzh", "Grands groupes bretons"],
    ["nat", "Groupes nationaux"]
  ];
  const SECTEURS = {
    agro: "Agroalimentaire, agriculture", gc: "Grande consommation, cosmétique", com: "Commerce, distribution",
    ban: "Banque, assurance, comptabilité", ind: "Industrie, naval, défense", btp: "BTP, construction",
    tra: "Transport, logistique", ser: "Services, médias, hôtellerie", san: "Santé, recherche"
  };
  const ZONES = {
    brest: "Brest et pays de Brest", quimper: "Quimper et Cornouaille", quimperle: "Quimperlé",
    morlaix: "Morlaix, Léon, Landivisiau", fin: "Tout le Finistère", bzh: "Bretagne (hors Finistère)", fr: "France entière"
  };
  const COUL = { fin: "var(--b)", bzh: "var(--o)", nat: "var(--p)" };
  let cat = "", q = "", sec = "", zone = "", recrute = false;
  const ouverts = new Set();

  const norm = s => String(s || "").toLowerCase().normalize("NFD").replace(/\p{M}/gu, "");
  const RX = new Map(SITES.map(x => [x.n, new RegExp(x.k)]));
  const offresDe = x => {
    const rx = RX.get(x.n);
    return offres().filter(o => o.ct === "alt" && (rx.test(norm(o.e)) || (o.cible && rx.test(norm(o.cible)))))
      .sort((a, b) => String(b.d || "").localeCompare(String(a.d || "")));
  };
  const visibles = () => SITES.filter(x => (!cat || x.cat === cat) && (!sec || x.g === sec) &&
    (!zone || x.z === zone || (zone !== "fr" && zone !== "bzh" && x.z === "fin")) &&
    (!q || norm(x.n + " " + x.s + " " + x.l).includes(norm(q))) &&
    (!recrute || offresDe(x).length > 0));

  const carte = x => {
    const O = offresDe(x), ouvert = ouverts.has(x.n) && O.length;
    return `<article class="car-c" style="--cc:${COUL[x.cat]}">
    <h3>${esc(x.n)}</h3>
    <p class="note">${esc(x.s)} · ${esc(x.l)}</p>
    <p class="car-t"><span>${esc(SECTEURS[x.g])}</span><span>${esc(ZONES[x.z])}</span></p>
    <p class="car-n ${O.length ? "oui" : ""}">${O.length ? `<b>${O.length}</b> offre${O.length > 1 ? "s" : ""} d'alternance en cours` : "Aucune offre d'alternance repérée pour l'instant"}</p>
    <div class="car-b">${O.length ? `<button type="button" class="btn sm" data-carof="${esc(x.n)}" aria-expanded="${!!ouvert}">${ouvert ? "Masquer les offres" : "Voir les offres ici"}</button>` : ""}
    <a class="btn sm pri" href="${esc(safeUrl(x.u))}" target="_blank" rel="noopener noreferrer">Site carrière ↗</a></div>
  </article>${ouvert ? `<section class="car-o" style="--cc:${COUL[x.cat]}"><div class="grph" style="--gc:${COUL[x.cat]}"><h2>${esc(x.n)} <span>${O.length}</span></h2><p class="note">Offres d'alternance de cette entreprise repérées par la veille (La bonne alternance et son site carrière).</p></div><div class="list">${O.map(card).join("")}</div></section>` : ""}`;
  };

  const liste = () => {
    const L = visibles();
    return L.length ? `<div class="car-g">${L.map(carte).join("")}</div>`
      : `<div class="empty">Aucun site ne correspond à ces filtres.</div>`;
  };

  V.car = () => `<section class="panel" style="margin-bottom:12px">
      <h2 style="margin:0 0 4px;font-size:22px">Sites carrière des entreprises</h2>
      <p class="note">Les pages recrutement officielles des entreprises du Finistère, des grands groupes bretons et de groupes nationaux qui recrutent en Bretagne. Sous chaque entreprise, ses offres d'alternance repérées par la veille s'affichent au même format que l'onglet Alternance. Sur le site carrière, filtre la localisation sur « Bretagne » ou « Finistère » et le contrat sur « Alternance » ou « Apprentissage ».</p>
    </section>
    <div class="car-seg" role="tablist" aria-label="Catégorie">${CATS.map(([k, l]) =>
      `<button type="button" role="tab" data-carcat="${k}" aria-selected="${cat === k}">${l} <b>${k ? SITES.filter(x => x.cat === k).length : SITES.length}</b></button>`).join("")}</div>
    <div class="tools" style="margin-bottom:12px">
      <label style="flex:2 1 260px">Recherche<input id="carQ" type="search" value="${esc(q)}" placeholder="Entreprise, secteur, ville…"></label>
      <label style="flex:1 1 220px">Secteur<select id="carSec"><option value="">Tous les secteurs</option>${Object.entries(SECTEURS).map(([k, l]) =>
        `<option value="${k}"${sec === k ? " selected" : ""}>${esc(l)} (${SITES.filter(x => x.g === k).length})</option>`).join("")}</select></label>
      <label style="flex:1 1 220px">Localisation<select id="carZone"><option value="">Toutes les localisations</option>${Object.entries(ZONES).map(([k, l]) =>
        `<option value="${k}"${zone === k ? " selected" : ""}>${esc(l)}</option>`).join("")}</select></label>
      <label class="chk"><input id="carRec" type="checkbox"${recrute ? " checked" : ""}> Seulement celles qui recrutent en alternance</label>
      <button type="button" class="btn sm" id="carRaz" style="min-height:44px">Effacer les filtres</button>
    </div>
    <div id="carListe">${liste()}</div>`;

  // Onglet dans la barre
  const tabs = document.getElementById("tabs");
  if (tabs && !tabs.querySelector('[data-v="car"]')) {
    const b = document.createElement("button");
    b.className = "tab"; b.setAttribute("role", "tab"); b.dataset.v = "car";
    b.innerHTML = `Sites carrière <span>(${SITES.length})</span>`;
    tabs.appendChild(b);
  }

  // Styles propres à l'onglet
  const st = document.createElement("style");
  st.textContent = `
  .car-seg{display:flex;border:1px solid var(--line);border-radius:12px;overflow:hidden;background:var(--card);margin-bottom:10px;flex-wrap:wrap}
  .car-seg button{flex:1 1 160px;min-height:52px;border:0;border-right:1px solid var(--line);background:none;cursor:pointer;font-weight:600;font-size:16px}
  .car-seg button:last-child{border-right:0}
  .car-seg button[aria-selected=true]{background:var(--ink);color:var(--bg)}
  .car-seg b{font-size:14px;padding:1px 8px;border-radius:999px;background:color-mix(in srgb,var(--mut) 18%,transparent)}
  .car-g{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px}
  .car-c{background:var(--card);border:1px solid var(--line);border-left:6px solid var(--cc);border-radius:12px;padding:14px 16px;display:flex;flex-direction:column;gap:8px}
  .car-t{display:flex;flex-wrap:wrap;gap:6px;margin:0}
  .car-t span{font-size:12px;padding:2px 9px;border-radius:999px;background:color-mix(in srgb,var(--cc) 14%,transparent)}
  .car-n{margin:0;font-size:14px;color:var(--mut)}
  .car-n.oui{color:var(--ink)}.car-n b{font-size:18px;color:var(--g)}
  .car-b{display:flex;flex-wrap:wrap;gap:8px;margin-top:auto}
  .car-o{grid-column:1/-1;background:color-mix(in srgb,var(--cc) 6%,transparent);border:1px solid var(--line);border-radius:12px;padding:12px}
  .car-o .list{margin-top:10px}
  .car-c h3{margin:0;font-size:17px;line-height:1.25}
  .car-c .btn{text-decoration:none;display:inline-flex;align-items:center}`;
  document.head.appendChild(st);

  document.addEventListener("click", e => {
    const b = e.target.closest("[data-carcat]");
    if (!b) return;
    cat = b.dataset.carcat;
    render(true);
  });
  const majListe = () => { const box = document.getElementById("carListe"); if (box) box.innerHTML = liste(); };
  document.addEventListener("input", e => {
    if (e.target.id !== "carQ") return;
    q = e.target.value;
    majListe();
  });
  document.addEventListener("change", e => {
    if (e.target.id === "carSec") { sec = e.target.value; majListe(); }
    else if (e.target.id === "carZone") { zone = e.target.value; majListe(); }
    else if (e.target.id === "carRec") { recrute = e.target.checked; majListe(); }
  });
  document.addEventListener("click", e => {
    const t = e.target.closest("[data-carof]");
    if (!t) return;
    const n = t.dataset.carof;
    ouverts.has(n) ? ouverts.delete(n) : ouverts.add(n);
    majListe();
  });
  document.addEventListener("click", e => {
    if (!e.target.closest("#carRaz")) return;
    q = ""; sec = ""; zone = ""; cat = ""; recrute = false; ouverts.clear();
    render(true);
  });

})();
