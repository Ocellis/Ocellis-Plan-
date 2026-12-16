import { memo, useId, useRef, useState, type CSSProperties, type KeyboardEvent, type RefObject } from 'react';
import logoUrl from '../assets/ocellis-logo.png';
import type { Categorie, CategorieId, Espace, PlanInfo } from '../types';
import { ChevronIcon, CloseIcon, ListIcon, MenuIcon, SearchIcon } from './Icons';

interface SidebarProps {
  panelRef: RefObject<HTMLElement | null>;
  plan: PlanInfo;
  categories: Categorie[];
  results: Espace[];
  total: number;
  query: string;
  onQueryChange: (query: string) => void;
  selectedId: string | null;
  onSelect: (id: string) => void;
  onHover: (id: string | null) => void;
  isDesktop: boolean;
  /** Vue Maquette : glisser fait pivoter au lieu de déplacer. */
  maquette?: boolean;
  /** Ordinateur : panneau ouvert (sinon replié en un bouton menu et le logo). */
  menuOuvert?: boolean;
  onMenuChange?: (ouvert: boolean) => void;
}

function SidebarBrut({
  panelRef,
  plan,
  categories,
  results,
  total,
  query,
  onQueryChange,
  selectedId,
  onSelect,
  onHover,
  isDesktop,
  maquette = false,
  menuOuvert = true,
  onMenuChange,
}: SidebarProps) {
  const inputRef = useRef<HTMLInputElement>(null);
  const listId = useId();
  const [listOpen, setListOpen] = useState(false);
  const [activeIndex, setActiveIndex] = useState(-1);
  const searching = query.trim() !== '';
  // Menu (burger) : une fois ouvert, il montre la recherche et la liste, sur ordinateur comme
  // sur téléphone. Sans menu, sur téléphone, la liste ne s'affiche qu'à la demande.
  const menu = onMenuChange;
  const showList = isDesktop || !!menu || listOpen || searching;

  const categoryById = new Map(categories.map((c) => [c.id, c]));
  const groups = categories
    .map((categorie) => ({ categorie, espaces: results.filter((e) => e.categorie === categorie.id) }))
    .filter((group) => group.espaces.length > 0);

  // Catégories dépliables, repliées au départ ; celle de l'espace sélectionné s'ouvre d'elle-même.
  const categorieDe = (id: string | null) => (id ? results.find((e) => e.id === id)?.categorie : undefined);
  const [ouvertes, setOuvertes] = useState<Set<CategorieId>>(() => {
    const c = categorieDe(selectedId);
    return new Set(c ? [c] : []);
  });
  const [selectionVue, setSelectionVue] = useState(selectedId);
  if (selectedId !== selectionVue) {
    setSelectionVue(selectedId);
    const c = categorieDe(selectedId);
    if (c && !ouvertes.has(c)) setOuvertes(new Set(ouvertes).add(c));
  }
  const basculer = (id: CategorieId) => {
    const suivantes = new Set(ouvertes);
    if (!suivantes.delete(id)) suivantes.add(id);
    setOuvertes(suivantes);
  };

  // Ordre de navigation clavier : celui de l'affichage (catégories ouvertes, sauf pendant une recherche).
  const ordered = searching ? results : groups.filter((g) => ouvertes.has(g.categorie.id)).flatMap((g) => g.espaces);

  const choose = (id: string) => {
    onSelect(id);
    // Le menu se replie pour laisser voir le plan et la fiche.
    onMenuChange?.(false);
    if (!isDesktop) {
      setListOpen(false);
      inputRef.current?.blur();
    }
  };

  const onSearchKeyDown = (event: KeyboardEvent<HTMLInputElement>) => {
    if (event.key === 'ArrowDown') {
      event.preventDefault();
      setActiveIndex((i) => Math.min(i + 1, ordered.length - 1));
    } else if (event.key === 'ArrowUp') {
      event.preventDefault();
      setActiveIndex((i) => Math.max(i - 1, 0));
    } else if (event.key === 'Enter') {
      const target = ordered[activeIndex] ?? ordered[0];
      if (target) choose(target.id);
    } else if (event.key === 'Escape') {
      if (query) onQueryChange('');
      else inputRef.current?.blur();
      setListOpen(false);
    }
  };

  const renderItem = (espace: Espace) => {
    const categorie = categoryById.get(espace.categorie);
    const index = ordered.indexOf(espace);
    const classes = ['space-item'];
    if (espace.id === selectedId) classes.push('is-selected');
    if (index === activeIndex) classes.push('is-active');
    return (
      <li key={espace.id}>
        <button
          type="button"
          id={`${listId}-${espace.id}`}
          className={classes.join(' ')}
          style={{ '--cat-color': categorie?.couleur } as CSSProperties}
          aria-current={espace.id === selectedId || undefined}
          onClick={() => choose(espace.id)}
          onPointerEnter={(e) => e.pointerType === 'mouse' && onHover(espace.id)}
          onPointerLeave={(e) => e.pointerType === 'mouse' && onHover(null)}
        >
          {searching && <span className="swatch" aria-hidden="true" />}
          <span className="space-item-text">
            <span className="space-item-name">{espace.nom}</span>
            {searching && categorie && <span className="space-item-cat">{categorie.libelle}</span>}
          </span>
          <ChevronIcon className="space-item-chevron" width={16} height={16} />
        </button>
      </li>
    );
  };

  const replie = menu && !menuOuvert;

  const brand = (
    <header className="brand">
      <div className="brand-row">
        {menu && (
          <button
            type="button"
            className="icon-button menu-toggle"
            aria-label={replie ? 'Ouvrir le menu des espaces' : 'Fermer le menu des espaces'}
            aria-expanded={!replie}
            title={replie ? 'Rechercher et parcourir les espaces' : 'Fermer le menu'}
            onClick={() => onMenuChange(!!replie)}
          >
            {replie ? <MenuIcon width={20} height={20} /> : <CloseIcon width={18} height={18} />}
            {replie && searching && <span className="menu-toggle-pastille" aria-hidden="true" />}
          </button>
        )}
        <h1 className="brand-logo">
          <img src={logoUrl} alt={plan.titre} />
        </h1>
      </div>
      {plan.sousTitre && <p className="brand-subtitle">{plan.sousTitre}</p>}
    </header>
  );

  // Menu replié : seuls le bouton menu et le logo restent, le plan a toute la place.
  if (replie) {
    return (
      <aside ref={panelRef} className="sidebar is-collapsed" data-no-pan aria-label="Menu des espaces">
        {brand}
      </aside>
    );
  }

  return (
    <aside
      ref={panelRef}
      className={`sidebar${showList ? ' is-list-open' : ''}${menu ? ' is-menu-open' : ''}`}
      data-no-pan
      aria-label="Recherche et liste des espaces"
    >
      {brand}

      <div className="search">
        <SearchIcon className="search-icon" />
        <input
          ref={inputRef}
          type="search"
          inputMode="search"
          placeholder="Rechercher un espace"
          aria-label="Rechercher un espace"
          aria-controls={listId}
          aria-activedescendant={ordered[activeIndex] ? `${listId}-${ordered[activeIndex].id}` : undefined}
          value={query}
          onChange={(e) => {
            onQueryChange(e.target.value);
            setActiveIndex(-1);
          }}
          onFocus={() => setListOpen(true)}
          onKeyDown={onSearchKeyDown}
          autoComplete="off"
          spellCheck={false}
        />
        {query ? (
          <button type="button" className="icon-button search-clear" aria-label="Effacer la recherche" onClick={() => onQueryChange('')}>
            <CloseIcon width={16} height={16} />
          </button>
        ) : (
          !isDesktop &&
          !menu && (
            <button
              type="button"
              className="icon-button search-clear"
              aria-label={listOpen ? 'Masquer la liste des espaces' : 'Afficher la liste des espaces'}
              aria-expanded={listOpen}
              onClick={() => setListOpen((open) => !open)}
            >
              {listOpen ? <CloseIcon width={16} height={16} /> : <ListIcon width={16} height={16} />}
            </button>
          )
        )}
      </div>

      {showList && (
        <section className="results" id={listId} aria-label="Liste des espaces">
          <div className="results-header">
            <h2 className="label">{searching ? `${results.length} sur ${total} espaces` : `${total} espaces`}</h2>
          </div>

          {results.length === 0 ? (
            <p className="empty">
              {searching
                ? `Aucun espace ne correspond à « ${query.trim()} ». Essayez un autre mot.`
                : 'Aucun espace dans cette sélection.'}
            </p>
          ) : searching ? (
            <ul className="space-list">{results.map(renderItem)}</ul>
          ) : (
            groups.map(({ categorie, espaces }) => {
              const ouverte = ouvertes.has(categorie.id);
              const groupeId = `${listId}-groupe-${categorie.id}`;
              return (
                <section key={categorie.id} className={`space-group${ouverte ? ' is-open' : ''}`}>
                  <h3 style={{ '--cat-color': categorie.couleur } as CSSProperties}>
                    <button
                      type="button"
                      className="space-group-toggle"
                      aria-expanded={ouverte}
                      aria-controls={groupeId}
                      onClick={() => basculer(categorie.id)}
                    >
                      <span className="swatch" aria-hidden="true" />
                      <span className="space-group-nom">{categorie.libelle}</span>
                      <span className="space-group-count">{espaces.length}</span>
                      <ChevronIcon className="space-group-chevron" width={16} height={16} />
                    </button>
                  </h3>
                  {ouverte && (
                    <ul id={groupeId} className="space-list">
                      {espaces.map(renderItem)}
                    </ul>
                  )}
                </section>
              );
            })
          )}
        </section>
      )}

      {isDesktop && (
        <footer className="sidebar-footer">
          <span>
            <kbd>Molette</kbd> zoomer
          </span>
          <span>
            <kbd>Glisser</kbd> {maquette ? 'pivoter' : 'se déplacer'}
          </span>
          <span>
            <kbd>/</kbd> rechercher
          </span>
        </footer>
      )}
    </aside>
  );
}

/** Le panneau ne dépend pas du cadrage du plan : pas de nouveau rendu pendant un déplacement. */
export const Sidebar = memo(SidebarBrut);
