import {
  useMemo,
  useRef,
  type CSSProperties,
  type KeyboardEvent,
  type PointerEvent,
  type ReactNode,
  type SVGProps,
} from 'react';
import type { View } from '../hooks/usePanZoom';
import { toSvgPoints } from '../lib/geometry';
import type { PlanInfo } from '../types';
import type { ZoneGeom } from '../lib/zones';
import { PlanDessin } from '../plan/PlanDessin';
import { CheckIcon } from './Icons';
import { OBJETS, type JeuVue } from '../jeu/objets';

interface PlanViewProps {
  plan: PlanInfo;
  view: View;
  /** Zones triées de la plus grande à la plus petite (les petites restent cliquables au-dessus). */
  zones: ZoneGeom[];
  colorOf: (zone: ZoneGeom) => string;
  selectedId: string | null;
  hoveredId: string | null;
  /** Ensemble des zones retenues par la recherche ou les filtres ; `null` si aucun filtre actif. */
  matchIds: Set<string> | null;
  editing: boolean;
  onZoneClick: (id: string) => void;
  onZoneHover: (id: string | null) => void;
  onZonePointerDown?: (id: string, event: PointerEvent<SVGPolygonElement>) => void;
  svgProps?: SVGProps<SVGSVGElement>;
  /** Calques supplémentaires dessinés dans le repère du plan (éditeur). */
  children?: ReactNode;
  /** Partie de chasse aux objets en cours : objets posés sur le plan. */
  jeu?: JeuVue | null;
}

/** `?calque` superpose le plan d'origine au dessin pour contrôler l'alignement. */
const calque = typeof window !== 'undefined' && new URLSearchParams(window.location.search).has('calque');

