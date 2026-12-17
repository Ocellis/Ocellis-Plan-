/**
 * Jeu de chasse « Trouve les 5 objets cachés ».
 *
 * Cinq petits objets dessinés sont posés dans les bureaux ; ils n'apparaissent que
 * pendant une partie. Position dans le repère du plan (624 × 625, comme les contours
 * de espaces.json) ; `z` : hauteur en mètres dans la maquette 3D (0 = au sol, 0,75 =
 * sur un bureau). Pour déplacer un objet, modifier `u`, `v` (et `z`) ici.
 */
export type ObjetId = 'canard' | 'cle' | 'plante' | 'tasse' | 'parapluie';

export interface ObjetCache {
  id: ObjetId;
  /** Nom affiché (compteur, messages). */
  nom: string;
  /** Message affiché quand on le trouve. */
  trouve: string;
  /** Espace où il est caché (indice affiché une fois trouvé). */
  lieu: string;
  u: number;
  v: number;
  z: number;
}

export const OBJETS: ObjetCache[] = [
  { id: 'tasse', nom: 'Tasse de café', trouve: 'Tasse de café trouvée', lieu: 'Nova', u: 118, v: 22, z: 0.4 },
  { id: 'plante', nom: 'Petite plante', trouve: 'Petite plante trouvée', lieu: 'Îlot 3', u: 70, v: 380, z: 0.75 },
  { id: 'parapluie', nom: 'Parapluie', trouve: 'Parapluie trouvé', lieu: 'Osmose', u: 150, v: 585, z: 0 },
  { id: 'cle', nom: 'Clé', trouve: 'Clé trouvée', lieu: 'Lobby', u: 430, v: 300, z: 1.05 },
  {
    id: 'canard',
    nom: 'Canard en plastique',
    trouve: 'Canard en plastique trouvé',
    lieu: 'Oasis',
    u: 560,
    v: 470,
    z: 0.5,
  },
];

export const TOTAL_OBJETS = OBJETS.length;

const CLE_STOCKAGE = 'ocellis.jeu';

/** Objets déjà trouvés, gardés dans le navigateur pour reprendre la partie plus tard. */
export function lireTrouves(): Set<ObjetId> {
  try {
    const brut = JSON.parse(localStorage.getItem(CLE_STOCKAGE) ?? '[]');
    const ids = new Set(OBJETS.map((o) => o.id));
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

/** Ce que les vues (3D et Plan) reçoivent pendant une partie. */
export interface JeuVue {
  trouves: Set<ObjetId>;
  onTrouve: (id: ObjetId) => void;
}
