# Fenêtres de fichiers GTK (L3-29) — plan

**But :** donner aux fenêtres de fichiers GTK le style de Dolphin, et le garder au changement de teinte.
**Fiche :** `docs/superpowers/specs/2026-12-27-fenetres-fichiers-gtk-design.md`. **Exécution :** directe, dans la session.

## Contraintes

- Noms : thème fixe `DuneI-GTK` (jeton `icons.gtk_theme`), thèmes alternés `DuneI-GTK-A` et `DuneI-GTK-B`.
- Couleur des dossiers : l'accent de remplissage (`model["accent"]`). Colonne : `@accent_color`.
- Police : `typography.interface`, à `base_size` × 0,75 point, comme `kdeglobals`.
- Aucune couleur écrite en dur ; les `settings.ini` gardent `DuneI`.

## Points à surveiller

- Breeze absent : aucun thème alterné écrit, `icon-theme` laissé tel quel, une note au journal.
- Retour à une teinte déjà écrite dans l'autre emplacement : rien ne change sur le disque, mais `icon-theme` bascule.
- Première application après la pose, feuille GTK 3 inchangée : les dossiers sont écrits et `icon-theme` est réglé.
- `make install` répété : il ne remet pas `DuneI` à la place du thème choisi par le démon.
- Durée : l'écriture des images ne doit pas retarder sensiblement `applique.json`, que la vague attend.

## Tâches

- [x] **1. Thème fixe.** `generate_icones.py`, `tokens.toml`, `tests/test_icones.py` : `generer` écrit `DuneI-GTK`, avec
  `lieux/<nom>-symbolic.svg` en variante pleine et le lien `types` vers les types de fichiers de Breeze.
- [x] **2. Thèmes alternés.** `dunei_theme/emitters/icones_gtk.py` : `emettre(model, nom) -> dict[str, str]`, chemins relatifs
  et textes, vide sans Breeze ; `sorties.calculer` en fait des sorties de cible `icones` ; `recharger` reçoit
  `theme_icones` et règle `icon-theme` ; `gtk.emit_gtk3_theme` colore la colonne.
- [x] **3. Pose.** `deploy.plan_icones` lie `DuneI-GTK`, règle `font-name` et respecte le thème du démon.
- [x] **4. Vérification.** Essais ciblés, `make install`, capture du vrai portail de jour et de nuit, suite complète une
  fois, documentation, recette de JuneI, PR.
