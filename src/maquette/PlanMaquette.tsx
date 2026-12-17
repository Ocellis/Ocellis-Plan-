/**
 * Maquette axonométrique illustrée du plateau, vue d'ouverture du site.
 *
 * Le dessin (traits à l'encre, aplats doux, personnages, végétation) est recalculé à
 * chaque mouvement sur un canvas 2D : rotation libre, inclinaison, zoom et déplacement.
 * Les espaces de espaces.json sont cliquables directement sur la maquette.
 *
 * Gestes : à la souris, glisser pour pivoter et incliner, molette pour zoomer,
 * clic droit ou Maj + glisser pour déplacer ; au doigt, un doigt pivote et incline,
 * deux doigts déplacent, zooment (pincer) et font tourner, boutons ↺ ↻ en plus.
 */
import { useCallback, useEffect, useImperativeHandle, useMemo, useRef, useState, type Ref } from 'react';
import type { Insets } from '../hooks/usePanZoom';
import { Bulle } from '../components/Bulle';
import { CheckIcon } from '../components/Icons';
import { OBJETS, type JeuVue } from '../jeu/objets';
import type { PositionDefilement } from '../components/BarresDefilement';
import { labelPoint, pointInPolygon } from '../lib/geometry';
import type { ZoneGeom } from '../lib/zones';
import { boucleMarcheur } from './marcheur';
import { chargerLogoEcran, dessinerScene, ecranMarcheur, emprise, preparer, projeter, solSousEcran, type Camera, type EtatMarcheur, type Preparee, type Scene, type ZoneRendu } from './rendu';

export interface PlanMaquetteHandle {
  zoomBy: (factor: number) => void;
  /** Revient à la vue de trois quarts depuis le sud-est, plateau entier. */
  reset: () => void;
  focus: (zone: ZoneGeom) => void;
  /** Quart de tour (sens = 1 : sens horaire vu de dessus). */
  rotate: (sens: 1 | -1) => void;
  /** Place le plan sur un axe : 0 = bord haut / gauche du plateau au bord de l'écran, 1 = bas / droite. */
  positionner: (axe: 'x' | 'y', t: number) => void;
}

interface PlanMaquetteProps {
  ref?: Ref<PlanMaquetteHandle>;
  zones: ZoneGeom[];
  colorOf: (zone: ZoneGeom) => string;
  selectedId: string | null;
  hoveredId: string | null;
  matchIds: Set<string> | null;
  onZoneClick: (id: string) => void;
  onZoneHover: (id: string | null) => void;
  onBackgroundClick: () => void;
  getInsets: () => Insets;
  isDesktop: boolean;
  /** Position et partie visible du plan sur chaque axe, signalées à chaque image dessinée. */
  onDefilement?: (p: PositionDefilement) => void;
  /** Personnage animé en mouvement (false : figé là où il est). */
  animations?: boolean;
  /** Appelé une fois, quand la première image de la maquette est à l'écran. */
  onPremiereImage?: () => void;
  /** Signale si la maquette contient des personnages animés (bouton de pause). */
  onAnimationsDisponibles?: (oui: boolean) => void;
  /** Partie de chasse aux objets en cours : objets posés sur la maquette. */
  jeu?: JeuVue | null;
}

/** État de la vue : azimut et inclinaison (radians), échelle (px / m), point du plan au centre de la zone libre. */
interface Etat {
  az: number;
  el: number;
  k: number;
  px: number;
  py: number;
}

const AZ_DEPART = Math.PI / 4; // vue depuis le sud-est : terrasse et accès au premier plan
const EL_DEPART = (52 * Math.PI) / 180;
const EL_MIN = (22 * Math.PI) / 180;
const EL_MAX = (84 * Math.PI) / 180;
/** Accent de sélection : terracotta de la DA du lieu. */
const ACCENT = '#ae6542';
const PAPIER = '#f7f2ed';

const lisser = (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2);

/**
 * Passage d'une image à une autre pour les points du sol : écran(cam2) = M · écran(cam1) + t,
 * rendu sous la forme [a, b, c, d, e, f] de setTransform.
 */
function passageSol(c1: Camera, c2: Camera): [number, number, number, number, number, number] {
  const A = (c: Camera) => {
    const sa = Math.sin(c.az),
      ca = Math.cos(c.az),
      se = Math.sin(c.el);
    return [sa * c.k, -ca * c.k, ca * se * c.k, sa * se * c.k];
  };
  const [p, q, r, s] = A(c1);
  const det = p * s - q * r;
  const inv = [s / det, -q / det, -r / det, p / det];
  const [a, b, cc, d] = A(c2);
  const m11 = a * inv[0] + b * inv[2],
    m12 = a * inv[1] + b * inv[3],
    m21 = cc * inv[0] + d * inv[2],
    m22 = cc * inv[1] + d * inv[3];
  const e = c2.tx - (m11 * c1.tx + m12 * c1.ty),
    f = c2.ty - (m21 * c1.tx + m22 * c1.ty);
  return [m11, m21, m12, m22, e, f];
}

