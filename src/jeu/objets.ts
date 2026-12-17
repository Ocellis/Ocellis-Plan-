/**
 * Jeu de chasse aux objets cachés.
 *
 * Les objets font partie du dessin des bureaux (maquette 3D et plan), au même trait
 * que le mobilier : ils sont toujours là, sur le lien habituel, et se fondent dans le
 * décor. Pendant une partie, un clic dessus les coche dans le compteur.
 *
 * Pour ajouter un objet :
 * 1. le dessiner dans la 3D (outils/maquette : `cocker_dort` dans meubles.py, posé dans
 *    plateau.py) puis relancer `python3 outils/maquette/export.py` ;
 * 2. le dessiner sur le plan (src/plan/PlanDessin.tsx : `CockerDort`) ;
 * 3. l'ajouter ci-dessous, avec la zone cliquable aux mêmes endroits, et son icône
 *    dans IconesJeu.tsx.
 */
export type ObjetId = 'chien';

export interface ObjetCache {
  id: ObjetId;
  /** Nom affiché (compteur, message de fin). */
  nom: string;
  /** Message affiché quand on le trouve. */
  trouve: string;
  /** Espace où il est caché. */
  lieu: string;
  /** Zone cliquable sur le plan (repère 624 × 625) : centre et rayon. */
  plan: { u: number; v: number; r: number };
  /**
   * Zone cliquable dans la maquette 3D : centre (repère du plan, `z` en mètres),
   * largeur et hauteur en mètres. `face` [nx, ny] : l'objet n'est cliquable que si la
   * caméra est de ce côté (ailleurs un mur le cache ; [0, -1] = vue depuis le nord).
   */
  maquette: { u: number; v: number; z: number; l: number; h: number; face?: [number, number] };
}

export const OBJETS: ObjetCache[] = [
  {
    id: 'chien',
    nom: 'Cocker endormi',
    trouve: 'Chut… le cocker dort sur la banquette d’Ocelle',
    lieu: 'Ocelle',
    plan: { u: 452, v: 206.6, r: 6.5 },
    // Le mur sud d'Ocelle cache la banquette : il faut pivoter la vue 3D pour le voir.
    maquette: { u: 452.1, v: 212.2, z: 0.52, l: 0.6, h: 0.45, face: [0, -1] },
  },
];

export const TOTAL_OBJETS = OBJETS.length;

/** « l'objet caché » ou « les 3 objets cachés ». */
export const OBJETS_CACHES = TOTAL_OBJETS === 1 ? 'l’objet caché' : `les ${TOTAL_OBJETS} objets cachés`;

const CLE_STOCKAGE = 'ocellis.jeu';

/** Objets déjà trouvés, gardés dans le navigateur pour reprendre la partie plus tard. */
export function lireTrouves(): Set<ObjetId> {
  try {
    const brut = JSON.parse(localStorage.getItem(CLE_STOCKAGE) ?? '[]');
    const ids = new Set<string>(OBJETS.map((o) => o.id));
    return new Set((Array.isArray(brut) ? brut : []).filter((id): id is ObjetId => ids.has(id)));
  } catch {
    return new Set();
  }
}

export function ecrireTrouves(trouves: Set<ObjetId>) {
  try {
    localStorage.setItem(CLE_STOCKAGE, JSON.stringify([...trouves]));
  } catch {
    // Stockage indisponible (navigation privée) : la partie reste en mémoire.
  }
}

/** Partie en cours, transmise aux vues du plan. */
export interface JeuVue {
  trouves: Set<ObjetId>;
  onTrouve: (id: ObjetId) => void;
}
