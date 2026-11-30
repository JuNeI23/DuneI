# Aide-mémoire des raccourcis (L2-28) — conception

Version 0.3 — 2026-11-30

## Intention

Nicolas ouvre l'aide-mémoire dès qu'il a oublié une combinaison : un coup d'œil, puis il le referme. Le panneau
montre tous les raccourcis globaux de DuneI, lus en direct dans Hyprland, rangés par groupe. Il ne sert qu'à lire :
on n'y modifie rien. Il occupe la touche `SUPER + /`, réservée depuis D35 pour cet usage.

## Objectifs

- `SUPER + /` ouvre l'aide-mémoire ; il reste ouvert jusqu'à Échap, un clic hors de lui ou un nouvel appui sur
  `SUPER + /` (décision de Nicolas : il s'ouvre et reste, il ne s'affiche pas seulement tant que la touche est tenue).
- Tout est visible d'un bloc, en colonnes, sans champ de recherche (décision de Nicolas : « on n'en aura pas tant que
  ça »).
- Les données viennent de `hyprctl binds -j` : le panneau montre ce qui est réellement lié, pas ce qui est déclaré
  (approche 1, retenue par Nicolas). Une liaison ajoutée à `raccourcis.lua` y paraît sans autre travail.
- Le panneau se relit à chaque rechargement de la configuration de Hyprland.

## Non-objectifs

- Modifier un raccourci depuis le panneau.
- Les raccourcis propres aux applications (kitty, Firefox, etc.).
- Le nettoyage des gestes et des touches de `generique.lua`.
- La recherche, le filtre par groupe, la navigation au clavier dans le panneau.

## Anti-objectifs

- Une liste écrite à la main dans le QML ou dans un fichier intermédiaire qui puisse diverger de ce qui est lié.
- Une description illisible : les actions Lua paraissent dans `hyprctl binds -j` sous la forme `function: 0x…` ;
  seule la description est affichée, jamais `dispatcher` ni `arg`.
- Un panneau qui saute ou se redimensionne en mouvement (D132, D134 : la forme bouge, la surface ne bouge pas).

## Ce que Nicolas a validé à l'écran

Maquettes : `.superpowers/preview/raccourcis-v1.html` et `raccourcis-v2.html`.

- **Touches en capuchons** (v1, variante A), et non en texte.
- **Super dessiné en quatre carrés pleins**, le logo moderne gravé sur ses claviers. Le `windows-logo` de Phosphor
  est l'ancien drapeau en perspective : le glyphe est donc dessiné, quatre carrés égaux séparés d'un jour, en
  `color.textEmphasis`.
- **Encoche du bord bas** (v2, variante B) : centrée, collée au bord bas de l'écran, angles évasés
  (`presquile.evasement`), au verre de la presqu'île (élévation E3, `glass.presquile`), comme le panneau des
  notifications sur le bord droit. Quatre colonnes de groupes.

## Approches considérées

1. **Lecture en direct de `hyprctl binds -j` (retenue par Nicolas).** Chaque entrée de la table porte un groupe, que
   `clavier.lua` préfixe à la description passée à Hyprland. La coque lit les liaisons, découpe groupe et
   description, décode les modificateurs, fusionne les lignes identiques. Gain : le panneau dit la vérité du
   compositeur ; une liaison qui échoue n'y paraît pas. Coût : le décodage (modificateurs, codes physiques, noms de
   touches) vit en JavaScript dans la coque.
2. **Export de la table en JSON** par un script Lua lancé par `make install` et au rechargement. Gain : QML plus
   simple, fusion déclarée. Coût : une étape de plus dans la chaîne, et le panneau montre le déclaré et non le lié,
   l'écart que D34 voulait éviter. Écartée.
3. **Lecture des commentaires de la configuration** (JaKooLit, hyprKCS). Casse avec une configuration en Lua et avec
   les boucles de la table. Écartée d'emblée.

Référence de mise en œuvre : end-4/dots-hyprland (`services/HyprlandKeybinds.qml`, `modules/ii/cheatsheet/`), qui
relit `hyprctl binds -j` à chaque `configreloaded` et prend la catégorie dans un préfixe de la description.

## Conception

### Données : `raccourcis.lua` et `clavier.lua`

