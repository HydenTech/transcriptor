# -*- coding: utf-8 -*-
"""
Schémas dessinés par Transcriptor lui-même, pour ce que mermaid rend mal.

    ```cercles                        systèmes emboîtés, du centre vers l'extérieur
    centre : Individu | âge, santé, tempérament
    Microsystème | famille, école, amis
    Mésosystème | liens entre les microsystèmes
    temps : Chronosystème | événements de vie, époque
    ```

    ```frise                          étapes, stades, âges de la vie
    0-2 ans | Sensori-moteur | permanence de l'objet
    2-7 ans | Préopératoire | langage, égocentrisme
    ```

    ```pyramide                       niveaux superposés, de la base vers le sommet
    Besoins physiologiques | boire, manger, dormir
    Besoin de sécurité | se sentir à l'abri, en confiance
    ```

    ```cycle                          étapes qui se bouclent (cercle vicieux ou vertueux)
    Base de sécurité | la figure d'attachement est stable
    Exploration | l'enfant s'éloigne et découvre
    Retour | il cherche le contact
    ```

    ```continuum                      traits ou notions entre deux pôles
    pôles : Score faible | Score élevé
    Ouverture | prudente, traditionnelle | curieuse, créative
    ```

La lecture est tolérante (puces, numéros, « : » ou « — » à la place de « | »,
centre donné en dernier). Le dessin est du HTML/SVG rendu par le même Chromium
que mermaid ; sans Chromium, generate_docx.py en fait un tableau.
"""
from __future__ import annotations

import re
import unicodedata

GENRES = {"mermaid": "mermaid",
          "cercles": "cercles", "cercle": "cercles", "systemes": "cercles", "systeme": "cercles",
          "emboites": "cercles", "emboitement": "cercles",
          "frise": "frise", "etapes": "frise", "stades": "frise", "chronologie": "frise",
          "pyramide": "pyramide", "niveaux": "pyramide",
          "cycle": "cycle", "boucle": "cycle",
          "continuum": "continuum", "axes": "continuum", "poles": "continuum"}

_CENTRE = {"centre", "coeur", "noyau"}
_TEMPS = {"temps", "fleche", "axe", "transversal"}


def _plat(texte: str) -> str:
    s = unicodedata.normalize("NFD", texte.lower().replace("œ", "oe"))
    return "".join(c for c in s if unicodedata.category(c) != "Mn").strip()


def genre_de_bloc(mot: str) -> str:
    """« cercles », « Systèmes »… -> genre de schéma, ou « »."""
    return GENRES.get(_plat(mot), "")


def _lignes(code: str) -> list[str]:
    sortie = []
    for brut in code.splitlines():
        l = re.sub(r"^\s*(?:[-*•+]|\d{1,2}[.)])\s+", "", brut).strip().strip("|").strip()
        if l and not l.startswith(("%%", "//")):
            sortie.append(l)
    return sortie


def _colonnes(ligne: str, n: int) -> list[str]:
    """`ligne` en `n` colonnes au plus : séparées par « | », à défaut par
    « : » ou « — »."""
    if "|" in ligne:
        cols = ligne.split("|", n - 1)
    else:
        cols = re.split(r"\s+[:—–]\s+|:\s+", ligne, maxsplit=n - 1)
    return [" ".join(c.split()) for c in cols if c.strip()]