/** Copie hors ligne (fichier HTML unique) : les images y sont intégrées sous forme de données. */
const imagesIntegrees = typeof window !== 'undefined' ? (window as { __OCELLIS_IMAGES__?: Record<string, string> }).__OCELLIS_IMAGES__ : undefined;
const imageUrl = (path: string) => {
  const cle = path.replace(/^\//, '');
  return imagesIntegrees?.[cle] ?? `${import.meta.env.BASE_URL}${cle}`;
};

export function PlanView({
  plan,
  view,
  zones,
  colorOf,
  selectedId,
  hoveredId,
  matchIds,
  editing,
  onZoneClick,
  onZoneHover,
  onZonePointerDown,
  svgProps,
  children,
  jeu = null,
}: PlanViewProps) {
  const selected = zones.find((z) => z.espace.id === selectedId) ?? null;
  // Teinte de chaque espace (couleur de sa catégorie), les plus petits dessinés par-dessus.
  const teintes = useMemo(() => zones.map((z) => ({ contour: z.espace.contour, couleur: colorOf(z) })), [zones, colorOf]);
  // Conserve la dernière zone sélectionnée pour que le voile s'estompe sans clignoter.
  const lastSelectedRef = useRef<ZoneGeom | null>(null);
  if (selected) lastSelectedRef.current = selected;
  const spotlight = selected ?? lastSelectedRef.current;
  const showSpotlight = selected !== null && !editing;

  const onKeyDown = (id: string) => (event: KeyboardEvent) => {
    if (event.key === 'Enter' || event.key === ' ') {
      event.preventDefault();
      onZoneClick(id);
    }
  };

  const classes = ['plan-svg'];
  if (matchIds) classes.push('is-filtering');
  if (editing) classes.push('is-editing');
  if (selected) classes.push('has-selection');

  return (
    <svg className={classes.join(' ')} width="100%" height="100%" {...svgProps}>
      <defs>
        <mask id="spotlight-mask" maskUnits="userSpaceOnUse" x={0} y={0} width={plan.largeur} height={plan.hauteur}>
          <rect x={0} y={0} width={plan.largeur} height={plan.hauteur} fill="white" />
          {spotlight && <polygon points={toSvgPoints(spotlight.espace.contour)} fill="black" />}
        </mask>
      </defs>

      <g transform={`translate(${view.x} ${view.y}) scale(${view.k})`}>
        {/* Dessin vectoriel du plan. */}
        <g className="plan-layer is-visible">
          <PlanDessin largeur={plan.largeur} hauteur={plan.hauteur} teintes={teintes} />
        </g>
        {/* ?calque : plan d'origine en transparence, chargé seulement dans ce cas. */}
        {calque && (
          <g className="plan-layer is-visible is-calque">
            <rect className="plan-original-sheet" x={0} y={0} width={plan.largeur} height={plan.hauteur} />
            <image
              href={imageUrl(plan.image)}
              x={0}
              y={0}
              width={plan.largeur}
              height={plan.hauteur}
              preserveAspectRatio="none"
              className="plan-image"
            />
          </g>
        )}

        <g className="zones" role="list" aria-label="Espaces du plan">
          {zones.map((zone) => {
            const { espace } = zone;
            const isMatch = matchIds?.has(espace.id) ?? false;
            const zoneClasses = ['zone'];
            if (isMatch) zoneClasses.push('is-match');
            if (espace.id === hoveredId) zoneClasses.push('is-hovered');
            if (espace.id === selectedId) zoneClasses.push('is-selected');
            const hiddenByFilter = matchIds !== null && !isMatch && !editing;
            return (
              <polygon
                key={espace.id}
                className={zoneClasses.join(' ')}
                style={{ '--zone-color': colorOf(zone) } as CSSProperties}
                points={toSvgPoints(espace.contour)}
                vectorEffect="non-scaling-stroke"
                data-zone-id={espace.id}
                data-shift-drag={editing && espace.id === selectedId ? '' : undefined}
                role="listitem"
                tabIndex={hiddenByFilter ? -1 : 0}
                aria-label={espace.nom}
                aria-hidden={hiddenByFilter || undefined}
                onClick={() => onZoneClick(espace.id)}
                onKeyDown={onKeyDown(espace.id)}
                onPointerEnter={(e) => e.pointerType === 'mouse' && onZoneHover(espace.id)}
                onPointerLeave={(e) => e.pointerType === 'mouse' && onZoneHover(null)}
                onFocus={() => onZoneHover(espace.id)}
                onBlur={() => onZoneHover(null)}
                onPointerDown={onZonePointerDown ? (e) => onZonePointerDown(espace.id, e) : undefined}
              />
            );
          })}
        </g>

        <rect
          className={`spotlight${showSpotlight ? ' is-visible' : ''}`}
          x={0}
          y={0}
          width={plan.largeur}
          height={plan.hauteur}
          mask="url(#spotlight-mask)"
        />

        {selected && !editing && (
          <g className="selection">
            <polygon className="selection-halo" points={toSvgPoints(selected.espace.contour)} vectorEffect="non-scaling-stroke" />
            <polygon className="selection-line" points={toSvgPoints(selected.espace.contour)} vectorEffect="non-scaling-stroke" />
          </g>
        )}

        {/* Chasse aux objets : zones cliquables sur les objets cachés, au-dessus des zones */}
        {jeu && !editing && (
          <g className="jeu-objets-plan">
            {OBJETS.map((o) => {
              const ok = jeu.trouves.has(o.id);
              return (
                <g
                  key={o.id}
                  className={`jeu-objet-plan${ok ? ' is-trouve' : ''}`}
                  data-no-pan
                  role="button"
                  tabIndex={ok ? -1 : 0}
                  aria-label={ok ? `${o.nom} (déjà trouvé)` : 'Objet caché'}
                  aria-disabled={ok || undefined}
                  onClick={(e) => {
                    e.stopPropagation();
                    if (!ok) jeu.onTrouve(o.id);
                  }}
                  onKeyDown={(e) => {
                    if (!ok && (e.key === 'Enter' || e.key === ' ')) {
                      e.preventDefault();
                      jeu.onTrouve(o.id);
                    }
                  }}
                >
                  {/* Zone cliquable invisible : l'objet lui-même est dessiné dans le plan. */}
                  <circle className="jeu-objet-cible" cx={o.plan.u} cy={o.plan.v} r={o.plan.r} />
                  {ok && (
                    <g className="jeu-trouve-marque" transform={`translate(${o.plan.u + o.plan.r * 0.7} ${o.plan.v - o.plan.r * 0.7})`}>
                      <circle r={3.2} />
                      <CheckIcon x={-2.2} y={-2.2} width={4.4} height={4.4} />
                    </g>
                  )}
                </g>
              );
            })}
          </g>
        )}

        {children}
      </g>
    </svg>
  );
}
