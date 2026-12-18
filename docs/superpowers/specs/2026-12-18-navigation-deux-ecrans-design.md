# Navigation à deux écrans (L2-101) — fiche courte

Version 1.1 · 18 décembre 2026 · conception validée par Nicolas le 18 décembre 2026.

## Intention

À la recette de L1-09 avec un écran externe, Nicolas a relevé que `SUPER + 1`, tapé avec le pointeur sur l'écran
externe, l'envoyait sur l'écran interne, qui passait au bureau 1. Il veut que le bureau demandé vienne sur l'écran
où il se trouve : le contrôle suit la position du pointeur, il n'y a pas d'écran principal. Ce point réglé, la
navigation à deux écrans lui convient. DuneI ira bientôt sur une machine à deux écrans fixes.

## Buts

- `SUPER + n`, `SUPER` + molette, le clic et la molette sur les points de la presqu'île changent le bureau de
  l'écran sous le pointeur. Si l'autre écran affiche le bureau demandé, les deux écrans échangent leurs bureaux.
- Capot fermé, écran externe branché : l'écran externe affiche aussitôt le bureau que montrait l'écran interne.
  Nicolas a d'abord demandé de retirer cette reprise, la transition lui paraissant laide ; la laideur venait du
  plantage de la coque (D388), et, l'essai refait sans plantage, il l'a gardée.

## Hors du périmètre

- `SUPER + Maj + n` (envoyer une fenêtre vers un bureau) ne change pas.
- Le même bureau sur deux écrans à la fois : abandonné. La recopie de Hyprland rend l'écran copié inatteignable
  au pointeur et au clavier, et l'échange couvre le besoin.
- L'agencement des écrans (positions logiques conformes à la disposition physique) : feature suivante, L3-10
  avancée au lot 2.

## Voies examinées

- **Échange natif de Hyprland** (`hl.dsp.focus({ workspace, on_current_monitor = true })`), retenu. Éprouvé sur un
  Hyprland imbriqué à deux sorties sans tête : le bureau visible sur l'autre écran est échangé, un bureau caché ou
  inexistant vient sur l'écran courant. Aucun greffon, aucun état à tenir.
- **Bureaux propres à chaque écran** (greffons `split-monitor-workspaces`, `hyprsplit`), écarté : Nicolas veut une
  seule rangée de bureaux, partagée.
- **Recopie à la demande** (`mirror`), écartée : l'écran copié sort de la disposition, le pointeur ne peut plus y
  aller, et en sortir demande un geste à part. Le banc a aussi montré que l'activer bascule le bureau de la source.

## Conception

- `config/hypr/modules/clavier.lua` : l'action `bureau` passe `on_current_monitor = true`.
- `coque/Presquile/bureaux.js` : `commandeBureau` émet la même option. Le clic se fait sur la presqu'île de l'écran
  visé, sous le pointeur : l'écran courant est donc le bon.
- `config/hypr/modules/couvercle.lua` : avant de désactiver l'écran interne, retenir son bureau actif ; après, le
  donner au premier autre écran (focus de cet écran, puis bureau sur l'écran courant). À la réouverture, Hyprland rend
  un bureau à l'écran interne, si bien que les deux écrans peuvent se retrouver échangés ; Nicolas l'accepte.
- Essais : les essais de `clavier.lua` et de `bureaux.js` qui figent la commande émise sont mis à jour ; un essai
  pour le couvercle si son module en a déjà.

## Laissé à l'exécutant

La forme exacte des objets moniteur de l'API Lua (stubs de Hyprland), le choix de l'événement à suivre pour la
réouverture.

## Historique des versions

| Version | Date | Changement |
| --- | --- | --- |
| 1.0 | 2026-12-18 | Fiche validée |
| 1.1 | 2026-12-18 | Recette : la reprise du bureau capot fermé, un temps refusée, est gardée par Nicolas |