def lire_cercles(code: str) -> dict:
    """{"cercles": [(nom, détail), …] du centre vers l'extérieur,
    "temps": (nom, détail) ou None}."""
    cercles: list[tuple[str, str]] = []
    temps = None
    rang_centre = None
    for ligne in _lignes(code):
        m = re.match(r"^([^\W\d_]+)\s*:\s*(.+)$", ligne)
        cle = _plat(m.group(1)) if m else ""
        if cle in _CENTRE | _TEMPS:
            ligne = m.group(2)
        cols = _colonnes(ligne, 2) or [ligne]
        entree = (cols[0], cols[1] if len(cols) > 1 else "")
        if cle in _TEMPS:
            temps = entree
            continue
        if cle in _CENTRE:
            rang_centre = len(cercles)
        cercles.append(entree)
    if rang_centre and rang_centre == len(cercles) - 1:
        cercles.reverse()                       # donné de l'extérieur vers le centre
    elif rang_centre:
        cercles.insert(0, cercles.pop(rang_centre))
    if not 2 <= len(cercles) <= 7:
        raise ValueError(f"un schéma « cercles » compte 2 à 7 cercles ({len(cercles)} trouvé(s))")
    return {"cercles": cercles, "temps": temps}


def lire_frise(code: str) -> dict:
    """{"etapes": [(repère, nom, détail), …]}."""
    etapes = []
    for ligne in _lignes(code):
        cols = _colonnes(ligne, 3)
        if len(cols) == 1:
            etapes.append(("", cols[0], ""))
        elif len(cols) == 2:
            etapes.append((cols[0], cols[1], ""))
        else:
            etapes.append((cols[0], cols[1], cols[2]))
    if not 2 <= len(etapes) <= 12:
        raise ValueError(f"une frise compte 2 à 12 étapes ({len(etapes)} trouvée(s))")
    return {"etapes": etapes}


def lire_pyramide(code: str) -> dict:
    """{"niveaux": [(nom, détail), …] de la base vers le sommet}."""
    niveaux = []
    for ligne in _lignes(code):
        cols = _colonnes(ligne, 2) or [ligne]
        niveaux.append((cols[0], cols[1] if len(cols) > 1 else ""))
    if not 2 <= len(niveaux) <= 7:
        raise ValueError(f"une pyramide compte 2 à 7 niveaux ({len(niveaux)} trouvé(s))")
    return {"niveaux": niveaux}


def lire_cycle(code: str) -> dict:
    """{"etapes": [(nom, détail), …] dans l'ordre, "centre": texte ou ""}."""
    etapes, centre = [], ""
    for ligne in _lignes(code):
        m = re.match(r"^([^\W\d_]+)\s*:\s*(.+)$", ligne)
        if m and _plat(m.group(1)) in _CENTRE:
            centre = m.group(2).strip()
            continue
        cols = _colonnes(ligne, 2) or [ligne]
        etapes.append((cols[0], cols[1] if len(cols) > 1 else ""))
    if not 3 <= len(etapes) <= 7:
        raise ValueError(f"un cycle compte 3 à 7 étapes ({len(etapes)} trouvée(s))")
    return {"etapes": etapes, "centre": centre}


def lire_continuum(code: str) -> dict:
    """{"axes": [(nom, pôle de gauche, pôle de droite), …],
    "poles": (titre de gauche, titre de droite) ou None}."""
    axes, poles = [], None
    for ligne in _lignes(code):
        m = re.match(r"^([^\W\d_]+)\s*:\s*(.+)$", ligne)
        if m and _plat(m.group(1)) in {"poles", "pole", "titres"}:
            cols = _colonnes(m.group(2), 2)
            if len(cols) == 2:
                poles = (cols[0], cols[1])
            continue
        cols = [" ".join(c.split()) for c in ligne.split("|")]
        if len(cols) < 3:
            raise ValueError("un continuum s'écrit « nom | pôle de gauche | pôle de droite »")
        axes.append((cols[0], cols[1], cols[2]))
    if not 1 <= len(axes) <= 10:
        raise ValueError(f"un continuum compte 1 à 10 lignes ({len(axes)} trouvée(s))")
    return {"axes": axes, "poles": poles}


def lire(genre: str, code: str) -> dict:
    return {"cercles": lire_cercles, "pyramide": lire_pyramide, "cycle": lire_cycle,
            "continuum": lire_continuum}.get(genre, lire_frise)(code)


