# Navigateur (L3-20) — fiche de conception

Version 0.2 — 2026-12-27

## Intention

Firefox est la fenêtre la plus ouverte du système, et rien ne la relie à DuneI : « c'est pas lié, c'est le problème
principal » (JuneI). Son cadre prendra les couleurs de DuneI et les suivra en direct, au changement de moment comme de teinte.

## Buts

- Le cadre de Firefox (onglets, barre, champ d'adresse, menus) et ses pages internes portent les couleurs de DuneI.
- Un changement de moment ou de teinte s'y voit sans redémarrer Firefox.
- Les réglages de DuneI pour Firefox sont dans le dépôt et se posent par `make install` sur une machine neuve.

## Hors champ

- La forme de Firefox : disposition, onglets verticaux, arrondis, animations.
- Le contenu des sites, le compte Mozilla, les mots de passe, les marque-pages et l'historique.
- Le client de visioconférence (L3-21).

## Anti-buts

- Une couleur recopiée en dur : elle ne suivrait plus la teinte.
- Un Firefox inutilisable après une mise à jour : sans la feuille de style, le thème du système doit suffire.
- Toucher au profil de JuneI au-delà des deux feuilles de style.

## Voies examinées

| Voie | Ce qu'elle coûte | Sort |
|---|---|---|
| Thème du système et courte feuille de style | Quelques variables à vérifier aux mises à jour | **Retenue par JuneI le 27 décembre 2026** |
| Extension DuneI, par l'interface des thèmes | Signature par un compte Mozilla, programme relais | Repli si la première cesse de suivre |
| Feuille de style complète, en valeurs générées | Relancer Firefox à chaque changement, entretien élevé | Écartée |

## Ce que l'essai a montré

Firefox 162.0.2, profil jetable, 27 décembre 2026.

- `browser.theme.native-theme` à vrai et aucun thème installé : le bandeau prend le fond de fenêtre de DuneI (`#0b0b0b`).
- Le cadre suit un changement de `gtk-theme` en 1,4 s environ. JuneI a ensuite essayé le jour, la nuit et la teinte dans sa
  session : « oui, ça marche ».
- `AccentColor` donne l'accent de DuneI (`#006ebe`) dans les pages internes.
- Restent à corriger : le fond des pages internes (`#1c1b22`), le texte sombre posé sur l'accent, le champ d'adresse
  trop noir (`#040404`).

## Conception

1. **Réglages.** `systeme/etc/firefox/policies/policies.json` pose `browser.theme.native-theme` et
   `toolkit.legacyUserProfileCustomizations.stylesheets`. Le code de Firefox 162 admet les deux dans une politique. Le JSON
   n'ayant pas de commentaires, la marque « Posé par DuneI » exigée des fichiers système tient dans une clé `DuneI`, en
   deuxième ligne, à côté de `policies` : Firefox ne lit que cette dernière.
2. **Feuilles de style.** `config/firefox/userChrome.css` et `userContent.css` n'emploient que des couleurs système
   (`-moz-headerbar`, `Menu`, `AccentColor`, `AccentColorText`). La seconde ne vise que les pages `about:`, et seulement
   par des noms en `-moz-` et l'accent : dans une page, Firefox remplace `Canvas`, `Field` et `Menu` par ses propres gris.
   La page d'accueil privée garde son violet, qui la distingue.
3. **Pose.** Une destination de `deploy.py` lie les deux fichiers dans le dossier `chrome/` du profil par défaut, lu dans
   `profiles.ini`. Sans profil, elle le signale sans échouer. Un fichier étranger n'est jamais écrasé.
4. **Extensions.** « Toutes les extensions sont à installer » (JuneI) : la politique installe uBlock Origin, BetterTTV,
   Return YouTube Dislike et Fonts Ninja depuis le catalogue de Mozilla, en `normal_installed`, donc désactivables.
   Pywalfox et Firefox Color n'y sont pas : elles recolorent Firefox et passeraient devant DuneI.
5. **Une fois, à la main.** JuneI choisit le thème du système à la place de Lagoon et retire Pywalfox et Firefox Color.
6. **Vague jour/nuit.** Le délai de Firefox est remesuré avec le nouveau réglage ; la marge de 1 100 ms (L2-86) n'est
   relevée que si Firefox bascule après l'onde.

## Vérification

- Tests : JSON valide et réglages attendus, aucune couleur en dur dans les feuilles, pose avec, sans et malgré un profil étranger.
- À l'écran, dans un profil jetable puis dans celui de JuneI : jour, nuit, teinte, menu ouvert, page interne, fenêtre privée.
- Lisibilité du texte sur l'accent, au jour et à la nuit.

## Laissé au réalisateur

Le choix exact des variables de Firefox, le nom de la destination, la façon de porter la marque dans le JSON.

## Historique des versions

| Version | Date | Changement |
|---|---|---|
| 0.1 | 2026-12-27 | Première rédaction, après l'essai en profil jetable |
| 0.2 | 2026-12-27 | Toutes les extensions de JuneI s'installent seules ; marque du JSON et couleurs système précisées par l'essai |
