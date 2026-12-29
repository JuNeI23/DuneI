# Volumes amovibles : retirer sans risque et formater (L3-07, L3-08)

29 décembre 2026. Version 0.2, validée par JuneI, retouchée après la première recette.

## Intention

JuneI utilise parfois des clés USB, pour deux gestes : les **retirer sans risque** et les **formater**, afin de transporter des fichiers.
Aujourd'hui, rien ne réagit au branchement, et la machine n'a pas les outils qui formatent en exFAT ou en FAT32.

## Voies examinées

- **A. Icône dans la barre et popover**, présents tant qu'une clé est branchée. Recommandée par Claude : le geste reste sous les yeux. Plus à écrire.
- **B. Notification avec actions. Choisie par JuneI.** Plus légère. Son défaut, la carte qui s'efface, est couvert par le panneau : une
  notification gardée y reste avec ses actions.
- **C. Dolphin et KDE Partition Manager.** Presque rien à écrire, mais deux endroits à connaître, dont un outil qui montre le disque interne.

## Ce que JuneI voit

| Moment | Notification | Actions |
|---|---|---|
| Branchement | « SANDISK » · « 14,9 Go, exFAT » | Ouvrir, Retirer, Formater |
| Après « Ouvrir » | Dolphin s'ouvre sur la clé ; la notification revient, sans son | Ouvrir, Retirer, Formater |
| Après « Retirer » | « Écriture en cours, ne la débranche pas » | aucune |
| Retrait prêt | « Tu peux retirer SANDISK » · « Tout est écrit » | aucune |
| Clé occupée | « SANDISK est encore utilisée » · « Ferme les fichiers ouverts, puis réessaie » | Ouvrir, Retirer, Formater |
| Après « Formater » | « Tout effacer sur SANDISK ? » · « 14,9 Go, sans retour possible » | Tout effacer, Annuler |
| Formatage | « Formatage en cours, ne la débranche pas » | aucune |
| Formatage fini | « SANDISK est prête » · « Vide, en exFAT » | Ouvrir, Retirer, Formater |
| Débranchée alors qu'elle était montée | « SANDISK a été débranchée trop tôt » · « Des fichiers ont pu être perdus » | aucune |

Une clé n'a jamais qu'une notification, qui **change sur place** : dans le panneau si l'on a cliqué dans le panneau, dans la carte si l'on a
cliqué sur la carte. Panneau fermé, seul un résultat (retrait prêt, clé prête, échec) ressort en carte. « Annuler » prend la place de
« Formater », sous le pointeur : un double clic annule. La carte effacée attend dans le panneau de la cloche, actions
comprises, et elle disparaît quand la clé est débranchée. Écartée à la main, elle ne revient qu'au prochain branchement ; Dolphin reste le recours.

## Règles

- **Rien n'est monté ni lancé au branchement.** Seul « Ouvrir » monte la clé, sans droit d'exécution (`noexec`, `nosuid`, `nodev`).
- **Retirer** démonte toutes les partitions, puis coupe l'alimentation si le lecteur le permet. Jamais de démontage forcé. « Tu peux
  retirer » ne paraît qu'une fois ces opérations réussies. Un lecteur de cartes intégré n'est pas éteint : la carte est seulement démontée.
- **Formater** refait la clé entière : une table MBR et une seule partition exFAT, y compris si elle portait une image d'installation. C'est un
  formatage rapide : les anciennes données ne sont pas effacées physiquement.
- **Le nom est conservé**, ramené aux 11 caractères qu'exFAT permet ; sans nom, « CLE USB ». Une notification n'a pas de champ de saisie.
- **Confirmation.** Un clic sur la carte, hors des boutons, ne formate jamais. Sans réponse au bout de 30 s, la demande est annulée. L'identité
  du disque est relue juste avant d'effacer : si la clé a changé, rien n'est touché.
- **Garde du disque interne.** Seuls les supports USB ou SD que `udisks2` ne classe pas comme système sont annoncés. « Formater » n'est proposé
  que pour un support amovible (clé, carte SD), jamais pour un disque dur externe, qui n'a qu'« Ouvrir » et « Retirer ».
- **Clé chiffrée** : annoncée comme telle, avec « Retirer » et « Formater » seulement.
- **Clé illisible ou vierge** : « Retirer » et « Formater » seulement.
- Tout échec est dit dans la notification, avec sa cause ; aucun n'est silencieux.

## Construction

- **`config/bin/dunei-volumes`**, en Python, lancé avec la session par `dunei-volumes.service` (`session.toml`), sur le modèle de
  `dunei-presse-papiers`. Il parle par D-Bus à `udisks2` et au serveur de notifications ; la coque n'a rien à apprendre des clés.
- **La coque** apprend une seule règle, `surPlace` (`garde.js`) : une notification résidente qui porte l'indice `x-dunei-sur-place` n'est pas
  écartée par ses actions, et son application la remplace là où elle se trouve. Toute autre application garde son comportement.
- **Décisions séparées des appels** : support admissible, actions proposées, nom retenu et textes sont des fonctions pures, testées sans matériel.
- **`paquets.toml`** déclare `udisks2`, `python-gobject` et `exfatprogs`, s'ils n'y sont pas. FAT32 n'étant pas proposé, `dosfstools` n'est pas ajouté.
- **Aucun mot de passe** : polkit autorise ces gestes à la session active pour un support non système (vérifié sur la machine).

## Essais

1. Fonctions pures, et parcours complet contre un faux `udisks2` et un faux serveur de notifications, sur un bus privé.
2. Formatage réel sur une image disque factice, jamais sur un disque de la machine.
3. Recette avec une vraie clé au contenu sans importance : brancher, ouvrir, copier, retirer, formater, débrancher trop tôt.

## Hors périmètre

Écrire une image ISO, choisir un autre format, renommer au formatage, déverrouiller une clé chiffrée, téléphones, disques réseau.

## Historique des versions

| Version | Date | Changement |
|---|---|---|
| 0.2 | 2026-12-29 | Notification qui change sur place, après la recette de JuneI : la confirmation sortait en carte sous le panneau |
| 0.1 | 2026-12-29 | Première rédaction |