def en_lignes(genre: str, donnees: dict) -> tuple[list[str], list[list[str]]]:
    """(en-tête, lignes) du tableau qui remplace le dessin sans Chromium."""
    if genre == "cercles":
        lignes = [[nom, detail] for nom, detail in donnees["cercles"]]
        if donnees["temps"]:
            lignes.append(list(donnees["temps"]))
        return ["Système (du centre vers l'extérieur)", "Ce qu'il contient"], lignes
    if genre == "pyramide":
        return (["Niveau (de la base vers le sommet)", "Ce qu'il contient"],
                [[f"{i}. {nom}", detail] for i, (nom, detail) in enumerate(donnees["niveaux"], 1)])
    if genre == "cycle":
        return (["Étape (la dernière ramène à la première)", "Ce qui se passe"],
                [[f"{i}. {nom}", detail] for i, (nom, detail) in enumerate(donnees["etapes"], 1)])
    if genre == "continuum":
        gauche, droite = donnees["poles"] or ("D'un côté", "De l'autre")
        return ["", gauche, droite], [list(a) for a in donnees["axes"]]
    return ["Repère", "Étape", "Ce qui la caractérise"], [list(e) for e in donnees["etapes"]]


# ----------------------------------------------------------------------
# Dessin (dans la page de Chromium, zone #zone)
# ----------------------------------------------------------------------
_COMMUN = r"""
  const zone = document.getElementById('zone');
  zone.innerHTML = '';
  const NS = 'http://www.w3.org/2000/svg';
  // Texte avec **mots-clés** en gras, sans interpréter de HTML.
  const riche = (n, texte) => {
    String(texte || '').split('**').forEach((bout, i) => {
      if (!bout) return;
      const e = document.createElement(i % 2 ? 'b' : 'span');
      e.textContent = bout;
      n.appendChild(e);
    });
    return n;
  };
  const el = (parent, tag, css, texte) => {
    const e = document.createElement(tag);
    e.style.cssText = css;
    if (texte !== undefined) riche(e, texte);
    parent.appendChild(e);
    return e;
  };
  const svgEl = (parent, tag, attrs) => {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    parent.appendChild(e);
    return e;
  };
"""

