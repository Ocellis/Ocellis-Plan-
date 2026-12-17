import type { SVGProps } from 'react';
import type { ObjetId } from './objets';

/** Petits objets du jeu, dessinés à l'encre comme la maquette (aplats doux, trait foncé). */
const TRAIT = { stroke: '#1d1a1c', strokeWidth: 1.3, strokeLinejoin: 'round', strokeLinecap: 'round' } as const;

function Canard() {
  return (
    <>
      <path
        {...TRAIT}
        fill="#f2c94c"
        d="M4.5 14.5c0-2.4 2-3.6 4.6-3.6h1.6c-.6-.7-.9-1.6-.9-2.6 0-2.3 1.8-4 4-4s4 1.7 4 4c0 1.5-.8 2.7-1.9 3.4 1.7.6 2.6 1.9 2.6 3.5 0 2.7-2.6 4.3-6.6 4.3H9.8c-3.2 0-5.3-1.8-5.3-5Z"
      />
      <path {...TRAIT} fill="#e0793f" d="M17.8 7.6 21 8.4l-3 1.5" />
      <circle cx="15.2" cy="7.6" r="0.9" fill="#1d1a1c" />
      <path {...TRAIT} fill="none" d="M8.5 14.4c1.4 1.3 3.6 1.4 5.2.2" />
    </>
  );
}

function Cle() {
  return (
    <>
      <path {...TRAIT} fill="#d9a441" d="M11 10.8h10.2v2.6h-1.6v2.4h-2.2v-2.4h-1.4v1.8h-2.1v-1.8H11Z" />
      <circle {...TRAIT} cx="7.5" cy="12.1" r="4.3" fill="#d9a441" />
      <circle {...TRAIT} cx="6.9" cy="12.1" r="1.5" fill="#fbf8f5" />
    </>
  );
}

function Plante() {
  return (
    <>
      <path {...TRAIT} fill="#6f9a6b" d="M12 14c-.2-4-2.6-6.6-6.6-6.8.1 4 2.6 6.6 6.6 6.8Z" />
      <path {...TRAIT} fill="#88ad7c" d="M12 14c0-5 2.2-8.4 6.4-9-.1 4.7-2.2 8.3-6.4 9Z" />
      <path {...TRAIT} fill="#c4714a" d="M7.6 14h8.8l-1.2 6.6H8.8Z" />
    </>
  );
}

function Tasse() {
  return (
    <>
      <path {...TRAIT} fill="none" d="M9 3.5c-.8 1 .8 1.8 0 2.8M12.5 3.5c-.8 1 .8 1.8 0 2.8" />
      <path {...TRAIT} fill="none" d="M16.4 10.4h1.3a2.5 2.5 0 0 1 0 5h-1.6" />
      <path {...TRAIT} fill="#3e6f82" d="M5 8.6h11.6v4.6a5 5 0 0 1-5 5h-1.6a5 5 0 0 1-5-5Z" />
      <path {...TRAIT} fill="#e8dccf" d="M3.6 20h14.2" />
    </>
  );
}

function Parapluie() {
  return (
    <>
      <path {...TRAIT} fill="none" d="M12 12.2v6.4a2 2 0 0 1-4 0" />
      <path
        {...TRAIT}
        fill="#b9563f"
        d="M3 12.4a9 8.4 0 0 1 18 0c-1-.9-2-.9-3 0-1-.9-2-.9-3 0-1-.9-2-.9-3 0-1-.9-2-.9-3 0-1-.9-2-.9-3 0Z"
      />
      <path {...TRAIT} fill="none" d="M12 4V2.6M12 4c-2 2-2.8 5-3 8.4M12 4c2 2 2.8 5 3 8.4" />
    </>
  );
}

const DESSINS: Record<ObjetId, () => React.JSX.Element> = {
  canard: Canard,
  cle: Cle,
  plante: Plante,
  tasse: Tasse,
  parapluie: Parapluie,
};

export function IconeObjet({ id, ...props }: { id: ObjetId } & SVGProps<SVGSVGElement>) {
  const Dessin = DESSINS[id];
  return (
    <svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true" {...props}>
      <Dessin />
    </svg>
  );
}
