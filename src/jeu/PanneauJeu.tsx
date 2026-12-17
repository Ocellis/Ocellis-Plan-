import { useEffect, useRef } from 'react';
import { CheckIcon, CloseIcon } from '../components/Icons';
import { IconeObjet } from './IconesJeu';
import { OBJETS, OBJETS_CACHES, TOTAL_OBJETS, type ObjetId } from './objets';

interface PanneauJeuProps {
  trouves: Set<ObjetId>;
  /** Dernier objet trouvé, pour le petit message de confirmation. */
  dernier: ObjetId | null;
  onFermer: () => void;
  onRejouer: () => void;
}

/** Compteur de la chasse aux objets, puis message de félicitations à la fin. */
export function PanneauJeu({ trouves, dernier, onFermer, onRejouer }: PanneauJeuProps) {
  const nb = trouves.size;
  const fini = nb === TOTAL_OBJETS;
  const objetDernier = OBJETS.find((o) => o.id === dernier);
  const boutonBravo = useRef<HTMLButtonElement>(null);
  useEffect(() => {
    if (!fini) return;
    boutonBravo.current?.focus();
    const echap = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onFermer();
    };
    window.addEventListener('keydown', echap);
    return () => window.removeEventListener('keydown', echap);
  }, [fini, onFermer]);

  return (
    <>
      <section className="jeu-panneau" data-no-pan aria-label="Chasse aux objets">
        <div className="jeu-entete">
          <p className="jeu-titre">
            Trouve {OBJETS_CACHES}
            <span className="jeu-score" aria-live="polite">
              {nb}/{TOTAL_OBJETS}
            </span>
          </p>
          <button
            type="button"
            className="icon-button jeu-fermer"
            aria-label="Quitter le jeu"
            title="Quitter le jeu"
            onClick={onFermer}
          >
            <CloseIcon width={16} height={16} />
          </button>
        </div>
        <ul className="jeu-objets">
          {OBJETS.map((o) => {
            const ok = trouves.has(o.id);
            return (
              <li
                key={o.id}
                className={`jeu-case${ok ? ' is-trouve' : ''}${o.id === dernier ? ' is-dernier' : ''}`}
                title={ok ? `${o.nom} : trouvé (${o.lieu})` : 'Objet à trouver'}
              >
                <IconeObjet id={o.id} width={26} height={26} />
                {ok && (
                  <span className="jeu-coche" aria-hidden="true">
                    <CheckIcon width={10} height={10} />
                  </span>
                )}
                <span className="visually-hidden">{ok ? `${o.nom}, trouvé` : 'Objet pas encore trouvé'}</span>
              </li>
            );
          })}
        </ul>
        <p className="jeu-aide" aria-live="polite">
          {fini
            ? `${TOTAL_OBJETS === 1 ? 'Objet trouvé' : 'Tout est trouvé'}, bravo !`
            : objetDernier
              ? `${objetDernier.trouve} (${objetDernier.lieu}) !`
              : nb === 0
                ? `${TOTAL_OBJETS === 1 ? 'Il se fond' : 'Ils se fondent'} dans le décor : explorez les pièces, zoomez et cliquez dessus.`
                : 'Continuez à explorer les bureaux…'}
        </p>
      </section>

      {fini && (
        <div className="jeu-bravo-fond" data-no-pan>
          <div className="jeu-bravo" role="dialog" aria-modal="true" aria-labelledby="jeu-bravo-titre">
            <div className="jeu-confettis" aria-hidden="true">
              {Array.from({ length: 14 }, (_, i) => (
                <span key={i} style={{ '--i': i } as React.CSSProperties} />
              ))}
            </div>
            <h2 id="jeu-bravo-titre">Bravo !</h2>
            <p>Vous avez trouvé {OBJETS_CACHES} et fait le tour des nouveaux bureaux. Bienvenue chez Ocellis !</p>
            {objetDernier && <p className="jeu-bravo-objet">{objetDernier.trouve}.</p>}
            <ul className="jeu-objets is-grand">
              {OBJETS.map((o) => (
                <li key={o.id} className="jeu-case is-trouve" title={`${o.nom} (${o.lieu})`}>
                  <IconeObjet id={o.id} width={30} height={30} />
                </li>
              ))}
            </ul>
            <div className="jeu-bravo-actions">
              <button ref={boutonBravo} type="button" className="button button-primary" onClick={onFermer}>
                Terminer
              </button>
              <button type="button" className="button button-ghost" onClick={onRejouer}>
                Rejouer
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  );
}