# Cercles emboîtés à gauche (chaque nom dans sa couronne, élargie vers le haut),
# explications à droite reliées par un trait, flèche du temps en bas.
JS_CERCLES = "({d, s}) => {" + _COMMUN + r"""
  const n = d.cercles.length;                      // 0 = centre … n-1 = extérieur
  const haut = {2: 58, 3: 54, 4: 50, 5: 46, 6: 42, 7: 38}[n];
  const bas = Math.round(haut * 0.34);
  const centre = {2: 150, 3: 134, 4: 118, 5: 106, 6: 96, 7: 90}[n];
  const diam = i => centre + i * (haut + bas);     // diamètre du cercle i
  const D = diam(n - 1), W = s.largeur;
  const avecTexte = d.cercles.some(c => c[1]);
  const xTexte = D + 44;
  const boite = el(zone, 'div', `position:relative;width:${avecTexte ? W : D + 4}px;font-family:${s.police};color:#222`);

  // Explications, de l'extérieur (en haut) vers le centre (en bas).
  const blocs = [];
  if (avecTexte) for (let i = n - 1; i >= 0; i--) {
    const b = el(boite, 'div', `position:absolute;left:${xTexte}px;top:0;width:${W - xTexte}px;`
      + `box-sizing:border-box;border-left:4px solid ${s.fort};padding:1px 0 2px 9px;line-height:1.22`);
    el(b, 'div', `font-weight:700;font-size:14px;color:${s.fort}`, d.cercles[i][0]);
    if (d.cercles[i][1]) el(b, 'div', 'font-size:13px', d.cercles[i][1]);
    blocs[i] = b;
  }
  const H = blocs.reduce((t, b) => t + b.offsetHeight, 0);
  const haut0 = Math.max(D + 4, H + (n - 1) * 9);
  const y0 = (haut0 - D) / 2;                      // cercles centrés sur la hauteur du texte
  let y = 0;
  const pas = n > 1 ? (haut0 - H) / (n - 1) : 0;
  for (let i = n - 1; i >= 0 && avecTexte; i--) {
    blocs[i].style.top = y + 'px';
    blocs[i]._y = y + 10;
    y += blocs[i].offsetHeight + pas;
  }

  const svg = document.createElementNS(NS, 'svg');
  svg.setAttribute('width', avecTexte ? xTexte : D + 4);
  svg.setAttribute('height', haut0);
  svg.style.cssText = 'display:block;overflow:visible';
  boite.appendChild(svg);
  const cx = D / 2 + 2;
  const sommet = i => y0 + (n - 1 - i) * haut;     // point le plus haut du cercle i
  for (let i = n - 1; i >= 0; i--)
    svgEl(svg, 'circle', {cx, cy: sommet(i) + diam(i) / 2, r: diam(i) / 2 - 0.8,
                          fill: s.teintes[i], stroke: s.fort, 'stroke-width': i ? 1.3 : 0});
  for (let i = n - 1; i >= 0; i--) {
    const R = diam(i) / 2;
    const yNom = i ? sommet(i) + haut / 2 + 2 : sommet(0) + R;
    const dy = Math.abs(yNom - (sommet(i) + R));
    const corde = 2 * Math.sqrt(Math.max(0, R * R - dy * dy));
    const t = svgEl(svg, 'text', {x: cx, y: yNom, 'text-anchor': 'middle', 'dominant-baseline': 'central',
      'font-family': s.police, 'font-weight': 700, 'font-size': 14, fill: s.encres[i]});
    const nom = d.cercles[i][0].replace(/\*\*/g, '');
    t.textContent = nom;
    let taille = 14;
    while (t.getComputedTextLength() > corde - 16 && taille > 10.5) t.setAttribute('font-size', taille -= 0.5);
    if (t.getComputedTextLength() > corde - 12) {  // trop long : sur deux lignes, coupé au milieu
      const mots = nom.split(' ');
      if (mots.length > 1) {
        let k = 1, meilleur = 1e9;
        for (let j = 1; j < mots.length; j++) {
          const ecart = Math.abs(mots.slice(0, j).join(' ').length - mots.slice(j).join(' ').length);
          if (ecart < meilleur) { meilleur = ecart; k = j; }
        }
        t.textContent = '';
        [mots.slice(0, k), mots.slice(k)].forEach((m, j) => {
          const l = svgEl(t, 'tspan', {x: cx, dy: j ? '1.08em' : '-0.54em'});
          l.textContent = m.join(' ');
        });
      }
    }
    if (avecTexte) {                               // du bord de la couronne à son explication
      const x = i ? cx + corde / 2 - 9 : cx + R - 9;
      const clair = s.encres[i] === '#ffffff';
      svgEl(svg, 'path', {d: `M ${x} ${yNom} H ${D + 10} L ${xTexte - 1} ${blocs[i]._y}`,
                          fill: 'none', stroke: s.fort, 'stroke-width': 1.2});
      svgEl(svg, 'circle', {cx: x, cy: yNom, r: 3.2, fill: clair ? '#ffffff' : s.fort, stroke: s.fort});
    }
  }
  if (d.temps) {
    const f = el(boite, 'div', `margin-top:14px;padding:7px 40px 8px 14px;line-height:1.22;font-size:13px;`
      + `background:${s.clair};border-left:4px solid ${s.fort};`
      + 'clip-path:polygon(0 0,calc(100% - 24px) 0,100% 50%,calc(100% - 24px) 100%,0 100%)');
    el(f, 'b', `font-size:14px;color:${s.fort}`, d.temps[0].replace(/\*\*/g, ''));
    if (d.temps[1]) { el(f, 'span', '', ' — '); el(f, 'span', '', d.temps[1]); }
  }
  const r = zone.getBoundingClientRect();
  return {largeur: r.width, hauteur: r.height};
}"""