export default function PlanMaquette({
  ref,
  zones,
  colorOf,
  selectedId,
  hoveredId,
  matchIds,
  onZoneClick,
  onZoneHover,
  onBackgroundClick,
  getInsets,
  onDefilement,
  animations = true,
  onPremiereImage,
  onAnimationsDisponibles,
  jeu = null,
}: PlanMaquetteProps) {
  const conteneurRef = useRef<HTMLDivElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const etiquettesRef = useRef<HTMLDivElement>(null);
  const [scene, setScene] = useState<Preparee | null>(null);
  const [erreur, setErreur] = useState<string | null>(null);
  /** Première image dessinée : le message de chargement disparaît. */
  const [pret, setPret] = useState(false);

  const etat = useRef<Etat>({ az: AZ_DEPART, el: EL_DEPART, k: 30, px: 12, py: 12 });
  const kAjuste = useRef(30);
  const anim = useRef<{ de: Etat; vers: Etat; debut: number; duree: number } | null>(null);
  const interaction = useRef(0);
  /** Doigts ou boutons appuyés sur la maquette : tant qu'il y en a, le geste n'est pas fini. */
  const appuis = useRef(0);
  const cliche = useRef<{ canvas: HTMLCanvasElement; cam: Camera } | null>(null);
  const basse = useRef<HTMLCanvasElement | null>(null);
  /** Image de référence pendant un geste (rotation au doigt) : transformée plutôt que redessinée. */
  const geste = useRef<{ canvas: HTMLCanvasElement; cam: Camera; dpr: number } | null>(null);
  /** Canvas de travail des images d'animation (zone autour des personnages). */
  const zoneMarche = useRef<HTMLCanvasElement | null>(null);
  /** Sol de la dernière image complète, recopié par les images d'animation. */
  const coucheSol = useRef<HTMLCanvasElement | null>(null);
  /** Un état (sélection, filtre, survol) a changé : l'image en cache n'est plus valable. */
  const etatChange = useRef(true);
  /** Cadrage demandé avant la fin du chargement (lien partagé #<identifiant>). */
  const enAttente = useRef<ZoneGeom | null>(null);
  const image = useRef(0);
  const sale = useRef(true);

  // Contours des espaces, en mètres, et libellés au sol
  const zonesRendu = useMemo<ZoneRendu[]>(() => {
    const sc = scene?.scene;
    if (!sc) return [];
    const { ox, oy, kx, ky } = sc.repere;
    const parNom = new Map<string, number>();
    for (const z of zones) {
      if (z.espace.categorie === 'circulations') continue;
      const nom = z.espace.nom;
      if ((parNom.get(nom) ?? 0) < z.area) parNom.set(nom, z.area);
    }
    return zones.map((z) => {
      const contour = z.espace.contour.map(([u, v]) => [(u - ox) / kx, (v - oy) / ky] as [number, number]);
      const xs = contour.map((p) => p[0]),
        ys = contour.map((p) => p[1]);
      const cote = Math.min(Math.max(...xs) - Math.min(...xs), Math.max(...ys) - Math.min(...ys));
      const nom = z.espace.nom;
      let taille = Math.min(0.36, cote / (nom.length * 0.72 + 0.4), cote * 0.45);
      const principal = parNom.get(nom) === z.area;
      if (z.espace.categorie === 'circulations' || !principal || taille < 0.12) taille = 0;
      return { id: z.espace.id, contour, nom, couleur: colorOf(z), libelle: taille };
    });
  }, [scene, zones, colorOf]);

  const rappels = useRef({ onZoneClick, onZoneHover, onBackgroundClick, getInsets, zones, zonesRendu, selectedId, hoveredId, matchIds, onDefilement, animations, onPremiereImage });
  rappels.current = { onZoneClick, onZoneHover, onBackgroundClick, getInsets, zones, zonesRendu, selectedId, hoveredId, matchIds, onDefilement, animations, onPremiereImage };

  // Personnages animés : boucles calculées une fois, horloge propre (arrêtée pendant la pause).
  const boucles = useMemo(() => (scene?.scene.marcheurs ?? []).filter((m) => m.chemin.length >= 2).map(boucleMarcheur), [scene]);
  const horloge = useRef({ t: 0, dernier: 0 });
  useEffect(() => {
    if (scene) onAnimationsDisponibles?.(boucles.length > 0);
  }, [scene, boucles, onAnimationsDisponibles]);

  // --- Chargement de la scène (fichier statique, généré par outils/maquette/export.py)
  useEffect(() => {
    let annule = false;
    // Copie hors ligne (fichier HTML unique) : la scène est déjà dans la page.
    const integree = (window as { __OCELLIS_SCENE__?: Scene }).__OCELLIS_SCENE__;
    if (integree) {
      setScene(preparer(integree));
      return;
    }
    fetch(`${import.meta.env.BASE_URL}maquette/scene.json?v=${import.meta.env.VITE_SCENE_VERSION ?? ''}`)
      .then((r) => {
        if (!r.ok) throw new Error(String(r.status));
        return r.json() as Promise<Scene>;
      })
      .then((sc) => {
        if (annule) return;
        performance.mark('maquette:donnees');
        setScene(preparer(sc));
      })
      .catch(() => {
        if (!annule) setErreur('La maquette n’a pas pu être chargée. La vue Plan reste disponible.');
      });
    return () => {
      annule = true;
    };
  }, []);

  /** Zone libre de l'écran (hors panneaux flottants), en px CSS. */
  const zoneLibre = useCallback(() => {
    const c = conteneurRef.current;
    const w = c?.clientWidth ?? 1,
      h = c?.clientHeight ?? 1;
    const m = rappels.current.getInsets();
    const lw = Math.max(w - m.left - m.right, 120),
      lh = Math.max(h - m.top - m.bottom, 120);
    return { w, h, x: m.left + lw / 2, y: m.top + lh / 2, lw, lh };
  }, []);

  const camera = useCallback(
    (e: Etat): Camera => {
      const { x, y } = zoneLibre();
      const sa = Math.sin(e.az),
        ca = Math.cos(e.az),
        se = Math.sin(e.el);
      return { az: e.az, el: e.el, k: e.k, tx: x - (e.px * sa - e.py * ca) * e.k, ty: y - (e.px * ca + e.py * sa) * se * e.k };
    },
    [zoneLibre],
  );

  /** Vue qui fait tenir la boîte [x0, y0, x1, y1] (m) dans la zone libre ; `part` = fraction occupée. */
  const cadrer = useCallback(
    (az: number, el: number, b: number[], part: number): Etat => {
      const { lw, lh } = zoneLibre();
      const essai: Camera = { az, el, k: 1, tx: 0, ty: 0 };
      const [a, bb, c, d] = emprise({ bornes: b } as Scene, essai);
      const k = Math.min(lw / (c - a), lh / (d - bb)) * part;
      // centre de la boîte projetée, ramené au sol
      const [px, py] = solSousEcran(essai, (a + c) / 2, (bb + d) / 2, 0);
      return { az, el, k, px, py };
    },
    [zoneLibre],
  );

  /**
   * Pour chaque axe : course de défilement, bord de la zone libre et bord du plateau à l'écran.
   * Vu en axonométrie, le plateau a une forme de losange : la course d'un axe est
   * mesurée sur la bande d'écran visible de l'autre axe, pour ne jamais tomber sur du vide.
   */
  const mesureDefilement = useCallback(
    (e: Etat) => {
      if (!scene) return null;
      const cam = camera(e);
      const [bx0, by0, bx1, by1] = scene.scene.bornes;
      const coins: number[][] = [];
      for (const z of [0, 2.9])
        for (const [X, Y] of [
          [bx0, by0],
          [bx1, by0],
          [bx1, by1],
          [bx0, by1],
        ])
          coins.push(projeter(cam, X, Y, z));
      const poly = enveloppeConvexe(coins);
      const { x, y, lw, lh } = zoneLibre();
      const axe = (k: 0 | 1, centre: number, libre: number, autreCentre: number, autreLibre: number) => {
        const [d0, fin] = etendueDansBande(poly, k, autreCentre - autreLibre / 2, autreCentre + autreLibre / 2);
        const taille = Math.max(fin - d0, 1);
        // Barres toujours utilisables, quel que soit le zoom : le plan peut glisser jusqu'à ce que
        // son bord atteigne le milieu de la zone libre (une demi-zone de marge de chaque côté).
        const debut = d0 - libre / 2;
        const course = taille;
        const bord = centre - libre / 2;
        return { debut, course, bord, t: (bord - debut) / course, part: libre / (taille + libre) };
      };
      return { x: axe(0, x, lw, y, lh), y: axe(1, y, lh, x, lw) };
    },
    [scene, camera, zoneLibre],
  );

  /** Décale la vue : le contenu glisse de (dx, dy) pixels à l'écran. */
  const glisser = (e: Etat, dx: number, dy: number): Etat => {
    const sa = Math.sin(e.az),
      ca = Math.cos(e.az),
      se = Math.sin(e.el);
    const a = dx / e.k,
      b = dy / (e.k * se);
    return { ...e, px: e.px - (a * sa + b * ca), py: e.py - (-a * ca + b * sa) };
  };

  const invalider = useCallback(() => {
    sale.current = true;
  }, []);

  const animer = useCallback(
    (vers: Etat, duree = 650) => {
      if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) duree = 0;
      const de = { ...etat.current };
      // plus court chemin angulaire
      let d = vers.az - de.az;
      d = Math.atan2(Math.sin(d), Math.cos(d));
      anim.current = { de, vers: { ...vers, az: de.az + d }, debut: performance.now(), duree };
      invalider();
    },
    [invalider],
  );

  const vueGenerale = useCallback(() => {
    if (!scene) return null;
    const v = cadrer(AZ_DEPART, EL_DEPART, scene.scene.bornes, 0.95);
    kAjuste.current = v.k;
    return v;
  }, [cadrer, scene]);

  // --- Boucle de rendu à la demande
  useEffect(() => {
    if (!scene) return;
    const cv = canvasRef.current,
      conteneur = conteneurRef.current;
    if (!cv || !conteneur) return;
    const ctx = cv.getContext('2d');
    if (!ctx) {
      setErreur('La maquette n’est pas disponible sur cet appareil.');
      return;
    }
    const depart = vueGenerale();
    if (depart) etat.current = depart;
    const attente = enAttente.current;
    enAttente.current = null;
    if (attente) requestAnimationFrame(() => poignee.current?.focus(attente));
    let dpr = 1;
    // Écran tactile : rendu en basse définition pendant les rotations.
    // Téléphone : pendant un geste, rendu identique (sans déformation), à une définition à peine
    // réduite (1,5 pixel par point au lieu de 2) pour suivre le doigt sans à-coups.
    const basseDef = window.matchMedia('(pointer: coarse)').matches;
    let rapidePrecedent = false;
    let premiereImage = false;
    /** La couche du sol correspond à l'image complète à l'écran. */
    let solPret = false;
    const redimensionner = () => {
      const w = conteneur.clientWidth,
        h = conteneur.clientHeight;
      if (!w || !h) return;
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      cv.width = Math.round(w * dpr);
      cv.height = Math.round(h * dpr);
      cliche.current = null; // taille changée : le cache n'est plus utilisable
      invalider();
    };
    redimensionner();
    const obs = new ResizeObserver(redimensionner);
    obs.observe(conteneur);

    const placerEtiquettes = (cam: Camera) => {
      const couche = etiquettesRef.current;
      if (!couche) return;
      const w = conteneur.clientWidth,
        h = conteneur.clientHeight;
      // Échelle (px par mètre) : les objets du jeu grandissent quand on zoome.
      couche.style.setProperty('--echelle', cam.k.toFixed(2));
      couche.querySelectorAll<HTMLElement>('[data-x]').forEach((el) => {
        const [sx, sy] = projeter(cam, Number(el.dataset.x), Number(el.dataset.y), Number(el.dataset.z));
        // Repère posé sur une face (porte d'entrée) : caché quand cette face est tournée vers l'arrière.
        const face =
          el.dataset.nx === undefined ? 1 : Number(el.dataset.nx) * Math.cos(cam.az) + Number(el.dataset.ny) * Math.sin(cam.az);
        el.style.visibility = face > 0.05 && sx > -20 && sx < w + 20 && sy > -20 && sy < h + 20 ? 'visible' : 'hidden';
        if (el.classList.contains('bulle')) {
          // La bulle part vers la droite, ou vers la gauche près du bord droit (fiche ouverte).
          el.classList.toggle('is-gauche', sx > w - (rappels.current.getInsets().right + 260));
          el.style.transform = `translate(${sx}px, ${sy}px)`;
        } else
          el.style.transform = `translate(${sx}px, ${sy}px) translate(-50%, ${el.dataset.centre === undefined ? -100 : -50}%)`;
      });
    };

    /** Pour chaque personnage animé : rectangle d'écran (px CSS) et état montrés à la dernière image. */
    let rectsMarche: [number, number, number, number][] = [];
    let clesMarche: string[] = [];
    const cle = (m: EtatMarcheur) =>
      [m.x, m.y, m.ang, m.phase, m.amp, m.alpha, m.assis ?? 0].map((v) => v.toFixed(3)).join() + (m.pose ?? '');
    let derniereMarche = 0;
    /** Instant de l'horloge des animations montré à l'écran. */
    let tDessine = -1;
    const etatsMarche = (): EtatMarcheur[] => boucles.map((b) => b.etat(horloge.current.t));
    const optionsRendu = () => {
      const r = rappels.current;
      return {
        zones: r.zonesRendu,
        survolId: r.hoveredId !== r.selectedId ? r.hoveredId : null,
        choixId: r.selectedId,
        correspondances: r.matchIds,
        libelles: false, // les noms s'affichent dans une bulle au clic
        accent: ACCENT,
        papier: PAPIER,
      };
    };

    const boucle = (now: number) => {
      image.current = requestAnimationFrame(boucle);
      // Horloge des animations : avance seulement quand elles sont actives (pause, onglet caché).
      const hor = horloge.current;
      const dt = hor.dernier ? Math.min(now - hor.dernier, 100) : 0;
      hor.dernier = now;
      const anime = rappels.current.animations && boucles.length > 0;
      if (anime) hor.t += dt / 1000;
      const a = anim.current;
      if (a) {
        const t = a.duree === 0 ? 1 : Math.min(1, (now - a.debut) / a.duree);
        const e = lisser(t);
        etat.current = {
          az: a.de.az + (a.vers.az - a.de.az) * e,
          el: a.de.el + (a.vers.el - a.de.el) * e,
          k: Math.exp(Math.log(a.de.k) + (Math.log(a.vers.k) - Math.log(a.de.k)) * e),
          px: a.de.px + (a.vers.px - a.de.px) * e,
          py: a.de.py + (a.vers.py - a.de.py) * e,
        };
        if (t >= 1) anim.current = null;
        sale.current = true;
      }
      // Le geste dure tant qu'un doigt est posé, puis 180 ms après le dernier mouvement.
      const enMouvement = !!anim.current || appuis.current > 0 || now - interaction.current < 180;
      // une image soignée dès que le mouvement s'arrête
      if (!enMouvement && rapidePrecedent) sale.current = true;
      if (!sale.current) {
        // Image fixe à jour : seuls les personnages bougent, on ne redessine que leur zone (20 images/s),
        // et rien tant qu'ils sont immobiles (arrêts, assis, au café).
        // (une dernière image aussi juste après la pause, pour montrer l'instant exact où ils se sont figés)
        if ((anime || hor.t !== tDessine) && boucles.length > 0 && !enMouvement && now - derniereMarche >= 50) {
          derniereMarche = now;
          tDessine = hor.t;
          const cam = camera(etat.current);
          const w = conteneur.clientWidth,
            h = conteneur.clientHeight;
          const etats = etatsMarche();
          let zone: number[] | null = null;
          etats.forEach((m, i) => {
            const k = cle(m);
            if (k === clesMarche[i]) return; // immobile : rien à redessiner
            clesMarche[i] = k;
            const neuf = ecranMarcheur(cam, m);
            for (const r of [neuf, rectsMarche[i]])
              if (r) zone = zone ? [Math.min(zone[0], r[0]), Math.min(zone[1], r[1]), Math.max(zone[2], r[2]), Math.max(zone[3], r[3])] : [...r];
            rectsMarche[i] = neuf;
          });
          if (!zone) return;
          // Rectangle aligné sur les pixels de l'écran : dessiné à part, puis recopié tel quel.
          const X0 = Math.max(0, Math.floor(zone[0] * dpr)),
            Y0 = Math.max(0, Math.floor(zone[1] * dpr)),
            X1 = Math.min(cv.width, Math.ceil(zone[2] * dpr)),
            Y1 = Math.min(cv.height, Math.ceil(zone[3] * dpr));
          if (X1 <= X0 || Y1 <= Y0) return; // hors écran
          // Canvas de travail de la taille de l'écran : mêmes coordonnées que l'image complète.
          const travail = (zoneMarche.current ??= document.createElement('canvas'));
          if (travail.width !== cv.width || travail.height !== cv.height) {
            travail.width = cv.width;
            travail.height = cv.height;
          }
          const region: [number, number, number, number] = [X0 / dpr, Y0 / dpr, X1 / dpr, Y1 / dpr];
          dessinerScene(travail.getContext('2d')!, scene, cam, w, h, dpr, { ...optionsRendu(), rapide: false, marcheurs: etats, region, coucheSol: solPret ? (coucheSol.current ?? undefined) : undefined });
          ctx.setTransform(1, 0, 0, 1, 0, 0);
          ctx.drawImage(travail, X0, Y0, X1 - X0, Y1 - Y0, X0, Y0, X1 - X0, Y1 - Y0);
        }
        return;
      }
      sale.current = false;
      rapidePrecedent = enMouvement;
      const r = rappels.current;
      const cam = camera(etat.current);
      const w = conteneur.clientWidth,
        h = conteneur.clientHeight;
      const etatsM = etatsMarche();
      tDessine = hor.t;
      rectsMarche = etatsM.map((m) => ecranMarcheur(cam, m));
      clesMarche = etatsM.map(cle);
      const options = { ...optionsRendu(), marcheurs: etatsM };
      const c = cliche.current;
      // Image de départ du geste : la dernière image complète, ou la dernière image allégée du geste.
      const g = !enMouvement || etatChange.current ? null : (geste.current ?? (c ? { canvas: c.canvas, cam: c.cam, dpr } : null));
      if (!enMouvement || etatChange.current) geste.current = null;
      const pur = g && g.cam.az === cam.az && g.cam.el === cam.el;
      if (g && pur) {
        // Déplacement ou zoom pur : on réutilise l'image de départ, décalée et agrandie
        // (aucune déformation) ; l'image détaillée est redessinée à l'arrêt. Une rotation est
        // toujours redessinée, comme sur ordinateur.
        const M = passageSol(g.cam, cam);
        ctx.setTransform(1, 0, 0, 1, 0, 0);
        ctx.fillStyle = PAPIER;
        ctx.fillRect(0, 0, cv.width, cv.height);
        ctx.setTransform(dpr * M[0], dpr * M[1], dpr * M[2], dpr * M[3], dpr * M[4], dpr * M[5]);
        ctx.imageSmoothingEnabled = true;
        ctx.drawImage(g.canvas, 0, 0, g.canvas.width / g.dpr, g.canvas.height / g.dpr);
      } else if (enMouvement && basseDef) {
        // Rotation sur téléphone : rendu allégé en basse définition, agrandi à l'écran.
        const lr = (basse.current ??= document.createElement('canvas'));
        const ech = Math.min(dpr, 1.5);
        if (lr.width !== Math.round(w * ech) || lr.height !== Math.round(h * ech)) {
          lr.width = Math.round(w * ech);
          lr.height = Math.round(h * ech);
        }
        const lctx = lr.getContext('2d')!;
        dessinerScene(lctx, scene, cam, w, h, ech, { ...options, rapide: true });
        ctx.setTransform(1, 0, 0, 1, 0, 0);
        ctx.imageSmoothingEnabled = true;
        ctx.drawImage(lr, 0, 0, cv.width, cv.height);
        // nouvelle image de départ pour la suite du geste
        const copie = geste.current?.canvas && geste.current.canvas !== cliche.current?.canvas ? geste.current.canvas : document.createElement('canvas');
        copie.width = lr.width;
        copie.height = lr.height;
        copie.getContext('2d')!.drawImage(lr, 0, 0);
        geste.current = { canvas: copie, cam, dpr: ech };
      } else {
        // Ouverture : une première image allégée (sans matières ni ombres) s'affiche au plus vite,
        // l'image complète suit à l'image suivante.
        const allegee = enMouvement || !premiereImage;
        const debutRendu = performance.now();
        dessinerScene(ctx, scene, cam, w, h, dpr, { ...options, rapide: allegee, coucheSol: allegee ? undefined : (coucheSol.current ??= document.createElement('canvas')) });
        solPret = !allegee;
        // Repères de mesure du chargement (outils de développement du navigateur, onglet Performance).
        if (!premiereImage) {
          premiereImage = true;
          rapidePrecedent = true; // redessiner en qualité complète juste après
          sale.current = true;
          performance.measure('maquette:rendu', { start: debutRendu, end: performance.now() });
          performance.mark('maquette:premiere-image');
          setPret(true);
          rappels.current.onPremiereImage?.();
        }
        if (!allegee) {
          // Image complète gardée en cache pour les déplacements et zooms suivants.
          const copie = cliche.current?.canvas ?? document.createElement('canvas');
          copie.width = cv.width;
          copie.height = cv.height;
          copie.getContext('2d')!.drawImage(cv, 0, 0);
          cliche.current = { canvas: copie, cam };
          etatChange.current = false;
        }
      }
      placerEtiquettes(cam);
      const md = mesureDefilement(etat.current);
      const b = (v: number) => Math.min(1, Math.max(0, v));
      if (md) r.onDefilement?.({ x: { t: b(md.x.t), part: md.x.part }, y: { t: b(md.y.t), part: md.y.part } });
    };
    image.current = requestAnimationFrame(boucle);
    return () => {
      cancelAnimationFrame(image.current);
      obs.disconnect();
    };
  }, [scene, camera, invalider, vueGenerale, mesureDefilement, boucles]);

  useEffect(() => {
    etatChange.current = true;
    invalider();
  }, [selectedId, hoveredId, matchIds, zonesRendu, invalider]);

  // Logo des écrans des salles : redessiner dès qu'il est prêt.
  useEffect(() => {
    let actif = true;
    chargerLogoEcran().then(() => actif && invalider());
    return () => {
      actif = false;
    };
  }, [invalider]);

  // Objets du jeu apparus ou trouvés : les replacer à la prochaine image.
  useEffect(() => {
    invalider();
  }, [jeu, invalider]);

  // --- Gestes
  useEffect(() => {
    const cv = canvasRef.current;
    if (!cv || !scene) return;
    const pointeurs = new Map<number, { x: number; y: number }>();
    let mode: 'orbite' | 'deplacer' | null = null;
    let bouge = false;
    let depart = { x: 0, y: 0 };
    let pincement: { d: number; cx: number; cy: number; ang: number } | null = null;

    const local = (e: { clientX: number; clientY: number }) => {
      const r = cv.getBoundingClientRect();
      return { x: e.clientX - r.left, y: e.clientY - r.top };
    };
    const toucher = () => {
      interaction.current = performance.now();
      anim.current = null;
      sale.current = true;
    };
    const solSous = (x: number, y: number) => solSousEcran(camera(etat.current), x, y, 0);
    const deplacer = (dx: number, dy: number) => {
      const e = etat.current;
      const sa = Math.sin(e.az),
        ca = Math.cos(e.az),
        se = Math.sin(e.el);
      const a = dx / e.k,
        b = dy / (e.k * se);
      e.px -= a * sa + b * ca;
      e.py -= -a * ca + b * sa;
    };
    const zoomer = (x: number, y: number, f: number) => {
      const e = etat.current;
      const avant = solSous(x, y);
      e.k = Math.min(Math.max(e.k * f, kAjuste.current * 0.55), kAjuste.current * 16);
      const apres = solSous(x, y);
      e.px += avant[0] - apres[0];
      e.py += avant[1] - apres[1];
    };
    // Plafonds (noyau central) : un clic sur le plafond vise l'espace juste en dessous,
    // pas celui que l'on verrait au sol derrière lui.
    const plafonds = scene.scene.objets.filter((o) => o.t === 'plafond').map((o) => o.b);
    const viser = (x: number, y: number): string | null => {
      const r = rappels.current;
      let [X, Y] = solSous(x, y);
      for (const [x0, y0, x1, y1, , z1] of plafonds) {
        const [hx, hy] = solSousEcran(camera(etat.current), x, y, z1);
        if (hx >= x0 && hx <= x1 && hy >= y0 && hy <= y1) {
          [X, Y] = [hx, hy];
          break;
        }
      }
      const { ox, oy, kx, ky } = scene.scene.repere;
      const u = X * kx + ox,
        v = Y * ky + oy;
      // zones triées de la plus grande à la plus petite : la plus petite qui contient le point l'emporte
      for (let i = r.zones.length - 1; i >= 0; i--) {
        const z = r.zones[i];
        if (pointInPolygon([u, v], z.espace.contour)) return z.espace.id;
      }
      return null;
    };

    const bas = (e: PointerEvent) => {
      if (e.pointerType === 'touch') return; // le doigt passe par les événements tactiles (plus bas)
      try {
        cv.setPointerCapture(e.pointerId);
      } catch {
        // pointeur déjà relâché : sans conséquence
      }
      const p = local(e);
      pointeurs.set(e.pointerId, p);
      appuis.current = pointeurs.size;
      if (pointeurs.size === 1) {
        // Un doigt (ou la souris) fait pivoter et incliner la maquette ; deux doigts la déplacent,
        // zooment (pincer) et la font tourner ; clic droit ou Maj + glisser : déplacer.
        mode = e.button === 2 || e.shiftKey ? 'deplacer' : 'orbite';
        bouge = false;
        depart = p;
      } else if (pointeurs.size === 2) {
        const [a, b] = [...pointeurs.values()];
        pincement = { d: Math.hypot(a.x - b.x, a.y - b.y), cx: (a.x + b.x) / 2, cy: (a.y + b.y) / 2, ang: Math.atan2(b.y - a.y, b.x - a.x) };
        bouge = true;
      }
    };
    const deplace = (e: PointerEvent) => {
      if (e.pointerType === 'touch') return;
      const p = local(e);
      const precedent = pointeurs.get(e.pointerId);
      if (!precedent) {
        if (e.pointerType === 'mouse') {
          const id = viser(p.x, p.y);
          if (id !== rappels.current.hoveredId) rappels.current.onZoneHover(id);
        }
        return;
      }
      pointeurs.set(e.pointerId, p);
      if (pointeurs.size === 2 && pincement) {
        const [a, b] = [...pointeurs.values()];
        const d = Math.hypot(a.x - b.x, a.y - b.y);
        const cx = (a.x + b.x) / 2,
          cy = (a.y + b.y) / 2;
        const ang = Math.atan2(b.y - a.y, b.x - a.x);
        deplacer(cx - pincement.cx, cy - pincement.cy);
        if (pincement.d > 0) zoomer(cx, cy, d / pincement.d);
        // Deux doigts qui tournent : la maquette pivote avec eux (rotation libre à 360°),
        // autour du point situé entre les doigts.
        let da = ang - pincement.ang;
        da = Math.atan2(Math.sin(da), Math.cos(da));
        if (Math.abs(da) > 0.0005) {
          const avant = solSous(cx, cy);
          etat.current.az -= da;
          const apres = solSous(cx, cy);
          etat.current.px += avant[0] - apres[0];
          etat.current.py += avant[1] - apres[1];
        }
        pincement = { d, cx, cy, ang };
        toucher();
        return;
      }
      if (!bouge && Math.hypot(p.x - depart.x, p.y - depart.y) < 4) return;
      bouge = true;
      const dx = p.x - precedent.x,
        dy = p.y - precedent.y;
      if (mode === 'deplacer') deplacer(dx, dy);
      else {
        const s = etat.current;
        const f = e.pointerType === 'touch' ? 1.4 : 1; // un peu plus vif au doigt
        s.az += dx * 0.008 * f;
        s.el = Math.min(Math.max(s.el + dy * 0.005 * (e.pointerType === 'touch' ? 1.4 : 1), EL_MIN), EL_MAX);
      }
      toucher();
    };
    const haut = (e: PointerEvent) => {
      if (e.pointerType === 'touch') return;
      const p = pointeurs.get(e.pointerId);
      pointeurs.delete(e.pointerId);
      appuis.current = pointeurs.size;
      interaction.current = performance.now();
      if (pointeurs.size < 2) pincement = null;
      if (pointeurs.size === 0) {
        if (!bouge && p && e.type === 'pointerup' && e.button !== 2) {
          const id = viser(p.x, p.y);
          if (id) rappels.current.onZoneClick(id);
          else rappels.current.onBackgroundClick();
        }
        mode = null;
      }
    };
    const molette = (e: WheelEvent) => {
      e.preventDefault();
      const p = local(e);
      zoomer(p.x, p.y, Math.exp(-e.deltaY * (e.ctrlKey ? 0.01 : 0.0015)));
      toucher();
    };
    const double = (e: MouseEvent) => {
      const p = local(e);
      const s = { ...etat.current };
      const avant = solSous(p.x, p.y);
      const vers = { ...s, k: Math.min(s.k * 2, kAjuste.current * 16) };
      // garder le point visé sous le curseur
      const cam = camera(vers);
      const apres = solSousEcran(cam, p.x, p.y, 0);
      vers.px += avant[0] - apres[0];
      vers.py += avant[1] - apres[1];
      animer(vers, 320);
    };
    const quitter = () => {
      if (rappels.current.hoveredId) rappels.current.onZoneHover(null);
    };
    const menu = (e: Event) => e.preventDefault();
    // --- Doigt : événements tactiles natifs (les plus fiables sur iPhone et Android).
    // Un doigt : pivoter et incliner. Deux doigts : déplacer, pincer pour zoomer, tourner.
    // Tap : ouvrir l'espace touché ; double tap : zoomer. Chaque image repart des doigts
    // réellement posés : ajouter ou lever un doigt ne fait jamais sauter la vue.
    const bloquer = (e: Event) => e.preventDefault();
    let doigts: { x: number; y: number }[] = [];
    let tap: { x: number; y: number; t: number; bouge: boolean } | null = null;
    let dernierTap: { x: number; y: number; t: number } | null = null;
    const lireDoigts = (e: TouchEvent) => {
      const out: { x: number; y: number }[] = [];
      for (let i = 0; i < Math.min(2, e.touches.length); i++) out.push(local(e.touches[i]));
      return out;
    };
    const toucheDebut = (e: TouchEvent) => {
      e.preventDefault();
      doigts = lireDoigts(e);
      appuis.current = e.touches.length;
      interaction.current = performance.now();
      if (e.touches.length === 1) tap = { ...doigts[0], t: performance.now(), bouge: false };
      else tap = null;
    };
    const toucheMouvement = (e: TouchEvent) => {
      e.preventDefault();
      const n = lireDoigts(e);
      if (n.length !== doigts.length || n.length === 0) {
        doigts = n;
        return;
      }
      if (n.length === 1) {
        const dx = n[0].x - doigts[0].x,
          dy = n[0].y - doigts[0].y;
        if (tap && !tap.bouge && Math.hypot(n[0].x - tap.x, n[0].y - tap.y) < 8) return;
        if (tap) tap.bouge = true;
        const s = etat.current;
        s.az += dx * 0.011;
        s.el = Math.min(Math.max(s.el + dy * 0.007, EL_MIN), EL_MAX);
      } else {
        const [a0, b0] = doigts,
          [a1, b1] = n;
        const c0x = (a0.x + b0.x) / 2,
          c0y = (a0.y + b0.y) / 2,
          c1x = (a1.x + b1.x) / 2,
          c1y = (a1.y + b1.y) / 2;
        const d0 = Math.hypot(a0.x - b0.x, a0.y - b0.y),
          d1 = Math.hypot(a1.x - b1.x, a1.y - b1.y);
        deplacer(c1x - c0x, c1y - c0y);
        if (d0 > 4) zoomer(c1x, c1y, d1 / d0);
        let da = Math.atan2(b1.y - a1.y, b1.x - a1.x) - Math.atan2(b0.y - a0.y, b0.x - a0.x);
        da = Math.atan2(Math.sin(da), Math.cos(da));
        if (Math.abs(da) > 0.0005) {
          const avant = solSous(c1x, c1y);
          etat.current.az -= da;
          const apres = solSous(c1x, c1y);
          etat.current.px += avant[0] - apres[0];
          etat.current.py += avant[1] - apres[1];
        }
      }
      doigts = n;
      toucher();
    };
    const toucheFin = (e: TouchEvent) => {
      e.preventDefault();
      doigts = lireDoigts(e);
      appuis.current = e.touches.length;
      interaction.current = performance.now();
      if (e.touches.length > 0 || e.type === 'touchcancel') {
        if (e.type === 'touchcancel') tap = null;
        return;
      }
      const t = tap;
      tap = null;
      if (!t || t.bouge || performance.now() - t.t > 500) return;
      const maintenant = performance.now();
      if (dernierTap && maintenant - dernierTap.t < 320 && Math.hypot(t.x - dernierTap.x, t.y - dernierTap.y) < 30) {
        // double tap : zoom sur le point touché
        dernierTap = null;
        const s = { ...etat.current };
        const avant = solSous(t.x, t.y);
        const vers = { ...s, k: Math.min(s.k * 2, kAjuste.current * 16) };
        const apres = solSousEcran(camera(vers), t.x, t.y, 0);
        vers.px += avant[0] - apres[0];
        vers.py += avant[1] - apres[1];
        animer(vers, 320);
        return;
      }
      dernierTap = { x: t.x, y: t.y, t: maintenant };
      const id = viser(t.x, t.y);
      if (id) rappels.current.onZoneClick(id);
      else rappels.current.onBackgroundClick();
    };
    cv.addEventListener('touchstart', toucheDebut, { passive: false });
    cv.addEventListener('touchmove', toucheMouvement, { passive: false });
    cv.addEventListener('touchend', toucheFin, { passive: false });
    cv.addEventListener('touchcancel', toucheFin, { passive: false });
    cv.addEventListener('gesturestart', bloquer);
    cv.addEventListener('gesturechange', bloquer);
    cv.addEventListener('pointerdown', bas);
    cv.addEventListener('pointermove', deplace);
    cv.addEventListener('pointerup', haut);
    cv.addEventListener('pointercancel', haut);
    cv.addEventListener('pointerleave', quitter);
    cv.addEventListener('wheel', molette, { passive: false });
    cv.addEventListener('dblclick', double);
    cv.addEventListener('contextmenu', menu);
    return () => {
      cv.removeEventListener('pointerdown', bas);
      cv.removeEventListener('pointermove', deplace);
      cv.removeEventListener('pointerup', haut);
      cv.removeEventListener('pointercancel', haut);
      cv.removeEventListener('pointerleave', quitter);
      cv.removeEventListener('wheel', molette);
      cv.removeEventListener('dblclick', double);
      cv.removeEventListener('contextmenu', menu);
      cv.removeEventListener('touchstart', toucheDebut);
      cv.removeEventListener('touchmove', toucheMouvement);
      cv.removeEventListener('touchend', toucheFin);
      cv.removeEventListener('touchcancel', toucheFin);
      cv.removeEventListener('gesturestart', bloquer);
      cv.removeEventListener('gesturechange', bloquer);
    };
  }, [scene, camera, animer]);

  const poignee = useRef<PlanMaquetteHandle | null>(null);
  useImperativeHandle(
    ref,
    () => (poignee.current = {
      zoomBy: (f) => {
        const s = etat.current;
        animer({ ...s, k: Math.min(Math.max(s.k * f, kAjuste.current * 0.55), kAjuste.current * 16) }, 280);
      },
      reset: () => {
        const v = vueGenerale();
        if (v) animer(v);
      },
      rotate: (sens) => {
        const s = etat.current;
        // aligner sur le huitième de tour le plus proche
        const pas = Math.PI / 4;
        const cible = (Math.round((s.az - AZ_DEPART) / pas) - sens * 2) * pas + AZ_DEPART;
        animer({ ...s, az: cible }, 600);
      },
      positionner: (axe, t) => {
        const s = etat.current;
        const md = mesureDefilement(s);
        if (!md) return;
        const m = md[axe];
        const d = m.bord - t * m.course - m.debut;
        anim.current = null;
        etat.current = axe === 'x' ? glisser(s, d, 0) : glisser(s, 0, d);
        interaction.current = performance.now();
        invalider();
      },
      focus: (zone) => {
        const sc = scene?.scene;
        if (!sc) {
          enAttente.current = zone;
          return;
        }
        const { ox, oy, kx, ky } = sc.repere;
        const xs = zone.espace.contour.map(([u]) => (u - ox) / kx);
        const ys = zone.espace.contour.map(([, v]) => (v - oy) / ky);
        const s = etat.current;
        const v = cadrer(s.az, s.el, [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)], 0.5);
        v.k = Math.min(v.k, kAjuste.current * 6);
        animer(v);
      },
    }),
    [animer, cadrer, scene, vueGenerale, mesureDefilement, zoneLibre, invalider],
  );

  // --- Bulle du nom de l'espace choisi, ancrée au sol dans la pièce
  const bulle = (id: string | null) => {
    const z = id ? zonesRendu.find((r) => r.id === id) : undefined;
    const geom = id ? zones.find((g) => g.espace.id === id) : undefined;
    if (!z || !geom) return null;
    const [x, y] = labelPoint(z.contour);
    return <Bulle key={id} nom={geom.espace.nom} data={{ x, y, z: 0.05 }} couleur={colorOf(geom)} />;
  };

  return (
    <div className="plan3d maquette" ref={conteneurRef} data-no-pan>
      {erreur ? (
        <p className="plan3d-erreur">{erreur}</p>
      ) : (
        <>
          <canvas ref={canvasRef} role="img" aria-label="Maquette axonométrique illustrée du plateau, terrasse comprise" />
          {!pret && (
            <p className="plan3d-chargement" role="status">
              <span>Chargement de la maquette…</span>
            </p>
          )}
          <div className="plan3d-etiquettes" ref={etiquettesRef}>
            {scene?.scene.reperes?.map((r) => (
              <div
                key={r.nom}
                className="maquette-repere"
                data-x={r.x}
                data-y={r.y}
                data-z={r.z}
                data-nx={r.n?.[0]}
                data-ny={r.n?.[1]}
              >
                <span className="maquette-repere-nom">{r.nom}</span>
                <svg className="maquette-repere-fleche" width="12" height="18" viewBox="0 0 12 18" aria-hidden="true">
                  <path d="M6 1V16M1.5 11.5L6 16L10.5 11.5" />
                </svg>
              </div>
            ))}
            {jeu &&
              scene &&
              OBJETS.map((o) => {
                const { ox, oy, kx, ky } = scene.scene.repere;
                const ok = jeu.trouves.has(o.id);
                const { u, v, z, l, h, face } = o.maquette;
                return (
                  // Zone cliquable invisible posée sur l'objet, dessiné dans la maquette.
                  <button
                    key={o.id}
                    type="button"
                    className={`jeu-objet${ok ? ' is-trouve' : ''}`}
                    data-x={(u - ox) / kx}
                    data-y={(v - oy) / ky}
                    data-z={z}
                    data-centre=""
                    data-nx={face?.[0]}
                    data-ny={face?.[1]}
                    style={{ '--l': l, '--h': h } as React.CSSProperties}
                    aria-label={ok ? `${o.nom} (déjà trouvé)` : 'Objet caché'}
                    disabled={ok}
                    onClick={() => jeu.onTrouve(o.id)}
                  >
                    {ok && (
                      <span className="jeu-trouve-marque">
                        <CheckIcon width={12} height={12} />
                      </span>
                    )}
                  </button>
                );
              })}
            {bulle(selectedId)}
          </div>
        </>
      )}
    </div>
  );
}