- Chaque entrée de `M.touches` reçoit un champ `groupe` **obligatoire** : une chaîne (« Fenêtre », « Capture »,
  « Déplacement », « Applications », « Bureaux », « Session ») ou `false` pour une liaison volontairement absente de
  l'aide-mémoire. `M.verifier` refuse une entrée sans `groupe` : un oubli ne peut pas cacher une liaison en silence.
- Les touches matérielles (son, micro, luminosité, bouton marche) portent `groupe = false` : elles sont gravées sur
  le clavier (proposition de l'assistant, non contestée par Nicolas).
- `clavier.lua` passe à `hl.bind` la description `"<groupe> : <description>"` quand le groupe est une chaîne, la
  description seule quand il vaut `false`. Les gestes ne sont pas concernés.
- **Les lignes à fusionner portent la même description.** Dans les boucles, les quatre directions décrivent toutes
  « Focus », « Déplacer la fenêtre » ou « Redimensionner » ; les bureaux « Aller au bureau » et « Envoyer, sans
  suivre » ; les deux crans de molette « Bureau occupé voisin ». La description par touche disparaît de Hyprland ;
  personne d'autre ne la lit.
- Libellés : ceux de la maquette v2 (courts, sans « la fenêtre » répété quand le groupe le dit), repris à la main
  dans la table.
- L'entrée réservée `SUPER + slash` devient une vraie liaison : `action = "commande"`,
  `commande = "qs ipc -c dunei call raccourcis basculer"`, groupe « Session », description « Ces raccourcis ».
  D35 est révisé (la réserve de L2-28 est levée).
- **La touche suit le symbole « / » de chaque clavier** (décision de Nicolas). Sur `caladan` (disposition gb), « / »
  est une touche directe : `SUPER + slash`. Sur `arrakis-core` (disposition fr), « / » se tape `Maj + :` : la
  liaison y devient `SUPER + SHIFT` sur la touche « : », désignée par son code physique (`code:60`), parce qu'une
  liaison par symbole ne se déclenche pas sur la rangée qui demande Maj (D159). La touche varie donc par machine :
  le fichier machine (ou une donnée qu'il fournit à la table) la remplace, sans dupliquer l'entrée. Le panneau
  affiche la combinaison réellement liée sur la machine (« Super Shift : » sur `arrakis-core`) ; le nom d'un code
  physique dépend de la disposition, donc la table de substitution des codes en tient compte. Avant de figer le
  mécanisme, éprouver sur la machine si une liaison par symbole `SUPER + SHIFT + slash` suffirait sous AZERTY ; ne
  retenir le code physique que si elle échoue.

### Lecture et décodage : la coque

Un singleton (ou un objet du module) lit `hyprctl binds -j` par un `Process` au démarrage de la coque et à chaque
événement `configreloaded` (`Hyprland.rawEvent`). Une fonction JavaScript pure, testée, transforme le JSON en
groupes ordonnés :

- **Filtre** : `has_description` vrai, `submap` vide, description contenant le séparateur « : ».
- **Découpe** : groupe avant le premier « : », description après, espaces retirés.
- **Modificateurs** : `modmask` décodé bit à bit (SHIFT 1, CAPS 2, CTRL 4, ALT 8, MOD2 16, MOD3 32, SUPER 64, MOD5
  128), rendus dans l'ordre Super, Ctrl, Alt, Shift.
- **Touche** : `key` si non vide, sinon `keycode` (codes 10 à 19 → « 1 » à « 0 », comme les bureaux de D159).
  Substitutions de noms : `Print` → « Impr », `Escape` → « Échap », `slash` → « / », `Tab` → « Tab »,
  `left/up/right/down` → flèches, `mouse:272` → « Clic », `mouse:273` → « Clic droit », `mouse_up/mouse_down` →
  « Molette ». La table de substitution est une donnée, extensible.
- **Fusion** : les liaisons de même groupe, même description et mêmes modificateurs deviennent une ligne. Leurs
  touches se combinent : quatre flèches → « ← ↑ → ↓ » dans cet ordre ; chiffres consécutifs → « 1–4 » ; deux crans
  de molette → « Molette ». Une combinaison que la fusion ne sait pas résumer garde ses touches côte à côte.
- **Ordre** : groupes et lignes dans l'ordre où `hyprctl binds -j` les rend, qui suit l'ordre de la table (à
  vérifier sur la machine au début de la mise en œuvre). Un groupe prend la place de sa première liaison. Pour que
  l'écran suive la maquette v2 (Fenêtre, Déplacement, Bureaux, Applications, Capture, Session), **la table est
  réordonnée par sections** : les boucles des directions et des bureaux, et le bloc « Souris », s'insèrent à la
  place de leur groupe au lieu d'être ajoutés en fin de table. La table reste ainsi l'unique source de l'ordre ;
  aucune liste d'ordre n'entre dans les jetons (choix de l'assistant, pour ne pas rouvrir une liste qui diverge).

### Présentation : le module `coque/Raccourcis/`

- **Calque** : une `PanelWindow` à part (namespace `dunei-raccourcis`, règle de verre générée depuis `tokens.toml`
  comme `dunei-panneau`), ancrée en bas, de taille constante, transparente et sans masque de saisie quand le panneau
  est fermé. Elle prend le clavier tant qu'il est ouvert ; une `HyprlandFocusGrab` le ferme au premier clic dehors.
  Échap le ferme. Elle s'ouvre sur l'écran qui a le focus.
- **Forme** : une `Encoche` collée au bord bas, centrée, évasement aux deux coins du bas. `Encoche` sait aujourd'hui
  le côté droit (panneau des notifications) ; elle apprend le côté bas.
- **Mouvement** : la séquence de `FormePanneau`, transposée au bord bas : la forme sort du bord et s'étire au ressort
  de la presqu'île, le contenu paraît en fondu quand il ne reste que `presquile.entree` à parcourir ; à la
  fermeture, le contenu s'efface, puis la forme rentre sous `presquile.sortie`. En mouvement réduit, la forme se pose
  d'un coup et seuls les fondus durent.
- **Contenu** : un en-tête « Raccourcis », suivi de « Échap pour fermer » en `textTertiary` ; quatre colonnes ;
  chaque groupe a son titre en capitales, `textTertiary`, 12 px, `weightMedium` ; chaque ligne a sa description en
  `textPrimary` à gauche et ses capuchons à droite, sur 26 px de haut. Les groupes se répartissent en colonnes dans
  leur ordre, en équilibrant la hauteur des colonnes.
- **Capuchon** : un composant (`Capuchon.qml`) : fond `color.controlRaised`, rayon `radius.small`, liseré
  `material.edgeLight` en haut, texte `textSecondary`, 12 px, `weightMedium`, hauteur 20, largeur minimale 22,
  marge horizontale 6 ; le capuchon Super porte le glyphe des quatre carrés. Le jour, les contrôles clairs prennent le
  contour d'un pixel et l'ombre de la bible (chapitre 2, rôle des contrôles blancs du jour).
- **Valeurs** : les dimensions de la maquette (marges 18 × 22, écart de colonnes 32, ligne 26) deviennent des jetons
  `[raccourcis]` de `tokens.toml`, émis dans `coque-tokens.json`.
- **Autres calques ouverts** : `SUPER + /` ouvre l'aide-mémoire même si le panneau des notifications, la galerie
  ou le menu de déconnexion est ouvert. Sa prise du clavier remplace la leur, qui se lève et les ferme, comme un
  clic dehors ; aucun arbitrage partagé entre modules n'est ajouté (choix de l'assistant).
- **Plein écran** : le panneau, demandé par l'utilisateur, passe au-dessus d'une fenêtre en plein écran (couche
  Overlay), contrairement à la presqu'île qui s'efface devant elle (D97).

### Documentation

Journal (nouvelles décisions, révision de D35), bible (annexe E : l'aide-mémoire ; composant capuchon), carnet
(section L2-28 et sa recette), backlog (L2-28), notes de direction (état d'avancement et prochaine étape).

## Laissé au constructeur

- Le découpage exact des fichiers QML et le nom du singleton de lecture.
- La forme des essais : la fonction de décodage est testée sur un JSON réel capturé sur `caladan` ; le module suit
  la règle des modules de coque neufs (liens `essai/`, `skipUnless` Wayland et `qs`).
- L'algorithme d'équilibrage des colonnes.

## Historique des versions

| Version | Date | Changement |
|---|---|---|
| 0.1 | 2026-11-30 | Première rédaction, après les maquettes v1 et v2 et le choix de l'approche 1 |
| 0.2 | 2026-11-30 | Relecture du constructeur : ordre par la table réordonnée, prise du clavier face aux autres calques |
| 0.3 | 2026-11-30 | Touche de l'AZERTY : celle qui porte « / », Maj + « : » (décision de Nicolas) |