# Étapes en chevrons, repère (âge, date) au-dessus, caractéristiques en dessous.
JS_FRISE = "({d, s}) => {" + _COMMUN + r"""
  const n = d.etapes.length, W = s.largeur;
  const rangs = n <= 5 ? 1 : Math.ceil(n / 5);
  const boite = el(zone, 'div', `width:${W}px;font-family:${s.police};color:#222`);
  let i = 0;
  for (let r = 0; r < rangs; r++) {
    const k = Math.ceil((n - i) / (rangs - r));
    const colonnes = Math.ceil(n / rangs);
    const g = el(boite, 'div', `display:grid;grid-template-columns:repeat(${colonnes},1fr);`
      + `column-gap:0;${r ? 'margin-top:14px' : ''}`);
    const tranche = d.etapes.slice(i, i + k);
    if (tranche.some(e => e[0]))
      tranche.forEach((e, j) => el(g, 'div', `grid-row:1;grid-column:${j + 1};font-weight:700;font-size:13px;`
        + `color:${s.fort};text-align:center;align-self:end;padding:0 10px 4px 14px;line-height:1.15`, e[0]));
    tranche.forEach((e, j) => {
      const premier = j === 0, a = 13;
      el(g, 'div', `grid-row:2;grid-column:${j + 1};display:flex;align-items:center;justify-content:center;`
        + `text-align:center;font-weight:700;font-size:13.5px;line-height:1.13;min-height:44px;box-sizing:border-box;`
        + `padding:6px ${a + 5}px 6px ${premier ? 9 : a + 8}px;margin-right:${j === k - 1 ? 0 : -a + 4}px;`
        + `background:${s.teintes[i + j]};color:${s.encres[i + j]};`
        + `clip-path:polygon(0 0,calc(100% - ${a}px) 0,100% 50%,calc(100% - ${a}px) 100%,0 100%${premier ? '' : `,${a}px 50%`})`,
        e[1].replace(/\*\*/g, ''));
    });
    if (tranche.some(e => e[2]))
      tranche.forEach((e, j) => el(g, 'div', `grid-row:3;grid-column:${j + 1};font-size:12.5px;line-height:1.2;`
        + 'text-align:center;padding:5px 9px 0 13px', e[2]));
    i += k;
  }
  const r = zone.getBoundingClientRect();
  return {largeur: r.width, hauteur: r.height};
}"""

# Pyramide à gauche (niveaux numérotés depuis la base), explications à droite,
# chacune à la hauteur de son niveau.
JS_PYRAMIDE = "({d, s}) => {" + _COMMUN + r"""
  const n = d.niveaux.length, W = s.largeur, B = Math.min(290, Math.round(W * 0.44)), xTexte = B + 34;
  const boite = el(zone, 'div', `position:relative;width:${W}px;font-family:${s.police};color:#222`);
  const blocs = d.niveaux.map(v => {
    const b = el(boite, 'div', `position:absolute;left:${xTexte}px;top:0;width:${W - xTexte}px;`
      + `box-sizing:border-box;border-left:4px solid ${s.fort};padding:1px 0 2px 9px;line-height:1.22`);
    el(b, 'div', `font-weight:700;font-size:14px;color:${s.fort}`, v[0]);
    if (v[1]) el(b, 'div', 'font-size:13px', v[1]);
    return b;
  });
  const hauteurs = blocs.map(b => Math.max(46, b.offsetHeight + 12));
  const H = hauteurs.reduce((t, h) => t + h, 0);
  const svg = document.createElementNS(NS, 'svg');
  svg.setAttribute('width', xTexte);
  svg.setAttribute('height', H);
  svg.style.cssText = 'display:block;overflow:visible';
  boite.appendChild(svg);
  const cx = B / 2;
  let y = 0;
  for (let i = n - 1; i >= 0; i--) {               // du sommet vers la base
    const y1 = y + hauteurs[i], jeu = i ? 3 : 0;
    const a = B * y / H / 2, b = B * (y1 - jeu) / H / 2;
    svgEl(svg, 'polygon', {points: `${cx - a},${y} ${cx + a},${y} ${cx + b},${y1 - jeu} ${cx - b},${y1 - jeu}`,
                           fill: s.teintes[i]});
    const ym = i === n - 1 ? y + (y1 - y) * 0.66 : (y + y1 - jeu) / 2;
    const t = svgEl(svg, 'text', {x: cx, y: ym, 'text-anchor': 'middle', 'dominant-baseline': 'central',
      'font-family': s.police, 'font-weight': 700, 'font-size': 17, fill: s.encres[i]});
    t.textContent = i + 1;
    svgEl(svg, 'line', {x1: cx + B * ym / H / 2 + 5, y1: ym, x2: xTexte, y2: ym, stroke: s.fort, 'stroke-width': 1.1});
    blocs[i].style.top = (y + (hauteurs[i] - blocs[i].offsetHeight) / 2) + 'px';
    y = y1;
  }
  const r = zone.getBoundingClientRect();
  return {largeur: r.width, hauteur: r.height};
}"""

