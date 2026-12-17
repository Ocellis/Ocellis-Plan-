import { OBJETS_CACHES } from '../jeu/objets';
import {
  FitIcon,
  MinusIcon,
  PauseIcon,
  PlayIcon,
  PlusIcon,
  RotateLeftIcon,
  RotateRightIcon,
  SearchIcon,
} from './Icons';

interface MapControlsProps {
  onZoomIn: () => void;
  onZoomOut: () => void;
  onReset: () => void;
  /** Quart de tour de la maquette (présent seulement en vue Maquette). */
  onRotate?: (sens: 1 | -1) => void;
  /** Vue affichée : maquette ou plan dessiné. */
  variant?: PlanVariant;
  onVariantChange?: (variant: PlanVariant) => void;
  /** Propose la maquette (masquée pendant l'édition des contours). */
  allow3d?: boolean;
  /** Animations de la maquette (personnage qui marche) : présent seulement en vue Maquette. */
  animations?: { enPause: boolean; onToggle: () => void };
  /** Chasse aux objets : lance ou quitte la partie. */
  jeu?: { actif: boolean; onToggle: () => void };
}

export type PlanVariant = 'dessin' | '3d';

const VARIANTES: { value: PlanVariant; label: string; title: string }[] = [
  { value: '3d', label: '3D', title: 'Maquette illustrée en 3D, rotation libre' },
  { value: 'dessin', label: 'Plan', title: 'Plan redessiné et simplifié' },
];

export function MapControls({
  onZoomIn,
  onZoomOut,
  onReset,
  onRotate,
  variant,
  onVariantChange,
  allow3d = true,
  animations,
  jeu,
}: MapControlsProps) {
  // Sans la maquette (édition des contours), il ne reste que le dessin : pas de sélecteur.
  const variantes = VARIANTES.filter((v) => allow3d || v.value !== '3d');
  return (
    <div className="map-controls" data-no-pan>
      <div className="controls-gauche">
        {variant && onVariantChange && variantes.length > 1 && (
          <div className="segmented" role="radiogroup" aria-label="Rendu du plan">
            {variantes.map(({ value, label, title }) => (
              <button
                key={value}
                type="button"
                role="radio"
                aria-checked={variant === value}
                className={variant === value ? 'is-active' : ''}
                title={title}
                onClick={() => onVariantChange(value)}
              >
                {label}
              </button>
            ))}
          </div>
        )}
        {jeu && (
          <button
            type="button"
            className={`control-button control-jeu${jeu.actif ? ' is-active' : ''}`}
            aria-pressed={jeu.actif}
            title={jeu.actif ? 'Quitter la chasse aux objets' : `Jeu : trouve ${OBJETS_CACHES} dans les bureaux`}
            onClick={jeu.onToggle}
          >
            <SearchIcon width={18} height={18} />
            <span>Jeu</span>
          </button>
        )}
      </div>
      <div className="control-stack">
        {animations && (
          <div className="zoom-group" role="group" aria-label="Animations">
            <button
              type="button"
              className="control-button"
              aria-label={animations.enPause ? 'Reprendre les animations' : 'Mettre les animations en pause'}
              title={animations.enPause ? 'Reprendre les animations' : 'Mettre les animations en pause'}
              onClick={animations.onToggle}
            >
              {animations.enPause ? <PlayIcon /> : <PauseIcon />}
            </button>
          </div>
        )}
        {onRotate && (
          <div className="zoom-group" role="group" aria-label="Rotation">
            <button
              type="button"
              className="control-button"
              aria-label="Pivoter vers la gauche"
              title="Pivoter d'un quart de tour"
              onClick={() => onRotate(-1)}
            >
              <RotateLeftIcon />
            </button>
            <button
              type="button"
              className="control-button"
              aria-label="Pivoter vers la droite"
              title="Pivoter d'un quart de tour"
              onClick={() => onRotate(1)}
            >
              <RotateRightIcon />
            </button>
          </div>
        )}
        <div className="zoom-group" role="group" aria-label="Zoom">
          <button type="button" className="control-button" aria-label="Zoomer" title="Zoomer (+)" onClick={onZoomIn}>
            <PlusIcon />
          </button>
          <button
            type="button"
            className="control-button"
            aria-label="Dézoomer"
            title="Dézoomer (−)"
            onClick={onZoomOut}
          >
            <MinusIcon />
          </button>
        </div>
        <button type="button" className="control-button control-reset" title="Vue générale (0)" onClick={onReset}>
          <FitIcon />
          <span>Vue générale</span>
        </button>
      </div>
    </div>
  );
}