// ------------------------------------------------------------------ géométrie écran du défilement
function enveloppeConvexe(pts: number[][]): number[][] {
  const P = pts.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const cross = (o: number[], a: number[], b: number[]) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const bas: number[][] = [];
  for (const p of P) {
    while (bas.length >= 2 && cross(bas[bas.length - 2], bas[bas.length - 1], p) <= 0) bas.pop();
    bas.push(p);
  }
  const haut: number[][] = [];
  for (let i = P.length - 1; i >= 0; i--) {
    const p = P[i];
    while (haut.length >= 2 && cross(haut[haut.length - 2], haut[haut.length - 1], p) <= 0) haut.pop();
    haut.push(p);
  }
  return bas.slice(0, -1).concat(haut.slice(0, -1));
}

/**
 * Étendue du polygone convexe sur l'axe `k` (0 = x, 1 = y), limitée à la bande
 * où l'autre coordonnée est comprise entre `lo` et `hi`. Sans intersection : étendue totale.
 */
function etendueDansBande(poly: number[][], k: 0 | 1, lo: number, hi: number): [number, number] {
  const autre = 1 - k;
  const valeurs: number[] = [];
  for (let i = 0; i < poly.length; i++) {
    const a = poly[i],
      b = poly[(i + 1) % poly.length];
    if (a[autre] >= lo && a[autre] <= hi) valeurs.push(a[k]);
    for (const lim of [lo, hi]) {
      if ((a[autre] - lim) * (b[autre] - lim) < 0) {
        const t = (lim - a[autre]) / (b[autre] - a[autre]);
        valeurs.push(a[k] + (b[k] - a[k]) * t);
      }
    }
  }
  if (valeurs.length === 0) return [Math.min(...poly.map((p) => p[k])), Math.max(...poly.map((p) => p[k]))];
  return [Math.min(...valeurs), Math.max(...valeurs)];
}