# Étapes posées sur une ellipse, reliées par des flèches dans le sens horaire.
JS_CYCLE = "({d, s}) => {" + _COMMUN + r"""
  const n = d.etapes.length, W = s.largeur;
  const lb = {3: 190, 4: 184, 5: 172, 6: 160, 7: 150}[n];
  const boite = el(zone, 'div', `position:relative;width:${W}px;font-family:${s.police};color:#222`);
  const blocs = d.etapes.map(e => {
    const b = el(boite, 'div', `position:absolute;width:${lb}px;box-sizing:border-box;background:${s.clair};`
      + `border:1.5px solid ${s.fort};border-radius:7px;padding:5px 8px 6px;text-align:center;line-height:1.2`);
    el(b, 'div', `font-weight:700;font-size:13.5px;color:${s.fort}`, e[0]);
    if (e[1]) el(b, 'div', 'font-size:12.5px', e[1]);
    return b;
  });
  const hb = Math.max(...blocs.map(b => b.offsetHeight));
  const rangs = {3: 2, 4: 3, 5: 3, 6: 4, 7: 4}[n];
  const H = rangs * hb + (rangs - 1) * 34;
  const cx = W / 2, cy = H / 2, rx = Math.min((W - lb) / 2 - 4, 232), ry = (H - hb) / 2;
  const angle = i => -Math.PI / 2 + 2 * Math.PI * i / n;
  // Hauteurs réparties sur l'ellipse : le premier en haut, puis le sens horaire.
  const cadres = blocs.map((b, i) => {
    const x = cx + rx * Math.cos(angle(i)) - lb / 2, h = b.offsetHeight;
    const y = cy + ry * Math.sin(angle(i)) - h / 2;
    b.style.left = x + 'px'; b.style.top = y + 'px';
    return {x, y, w: lb, h};
  });
  const bas = Math.max(...cadres.map(c => c.y + c.h)), haut = Math.min(...cadres.map(c => c.y));
  boite.style.height = (bas - haut) + 'px';
  blocs.forEach((b, i) => { cadres[i].y -= haut; b.style.top = cadres[i].y + 'px'; });
  const svg = document.createElementNS(NS, 'svg');
  svg.setAttribute('width', W); svg.setAttribute('height', bas - haut);
  svg.style.cssText = 'position:absolute;left:0;top:0;overflow:visible';
  boite.insertBefore(svg, boite.firstChild);
  const defs = svgEl(svg, 'defs', {});
  const m = svgEl(defs, 'marker', {id: 'pointe', viewBox: '0 0 10 10', refX: 8, refY: 5, markerWidth: 7,
                                   markerHeight: 7, orient: 'auto-start-reverse'});
  svgEl(m, 'path', {d: 'M 0 0 L 10 5 L 0 10 z', fill: s.fort});
  const dans = (c, x, y, j) => x > c.x - j && x < c.x + c.w + j && y > c.y - j && y < c.y + c.h + j;
  for (let i = 0; i < n; i++) {
    const a = cadres[i], b = cadres[(i + 1) % n], t0 = angle(i), t1 = angle(i + 1), pts = [];
    for (let k = 0; k <= 120; k++) {
      const t = t0 + (t1 - t0) * k / 120, x = cx + rx * Math.cos(t), y = cy + ry * Math.sin(t) - haut;
      if (!dans(a, x, y, 3) && !dans(b, x, y, 4)) pts.push([x, y]);
    }
    if (pts.length > 2)
      svgEl(svg, 'path', {d: 'M ' + pts.map(p => p.map(v => v.toFixed(1)).join(' ')).join(' L '), fill: 'none',
                          stroke: s.fort, 'stroke-width': 1.8, 'marker-end': 'url(#pointe)'});
  }
  if (d.centre) {
    const c = el(boite, 'div', `position:absolute;left:${cx - 80}px;width:160px;text-align:center;`
      + `font-size:13.5px;font-weight:700;color:${s.fort};line-height:1.2`, d.centre);
    c.style.top = ((bas - haut) / 2 - c.offsetHeight / 2) + 'px';
  }
  const r = zone.getBoundingClientRect();
  return {largeur: r.width, hauteur: r.height};
}"""

