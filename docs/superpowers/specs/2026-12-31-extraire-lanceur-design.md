# Extraire une archive depuis le lanceur (L4-32)

31 décembre 2026 · parcours confié à Claude par JuneI ; recette validée à l'écran le même jour. Décision et raisons : D462.

## Intention
Extraire une archive sans ouvrir Ark ni Dolphin, au clavier, et retrouver aussitôt le résultat.

## Parcours
1. `SUPER + R`, puis un bout du nom de l'archive : `Entrée` l'ouvre, `Ctrl + Entrée` l'extrait. Ou « extraire » : les plus récentes viennent en tête,
   quelques lettres filtrent, `Entrée` extrait.
2. Le lanceur se ferme. Archive protégée : l'îlot demande le mot de passe, et le redemande s'il est faux ; Échap abandonne sans trace.
3. Extraction de plus d'une seconde : notification « Extraction en cours ».
4. Notification « Archive extraite » : « Ouvrir », et « Dossier » pour un fichier seul. En cas d'échec, la raison.

## Approches
- **Script `dunei-extraire` sur `7z` et `bsdtar`, retenu** : codes de sortie fiables, aucun paquet neuf, dossier d'extraction renommé à la fin.
- `ark --batch` : fenêtres à lui pour les erreurs et les mots de passe, résultat impossible à annoncer.
- `bsdtar` seul : ni 7z à noms chiffrés, ni fichier compressé seul.

## Hors périmètre
Archives hors du dossier personnel, création d'archives, avancement chiffré.
