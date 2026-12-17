import type { SVGProps } from 'react';
import cocker from './cocker.json';
import type { ObjetId } from './objets';

/** Cocker endormi : le même dessin que sur le plan et dans la 3D. */
function Chien() {
  return (
    <g stroke={cocker.encre} strokeLinejoin="round" strokeLinecap="round">
      {cocker.parties.map((p) => (
        <path key={p.nom} d={p.d} fill={p.fond ?? 'none'} strokeWidth={p.trait * 1.6} />
      ))}
    </g>
  );
}

/** Dessin de chaque objet et cadrage (viewBox) dans ses propres unités. */
const DESSINS: Record<ObjetId, { Dessin: () => React.JSX.Element; cadre: string }> = {
  chien: { Dessin: Chien, cadre: '-14.5 -14.5 31 31' },
};

export function IconeObjet({ id, ...props }: { id: ObjetId } & SVGProps<SVGSVGElement>) {
  const { Dessin, cadre } = DESSINS[id];
  return (
    <svg viewBox={cadre} width="24" height="24" aria-hidden="true" focusable="false" {...props}>
      <Dessin />
    </svg>
  );
}