# Une ligne par trait : pôle de gauche, double flèche sous le nom, pôle de droite.
JS_CONTINUUM = "({d, s}) => {" + _COMMUN + r"""
  const W = s.largeur, milieu = Math.round(W * 0.3);
  const g = el(zone, 'div', `display:grid;grid-template-columns:1fr ${milieu}px 1fr;width:${W}px;`
    + `font-family:${s.police};color:#222;row-gap:5px;align-items:stretch`);
  if (d.poles) {
    el(g, 'div', `font-weight:700;font-size:13.5px;color:${s.fort};text-align:right;padding:0 12px 1px`, d.poles[0]);
    el(g, 'div', '');
    el(g, 'div', `font-weight:700;font-size:13.5px;color:${s.fort};text-align:left;padding:0 12px 1px`, d.poles[1]);
  }
  d.axes.forEach(a => {
    const css = `background:${s.clair};font-size:13px;line-height:1.2;padding:7px 12px;display:flex;align-items:center`;
    el(el(g, 'div', css + ';justify-content:flex-end;text-align:right;border-radius:6px 0 0 6px'), 'div', '', a[1]);
    const c = el(g, 'div', `background:${s.clair};text-align:center;display:flex;flex-direction:column;`
      + 'justify-content:center;padding:4px 0 5px');
    el(c, 'div', `font-weight:700;font-size:14px;color:${s.fort};line-height:1.15`, a[0].replace(/\*\*/g, ''));
    const svg = document.createElementNS(NS, 'svg');
    svg.setAttribute('width', milieu); svg.setAttribute('height', 13);
    svg.style.display = 'block';
    c.appendChild(svg);
    svgEl(svg, 'path', {d: `M 9 6.5 H ${milieu - 9}`, stroke: s.fort, 'stroke-width': 2.4});
    svgEl(svg, 'path', {d: 'M 2 6.5 L 12 1 V 12 Z', fill: s.fort});
    svgEl(svg, 'path', {d: `M ${milieu - 2} 6.5 L ${milieu - 12} 1 V 12 Z`, fill: s.fort});
    el(el(g, 'div', css + ';justify-content:flex-start;text-align:left;border-radius:0 6px 6px 0'), 'div', '', a[2]);
  });
  const r = zone.getBoundingClientRect();
  return {largeur: r.width, hauteur: r.height};
}"""

DESSINS = {"cercles": JS_CERCLES, "frise": JS_FRISE, "pyramide": JS_PYRAMIDE,
           "cycle": JS_CYCLE, "continuum": JS_CONTINUUM}
