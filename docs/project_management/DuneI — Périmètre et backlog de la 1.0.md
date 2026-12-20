# DuneI — Périmètre et backlog de la 1.0

Oct 12, 2026 · @Nicolas

Version 2.39. Historique en fin de document.

La 1.0 est une machine de référence qui tourne au quotidien et qui est belle : **215 éléments** répartis en **cinq lots**, sur six chantiers.

Ce document dit ce qui est attendu, dans quel ordre, et à quelle condition c'est terminé. Il ne dit pas à quoi ça ressemble — c'est le rôle de la bible de design. En cas de contradiction : la bible l'emporte sur l'apparence, ce document l'emporte sur le périmètre.

## Définition de la 1.0

> **Une machine tourne au quotidien sous DuneI, et elle est belle.**

### Ce que la 1.0 contient

- Un socle installable par une procédure rejouable, partant d'un état documenté.
- Une coque originale, écrite par nous, conforme à la bible ligne par ligne.
- Une suite applicative empruntée à la famille dominante, thématisée.
- Trois usages irréprochables : développement et travail technique, web et bureautique, communication en visioconférence et messagerie.
- Une identité de système : nom, voix, écrans d'amorçage, de connexion et « À propos ».

### Ce que la 1.0 ne contient pas

Ces exclusions sont explicites. Aucune n'est un oubli, et aucune ne se rediscute pendant la 1.0.

| Exclu | Renvoyé à |
| --- | --- |
| Le jeu comme usage de premier plan — pilotes dédiés, couche de compatibilité, manettes | 1.1. En 1.0, un jeu est une fenêtre flottante de couche 2, palier D |
| Le provisionnement de flotte — plusieurs machines, identités multiples | 1.1 |
| La création visuelle — retouche, montage, 3D, production sonore | Non planifié |
| Le mode clair | Révisé le 2026-10-23 : des thèmes statiques clair et sombre entrent au lot 2 (L2-40), à la demande de Nicolas. La bible garantissait qu'il reste possible sans réécriture |
| Une image d'installation utilisable par un tiers | Non planifié |
| Toute application originale hors de la coque | Non planifié |
| Un budget de rendu et des paliers matériels | Annulé. Les effets visuels ne se restreignent pas pour des raisons de performance |

### Ce qui a été révisé en cours de cadrage

Consigné pour que personne ne le réintroduise par inadvertance.

- **Le budget de rendu et les paliers matériels sont supprimés.** Le flou, le sheen et le dithering sont des acquis, pas des options conditionnelles. Le seul repli qui subsiste est celui du mouvement réduit, qui relève de l'accessibilité et non de la performance.
- **Le budget d'applications de palier D est supprimé.** Il ne servait qu'à arbitrer un conflit lié au jeu, désormais hors périmètre.
- **Aucun critère de sélection du compositeur n'est imposé par le design.** Le choix redevient une décision technique ordinaire du lot 1.

## Stratégie de construction

> **La coque est à nous. Les applications sont empruntées. Le socle est rejouable.**

| Stratégie | Sur-mesure | Fonctions système | Bible opposable | Risque principal |
| --- | --- | --- | --- | --- |
| Assemblage thématisé de composants existants | Faible | À assembler | Non | Plafond atteint vite ; c'est l'état actuel qu'on veut quitter |
| **Coque maison sur socle existant** | **Élevé** | **À construire** | **Oui** | **Volume de travail** |
| Environnement de bureau complet recoloré | Moyen | Offert | Partiellement | Bras de fer permanent contre l'identité héritée |

La deuxième est retenue. Le compositeur reste un logiciel tiers ; toute la coque — barre, lanceur, overlays, réglages, verrouillage, panneau de thème — est écrite par nous, au-dessus de `tokens.toml`. La bible devient opposable ligne par ligne, ce qu'aucune des deux autres stratégies ne permet.

### La règle d'emprunt

Le projet est personnel, sans vocation publique ni commerciale. L'emprunt à des projets libres existants est encouragé partout où il accélère.

> **On emprunte du code, ****o****n**** s'****inspire**** du design.**

Ce qu'on prend chez un tiers, c'est de la mécanique : comment dialoguer avec le gestionnaire de réseau, comment dessiner une barre, comment structurer un démon de thème. Ce qu'on ne prend jamais, ce sont ses valeurs — ses rayons, ses durées, ses accents.

**Test d'emprunt :** si le code repris contient une couleur, une durée ou une dimension écrite en dur, elle est remplacée par un token avant intégration. Sans exception. C'est l'annexe A de la bible appliquée au code d'autrui.

### La frontière avec la suite applicative

L'empilement de la famille dominante se lit en quatre couches. On monte jusqu'aux applications incluses, et on s'arrête là.

| Couche | Contenu | Statut |
| --- | --- | --- |
| Bureau intégré | Barre, gestionnaire de fenêtres, réglages système, effets | **Écarté** — c'est la stratégie 3 refusée |
| Applications | Fichiers, terminal, éditeur, archives, visionneuses, capture, calculatrice | **Repris tel quel**, thématisé au palier B |
| Bibliothèques de la famille | Dépendances des applications | Repris, sans conséquence |
| Boîte à outils | Socle de tout ce qui précède | Repris, sans conséquence |

La boîte à outils et le projet de bureau ne sont pas deux options concurrentes : l'une est la bibliothèque, l'autre est ce qui est construit dessus. Prendre une application, c'est prendre la boîte à outils avec.

**Conséquence directe :** l'application de réglages appartient au bureau, pas aux applications. Elle est donc écartée avec lui, et une bonne moitié de ses panneaux serait de toute façon inerte ou trompeuse sur notre coque. L'écran de réglages est écrit par nous et devient un livrable de la 1.0.

## Carte des chantiers

Huit chantiers. Six dans la 1.0.

| # | Chantier | Périmètre | 1.0 |
| --- | --- | --- | --- |
| A | Socle et assemblage | Distribution de base, procédure d'installation rejouable, paquets, mises à jour, services système | Oui |
| B | Coque | Tout ce qui est écrit par nous : fenêtrage, barre, overlays, écrans système, contrôle des fonctions | Oui |
| C | Chaîne de thème | Sources de vérité, générateurs, extraction de teinte, rechargement à chaud | Oui, largement fait |
| D | Assets | Icônes, fond d'écran | Oui |
| E | Suite applicative | Curation, thématisation, cibles faites main | Oui |
| F | Identité et voix | Nom, catalogue de messages, écrans d'identité | Oui |
| G | Fonctions système | Dissous — voir ci-dessous | Réparti |
| H | Flotte | Provisionnement multi-machines | Non — 1.1 |

### La dissolution du chantier G

C'était le trou noir apparent du projet, et il n'existe pas. Il confondait deux problèmes de nature et de coût très différents.

- **Le service** — que le Wi-Fi se connecte, que le son sorte, que la veille se réveille. Ce n'est pas du produit. C'est offert par la distribution de base et remonte au chantier A.
- **Le contrôle** — l'indicateur de réseau dans la barre, le sélecteur de sortie audio, la bascule Bluetooth, l'agencement des écrans. C'est de l'interface, c'est spécifié par la bible, et ça descend dans le chantier B.

« Faire marcher le Bluetooth » est un problème résolu depuis quinze ans. « Dessiner le sélecteur Bluetooth » est notre travail. Les confondre faisait paraître le projet deux fois plus gros qu'il n'est.

### L'état du chantier C

Les sources de vérité et leurs générateurs sont écrits et testés. Ce qui reste n'est pas de la conception, c'est du branchement — connecter les cibles générées à des logiciels réels, et vérifier le rechargement à chaud sur une session vivante. Lots 2 et 4.

## Anatomie de la coque

Inventaire de ce que le chantier B recouvre. Chaque ligne vient soit d'une spécification de la bible, soit de la moitié « contrôle » de l'ancien chantier G.

Trois natures, qui ne se traitent pas de la même façon. Une ligne qui en réunit deux est dite mixte, quatrième ligne du tableau : chacune de ses parties suit l'exigence de sa nature.

| Nature | Ce que c'est | Exigence |
| --- | --- | --- |
| **Écrit** | Se conçoit, puis se code | La définition de terminé entière |
| **Configuré** | Se choisit, puis se règle | La thématisation seulement |
| **Offert** | Se vérifie | Aucune conception |
| **Mixte** | Réunit deux natures, par exemple un réglage et une partie écrite | Celle de chaque partie |
|  |  |  |

### Fenêtrage

| Élément | Nature |
| --- | --- |
| Compositeur, couche 1, tuilage, gouttières, fenêtre active | Configuré |
| Couche 2 — flottant applicatif, plein écran | Configuré |
| Bureaux virtuels | Configuré |
| Agencement multi-écran | Configuré + écrit pour l'interface |
| Masquage des décorations côté serveur | Configuré |

### Barre système — tout écrit

Structure et disposition à 32 px avec sheen et liseré sans ombre, horloge, indicateur de bureaux virtuels, indicateurs de réseau, audio, énergie et Bluetooth, zone d'état des applications tierces.

### Overlays d'attention — tout écrit

Voile, flou par instantané, transition `overlay`, un seul à la fois : lanceur, sélecteur de fenêtres, sélecteur de bureaux, menu de déconnexion, verrouillage.

### Overlays contextuels — tout écrit

Ni voile ni flou, ombre seule, peuvent coexister : popovers des indicateurs, serveur de notifications, menu contextuel du bureau, infobulles.

### Écrans système

Le chapitre que l'annexe C de la bible signale comme non écrit. Il devient un livrable.

| Élément | Nature |
| --- | --- |
| Écran de connexion | Configuré + écrit pour le thème |
| Amorçage silencieux | Configuré |
| Écran de réglages — grandit panneau par panneau | Écrit |
| Panneau de thème — teinte, chroma, fond d'écran, rétablir | Écrit |
| Fenêtre « À propos » | Écrit |

### Contrôle des fonctions système

Service offert, interface écrite, pour les six premières lignes.

| Élément | Nature |
| --- | --- |
| Réseau — Wi-Fi, connexion, VPN | Offert + écrit |
| Audio — volume, sorties, mixage par application | Offert + écrit |
| Énergie — batterie, veille, profils | Offert + écrit |
| Bluetooth — appairage, connexion | Offert + écrit |
| Écrans — résolution, agencement, facteur d'échelle | Offert + écrit |
| Volumes amovibles — montage, éjection | Offert + écrit |
| Luminosité, capture d'écran, presse-papiers | Écrit |
| Impression | Offert + configuré — **seule exception tolérée à un outil tiers visible** |

L'impression est la seule ligne où un outil tiers non thématisé est assumé visible. Écrire une interface d'impression pour une machine personnelle est un très mauvais investissement, et c'est un écran vu deux fois par mois.

### Services transverses

Invisibles, jamais présents dans une capture d'écran, et bloquants. C'est la catégorie qui fait couler les projets de ce type, parce que personne ne la met au backlog.

| Élément | Nature | Sans lui |
| --- | --- | --- |
| Portails de bureau — partage d'écran, sélecteur de fichiers, apparence | Configuré | Pas de partage d'écran en visioconférence |
| Agent d'authentification | Écrit | Aucune élévation de privilèges depuis l'interface |
| Trousseau de secrets | Configuré | Ressaisie permanente des mots de passe |
| Raccourcis clavier globaux | Configuré + écrit | Le clavier n'est plus un chemin complet |
| Démon de thème — rechargement à chaud, fond d'écran | Écrit | Le panneau de thème n'a aucun effet |

## Séquencement

### Les deux règles d'ordre

**Chaque lot laisse la machine en état de servir le soir même.** On empile des couches fonctionnelles complètes ; on ne mène pas les chantiers en parallèle pour ne les faire converger qu'à la fin.

**La coque naît thématisée.** Nos composants consomment les tokens dès leur première ligne. Il n'existe pas de phase de mise en beauté pour ce qui est écrit par nous. Le lot 4 ne porte que sur ce qu'on n'écrit pas — applications tierces, icônes, fond d'écran.

> **La beauté n'est pas une phase finale, c'est une condition d'acceptation de chaque lot.**

### Les cinq lots

| Lot | Nom | État de la machine à la sortie |
| --- | --- | --- |
| 1 | Socle amorçable | Spartiate, utilisable. DuneI se développe désormais depuis DuneI |
| 2 | Coque vitale | Habitable au quotidien, belle par construction |
| 3 | La bascule | **Machine principale.** La version bricolée est abandonnée |
| 4 | Accord visuel | Cohérente de bout en bout, bible opposable partout |
| 5 | Écrans système et voix | **1.0** |

**Lot 1 — socle amorçable.** Distribution de base installée par une procédure rejouable. Session qui démarre. Compositeur configuré. Tuilage nu, gouttières, fenêtre active. Un terminal. Rien d'autre. C'est le lot le moins gratifiant et le plus structurant : à sa sortie, le développement quitte la machine bricolée.

**Lot 2 — coque vitale.** Barre système et ses quatre indicateurs. Lanceur. Serveur de notifications. Verrouillage. Agent d'authentification. Démon de thème. Raccourcis globaux. Sélecteurs de fenêtres et de bureaux. La coque est belle dès ce lot, parce qu'elle est écrite au-dessus des tokens.

**Lot 3 — la bascule.** Navigateur. Portails et partage d'écran. Suite applicative. Périphériques et volumes amovibles. Impression. Éditeur. Visioconférence et messagerie. À la sortie, les trois usages irréprochables sont couverts.

**Lot 4 — accord visuel.** Thématisation Qt, GTK 3 et GTK 4 branchée sur des logiciels réels. Premier lot d'icônes et chaîne d'héritage. Fond d'écran original. Panneau de thème. Extraction de teinte. Thème du navigateur. Coloration syntaxique.

**Lot 5 — écrans système et voix.** L'écran de réglages se remplit panneau par panneau. Écran de connexion. Amorçage silencieux. Fenêtre « À propos ». Catalogue de messages. Correction de la dette documentaire. Recette visuelle complète.

## Backlog — lots 1 à 3

Chaque élément porte un chantier, un lot et une nature. Le chantier dit qui fait quoi, le lot dit quand, la nature dit comment le traiter.

### Lot 1 — socle amorçable

| Réf | Ch. | Nature | Élément |
| --- | --- | --- | --- |
| L1-01 | A | Configuré | Choisir la distribution de base selon les critères du carnet — **tranché : Arch Linux** |
| L1-02 | A | Écrit | Rédiger la procédure d'installation rejouable — **fait (D59)** : deux phases, `archinstall` avec `setup/archinstall.json` (ni disque ni secret), puis `make paquets`, Claude Code par son installateur et `make install` ; `paquets.toml`, source unique des paquets, et `paquets.py`, qui vérifie tout avant d'agir et ne propose aucun retrait sur une détection incomplète ; machine virtuelle de recette `setup/vm.sh` (UEFI, TPM2 simulé) ; recette en machine virtuelle validée par Nicolas, chiffrement non exercé (L1-25) |
| L1-03 | A | Configuré | Partitionnement, système de fichiers, chiffrement du disque — **fait (D53, D54, D76)** : ESP de 1 Go, `ext4` sans `/home` séparé ni instantanés, `zram` seul ; cible du chiffrement fixée (LUKS2, TPM2 et PIN, aucune liaison à l'état d'amorçage) ; procédure répétée en machine virtuelle, puis racine de `caladan` chiffrée par sa réinstallation (L1-25) |
| L1-04 | A | Configuré | Amorçage et gestionnaire de démarrage — **fait (D55)** : existant ratifié, systemd-boot, images unifiées par `mkinitcpio`, `linux` et `linux-lts`, microcode détecté ; `sd-encrypt` posé par `make chiffrement` (L1-25, D70) |
| L1-05 | A | Configuré | Gestion des paquets et politique de mise à jour — **fait (D56, D57)** : dépôts officiels seuls, `chaotic-aur` retiré, AUR par exception écrite ; `dunei-maj` (actualités par `sudo informant read`, `pacman -Syu`, `.pacnew`, avis de redémarrage) ; préchargement quotidien par `checkupdates -d`, abstention sur connexion mesurée ; cache borné à trois versions ; recette du 2026-10-16 : 89 paquets explicites ramenés à 70 |
| L1-06 | A | Configuré | Pilotes graphiques et accélération matérielle — **fait (D58)** : pilotes et microcode choisis par la détection du matériel (`materiel.*`), `mesa` dans `session`, plus aucun pilote X ; pilotes Intel, `nouveau` et X retirés de `caladan`, session, son de Firefox et XWayland vérifiés |
| L1-07 | A | Offert | Service réseau — vérification — **fait (D40)** : NetworkManager et `wpa_supplicant` conservés ; `wireless-regdb` installé, sans effet sur la carte *self-managed* de `caladan` ; connexion au démarrage, reconnexion après coupure et touche mode avion vérifiées |
| L1-08 | A | Offert | Service audio — vérification — **fait (D38)** : son, micro et haut-parleurs vérifiés ; `alsa-utils` installé, dont `alsactl` exécute l'initialisation UCM qui rattache la diode de sourdine au micro numérique : elle suit toute sourdine, F4 garde `wpctl` seul |
| L1-09 | A | Offert | Service d'énergie et de veille — vérification — **fait (D41 à D46), sauf la recette avec écran externe, en attente**, réserve de la sortie du lot 1 (D78) : `hypridle` et `hyprlock` installés ; échelle d'inactivité à quatre paliers, deux jeux de délais, dans `energie.toml` (`make energie`) ; verrouillage avant toute veille ; couvercle et bouton marche confiés à logind, l'écran interne à `couvercle.lua` ; premier fichier système déployé par `make install` ; rétroéclairage du clavier éteint à l'inactivité (pendant la veille, le pilote `thinkpad_acpi` l'éteint à la mise en veille, `kbdlight_suspend` / `led_classdev_suspend` ; constat visuel à l'écran en attente) ; décharge en veille mesurée à 0,42 % par heure ; garde du bouton marche au réveil (D99) : `dunei-garde-reveil.service`, tiré par `sleep.target`, bloque `handle-power-key` environ 10 s après chaque reprise, contre l'appui fantôme qui rendormait la machine ; double appui du bouton marche pendant la session (D106) : `dunei-bouton-marche.service` bloque `handle-power-key` le temps de la session et Hyprland met en veille sur deux appuis à 0,4 s au plus (D120), l'appui fantôme pouvant survenir plusieurs minutes après le réveil (validation à l'écran en attente). **Recette avec écran externe, 18 décembre 2026** : capot fermé, l'écran interne s'éteint sans veille et revient à la réouverture ; la veille et le réveil passent écran branché, l'écran externe revenant après quelques secondes de son propre fait ; le rétroéclairage du clavier s'éteint pendant la veille, constat validé par Nicolas. Deux défauts relevés : la coque plantait à chaque écran ajouté, corrigé (D388) ; les bureaux de l'écran interne passent derrière celui de l'écran externe, et Nicolas veut reprendre le fonctionnement à deux écrans (L2-101), qui reprendra ce cas |
| L1-10 | A | Configuré | Gestionnaire de session et démarrage automatique — **fait (D49 à D51)** : greetd et tuigreet remplacent SDDM (`dunei.toml`, surcharge de `greetd.service`) ; connexion automatique une fois par démarrage, écran de connexion après une sortie, menu limité à DuneI ; liste blanche du démarrage de session dans `session.toml` (autostart XDG masqué, `nm-applet` et `hypridle` seuls) ; session verrouillée dès son ouverture, en échec fermé (mode `verrou-initial`, `dunei-verrou-initial`), fond uni `surface-base` ; session lancée par uwsm, dépendance de L1-09 satisfaite. Recette du 2026-10-16 passée, démarrage de 18,3 s contre 18,9 s |
| L1-11 | B | Configuré | Choisir le compositeur selon les besoins de la bible — **tranché : Hyprland 0.56, configuration Lua** |
| L1-12 | B | Configuré | Tuilage — couche 1, gouttière 8 px, rayon 12 — **fait (D28)** : dwindle, placement au pointeur, découpes figées |
| L1-13 | B | Configuré | Fenêtre active ; inactive → modificateur de conteneur — **fait (D29)** : aucune bordure ; le repère de la fenêtre active revient à L2-03 |
| L1-14 | B | Configuré | Masquage des décorations côté serveur — **fait (D31)** : Hyprland ne dessine aucune barre de titre ; `QT_WAYLAND_DISABLE_WINDOWDECORATION` |
| L1-15 | B | Configuré | Couche 2 — flottant applicatif et plein écran — **fait (D30, D31)** : ombre des flottantes 16/4/2, plein écran sans coins ni ombre |
| L1-16 | B | Configuré | Bureaux virtuels et raccourcis — **fait (D33 à D37)** : table de données contrôlée (`donnees/raccourcis.lua`), applications par rôle, grammaire des modificateurs, bureau spécial `accueil`, Compose sur AltGr, touches réservées ; une fenêtre agrandie garde ses coins, `plein-ecran-nu` ne vise que le plein écran (D31, suite) |
| L1-17 | B | Configuré | Multi-écran de base et facteur d'échelle — **fait (D24 à D27)** : fragment `machines/<nom-d-hôte>.lua` lu depuis `/etc/hostname`, écrans inconnus étendus à droite, échelle 1,25 sur `caladan` |
| L1-18 | E | Configuré | Terminal — installation minimale — **fait (D52)** : kitty conservé après repérage (foot écarté), `config/kitty/kitty.conf` lié par `make install` (police canonique, intégration du shell, aucune couleur avant le lot 4) ; rôle en instance unique (`kitty -1`) ; `less` et `man-db` installés |
| L1-19 | C | Écrit | Polices et indirection de noms — **fait (D22, D23)** : `fonts.conf` généré depuis `tokens.toml`, déployé dans `fontconfig/conf.d`, vérifié par `fc-match` ; graisse d'accentuation 550 |
| L1-20 | C | Écrit | Chaîne de repli des polices — **fait (D23)** : latin, CJK japonais, emoji, symboles |
| L1-21 | C | Configuré | Brancher la génération dans la chaîne de construction — **fait (D77)** : la génération y était déjà (`make install` régénère avant de déployer) ; `make generes` refuse un `generated/` différent des sources ou un fichier hors de git ; crochet `pre-commit` posé par `make install` (`core.hooksPath`) ; contrôle GitHub `controle` (`make check` dans un conteneur Arch) exigé sur `main` par une règle versionnée ; contournement réservé à Nicolas, refusé à Claude par ses réglages |
| L1-22 | C | Écrit | Mettre `generate_tokens.py` et `extract_hue.py` en conformité avec la bible — écarts consignés au journal — **fait (D11)** |
| L1-23 | C | Écrit | Concevoir et écrire `motion.toml` et `generate_motion.py` — **fait (D14 à D20)** : paquet `dunei_motion/`, cibles Lua et JSON, contrôles bloquants, `make motion` |
| L1-24 | C | Écrit | Cible Hyprland en Lua pour les deux générateurs — **fait** : `hyprland-tokens.lua` et `motion.lua`, branchés dans la session par le point d'entrée `config/hypr/hyprland.lua` et `make install` (D21) |
| L1-25 | A | Configuré | Chiffrement de `caladan` (écart de L1-03, D53) par **réinstallation complète selon la procédure** (D61) — **fait (D66 à D74, D76)** : services système par liste blanche (`services.toml`), pare-feu allumé par `make install` ; `PATH` posé par `/etc/profile.d/dunei-bin.sh` ; `tpm2-tss` et `python` déclarés ; `make chiffrement`, une étape par passage déduite du disque, deux redémarrages : amorçage `systemd` (`sd-vconsole`, `sd-encrypt`, *discards* permis) possédé par la seule commande, image d'origine gardée au menu, puis clé de secours rangée dans Bitwarden et retapée, puis puce TPM2 avec phrase liée à aucun état d'amorçage, éprouvée par son jeton avant le retrait de la phrase d'`archinstall` ; `make phrase` pour réaligner la phrase sur le mot de passe de session ; procédure répétée de l'ISO à la session dans la machine virtuelle de recette le 2026-10-18, qui a fait corriger le carnet (`loadkeys uk` avant `archinstall`, racine à cocher au chiffrement) et `make phrase` (systemd 262 remplace seul la puce) ; `caladan` réinstallé selon le carnet le 2026-10-19 et recetté : puce et phrase, clé de secours, aucune unité en échec ; mise à jour du noyau et `make phrase` non éprouvées sur la machine, couvertes en machine virtuelle |
| L1-26 | A | Écrit | Outillage de développement par IA — **fait (D61 à D65)** : `atelier.toml` ; rtk épinglé (1.0.1), téléchargé et vérifié contre deux sommes `sha256` ; dépôt privé `JuNeI23/dunei-atelier` cloné dans `~/dunei-atelier` et relié par `make install` (réglages et instructions de Claude Code, réglages de rtk, mémoire de Claude par `autoMemoryDirectory`, identité git par inclusion) ; plugins installés depuis `enabledPlugins`, leur marché déclaré par `extraKnownMarketplaces` ; changements non envoyés signalés par `make install` et `dunei-maj` ; recette sur `caladan` et en machine virtuelle ; Codex ajouté comme second agent, hors du développement de DuneI (D119) : paquet `openai-codex`, instructions `~/.codex/AGENTS.md` et crochet rtk `~/.codex/hooks.json` reliés depuis l'atelier |
| L1-27 | A | Configuré | Mise à jour du BIOS et du contrôleur embarqué de `caladan` — **à faire, sur décision de Nicolas** : BIOS en 1.25 (2022), EC en 1.22 ; versions bien plus récentes proposées, sans correctif connu des appuis fantômes du bouton marche (D120). Repérage de la version et du chemin (fwupd ou Lenovo) avant tout geste : une partie du passage est irréversible, le retour en arrière étant interdit après la 1.40 |

### Lot 2 — coque vitale

| Réf | Ch. | Nature | Élément |
| --- | --- | --- | --- |
| L2-01 | B | Écrit | Bibliothèque de composants — les primitives de l'annexe E ; écrite en QML sur Quickshell, preuve par la maquette `proto/ilot` (D80) — **fait (D82)** : module `coque/Composants`, sept primitives sur `QtQuick.Templates`, contrôles de couche 1 et compléments à la manière de macOS (radio, jauge, pastilles de fenêtre, compteur, menu déroulant, infobulle, recherche, indicateur d'activité, section dépliable, bascule à glyphe), rôle `controlRaised` pour les contrôles posés sur E3, overlays des deux familles chargés à la demande ; planche à deux onglets validée à l'écran en cinq passes |
| L2-02 | B | Écrit | Les six états composables, dans l'ordre fixe — **fait (D82)** : composés par `Etat` dans les combinaisons précalculées de `Theme.stateColors`, animés au ressort `transitions.state.in`, retour au repos compris ; anneau réservé au clavier (`visualFocus`), contour intérieur sur les rangées, un seul arrêt de tabulation par liste et par barre d'onglets |
| L2-03 | B | Écrit | Modificateur `inactive` — chroma à zéro, contenu intact — seul repère de la fenêtre active (D29) — **fait (D82)** : `dnInactive` hérité par remontée des parents, réactif au reparentage ; accents en `activeMuted`, anneau en `focus.colorMuted`, contenu ni terni ni estompé |
| L2-04 | B | Écrit | Modèle d'élévation E0 à E3 — sheen, liseré, ombre — **fait (D85, D87, D88)** : matière peinte par un shader unique (`Materiau.qml`, `materiau.frag`, `.qsb` versionné dans `generated/` par `make shaders`), ombres par `RectangularShadow` (`OmbreElevation.qml`) ; verre dépoli le jour (0,85 en E2, 0,88 en E3), opaque la nuit, flouté par des règles de calque Hyprland générées (`generated/hyprland-layers.lua`, namespaces `dunei-barre` et `dunei-attention`, `ignore_alpha` 0,6) ; champ creusé par une ombre interne, clair le jour ; overlays à un écart sous leur ancre, sans retournement vertical, serrés dans l'écran par la coque ; menus sans contour de focus, rangées transparentes au repos ; texte de la coque en niveaux de gris ; banc d'essai du verre `coque/outils/verre/`, gardé après L2-08 |
| L2-05 | B | Écrit | Dithering par bruit sur tout dégradé de sheen — **fait (D85)** : bruit IGN indexé sur `gl_FragCoord`, ajouté avant quantification dans le shader du matériau |
| L2-06 | B | Écrit | Vocabulaire de mouvement — sept transitions, interruptibles — **fait pour les popovers de la barre (D110 à D116)** : cadre de verre unique qui naît sous l'icône et passe d'un popover à l'autre, ressort `overlay` retouché, table `[popover]` ; **le reste passe à L2-58** (menus, listes déroulantes, infobulles, chevron de section dépliable), fait depuis (D352) ; recette du mode réduit validée à l'écran le 4 novembre 2026 (D115), recette finale faite avec celles de L2-58 et L2-59, validées le 6 décembre 2026 |
| L2-07 | B | Écrit | Mode mouvement réduit — **fait (D115)** : préférence unique `mouvement.json`, commande `dunei-mouvement`, suivie à chaud par la coque et par Hyprland ; recette validée à l'écran par Nicolas le 4 novembre 2026 |
| L2-08 | B | Écrit | Barre système — structure, 32 px, couleur franche du thème — **fait (D89 à D92, D94, D95)** : barre transparente sans fond ni couleur franche, 28 px (ramenée de 32 à la recette), texte sur bureau choisi d'après `bureau.json`, survol et appui sans capsule, neuf indicateurs (logo, horloge, notifications, batterie, jour/nuit, Wi-Fi, VPN, Bluetooth, paramètres), coque de session `dunei-coque.service` ; recette validée à l'écran le 2026-10-26, **VPN non couvert, à éprouver quand un VPN existera** ; masque de saisie calculé rangée par rangée, pour suivre l'interrupteur jour/nuit quand le Wi-Fi apparaît à sa droite, et survol réservé aux éléments cliquables (D100) ; la surveillance résidente de `Relance` meurt avec sa coque (`setpriv --pdeathsig`, D278), après 1 610 `nmcli monitor` orphelins qui figeaient la machine |
| L2-09 | B | Écrit | Barre système — horloge, chiffres tabulaires — **fait (D95)** : « lun. 26 oct. 14:32 » en français, chiffres tabulaires par `Theme.police(echelon, moyen, tabulaire)`, précision à la minute |
| L2-10 | B | Écrit | Barre système — indicateur de bureaux virtuels — **fait (D96, D97)** : déplacé dans la presqu'île (D93, L2-46), quatre points identiques et pilule d'accent discret sur le bureau courant |
| L2-11 | B | Écrit | Indicateur réseau et son popover ; le sort de `nm-applet`, qui passait par `session.toml` et son unité `nm-applet.service` (L1-10, D50), est décidé : il est remplacé et retiré (D40) — **fait (D103 à D105), fusionné le 2 novembre 2026 (PR #42)** : popover D5 (288 px, verre de E3, réseau joint dans l'en-tête, mot de passe sans plaque, actions en texte seul, icône de la barre pleine tant qu'il est ouvert) ; fenêtre Réseau D4 en trois onglets (Wi-Fi, Filaire, VPN), cartes de réglages et sous-page par profil, validée à l'écran le 2026-11-01 ; **VPN minimal** (liste et interrupteur), le reste en L2-51 ; `nm-applet` retiré (sa ligne de `session.toml` passe en `retires`, son unité est supprimée) ; `nm-connection-editor` reste le recours |
| L2-12 | B | Écrit | Indicateur audio et son popover — volume, sorties ; niveau du micro numérique, qui sature à 100 % (relevé du 2026-10-15, D38) | — **fait, fusionné le 2026-11-08 (PR #52, D138 à D144)** : singleton `EtatAudio` sur le module PipeWire de Quickshell (D138), indicateur `Barre/Audio` aux seuils 33 et 66, popover du son (volume, micro, sorties et entrées, « Réglages du son… » affiché mais inactif), presqu'île-jauge au ressort continu avec glissements et jointures de l'encoche (D139), rétablissement du son par F1 ou l'icône seulement et message « Son actif » (D140), ouverture par toute source de changement avec garde de liaison et silence du popover (D141), annonce des changements de sortie et de micro avec fusion de 150 ms, bascule du Bose laissée à WirePlumber (D142), arbitre des modules (D143), jauge à icône cliquable, rangée active sans coche, contrat `disque` (D144) ; recette 1 validée à l'écran par Nicolas le 2026-11-08 ; reste à éprouver avant fusion : lisibilité de « Son actif » de jour à bas volume, et silence de la presqu'île au réveil de veille. — **hérite du popover hébergé** (L2-06) : `heberge: true`, `fonduContenu`, `fonduDisque` et `reinitialiser()` sur la racine du contenu, déclaré dans `popovers` de la barre
| L2-13 | B | Écrit | Indicateur d'énergie et son popover — **fait (D145 à D148), recette validée à l'écran par Nicolas le 2026-11-08** : batterie de la barre cliquable ; popover hébergé avec le pourcentage suivi du temps restant ou du temps jusqu'au plein, et le choix du profil d'énergie (Économie, Équilibré, Performance) par `PowerProfiles` de Quickshell, sans bascule automatique (D145) ; alerte de la presqu'île à 20 % (« Batterie faible », `warning`) et à 5 % (« Branchez le chargeur », `error`), seuils dans `energie.toml`, retenue derrière la galerie et le plein écran, priorité entre galerie et volume (D146) ; appareil lu dans `UPower.devices`, pourcentage en fraction, seuils sous `Theme.dir` (D147) ; segments déclarés et fond partant de la transparence dans les contrôles segmentés (D148). L'idée de D117 (couper les animations en `power-saver`) est écartée par Nicolas |
| L2-14 | B | Écrit | Indicateur Bluetooth et son popover — **fait (D107, D108), recette validée à l'écran le 2026-11-03** : popover copié du popover réseau, bascule de la radio, « Mes appareils » (connecter, déconnecter, oublier par le chevron), « Appareils à proximité » (recherche, appairage sans code, confiance puis connexion), appareils anonymes masqués, préfixe « LE- » masqué, voisins à hauteur fixe ; appairage par `dunei-bluetooth-appairer` (agent `NoInputNoOutput`, transport `bredr` pour l'audio, profil audio attendu) ; « Connecté » exige la sortie PipeWire d'un appareil audio ; popovers de la barre exclusifs et fermés 1,5 s après le départ de la souris |
| L2-15 | B | Fait | Zone d'état des applications tierces — **fait, recette validée par Nicolas le 3 décembre 2026 (D306 à D314)** : la coque tient le veilleur StatusNotifierItem par `Quickshell.Services.SystemTray` (D306) ; la rangée des icônes tierces ouvre la partie droite de la barre, séparée de la cloche par un filet de 1 × 14 px à 35 %, l'icône intacte à 82 % d'opacité au repos avec une ombre légère par le jeton `tierce`, l'attention en boule de la cloche (D309, D310) ; un clic gauche ou droit ouvre toujours le menu, Steam refusant `Activate` (D308), rendu par la coque dans un popover DuneI aux lignes de 28 px et à la plaque d'accent de la `Liste`, ses sous-menus en pile (D307, D311) ; un `PopoverZone` par icône porté par le délégué de la rangée, `CadrePopovers` à `ListModel` synchronisé dont le cadre suit une ancre déplacée (D312) ; essais sur un bus de session privé face à un élément SNI factice (D313) ; Steam, Bitwarden et `multilib` installés pour la recette (D314). Fiche : `docs/superpowers/specs/2026-12-03-zone-etat-design.md` ; plan : `docs/superpowers/plans/2026-12-03-zone-etat.md`. Suites différées : L2-89 |
| L2-16 | B | Fait | Lanceur — **fait (D190 à D196)** : `SUPER + R` ouvre le lanceur de la coque, overlay d'attention à voile et clavier exclusif ; accueil (« Fréquentes », « Suggestions »), liste et aperçu à scission, fenêtres ouvertes comme actions, commandes DuneI, calculs et conversions par `qalc`, « Nouvelle fenêtre » pour toute application ; wofi est désinstallé |
| L2-17 | B | Fait | Sélecteur de fenêtres — vignettes en neutre pur — **fait (D200 à D202)** : `SUPER + Tab` ouvre un geste tenu dans la coque (clavier exclusif, relâchement de SUPER vu par le calque), chaque Tab avance par un raccourci global de Quickshell (`dunei:selecteur`, médiane 6 ms), `Maj + Tab` recule, le relâchement amène la fenêtre après le retrait du calque, Échap et le clic sur le voile annulent ; un tap bref ramène à la fenêtre précédente sans rien montrer (délai `delays.selecteur` de 150 ms, calque invisible jusque-là) ; vignettes figées des bureaux 1 à 4, de la plus récente à la plus ancienne, en neutre pur limité à l'image, plaque d'accent plate sous la vignette choisie, défilement au-delà de l'écran ; `SUPER + SHIFT + Tab` non lié ; vignette partagée avec le lanceur (`VignetteFenetre`) ; dettes en L2-79 |
| L2-18 | B | Retiré | Sélecteur de bureaux — **retiré (D203)** : Nicolas n'en veut pas ; `SUPER + 1…4` reste la seule façon de changer de bureau |
| L2-19 | B | Écrit | Notifications — couleurs sémantiques invariantes ; référence visuelle : `~/dunei-atelier/inspiration/Shoddyconfection962/notifications.jpg`. Consigne de Nicolas : en haut à droite, classique et bien dessinée ; la notification ne naît pas de l'îlot (conception de L2-01, § 2) — **fait (D162)** : la coque est le serveur `org.freedesktop.Notifications`, dunst est retiré ; module `coque/Notifications/`, cartes de verre e3 empilées en haut à droite, plafond de cinq, remplacement par étiquette de pile, plein écran qui retient les cartes ; recette à l'écran validée le 2026-11-13 ; cloche de la barre simplifiée, suite en L2-67 |
| L2-20 | B | Retiré | Menu contextuel du bureau — **retiré (D331)** : Nicolas n'attend rien d'un clic droit sur le bureau, toutes les actions qu'il aurait réunies passant déjà par le clavier ; le calque du fond garde son masque vide et ne prend aucun clic |
| L2-21 | B | Retiré | Infobulles — **retiré (D315)** : Nicolas ne s'est jamais trouvé devant un élément de DuneI sans savoir ce qu'il fait ; le composant `Infobulle` reste, avec ses quatre emplois actuels, et aucune infobulle n'est déployée ailleurs |
| L2-22 | B | Écrit | Verrouillage — registre de spectacle ; `SUPER + L` est déjà lié à `loginctl lock-session` (L1-09, D41) ; le verrouilleur provisoire, `hyprlock`, ne se nomme qu'à un endroit, `verrouilleur` dans `energie.toml`, et c'est le seul point à remplacer ; l'esthétique du verrouillage reste ouverte, Nicolas acceptant d'y investir de la ressource machine — **fait (D236 à D240, voie B), recetté et validé à l'écran le 28 novembre 2026** : la coque verrouille elle-même (`WlSessionLock`, `PamContext` sur la pile de `hyprlock`), un seul dessinateur de la chute à la remontée ; `hyprlock` n'est plus qu'un secours ; lanceur `dunei-verrou` (seul nommé par `verrouilleur`) qui commande la coque et garde le verrou, reprise derrière le bloc et le rideau, `Restart=always` ; champ caché, sans pastille ni nom, média sous la date ; horloge en Fraunces (D239) et échec en points rouges sans message (D240) ; l'empreinte suit en L2-37 |
| L2-23 | B | Fait | Menu de déconnexion — action destructrice en `error` (D204 à D210) : overlay d'attention sans plaque (socle `Scene`), cinq boutons en verre (`VignetteVerre`), celui sous le curseur agrandi de 1,15 et teinté d'accent, les autres gris, armé en `error` avec « Confirmer » ; double appui pour Quitter Hyprland, Redémarrer et Éteindre ; ouvert par le logo et `SUPER + Échap`, `SUPER + ALT + M` gardé en secours ; le lanceur l'ouvre armé. Recette validée à l'écran par Nicolas le 23 novembre ; elle a corrigé le masque de saisie de la barre (logo et engrenage des Réglages) et renommé « Déconnexion » en « Quitter Hyprland » (D210) |
| L2-24 | B | Fait | Agent d'authentification — **fait (D222 à D225), recette validée par Nicolas le 2026-11-24** : agent polkit de la coque (module `Autorisation`), démarré avec `dunei-coque` et non par `session.toml` ; île à la forme de la presqu'île, garde de frappe, essais restants lus dans `faillock` ; règle PAM propre à polkit, pour qu'une annulation ne compte pas comme un échec ; cinq essais au lieu de trois |
| L2-25 | B | Configuré | Trousseau de secrets — **fait (D251 à D260), recette validée à l'écran par Nicolas le 29 novembre 2026** : `gnome-keyring` (Secret Service), dont les invites passent par un pont (`dunei-trousseau-prompter`, D-Bus brut, JSON sur stdio) jusqu'à l'îlot d'autorisation (titres « Ouvrir le trousseau », « Créer le trousseau », « Ouvrir la clé » ; bouton « Créer » à la création) ; « login » se crée au premier verrou suivi d'un déverrouillage au mot de passe (`pam_gnome_keyring` dans la pile `hyprlock`, démon démarré par sa `.socket` à `make install`) ; une demande polkit passe devant celle du trousseau ; agent SSH (`gcr-ssh-agent.socket`), aide `git` `libsecret`, drapeaux Electron ; `gh` migré par `gh auth login` ; limites : mot de passe de session changé non suivi, fenêtre GTK de `gcr-prompter` si la coque ne tourne pas ou n'a pas encore lancé le pont ; prochaine étape : L2-26 |
| L2-26 | B | Écrit | Démon de thème — rechargement à chaud — **fait (D261 à D270), recette et forme de la proposition validées à l'écran par Nicolas le 30 novembre 2026** : `dunei-theme.path` lance le service `oneshot` `dunei-theme-appliquer`, qui régénère les sorties et recharge dans l'ordre Hyprland, GTK3, `color-scheme`, GTK4, KDE, kitty ; chaque fond garde sa teinte, proposée au premier passage dans la presqu'île (coche et croix, `dunei-theme reproposer` pour y revenir) ; 22 teintes sur 72 sont interdites et la teinte extraite se recale sur la plus proche permise ; la coque anime la bascule (révision de D83) ; coque-tokens.json et hyprland-tokens.lua appartiennent au démon ; latence d'une bascule d'environ 0,5 s ; reste à passer la recette complète (carnet, section L2-26) ; prochaine étape : L2-28 |
| L2-27 | B | Écrit | Application du fond d'écran — **fait (D121 à D123)** : calque `dunei-fond` de la coque (module `Fond`), sans démon ; commande `dunei-fond <image>` ou `--aucun`, dossier `~/Documents/Images/Wallpapers` créé par `make install` ; montée interruptible au ressort `spectacle`, pose sans animation au démarrage ; `bureau.json` porte `image`, et `fond` est calculé sur la bande de la barre (écart à D90). Sans image, le bureau reste l'aplat `surface-base` (D51). Écran externe, écran pivoté et extinction pendant une montée non éprouvés |
| L2-28 | B | Mixte | Raccourcis clavier globaux et leur affichage — **fait (D271 à D277), recette validée à l'écran le 3 décembre 2026**, sauf sur `arrakis-core` : `SUPER + /` (`SUPER + SHIFT + code:60` sur `arrakis-core`) ouvre une encoche de verre au bord bas qui montre les raccourcis lus en direct dans `hyprctl binds -j`, rangés par groupe en quatre colonnes, touches en capuchons ; chaque entrée de la table porte un groupe obligatoire ; la prise du clavier attend la fenêtre active (D274) |
| L2-29 | B | Fait | Contrôle de la luminosité — **fait (D290 à D297), recette validée le 3 décembre 2026** ; une touche tenue ou une rafale (appuis à moins de 300 ms) avance de 10 points au lieu de 5 : les touches de luminosité appellent la coque (`qs -c dunei ipc call luminosite monter`, ou `baisser`), avec un repli `brightnessctl -e2.2 -n2` si elle est absente ; le singleton `EtatLuminosite` écrit par logind (`SetBrightness`, par `busctl`), un seul écrivain à la fois, la dernière valeur l'emportant ; courbe perceptive d'exposant 2,2, plancher affiché « 0 % », grille de 5 ; fondu au ressort `reflow`, changement extérieur (`dunei-attenuer`) adopté sans annonce ; la presqu'île annonce la luminosité avec la jauge du volume (deux icônes, seuil à 50) ; rebond de butée, l'encoche s'élargit de 8 px puis revient, pour la luminosité comme pour le volume, dont la butée est décidée par `dunei-volume` sur la valeur lue avant le réglage ; page « Écran » des Paramètres : jauge de luminosité (`Jauge.iconeCliquable`, D144 soldée) et rétroéclairage du clavier en contrôle segmenté selon son maximum ; pas de popover, la luminosité rejoindra celui du thème (L2-52) |
| L2-30 | B | Fait | Capture d'écran — **fait (D300 à D305), recette validée à l'écran le 3 décembre 2026** : `Print` (zone), `SHIFT + Print` (fenêtre) et `CTRL + Print` (écran) lancent le script `dunei-capture`, qui ouvre le calque de la coque (`coque/Capture/`) ou, sans coque, se replie sur l'écran entier ; l'image figée est rognée en pixels réels par Pillow (D300), copiée dans le presse-papiers et annoncée par une notification à deux actions, dans `~/Documents/Images/Captures` (D301, D302) ; hyprshot quitte `[provisoire]` (D305) |
| L2-31 | B | Fait | Presse-papiers et historique — **hors du lanceur** : il garde son propre raccourci et sa propre surface (fiche du lanceur) — **fait (D282 à D289), recette validée à l'écran le 2026-12-02** : `SUPER + SHIFT + V` ouvre une encoche de verre au bord gauche, centrée en hauteur, qui montre les dix dernières copies (D289), texte et images, la plus récente en tête ; `cliphist` tient l'historique en mémoire (`$XDG_RUNTIME_DIR`, rien sur le disque), porté par le seul script `dunei-presse-papiers` ; deux veilleurs `wl-paste`, le texte écartant les copies qui offrent aussi une image ; Entrée remet la copie choisie comme copie courante sans coller, Suppr l'oublie et, en tête, vide le presse-papiers (garde-fou accepté pour Bitwarden, qui ne marque pas ses copies) |
| L2-32 | B | Fait | Navigation clavier complète, boutons compris — **fait ; recette du 4 décembre 2026 : navigation validée, retours soldés (D327 à D330), fusionné le 4 décembre 2026, PR #94 (D317 à D330)** : une seule marque du curseur (plaque neutre K2, accent en touche sur l'icône, P2), `GroupeClavier` (un arrêt de tabulation, flèches à l'intérieur, boucle de Tab par surface), premier focus d'un popover silencieux à la souris, jauges et bascules marquées par le glyphe à l'accent, `SUPER + Home` vers Paramètres, choix de fenêtre de la capture au clavier (sélection de zone au glisser : exception) ; la barre reste hors du clavier ; à la recette, `GroupeClavier` ne recense plus qu'une fois par tour de boucle (Paramètres ouvert sur Wi-Fi : 11,9 s de blocage ramenées à 0,3 s), Paramètres s'ouvre sur Notifications, la recherche Bluetooth ne part qu'au bouton, la jauge se marque par sa partie remplie à l'accent pressé et le chevron des dépliants passe à l'accent |
| L2-33 | B | Fait | Barre de défilement superposée — 8 px, 12 au survol — **fait (D370 à D372), recette validée à l'écran le 13 décembre 2026, PR #103** : composant `BarreDefilement` à la façon de macOS, invisible au repos, paraît au défilement et s'efface après 800 ms ; barre complète, qu'on saisit, dans Paramètres et le panneau des notifications, sa zone ramenée à la marge libre de l'hôte ; témoin, qui ne prend jamais le pointeur, dans le lanceur, les popovers Réseau et Bluetooth et la barre latérale de Paramètres ; jetons `defilement.*` et `delays.defilement` ; reliquat soldé : les listes de la barre latérale défilent à la molette, par le composant `Molette`, commun avec la page et le panneau des notifications (D373) |
| L2-34 | C | Écrit | Brancher les tokens sur la bibliothèque de composants — **fait (D81)** : `coque-tokens.json` généré (couleurs sRGB, états composés, anneau de focus, matière, tailles), déployé sous `~/.config/dunei/` et surveillé par le module QML `coque/Theme` ; bascule de teinte d'un bloc, ressort de couleur `ColorSpring`, planche de contrôle `coque/outils/planche` (validée à l'écran) |
| L2-35 | B | Écrit | Flou des overlays et de la couche 1 ; ombre de gouttière de la fenêtre active — **fait (D374), recette validée à l'écran le 13 décembre 2026, PR #105** : la fenêtre active, tuile ou flottante, porte l'ombre des fenêtres (portée 16, décalage 4, noir à 36 %), toutes les autres la même ombre noire à 8 % (`window.shadow.inactive_opacity`), passage animé par `fadeShadow` ; la règle `couche-1-sans-ombre` disparaît, le plein écran reste nu ; section `[window.floating_shadow]` renommée `[window.shadow]`. Le flou des tuiles translucides est clos sans code : aucune tuile n'est translucide, et le flou global de Hyprland s'appliquerait d'office à une tuile qui le deviendrait |
| L2-36 | B | Écrit | Localiser le pointeur — **fait (D375), recette validée à l'écran le 14 décembre 2026, PR #107** : Ctrl gauche tenu seul 0,5 s (appui long de Hyprland, `input.repeat_delay` ramené de 600 à 500 ms, la seconde de D35 devenue une demi-seconde) fait partir trois ondes à l'accent autour de la pointe du pointeur, sur l'écran où il se trouve, au ressort `spectacle` (jetons `[pointeur]`) ; halo figé, qui ne suit pas le pointeur ; calque `dunei-pointeur` par écran, posé une fois, que les clics traversent ; un anneau unique fixe en mouvement réduit ; `CTRL + Print` éteint le halo avant `grim`, pour qu'il ne s'imprime pas dans l'image. Limite connue : sur un fond noir, les anneaux sont plus discrets et le liseré ne se voit plus |
| L2-37 | B | Configuré | Déverrouillage par empreinte — `fprintd` ; lecteur Goodix déjà reconnu ; `hyprlock`, `sudo` et connexion ; à traiter avec L2-22 et L2-24, la conception de l'interface restant au lot 5 (D46) — **fait (D241 à D249), recette validée à l'écran par Nicolas le 29 novembre 2026** : le doigt ouvre le verrou de la coque (second `PamContext` sur la pile `dunei-empreinte`, en parallèle du mot de passe), l'îlot d'autorisation (« Doigt ou mot de passe », phrase tapée gardée), `sudo` et le secours `hyprlock`, avec repli sur le mot de passe ; attente du doigt de 10 s ; un doigt refusé ne compte pas pour `faillock` et un abandon non plus (`authtok_err=die`) ; glyphe d'empreinte `error` sous la date au refus, rien au repos ; `make install` reprend les fichiers de paquet restés intacts (`sudo`, `hyprlock`), leurs mises à jour arriveront en `.pacnew` ; le doigt ne déverrouille jamais le disque ; limites : reprise après veille non câblée (une touche ou le pointeur relancent), lecteur réclamé par `hyprlock` et la coque au démarrage de session ; reste L2-25 |
| L2-38 | B | Fait | Avis « N mises à jour prêtes » dans la barre — nombre de paquets préchargés par `dunei-precharge` en attente de `dunei-maj` (D57) — **fait (D376, D377), recette validée à l'écran le 17 décembre 2026** : un paquet à pastille avant la cloche, sur un paquet sensible ou après quatre jours sans mise à jour complète, ouvre `dunei-maj` dans un terminal flottant centré ; le préchargement attend le réseau au réveil et garde sa base |
| L2-39 | A | Fait | Tri et vérification des miroirs — la liste écrite par `archinstall` (France, Allemagne, Suisse) n'est ni triée par vitesse ni purgée des miroirs retirés ; outil à choisir après repérage, `reflector` ou autre (D75) — **fait (D378), recette validée par Nicolas le 17 décembre 2026** : `reflector` réécrit chaque semaine la liste, dix miroirs HTTPS complets et frais de moins de douze heures, rangés au score d'archlinux.org ; réseau attendu, connexion mesurée épargnée, relances comme le préchargement ; premier tri par `make install` ; `mirrorlist.pacnew` supprimé par une règle pacman |
| L2-40 | C | Écrit | Thèmes statiques clair et sombre — à mener juste après L2-01, en plus de la colorisation par la teinte : des gris neutres, sans la teinte brun-orange qui dessert les contrôles ; rôle `knob` pour les boutons d'interrupteur et les poignées, aujourd'hui en `textPrimary` (D82) | — **fait (D83, D84)** : quatre thèmes, famille (thématisée, dominante) × moment (nuit, jour), précalculés dans `coque-tokens.json` et choisis à chaud par la commande `dunei-theme` (fichier `~/.config/dunei/theme.json`) ; rôles `knob` et `control-off`, planchers de contraste par rôle, contours des contrôles blancs du jour ; jour thématisé sur base colorée, dérogation au corps de texte accordée par Nicolas (D84). Le futur bouton jour/nuit de la coque et l'écran de paramètres appelleront `dunei-theme bascule` et `dunei-theme famille <nom>` ; ils ne sont pas dans cette tâche
| L2-41 | B | Écrit | Matière et texture — grain, sable, pierre, dégradés, dans l'esprit des films de Villeneuve ; à brainstormer avec L2-04 et L2-05, et à confronter au principe du silence visuel (D82) — **fermé, non retenu (D86)** : aucune texture visible ; la matière naît des couleurs, des liserés, des ombres et du flou, et « un effet de flou n'est pas du bruit » |
| L2-42 | B | Fait | Décoration des fenêtres — rôle et emplacement des pastilles de fenêtre sous tuilage ; proposition : fermer la fenêtre, l'envoyer au bureau spécial, la passer en plein écran ; le composant `Pastilles` n'expose que des signaux (D82) — **fait (D381 à D384), recette validée à l'écran le 18 décembre 2026** : un encart de verre portant les trois pastilles, en haut à gauche de chaque fenêtre, révélé quand le pointeur entre dans la gouttière qui borde ce coin, ou dans une bande en L de 8 px pour une flottante ou une fenêtre agrandie ; rouge ferme, orange bascule entre flottante et tuile, vert agrandit comme `SUPER + M` ; ni sur l'accueil ni en plein écran ; Firefox et les applications GTK sans boutons de fenêtre |
| L2-43 | D | Configuré | Thème de curseurs — repérage : Bibata, celui de Linux Mint, face à d'autres, au format hyprcursor (D82) |
| L2-44 | C | Fait | Reliquats des thèmes statiques (L2-40) — au jour, `Compteur` et piste de la `Jauge` sans contour, sélection inactive d'une liste presque invisible ; texte des contrôles du jour thématisé descendu à Lc 65 au survol et à la pression, sans plancher ; disque du `knob` et poignée désactivés qui ne s'animent plus (hors `ColorSpring`) ; la planche ne montre plus les couleurs des pastilles ; test de la suppression de `theme.json` pendant l'exécution (D83) — **soldé (D396)** : jauge, poignées, planche et jour thématisé réglés ou retirés depuis (L2-97, L2-50, L2-32) ; le compteur garde le filet de tous les champs ; test de la suppression de `theme.json` ajouté |
| L2-45 | C | Écrit | Reliquats de l'élévation (L2-04) — **à juger à l'écran** : liserés en rangées droites qui ne suivent pas l'arc des coins, liseré clair à 75 % de couverture sur une surface décalée d'un quart de pixel (échelle 1,25), ombre E3 qui transparaît d'environ 4 % sous le verre du jour, champ du `Compteur` sans ombre interne alors que `Champ` en porte une, ombre E2 du jour sous la barre sans objet (la barre de L2-08 est transparente et ne porte aucune matière, D89 ; le point 3 de la recette n'a été vu que sur les overlays) ; **placement** : position de l'ancre lue à l'ouverture, qui ne suit pas une ancre qui bouge ; serrage vertical laissé au compositeur ; **tests** : liserés transparents au jour non testés, verre du jour testé en E2 seulement, câblage d'`Overlay` sur `ancrage.js` prouvé par captures seulement, gardes statiques (pragma du texte, namespaces lus comme littéraux, namespace de la fenêtre d'attention), `test_blur_popups_global_inactif` textuel, `expected()` de `test_hyprland` qui admet les littéraux 8 et 2 (ils viennent des jetons), tests du crochet qui exigent `qsb` sans saut ; **robustesse** : `blur_size` et `blur_passes` non validés, `glass` surchargé dans `familles.<f>.moments.<m>` qui échapperait au contrôle d'`ignore_alpha`, `min()` sur des moments vides (erreur opaque dans `hyprland.py`), `Theme.fichier` qui n'encode pas le chemin de son URL, bascule du banc du verre qui lève une erreur pour un nom inconnu ; **outillage** : `verre.sh` qui duplique la garde et la génération de `planche.sh`, `estMateriau` de la coque d'essai fondé sur `toString()` ; consommation de la coque avec le verre non relevée en chiffres (D80) ; **forme** : docstring de `hyprland.emit` incomplète, lignes de plus de 120 colonnes (`deploy.py`, `hyprland.py`, tests, coques d'essai) ; l'ombre de la presqu'île (`Encoche`) n'est pas évidée sous son verre de jour, contrairement aux popovers (D103) : à reprendre avec le même évidement |
| L2-46 | B | Écrit | Presqu'île — surface séparée au centre du haut de l'écran, plus haute que la barre, qui s'étire à la manière de l'îlot dynamique, sans zone exclusive ni masque autre que sa forme (D93) — **fait (D96 à D98)** : encoche continue de 28 px en couche haute, matière E3, trois parties indépendantes (surface, forme, modules), module des bureaux (quatre bureaux, souris, bureau spécial) ; recette du 2026-10-31 validée à l'écran |
| L2-47 | B | Écrit | Mouvement réduit dans la coque — l'interrupteur du mode (L2-07) n'est lu par aucun composant ; `Ressort` et `ColorSpring` devraient le respecter | — **fait (D115)** : `Ressort.nature` (`deplacement` posé aussitôt, `fondu` court), `Bureaux`, presqu'île, lignes des popovers, icône de la barre et `Activite` ; recette validée à l'écran le 4 novembre 2026 (D115)
| L2-48 | B | Écrit | Presqu'île — transitions d'apparition et de disparition (plein écran, démarrage, changement de module), à concevoir avec le premier module qui change sa forme (D98) — **fait (D124, D125, D220, D221)** : le changement de module est fait avec la galerie (L2-60), fondu de sortie, étirement de la forme et fondu d'entrée qui se chevauchent, seuils `presquile.sortie` et `presquile.entree`, surface pleine largeur de hauteur tenue pendant le mouvement ; l'encoche glisse hors du bord haut au démarrage et à la sortie d'un vrai plein écran, et y rentre à l'entrée (`Glissement`, ressort `overlay`, fondu en mouvement réduit) ; la coque lit le vrai plein écran en un seul endroit (`PleinEcran`) et ne le confond plus avec une fenêtre agrandie — recette validée le 2026-11-24 |
| L2-49 | B | Fait | Thème de plateforme Qt pour toute la session — `QT_QPA_PLATFORMTHEME` : icônes DuneI (D101), mais aussi polices, couleurs et dialogues ; Dolphin est la seule application Qt ; à traiter après repérage (voie large voulue par Nicolas, D101) — **fait (D379), recette validée par Nicolas le 18 décembre 2026** : même langue sous Breeze, disposition de Dolphin inchangée (suite : L4-28) ; `plasma-integration` et `breeze`, `QT_QPA_PLATFORMTHEME=kde` dans `env.lua`, coque à l'écart (`UnsetEnvironment`) ; paquet local `dunei-sans-portail-kde` contre le portail KDE et Plasma, table `[locaux]` de `paquets.toml` ; `kdeglobals` en points et au format de police de Qt 6 ; thème d'icônes DuneI recoloré selon la palette (`FollowsColorScheme`) ; rechargement à chaud par `notifyChange` ; fiche `docs/superpowers/specs/2026-12-17-theme-qt-design.md`, plan `docs/superpowers/plans/2026-12-17-theme-qt.md` |
| L2-50 | C | Écrit | Retrait du jour thématisé jusqu'au lot 4 (D102) — trois thèmes seulement : dominante jour, dominante nuit, thématisée nuit ; `coque-tokens.json`, `dunei-theme` (une demande « thématisée jour » se replie sur dominante jour), planche et tests ; la dérogation au corps de texte de D84 tombe avec lui — **fait (D102)** : couples retirés déclarés dans `theme.exclus` de `tokens.toml`, refusés par `model.theme_data` ; surcharges du jour thématisé et dérogation de D84 supprimées, trois autres thèmes identiques au bit près ; `dunei-theme` et `Theme.qml` replient un couple retiré sur la première famille qui offre son moment (`bascule` depuis la thématisée nuit mène à la dominante jour) ; tests et instantanés à trois thèmes |
| L2-51 | C | Reporté | VPN complet de la page VPN de l'application Paramètres (auparavant l'onglet VPN de la fenêtre Réseau, D165) — la page VPN minimale (liste et interrupteur par connexion, `nmcli connection up` ou `down` par uuid) est fait ; reste : import d'un fichier (`.conf` WireGuard, `.ovpn` OpenVPN) par `nmcli connection import`, sélecteur de fichiers par le portail FileChooser (`xdg-desktop-portal-gtk` à ajouter) ou champ de saisie avec dépôt, identifiants (gardés dans le profil ou confiés à un agent de secrets de la coque), sous-page d'un VPN (réglages, adresses), lecture du greffon (OpenVPN) pour l'aide de la rangée, paquets `networkmanager-vpn-plugin-openvpn` et `wireguard-tools` ; reporté à la demande de Nicolas (2026-11-01) faute d'accès VPN pour tester — **sorti du lot 2 (D396)** : lot 3, avec le portail de fichiers |
| L2-52 | C | Fait | Page « Apparence » des Paramètres — **fait (D398, D399), recette validée le 20 décembre 2026** : remplace le popover thème et luminosité, dont Nicolas ne veut plus ; groupe « Système », après Écran, à une septième teinte voisine ; deux vignettes Jour et Nuit aux couleurs des jetons, qui jouent la vague, et l'interrupteur « Nuit thématisée » ; aperçu du fond d'écran et accès à la galerie ; « Réduire les animations » ; la famille de la nuit est retenue pendant le jour ; la luminosité reste dans la page « Écran » ; la teinte attend L4-11 |
| L2-53 | B | Fait | Recherche partagée — la relance du balayage Wi-Fi (« nmcli device wifi rescan », l'indicateur d'activité et sa borne `motion.delays.scan`), aujourd'hui écrite deux fois, dans le popover réseau et dans la page Wi-Fi de la fenêtre, passe dans `Jonction`, déjà partagée entre eux (relecture finale de L2-11) — **fait avec L2-57 (D342), recette validée à l'écran le 6 décembre 2026, PR #97** : `Jonction` porte la relance, son état (`rechercheEnCours`), sa fin au retour de la liste et sa borne ; le popover réseau et la page Wi-Fi de Paramètres n'en gardent que l'affichage, inchangé (D326, D335) ; les grains du bouton de recherche du popover réseau passent en sourdine hors du curseur, comme ceux du Bluetooth (D348) |
| L2-54 | B | Fait | Saisie IPv4 protégée des relectures — **fait (D299), recette validée à l'écran le 3 décembre 2026** : `AvancesReseau.restaurer()` ne recale plus un champ IPv4 que l'utilisateur a changé, tant qu'une lecture ne lui rend pas ce même réglage ; Fixe choisi et pas encore écrit survit aux relectures ; une adresse refusée par nmcli reste dans son champ, l'erreur dessous (relecture finale de L2-11) |
| L2-55 | B | Fait | Rangées du popover réseau au clavier — **fait avec L2-32 (D318)** : les rangées (réseaux, actions) sont des membres d'un `GroupeClavier`, atteintes par tabulation, flèches, Entrée et Espace ; la marque ne vient que du clavier (D321) |
| L2-56 | B | Écrit | Animations de passage d'un popover de la barre à l'autre — demande de Nicolas à la recette de L2-14 (2026-11-03) : l'exclusion (D108) ferme l'un et ouvre l'autre sans transition | — **fait (D110, D111, D114)** : fenêtre hôte unique, passage par transformation de la même surface, disque d'en-tête tenu ; recette validée à l'écran par Nicolas le 4 novembre 2026
| L2-57 | B | Fait | Suites du popover Bluetooth (relecture finale de L2-14) — suivi des appareils par l'ObjectModel plutôt que par un tableau reconstruit à chaque balise ; recherche partagée entre écrans (un compteur de demandes) ; voisins gelés sous le pointeur pendant la recherche ; suivi des connexions purgé à l'oubli d'un appareil ; couleur d'erreur à confronter à la bible ; `Activite` lève « Cannot read property 'phase' of null » quand sa ligne est détruite en pleine animation (journal de la coque, 2026-11-03) ; exécutable d'appairage : adresse en minuscules (chemin D-Bus introuvable), signaux INT et TERM sans nettoyage, processus survivant au rechargement de la coque (lancer en groupe), écouteurs LE Audio seuls forcés en `bredr`, micro (`audio-input-*`) jamais « connecté » faute de `bluez_output` ; tests de ces cas — **fait (D339 à D341, D343 à D351), recette validée à l'écran le 6 décembre 2026, PR #97** : l'exécutable d'appairage normalise l'adresse en majuscules, vit dans son propre groupe de processus, le nettoie sur INT, TERM et HUP et le fait achever par un veilleur s'il est tué net (D339) ; la coque le lance lié à sa propre mort (D340) ; l'état suit les appareils par l'`ObjectModel` et les indexe par adresse, pour la justesse du suivi, sans gain de vitesse mesuré (D341) ; les écouteurs LE Audio seuls passent en L3-27 (D343) et la recherche partagée entre écrans est close sans code (D344) ; un échec s'écrit en `color.error` et s'efface à l'oubli de l'appareil, dont le suivi de connexion est purgé (D345) ; les deux listes se figent ensemble sous le pointeur (D346) ; le bouton de recherche reste au Tab pendant la recherche (D347), ses grains en sourdine hors du curseur (D348) ; un micro se dit connecté par son entrée PipeWire, sous le glyphe `microphone`, éprouvé sur des appareils simulés seulement (D349) ; à la relecture finale, oublier un appareil pendant son appairage arrête l'exécutable sans message (D350), et la ligne d'un appareil disparu pendant le gel reste en place, inerte, jusqu'au départ du pointeur (D351) ; `Activite` se garde d'un objet nul à sa destruction, l'avertissement du 2026-11-03 n'ayant pas été reproduit |
| L2-58 | B | Fait | Mouvement des autres surfaces (suite de L2-06) — menus contextuels (ceux de la zone d'état ; celui du bureau est retiré, D331), listes déroulantes et infobulles, qui gardent leur apparition actuelle ; leur fenêtre est distincte (`PopupWindow`) et leur verre est soumis à la même règle du flou que celui des popovers (D111), il leur faut donc une réponse propre. Le chevron de la section dépliable, d'abord compté ici, pivote au ressort depuis L2-65 (D157) — **fait (D352, D353)** : les menus de la zone d'état étaient déjà animés par `CadrePopovers` depuis L2-15 ; pour tout `Overlay` non hébergé (infobulles, liste déroulante, menu au point de clic), la fenêtre surgissante garde sa taille et le cadre se déploie depuis son ancre, au ressort `reveal` ou `overlay`, sans estomper son verre, puis s'y replie ; la fenêtre n'est détruite qu'au repos, une image vide présentée, si bien que le fondu de fermeture de Hyprland, qui coupait le flou (mesuré au banc imbriqué), ne montre plus rien ; chargeur commandé par écriture, une fenêtre achevée après sa fermeture restant sinon affichée ; `forme.js` rejoint `Composants` ; recette à l'écran validée le 2026-12-06 |
| L2-59 | B | Fait | Suites du mouvement (relecture finale de L2-06) — largeur et position du cadre figées à l'affichage, à réévaluer avec L2-12 et L2-13 ; en mouvement réduit, les lignes ne s'effacent pas en fondu (la place est rendue d'un coup) ; disque retenu qui peut sauter à une réouverture pendant la fermeture ; opacité qui saute à 1 si le réglage repasse à normal pendant un fondu de sortie ; une image isolée de 87 ms, de cause non identifiée (5 images sur 906 au-delà de 33 ms) ; `mouvement.json` écrit en 0600 et motif Lua strict qui le lit ; pas de cas négatif pour `passage_content_at`, cas limites de `forme.js` (cadre plus large que l'écran, opacité du nouveau à 0), tests `test_recharge_*` sans valeur propre, test `sens_force` sensible aux valeurs de `motion.toml`, défilement de `flickProches` non testé — **fait (D354 à D358)** : une sortie finit dans le mode de mouvement où elle a commencé (`MouvementFige`, popovers et surfaces surgissantes) ; en mouvement réduit, une ligne qui sort fond avant de rendre sa place (`Ressort.place()`) ; le disque retenu survit à une réouverture pendant la fermeture ; fichiers de préférence en 0644 et lecture Lua tolérante aux autres clés ; tests complétés, doublons retirés ; largeur figée et image de 87 ms closes sans code (D358) ; recette validée à l'écran par Nicolas le 2026-12-06, PR #99 |
| L2-60 | B | Écrit | Galerie de fonds d'écran dans la presqu'île, avec L2-48 — **fait (D124 à D131)** : module `Galerie` de la presqu'île ouvert par SUPER + W (`qs ipc -c dunei call galerie basculer`), relief à l'échelle 1,06 et voile `surface-base`, validation mise en valeur (`galerie.tenue`), `navigate` reréglé à environ 0,35 s ; recette validée à l'écran le 2026-11-07 ; cache de miniatures reporté à L2-63 (D135) ; préchauffage, surface de hauteur constante et mémoire de la coque ajoutés après la recette (D132 à D134). Demande d'origine, validée par Nicolas : SUPER + W agrandit la presqu'île et y montre `~/Documents/Images/Wallpapers` en bande horizontale, trois vignettes entières et une vignette coupée de chaque côté (une seule au bord de la liste) ; flèches ou souris pour défiler ; clic ou Entrée pour valider. Elle appelle `dunei-fond` (D121) |
| L2-61 | B | Fait | Verre du jour — colonne des fenêtres de réglages en `surfacePanel`, pleine hauteur et sans plateau détaché, verre à 90 % le jour et opaque la nuit (`glass.sidebar`, écart à D104, D136) ; contenu `surfaceWindow` opaque ; presqu'île à 82 % le jour, 60 % la nuit (`glass.presquile`, D137) ; points en `textDisabled` ; popovers gardés à 60 % ; validé à l'écran le 2026-11-08 |
| L2-62 | B | Écrit | Hauteur de la barre dans les jetons — `systemBarHeight` vaut 32 alors que la barre mesure 28 px (D89, D122) : aligner le jeton sur la hauteur réelle et faire lire celle-ci à `Barre.qml` — **fait (D338), recette validée le 5 décembre 2026** : un seul jeton, `layout.system_bar_height`, à 28 px ; `bureau.bande` est retiré, la barre et `dunei-fond` lisent ce jeton, et la barre n'est montrée qu'une fois le jeton lu |
| L2-63 | C | Fait | Cache de vignettes sur disque pour la galerie de fonds (suite de L2-60, D126, D135) — **fait (D359)** : `dunei-vignettes` fabrique hors de la coque des miniatures WebP recadrées au double des jetons dans `~/.cache/dunei/vignettes`, sous un nom md5 qui porte l'invalidation (nom, date, taille, dimensions) ; la coque calcule ce nom par `Qt.md5` et se replie sur l'image d'origine si la miniature manque ; l'ouvreuse lance le script au démarrage, au rechargement des jetons et à chaque ouverture. Fiche : `docs/superpowers/specs/2026-12-06-cache-vignettes-design.md` ; plan : `docs/superpowers/plans/2026-12-06-cache-vignettes.md`. Demande d'origine : miniatures précalculées, créées au premier passage ou à l'ajout d'une image, lues à l'ouverture : ouverture instantanée même sur un gros dossier (trente images lourdes : vignettes environ 0,6 s après l'étirement, accepté par Nicolas) et mémoire faible (le décodage pleine taille d'un PNG 4K a une crête de 32 Mio). À concevoir : emplacement (`~/.cache`), invalidation par date et taille, génération hors du fil de la coque |
| L2-64 | C | Reporté | Pages géantes transparentes en `madvise` pour tout le système — piste à trancher par Nicolas (D134, D135) : `MemoryTHP=madvise` n'est posé que sur l'unité de la coque (971 Mo de PSS devenus 160 Mo) ; passer `/sys/kernel/mm/transparent_hugepage/enabled` ou `transparent_hugepage=madvise` à toute la machine profiterait sans doute aux autres processus à jemalloc ou à tas épars. Choix de machine : mesurer d'abord les plus gros processus, et consigner la valeur dans le fragment de `caladan`, jamais dans le code commun — **sorti du lot 2 (D396)** : lot 3, après mesure |
| L2-65 | B | Écrit | Fenêtre Réseau allégée — **refaite de zéro dans l'application Paramètres : fait, fusionné (PR #60, D165 à D175)** : la fenêtre Réseau est retirée ; ses pages Wi-Fi, Filaire et VPN vivent dans l'application Paramètres (L5-01) : page Wi-Fi à cinq réseaux puis dépliant, jonction sans saut (« Connexion… » sur place, puis glissement en tête), partage de connexion reconnu et placé parmi « Mes réseaux », sous-pages « Réseaux enregistrés » et « Réseau masqué », popover de la barre à la même règle. Fiche : `docs/superpowers/specs/2026-11-14-parametres-design.md` ; plan : `docs/superpowers/plans/2026-11-14-parametres.md`. État précédent, que Nicolas jugeait « pas du tout » satisfaisant (D163), **fait et fusionné (PR #54, D149 à D157)** : fenêtre qui se ferme dès le clic (fermeture visible 76-85 ms au lieu de 650-830, D151), page Wi-Fi « liste d'abord » (recherche, réseau joint replié au nom mis en valeur, autres réseaux, connus repliés en fin de page, D149, D156), dépliant du réseau joint avec courbe vivante, tuiles adresse IP, routeur et connecté depuis, réglages courants et réglages avancés dépliés sur place ; sous-page de profil supprimée (D150, D155) ; sections dépliables, interrupteurs, pastilles et onglets animés au ressort (D157) ; aucune correction de Hyprland nécessaire (D152). La fenêtre Son, détachée le 2026-11-09, devient L2-66 (D153). Fiche : `docs/superpowers/specs/2026-11-09-fenetre-reseau-design.md` ; plan : `docs/superpowers/plans/2026-11-09-fenetre-reseau.md` ; recette à l'écran validée le 2026-11-10 |
| L2-66 | B | Fait | Fenêtre Son, sur le gabarit de la fenêtre Réseau (L2-65) — le lien « Réglages du son… » du popover du son (L2-12) l'ouvre ; volume par application, profils de la carte, effets et égaliseur y trouveront leur place ; repérage propre à faire avant la fiche ; réemploi des composants `Courbe`, `Tuile` et d'un dépliant dans le style de `DepliantReseau` ; même lot et même priorité que L2-65 (D153) — **fait (D360 à D367), recette à l'écran validée le 2026-12-08** : page « Son » de l'application Paramètres, entre Notifications et Écran, ouverte par le lien « Réglages du son… » du popover ou par `qs ipc -c dunei call parametres ouvrir son` ; trois sections, Sortie, Micro et Applications (une rangée par flux de lecture, volume et sourdine), et le niveau en direct dans chaque jauge de volume (`PwNodePeakMonitor`, écoutes ouvertes seulement page visible) ; sixième teinte catégorielle, `Jauge.niveau`, `Ligne.uneLigne`, micro Bluetooth sans bande de niveau, geste de la page non annoncé par la presqu'île. Fiche : `docs/superpowers/specs/2026-12-07-page-son-design.md` ; plan : `docs/superpowers/plans/2026-12-07-page-son.md`. Suites : L2-92 à L2-96. Historique : reportée à plus tard (D163), comme toute feature qui ouvre une fenêtre du genre de la fenêtre Réseau ; depuis D165, elle prend la forme d'une page « Son » de l'application Paramètres (L5-01) |
| L2-67 | B | Fait | Cloche des notifications — **fait (D176 à D180)** : la cloche de la barre porte le nombre de notifications à traiter (pilule, « 99+ ») ou une boule rouge dès qu'une critique attend, rien sous « ne pas déranger » ; elle ouvre le panneau des notifications, une presqu'île latérale de bord (groupes par application, « Tout effacer » en cascade, bascule « ne pas déranger » à libellé d'état unique) ; une notification vivante y reste jusqu'à son traitement, sauf les éphémères et les applications retirées (« Ne plus garder », « Remettre » dans Paramètres, page Notifications) ; la liste survit au rechargement de la coque ; clic droit sur la cloche : « ne pas déranger ». Fiche : `docs/superpowers/specs/2026-11-16-cloche-design.md` ; plan : `docs/superpowers/plans/2026-11-16-cloche.md` ; recette à l'écran validée le 2026-11-17, l'ouverture de l'application au clic restant à éprouver sur un vrai courriel ; après fusion, la bascule du panneau est allumée quand les notifications sont actives, sous la cloche, et éteinte sous « ne pas déranger », sous la cloche barrée (D182), et son pied mène aux réglages (« Réglages des notifications… », D183) ; la page Notifications de Paramètres suit le même sens, interrupteur dans l'en-tête (D184) |
| L2-68 | C | Fait | Son de notification — **fait (D185 à D188)** : deux voix KDE Ocean, Arrivée (`dialog-warning`, brève) et Urgence (`message-new-instant`, plus longue), jouées par `pw-play` au rôle Notification sans enregistrer de volume de rôle (`state.restore-props = false`) ; une notification sonne si le panneau la garderait, une mise à jour seulement après une minute ou en devenant critique, une seule par rafale de 2 s, et les normales se taisent sous « ne pas déranger » et en plein écran ; carte « Son » dans Paramètres › Notifications (Activé, Volume relatif, aperçu au relâchement). La synthèse d'une voix propre à DuneI est renvoyée au lot 5 (L5-31). En recette, le repli du dépliant Wi-Fi a été corrigé de même (D188) |
| L2-69 | C | Fait | « Ouvrir » propre à DuneI — **fait (D189)** : quand l'application ne fournit pas d'action `default`, la carte et le panneau proposent tout de même « Ouvrir », si la coque identifie l'application avec certitude (id de l'entrée de bureau, `StartupWMClass`, nom affiché ; jamais une entrée masquée ou de terminal) ; « Ouvrir » amène la fenêtre la plus récemment utilisée, bureau compris, ou lance l'application par `uwsm app`. Un clic sur la carte ouvre ; sans rien à ouvrir, la carte finit comme à l'échéance et la notification gardée passe au panneau, au lieu d'être perdue. Module `coque/Applications`, repris par le lanceur (L2-16). Fiche : `docs/superpowers/specs/2026-11-17-ouvrir-dunei-design.md` ; recette à l'écran validée le 2026-11-18 |
| L2-70 | C | Fait | Croix de fermeture des cartes — une petite croix au survol ferme une carte de notification sans l'ouvrir, le clic sur la carte ouvrant désormais l'application (D189) — **fait (D397), recette validée à l'écran le 19 décembre 2026** : la croix du panneau, devenue le composant `CroixEcart`, remplace l'heure au survol d'une carte et efface la notification pour de bon |
| L2-71 | C | Reporté | Recherche de fichiers dans le lanceur — repoussée par la fiche du lanceur (L2-16), sans lot fixé ; à repérer (index, `fd`, `plocate`, rices) avant toute décision — **sorti du lot 2 (D396)** : lot 3, avec le gestionnaire de fichiers |
| L2-72 | C | Écrit | Sélecteur d'émojis — un sélecteur à part, avec son propre raccourci, pas une source du lanceur ; Nicolas en voit l'intérêt |
| L2-73 | B | Fait | Revue des autres modules de la coque contre la règle « l'accent de sélection n'appartient qu'à l'élément sous le curseur, un seul curseur par vue » (D191, bible 0.40) — **fait (D197 à D199)** : un arbitre `VueCurseur` par vue, la plaque d'accent plate comme seule marque à la souris comme au clavier, l'anneau de focus retiré ; indicateurs distincts des sélections ; contrôles isolés sous `ZoneCurseur`, inversion des contrôles allumés sur la plaque, destructif en rouge, jeton `[reglages] evidence` ; popovers et panneau des notifications sans plaque autour des glyphes, bascules et jauges (`marque` faux), « Tout effacer » en lien rouge ; Réseau, Notifications, Paramètres, Audio, Bluetooth et Énergie revus, galerie déjà conforme |
| L2-74 | C | Fait | Lanceur, dettes de la relecture finale (L2-16) — **fait (D216, D217)** : (a), (c), (e), (f) et (h) réglés, la ligne est complète, recette validée à l'écran par Nicolas le 24 novembre ; mineurs relevés le 2026-11-20, aucun bloquant : (a) M2, la sélection tient par index et non par résultat quand la liste se réordonne (une fenêtre renommée, la réponse du calcul en tête) : `borner` doit d'abord replacer la sélection sur `cleChoisie` ; (b) réglé par L2-81 (D215) ; (c) M4, le relevé d'usage `lanceur.json` grossit sans fin de clés `fen:<adresse>` : élaguer dans `noter` sous un poids seuil, ou ne plus noter les fenêtres ; (d) réglé par L2-81 (D215) ; (e) M6, grandeurs écrites en dur à passer en cotes ou en jetons (`Medaillon` 0,68, `Apercu` 0,52, échelle de l'accueil 0,04, survols 0,06 et 0,03, anneau de `Vignette`, garde de 1000 ms) ; (f) M9, `Medaillon` instancie une `IconImage` vide dans tous les médaillons de la coque : la charger par un `Loader` ; (g) réglé par L2-81, le lanceur ayant son propre namespace (D215) ; (h) défaut latent du calcul : une ligne « warning » de `qalc` avant le résultat est prise pour la réponse, et le vrai résultat est perdu. Rapport : `.superpowers/sdd/2026-11-19-lanceur/final-review-report.md` |
| L2-75 | C | Retiré | Indicateur d'activité sur la plaque — dans les suffixes d'une rangée sous le curseur, l'indicateur `Activite` reste à l'accent sur la plaque d'accent, orange sur orange ; il doit prendre l'encre de la plaque comme les chevrons et les compteurs (relecture finale de L2-73) — **sans objet (D396)** : la plaque du curseur est grise depuis L2-32 |
| L2-76 | C | Retiré | Mini-courbe des débits sur la plaque — la courbe à deux séries de la rangée du réseau joint (`PageWifi`) garde ses couleurs catégorielles sur la plaque, faute d'encre de la plaque pour deux séries ; trouver une paire lisible sur l'accent, sans couleur inventée (relecture finale de L2-73) — **sans objet (D396)** : même raison que L2-75 |
| L2-77 | C | Fait | « Actualiser » perd le focus clavier — **fait avec L2-32 (D326)** : le bouton sort du délégué de section, reste actif pendant le balayage et se place après le groupe des réseaux dans l'ordre de Tab |
| L2-78 | C | Fait | Tests sensibles au minutage — `test_radio_eteinte` et les essais qui attendent 3 s échouent parfois quand la machine est chargée ; remplacer les attentes fixes par des attentes de condition bornées (relevé pendant L2-73) ; instables en parallèle et verts seuls, relevés pendant L2-57 : `test_barre.ZoneBarreTest.test_arrivee_animee`, `test_reseau.ReseauParametresTest.test_reglages_avances`, `test_barre.ElementBarreTest.test_couleur_ressort` et `test_barre.HoteReduitTest.test_fermeture_fondue_sur_place` ; essais qui touchent le vrai Bluetooth, relevés à la relecture finale de L2-57 : les scénarios « introuvable » et « appairageEchoue » de `coque/Bluetooth/essai/shell.qml` (depuis f4c7eeb et 458a6b1, L2-14) posent `EtatBluetooth.recherche = true` sur le vrai singleton, et peuvent donc lancer `discovering` sur l'adaptateur réel quand la radio est allumée : à isoler, non corrigé par L2-57 — **fait (D396)** : sur sept tests signalés, rejoués quatre fois sous une charge de deux fois le nombre de cœurs, deux échouaient encore et sont corrigés ; les essais du Bluetooth passent par un adaptateur factice |
| L2-79 | C | Fait | Sélecteur de fenêtres, dettes des relectures (L2-17) — mineurs relevés le 2026-11-21, aucun bloquant ; L2-80 en a réglé la plupart (b, c, d, f, g, h ; voir D211 à D214), et il reste : (a) un second `SUPER + Tab` arrivé pendant le fondu de sortie, ou avant `closelayer`, efface sans bruit la fenêtre choisie au geste précédent, `Scene` abandonnant l'action en attente quand elle est rouverte (D204, « changer d'avis ») ; (i) deux tests graphiques sont instables sous la charge de `make check`, sans lien avec L2-17 et déjà instables sur `main` : `test_notifications.CarteTest.test_actions` (hauteur relevée avant la fin du ressort, 78,0015 contre 78 ; un échec sur trois en isolé sur `main`) et `test_reseau.PageWifiTest.test_cinq_rangees` (boucle de liaison de `PageWifi.qml:312`, vert en isolé). Mineurs différés par la branche de L2-80 : `test_fermeture_avant_delai` est réglé ; modifier `delai` scène ouverte peut décorréler l'affichage de `montre` (jamais le cas en production) ; `test_vignette_mipmap` ne vérifie pas les pixels, et `test_vignette_sans_capture` garde une variable inutilisée et un contrôle « WARN » grossier ; le coût en mémoire des textures natives et de leurs paliers reste à mesurer avec beaucoup de fenêtres ; `test_retrait_du_lanceur_ignore` présente une course possible (échec intermittent seulement) ; l'IPC d'essai `vignette` lit `transform[1]` en dur, il faudrait exposer une échelle en lecture seule ; `largeurDispo: parent?.parent?.width` dans `CadreSelecteur` dépend de la structure de `FenetreScene` — **soldé (D395, D396)** : (a) deux gestes rapides reviennent à la fenêtre de départ ; course de `test_retrait_du_lanceur_ignore` supprimée, échelle exposée en lecture seule ; les autres mineurs, sans effet à l'usage, sont acceptés en l'état |
| L2-80 | B | Fait | Sélecteur de fenêtres, reprise sur `Scene` (suite de L2-23) — **fait (D211 à D214)** : le sélecteur est client de `Composants/Scene` (`FenetreSelecteur.qml` supprimée) ; vignettes nettes par capture native et `ShaderEffectSource` à mipmap, figée à l'arrivée (ouverture mesurée à environ 145 ms avant comme après) ; titre long coupé par « … » sans déplacer la rangée ; écart 32 ; plus de cadre ni de plaque de verre, rangée et légende posées sur le voile ; plus de plaque d'accent : la vignette choisie grandit à 1,15 en pleine image, les autres sont grisées à 0,5 d'opacité (D211, assouplissement de D201) ; namespace de calque par client de `Scene` (`dunei-attention-selecteur`, `-deconnexion`), ce qui règle le `closelayer` d'un autre calque pour eux, le lanceur gardant `dunei-attention` ; délai d'affichage dans `Scene` (`delai`, `montre`). `make install` est nécessaire pour les nouvelles règles de calque. Recette validée à l'écran par Nicolas le 24 novembre ; elle a arrondi les coins des captures claires, ôté un liseré clair autour des captures sombres pendant l'agrandissement et agrandi le titre de la légende à l'échelon 4 moyen (complément de D212) |
| L2-81 | B | Fait | Lanceur sur `Scene` (suite de L2-80) — **fait (D215)** : le lanceur est client de `Composants/Scene` (`FenetreLanceur.qml` supprimée), avec son propre namespace de calque, `dunei-attention-lanceur`, et reste au tiers haut de l'écran par la fonction de placement `positionner` que `Scene` gagne ; aucun changement visible, captures à l'appui. Il règle au passage L2-74 b (touches pendant le fondu de sortie), d (fenêtres suivies lanceur fermé) et g (`closelayer` partagé avec `FenetreAttention`). `make install` est nécessaire pour la nouvelle règle de calque. Recette validée à l'écran par Nicolas le 24 novembre |
| L2-82 | C | Fait | Lanceur, réponses inventées par qalc — **fait (D218), recette validée à l'écran par Nicolas le 24 novembre** : le lanceur ne répond que s'il comprend toute la saisie, d'après un vocabulaire à lui (`unites.js`), unités françaises comprises ; une conversion ou une somme de grandeurs différentes reste muette ; qalc lancé avec `-defaults`, à l'abri des réglages du terminal |
| L2-83 | C | Fait | Lanceur, montants répondus en dollars — **fait (D219)** : qalc convertissait tout montant dans la monnaie de la langue du système ; le lanceur lui passe `currency conversion off`, un montant garde sa monnaie |
| L2-84 | C | Fait | Calcul du lanceur, mineurs de la relecture (L2-82) — `log` est le logarithme népérien de qalc ; muets : « ch » et « chevaux », « kwh », « million », « carrée » et « au carré », « dollars américains », « sqrt 9 » et « sin 30 » sans parenthèse, `log` à deux arguments, « 4 atan(1) en ° », « 5 N en kg », « 1 5/8 in » ; un collage de plus de 10 000 caractères peut ralentir la frappe (borner `aEnvoyer`) ; une saisie en forme Unicode décomposée n'est pas reconnue ; un échec unique, non identifié, de `test_lanceur` et un de `test_vignette_sans_capture`, non reproduits — **fait (D394), recette validée à l'écran le 19 décembre 2026** ; « 5 N en kg » reste muet, une force n'étant pas une masse, comme `log` à deux arguments |
| L2-85 | B | Retiré | Verrouillage, pastille sur la date des petits écrans — **retiré (D238)** : la pastille et le nom disparaissent de l'écran verrouillé (voie B, D236), le défaut tombe avec eux |
| L2-86 | B | Fait | Transition jour/nuit en vague (D386, D387) — à l'appui sur le glyphe jour/nuit ou sur « Thème jour » et « Thème nuit » du lanceur, chaque écran est figé par `ScreencopyView` dans un calque Overlay, le thème bascule dessous, et une onde à crête lumineuse, partie du glyphe, révèle l'écran une fois `applique.json` réécrit et la marge de redessin passée, 1 100 ms pour laisser Firefox se redessiner (plafond 2 s) ; 1 000 ms sur une courbe de Bézier, seule courbe à durée fixe permise, réservée à `spectacle` ; saisie et clavier pris pendant la vague, sauf le glyphe ; mouvement réduit en fondu ; écrans en plein écran écartés ; coque à 0 % au repos, environ 14 % d'un cœur pendant une vague ; crête qui respire autour du glyphe pendant le chargement ; recette validée à l'écran par Nicolas le 18 décembre 2026 |
| L2-87 | C | Écrit | Suite de tests en parallèle — **fait (D279 à D281)** : `make test` passe par `tests/parallele.py`, une classe de test par processus sur tous les cœurs, la classe la plus longue fractionnée d'après les durées du dernier passage (`tests/.durees.json`, hors de git) ; une unité en échec est relancée seule, et nommée instable si elle passe ; `make test T="reseau verrou"` restreint aux modules nommés. De 29 min 30 à 2 min 30 environ |
| L2-88 | C | Fait | Paramètres, présence du matériel dans la recherche (suite de L2-29) — **fait (D298), recette validée à l'écran le 3 décembre 2026** : les services déclarent leurs conditions aux Paramètres (`EtatParametres.declarer`) : `EtatLuminosite` déclare « ecran » et « clavier », `EtatReseau` déclare « joint » ; les entrées de la page « Écran » les réclament par `exige`. La page Wi-Fi, qui déclarait « joint » seulement une fois construite, ne déclare plus rien : la recherche trouvait le réseau joint seulement après une visite de cette page. Les cartes de la page « Écran » paraissent et disparaissent au ressort `reveal` (composant `Apparition`), ce que D296 laissait en attente |
| L2-89 | C | Écrit | Zone d'état, suites différées de L2-15 (D306 à D314) — (a) ouvrir une icône tierce au clavier, **abandonné (D322)** : la barre et la presqu'île restent hors du clavier, et `auClavier` est retiré de `PopoverZone` et de `MenuZone` ; (b) le signe de la molette transmise à l'application, **vérifié le 4 décembre 2026 (D316)** : +1 vers le haut à la souris, comme KDE, et −1 pour un glissé vers le haut au pavé tactile, qui suit le défilement naturel du système ; (c) les infobulles des icônes tierces, **retiré avec L2-21 (D315)** ; (d) mineurs du registre qui méritent de survivre : `suivreAncre` ne recalcule pas `trajetTotal` pendant un passage en cours ; l'en-tête cliquable de `MenuZone` n'a pas de survol ; `MenuZone` compte environ 460 lignes, sa `Page` est à extraire ; un `lister()` du banc SNI lève `CalledProcessError` sans journal si la coque meurt ; les cotes 24 (hauteur), 14 (filet) et 4 (marge du filet) de `RangeeZone` sont en dur ; plusieurs lignes d'en-tête de `CadrePopovers` et de `essai/shell.qml` dépassent 120 colonnes ; `~/.config/dunei/coque-tokens.json` n'a pas `tierce` tant que `make install` ou le démon n'a pas tourné ; (e) l'amplitude au pavé tactile : un glissé court envoie une vingtaine de crans à l'application, ce qui ferait bondir un réglage tenu à la molette (volume, par exemple) ; sans effet aujourd'hui, Steam et Bitwarden ignorant la molette, et à traiter quand une application de Nicolas s'en servira (D316) |
| L2-90 | C | Écrit | Navigation clavier, suites différées de L2-32 (D317 à D326) — (a) performance de `GroupeClavier` sur une longue liste : depuis D327, le recensement ne se fait plus qu'une fois par tour de boucle et l'ordre à la flèche, mais chaque recensement reparcourt tout le sous-arbre et les suivis ne sont pas libérés, à revoir si un groupe dépasse une centaine de membres ; la page Wi-Fi coûte encore 0,3 s à l'ouverture ; (b) le premier focus d'un popover ouvert à la souris est posé deux fois ; (d) les actions d'un toast de notification n'ont pas d'arrêt de Tab ; (e) la plaque de survol d'« Actualiser » reste posée pendant la recherche ; (f) la normalisation d'adresse de fenêtre est copiée de `PastillesFenetre`, à ramener à une action de focalisation commune ; (g) `recenser` après un retrait sur un ordre périmé — **soldé le 4 décembre 2026, sauf (a), recette validée le 5 décembre 2026** : (b) premier focus donné une fois par ouverture, quand le contenu devient visible, ce qui corrige aussi une course où la première touche agissait (D337) ; (d) clos, le toast reste hors du clavier et le panneau ne reçoit pas de raccourci (D334) ; (e) pas de plaque au survol pendant la recherche, marque clavier gardée (D335) ; (f) Paramètres focalise sa fenêtre par `commandeFocus` de `applications.js` ; (g) focus au voisin d'écran après un retrait (D336) ; (a) reste ouvert, à revoir si un groupe dépasse une centaine de membres ; (h) relevé le 4 décembre 2026 : pendant le glissement d'une sous-page de Paramètres, la page quittée reste dans l'ordre de tabulation (Tab peut y tomber), à arbitrer |
| L2-91 | C | Écrit | Marque P2, retouches de recette et d'hygiène (D317, D320) — (a) icônes qui ne passent pas par `etat.icone` (croix de `LigneAttente`, `BoutonIcone` de Réseau ; le chevron de `Depliable` passe à l'accent depuis D330, le médaillon de `ReglageLigne` garde ses couleurs par choix de Nicolas) ; (b) contour des contrôles de jour : le `Bouton` le garde sur K2, l'`Onglet` le perd ; (c) `ZoneCurseur` peint toujours l'icône (D80) ; (d) tests : `marque()` sans `time.sleep(0.05)` dans `test_coque_composants`, essais K2 qui relisent le rôle qu'ils affirment, essais de clic sans visuel ni focus, sleeps fixes, `-k "a or b"` qui ne filtre rien sous `unittest`, bruit JSON transitoire des essais groupés, écritures Python en place, espace perdu dans l'essai Bluetooth ; (e) lignes de plus de 120 colonnes (`MenuZone`, `Panneau`, `LigneAttente`, essai Bluetooth), en-têtes périmés (`Bascule.qml`, `Groupe`), commentaire d'`Onglet` plus étroit que sa condition ; (f) déclaration de `k2` après `plaque` dans `Lanceur/Liste.qml` ; (g) `catch(e){}` muet dans `GroupeClavier` — **soldé le 4 décembre 2026, recette validée le 5 décembre 2026** : (a) croix d'écart à l'accent sous le pointeur seul (D333), `BoutonIcone` de Réseau et de Bluetooth sur `etat.iconeCible` ; (b) filet de jour du bouton fondu dans la plaque sous le curseur, comme celui de l'onglet (D332) ; (c) `ZoneCurseur` ne peint l'icône qu'à la demande (`peintIcone`, D335) ; (d) les essais P2 affirment un rôle écrit dans l'essai, et non celui que rapporte la coque (la plaque K2 a la même teinte pour `surfaceWindow`, `surfacePanel` et `controlRaised`, d'où l'affirmation du rôle en clair), `marque()` marque une pause, le clic de rangée vérifie focus et marque, les pauses fixes deviennent des attentes sur condition sauf les vérifications d'absence, bornées et commentées ; le bruit JSON venait d'une fonction IPC de coque d'essai qui lève : `qs ipc call` rend alors une ligne vide avec le code 0, et `EssaiCoque.decoder()` échoue désormais en citant l'erreur du journal, branché sur les essais de l'hôte des popovers ; aucun essai n'écrit en place dans le dépôt ; `-k "a or b"` ne filtre rien sous `unittest`, il faut répéter `-k` ; le lanceur n'expose que le booléen `neutre` et garde son essai ; (e) à (g) faits. Restent : `test_secret_dans_le_depliant` et `test_couper_replie`, instables en parallèle (voir L2-78), et des lignes de plus de 120 colonnes hors des fichiers de ce lot : 477 dans 109 QML de la coque au 4 décembre 2026, davantage dans les coques d'essai et les modules de test |
| L2-92 | C | Reporté | Égaliseur et effets du son — suite de L2-66 (D360), hors de sa première version : ils imposeraient un moteur audio permanent, EasyEffects ou une chaîne de filtres PipeWire ; repérage à faire avant la fiche, avec le coût en ressources et l'effet sur la latence — **sorti du lot 2 (D396)** : après la 1.0 |
| L2-93 | C | Reporté | Profil d'une carte audio — suite de L2-66 (D360, D363) : choisir musique ou appel pour le Bose NC 700, par exemple ; WirePlumber passe seul en mode casque quand une application prend le micro, et Quickshell 0.3.2 n'expose pas les profils (le type `PwDevice` n'a aucun type QML) : voie à repérer, par `wpctl` ou une extension de Quickshell — **sorti du lot 2 (D396)** : lot 3, avec la visioconférence et le casque Bluetooth |
| L2-94 | C | Reporté | Balance gauche-droite — suite de L2-66 (D360) : un curseur de balance par sortie, sous la rangée « Volume » de la page Son — **sorti du lot 2 (D396)** : après la 1.0 |
| L2-95 | C | Reporté | Sortie sur plusieurs appareils à la fois — suite de L2-66 (D360) : jouer le même son sur les haut-parleurs et sur un casque, par un puits combiné ; repérage à faire, avec le test des haut-parleurs — **sorti du lot 2 (D396)** : après la 1.0 |
| L2-96 | C | Fait | Page Son, suites techniques de la relecture finale de L2-66 (D365, D366) — (a) clé `object.serial` contre le réemploi d'un id PipeWire pendant le gel d'une rangée : une rangée inerte pourrait revivre avec une autre application (`EtatFlux.qml`) ; (b) « Afficher les 1 autres réseaux » de la page Wi-Fi : même défaut que la page Son avant D365, le repli ne doit commencer qu'à partir de deux rangées cachées ; (c) mettre en commun le pli local et le bloc jauge-valeur, dupliqués entre `PageSon.qml` et `RangeeFlux.qml` (qui recopie aussi le chargeur d'image de `Medaillon`) ; (d) noms d'appareils lisibles (« Haut-parleurs », « Micro numérique » au lieu des noms bruts de PipeWire), popover compris, à trancher par Nicolas ; (e) gain du micro interne : le bruit de fond mesuré à −11,8 dBFS RMS et −5,1 dBFS de crête laisse la bande vers 0,85 au repos, à regarder à l'écran avant de décider d'un réglage — **fait (D395, D396), recette validée à l'écran le 19 décembre 2026** : (a), (b) et (d) réglés ; (c) écarté, deux emplois ne justifiant pas un composant commun ; (e) vu à la recette, sans demande de réglage |
| L2-97 | B | Écrit | Creux du jour — **fait (D368, D369), recette du jour validée à l'écran le 8 décembre 2026** : le jour, le rôle `control-off` devient `text-primary` translucide (0,16, 0,21, 0,24), piste de l'interrupteur, de la bascule, des onglets, de la jauge, du curseur et de la progression ; champs de saisie, vignette neutre et nuit inchangés ; ressort de couleur prémultiplié ; à la recette, jauges des Paramètres sans plaque (D199 étendu), survol de la jauge sans retard, barre qui fonce au survol. Ligne d'origine : relevé à la recette de L2-66 (D367) : le jour, le fond des contrôles qui se creusent (primitive `field` : `Jauge`, `Onglets`, `Champ`, `Compteur`, `Materiau`) prend le même palier de surface que la carte d'une page de réglages, si bien qu'une jauge ou des onglets posés sur une carte se lisent blanc sur blanc (pages Son et Écran). Piste, à la manière des couleurs « fill » de macOS et de la règle déjà suivie par les filets posés sur le verre (D103) : le fond du creux devient la couleur de `text-primary` à faible opacité, qui fonce ce qu'il y a dessous le jour et l'éclaircit la nuit, quel que soit le support (carte, verre, fenêtre) ; le jour d'abord, la nuit à juger sur une planche avant/après ; tout le système aligné d'un coup |
| L2-98 | B | Fait | Dépôts propres à une machine dans `paquets.toml` — `make paquets` refuse `caladan` depuis D314, le dépôt officiel `multilib` y étant activé pour Steam, et rangerait `steam`, `bitwarden` et les `lib32-*` en excédent retirable ; admettre `multilib` pour la seule section de `caladan`, y déclarer ces paquets, et adapter `controler` ; relevé pendant L2-49 (D379) — **fait (D380), recette validée le 18 décembre 2026** : clé `depots` dans la section d'une machine (format 0.3.0), dépôt manquant activé dans `/etc/pacman.conf` puis `pacman -Syu`, Steam, Bitwarden et les `lib32-*` déclarés pour `caladan` |
| L2-99 | B | Reporté | Décorations en Lua de Hyprland 0.58 (`hl.decoration.register`) — à réévaluer à la sortie de 0.58 contre l'encart des pastilles de L2-42 (D381) : une décoration suivrait les animations du compositeur, que l'encart ne suit pas, mais sa boîte d'épaisseur fixe, extérieure à la fenêtre, débordait d'une gouttière de 8 px dans la version de la branche principale relevée le 18 décembre 2026 — **sorti du lot 2 (D396)** : en veille jusqu'à Hyprland 0.58 |
| L2-100 | C | Fait | Encart des pastilles, suites mineures de la relecture finale de L2-42 (D382) — (a) une bande haute ou gauche d'une flottante que couvre en partie une flottante plus récente, sans en couvrir le coin, garde sa zone et vole quelques pixels de pointeur à celle de devant : la retirer ou la découper ; (b) un événement d'une autre fenêtre, ou un changement de bureau sur l'autre écran, cache l'encart affiché : ne cacher que pour la fenêtre visée, son bureau ou son écran ; (c) sous un plein écran vrai, les bandes des flottantes cachées derrière restent posées sur la couche Top : éprouver si elles prennent le pointeur, et sinon écarter tout le bureau ; (d) les valeurs de repli des jetons dans `EtatFenetres.qml` recopient `tokens.toml` et `motion.toml` : un repli neutre tant que les jetons ne sont pas chargés — **fait (D385), recette validée à l'écran le 18 décembre 2026** : bandes découpées par les flottantes plus récentes, encart caché seulement par ce qui touche sa fenêtre, son bureau ou son écran, bureau d'un plein écran vrai écarté (le calque Top n'y prenait déjà plus le pointeur, éprouvé en Hyprland imbriqué), jetons `null` tant que le thème manque |
| L2-101 | B | Fait | Navigation à deux écrans — **fait (D389), recette validée à l'écran le 18 décembre 2026** : `SUPER + n`, `SUPER` + molette, le clic et la molette sur la presqu'île changent le bureau de l'écran sous le pointeur, échangé avec l'autre écran s'il l'affiche ; capot fermé, l'écran externe affiche aussitôt le bureau de l'écran interne ; recopie écartée |
| L2-102 | B | Fait | Agencement des écrans — **fait (D390 à D392), recette validée à l'écran le 19 décembre 2026** : avancé de L3-10 ; page Écran des Paramètres avec un plan où l'on fait glisser les écrans, « Identifier », et par écran l'allumage, la résolution, la fréquence, l'échelle et la rotation ; agencement retenu par ensemble d'écrans branchés ; réglage essayé 15 s sous un minuteur de systemd |
| L2-103 | C | Fait | Agencement des écrans, suites mineures de la relecture finale de L2-102 — **fait (D393)** : (a) le fichier d'état est relu avant chaque écriture, et copié en `ecrans.lua.copie` quand la coque ne sait pas le lire ; (b) un écran dont la description commence celle d'un autre écran branché est visé par son port |
| L2-104 | B | Écrit | Course du verrou à l'échéance d'hyprlock — `test_sans_onlocklocked_relais_a_l_echeance` échoue environ une fois sur quarante, sur `main` comme sur la branche de L2-52 : à l'échéance de 2,5 s sans `onLockLocked`, `dunei-verrou` passe parfois par la voie « verrou non pris » (`kill -KILL`) au lieu du relais à la coque qui tient (`kill -TERM`) ; chercher la cause dans le script avant de toucher au test |

### Lot 3 — la bascule

| Réf | Ch. | Nature | Élément |
| --- | --- | --- | --- |
| L3-01 | A | Configuré | Portails de bureau — installation et configuration |
| L3-02 | A | Configuré | Portail de partage d'écran — visioconférence |
| L3-03 | A | Configuré | Portail de sélection de fichiers |
| L3-04 | A | Configuré | Portail d'apparence — teinte aux applications en bac à sable |
| L3-05 | A | Offert | Service Bluetooth — vérification ; y éprouver le changement de sortie audio par un casque Bluetooth, réserve de la recette de sortie du lot 1 (D78) — le passage de la sortie audio au casque Bluetooth (Bose NC 700, appairé le 2026-11-02) est fait par WirePlumber sans réglage ; à confirmer à la recette de L2-14 |
| L3-06 | A | Offert | Service d'impression — vérification |
| L3-07 | A | Configuré | Service de montage des volumes amovibles |
| L3-08 | B | Écrit | Interface de montage et d'éjection des volumes |
| L3-09 | B | Écrit | Interface d'appairage Bluetooth — l'appairage sans code (casques, enceintes, souris) est fait dans le popover (L2-14, D107) ; reste l'agent d'appairage BlueZ pour les appareils à code (clavier, téléphone), que Quickshell ne fournit pas |
| L3-10 | B | Retiré | Interface d'agencement multi-écran — **avancée au lot 2 (L2-102, D389)** |
| L3-11 | E | Configuré | Appliquer la grille de sélection du chapitre 12 — terminal : kitty, provisoire depuis L1-18, face à Konsole, seul candidat de la famille coopérative (D52) |
| L3-12 | E | Configuré | Gestionnaire de fichiers |
| L3-13 | E | Configuré | Éditeur de texte |
| L3-14 | E | Configuré | Visionneuse d'images |
| L3-15 | E | Configuré | Lecteur de documents |
| L3-16 | E | Configuré | Gestionnaire d'archives |
| L3-17 | E | Configuré | Lecteur multimédia — neutre colorimétrique en plein écran |
| L3-18 | E | Configuré | Calculatrice |
| L3-19 | E | Configuré | Moniteur système |
| L3-20 | E | Configuré | Navigateur — installation et configuration |
| L3-21 | E | Configuré | Client de visioconférence |
| L3-22 | E | Configuré | Client de messagerie |
| L3-23 | E | Configuré | Environnement de développement avec Code - OSS dans `extra` (D250). Installation et démarrage local vérifiés sur Caladan avec un projet Next.js. Navigation TypeScript à confirmer à l’écran. |
| L3-24 | E | Configuré | Impression — outil tiers assumé visible |
| L3-25 | E | Écrit | Recenser les applications de palier D et leur traitement |
| L3-26 | A | Configuré | Améliorer l'atelier de développement par IA (L1-26) au fil des irritants relevés à l'usage ; premier constat : `~/CLAUDE.md` double `~/.claude/RTK.md` ; serveur de langage Python (`pyright-lsp`) posé à l'essai, à juger à l'usage sur une feature Python (D164) |
| L3-27 | B | Écrit | Écouteurs LE Audio seuls, à éprouver avec un appareil (suite de L2-57, D343) — l'exécutable d'appairage force le transport `bredr` pour tout appareil audio (D107), si bien que des écouteurs qui ne parlent que LE Audio restent introuvables ; choisir le transport exige de lire les services annoncés par l'appareil, sans jamais appairer en LE un appareil double comme le Bose NC 700 ; Nicolas n'en a pas et n'en prévoit pas : la ligne attend un appareil pour l'épreuve |

## Backlog — lots 4 et 5

### Lot 4 — accord visuel

| Réf | Ch. | Nature | Élément |
| --- | --- | --- | --- |
| L4-01 | C | Écrit | Cible Qt — brancher et valider sur applications réelles |
| L4-02 | C | Écrit | Cible GTK 3 — brancher et valider |
| L4-03 | C | Écrit | Cible GTK 4 — brancher et valider ; traiter les fonds pleins sémantiques de libadwaita (D12) |
| L4-04 | C | Écrit | Valider le contrat minimal : fond E1, police, accent |
| L4-05 | C | Écrit | Convergence du rayon de fenêtre — seule convergence géométrique |
| L4-06 | C | Écrit | Extraction de teinte depuis le fond d'écran |
| L4-07 | C | Écrit | Cache de thème indexé par empreinte d'image |
| L4-08 | C | Écrit | Mécanisme de surcharge — teinte et chroma hors de la source |
| L4-09 | C | Écrit | Rechargement à chaud vérifié sur session vivante |
| L4-10 | C | Écrit | Palette catégorielle — génération et écart angulaire vérifié |
| L4-11 | B | Écrit | Panneau de thème — aperçu à chaud, écrit dans la surcharge |
| L4-12 | D | Écrit | Thème d'icônes et chaîne d'héritage, noms freedesktop — **en cours (D101)** : première tranche faite, avancée avant L2-11 pour que le popover réseau soit dessiné avec ses vraies icônes ; thème XDG « DuneI » (`generated/icons/DuneI`, héritage lu dans `tokens.toml`), 50 noms freedesktop en `-symbolic` et `-fill-symbolic`, table `icones/correspondances.toml` (groupes `[barre]` et `[reseau]`), SVG Phosphor 2.1.1 (MIT) en bold et fill versionnés sous `icones/phosphor/`, `make phosphor` (rafraîchissement manuel) et `make icones`, destination `icones` de `deploy.py` (lien, `settings.ini` GTK 3 et 4, `gsettings`), `//@ pragma IconTheme DuneI` dans les cinq coques ; graisse bold retenue à l'écran ; reste : icônes-objet bicolores, premier lot par fréquence d'apparition, Qt (L2-49) |
| L4-13 | D | Écrit | Icônes-objet — dossiers et variantes |
| L4-14 | D | Écrit | Icônes-objet — types de fichiers génériques |
| L4-15 | D | Écrit | Icônes-objet — disques, périphériques, paquets, corbeille |
| L4-16 | D | Écrit | Symboliques d'action — les vingt à très haute fréquence |
| L4-17 | D | Écrit | Symboliques d'état — réseau, batterie, volume, Bluetooth |
| L4-18 | D | Écrit | Symboliques de dialogue — couleurs sémantiques invariantes |
| L4-19 | D | Écrit | Bascule contour → plein à l'état sélectionné actif |
| L4-20 | D | Écrit | Règle du fond d'accent — bascule en monochrome sur-accent |
| L4-21 | D | Écrit | Vérifier la recoloration symbolique côté Qt |
| L4-22 | D | Écrit | Vérifier le rendu bicolore à 16 px sur écran réel |
| L4-23 | D | Écrit | Fond d'écran original — chaleur, pas de vide sidéral |
| L4-24 | E | Écrit | Thème du navigateur généré depuis la source de vérité |
| L4-25 | E | Écrit | Coloration syntaxique par la palette catégorielle |
| L4-26 | E | Écrit | Thème de l'environnement de développement |
| L4-27 | C | Écrit | Arbitrer le traitement des dossiers étiquetés |
| L4-28 | B | Écrit | Revue complète de Dolphin et des applications Qt, suite de L2-49 — style Darkly, par exception AUR compilée avec `makepkg` (D56), réglé par un `darklyrc` généré depuis les jetons (rayons, transparence, contraste), avec version et sha256 épinglées, crochet pacman qui recompile après une montée de Qt, `kdecoration` ou `libplasma`, et test du chargement du style ; refonte de la disposition de Dolphin sur le modèle de Paramètres (barre d'outils réduite par `dolphinui.rc`, colonne d'emplacements, menu hamburger) ; L2-49 se limite à une même langue sous Breeze, choix de Nicolas du 17 décembre 2026 |

### Lot 5 — écrans système et voix

| Réf | Ch. | Nature | Élément |
| --- | --- | --- | --- |
| L5-01 | B | Écrit | Écran de réglages — coquille et navigation — **fait, fusionné (PR #60, D165)** : application Paramètres de la coque (`coque/Parametres/`), construite au clic dans le processus de la coque (ouverture en 57 à 59 ms en médiane) ; barre latérale à recherche et vignettes en verre, pages inscrites à un registre, sous-pages empilées, défilement lissé ; IPC `parametres ouvrir <page>` ; trois pages livrées, Wi-Fi, Filaire et VPN (L2-65) ; relief « Doux » de la maquette v4 |
| L5-02 | B | Écrit | Panneau — écrans |
| L5-03 | B | Écrit | Panneau — réseau |
| L5-04 | B | Écrit | Panneau — audio |
| L5-05 | B | Écrit | Panneau — énergie et veille |
| L5-06 | B | Écrit | Panneau — Bluetooth |
| L5-07 | B | Écrit | Panneau — périphériques d'entrée |
| L5-08 | B | Écrit | Panneau — raccourcis clavier |
| L5-09 | B | Écrit | Panneau — apparence, renvoyant au panneau de thème — **en grande partie fait par L2-52 (D399)** : reste le renvoi au panneau de thème (L4-11) |
| L5-10 | B | Écrit | Panneau — applications par défaut |
| L5-11 | B | Écrit | Panneau — date, heure, langue |
| L5-12 | B | Mixte | Écran de connexion — spectacle, couleur franche ; remplace tuigreet (greetd, `systeme/etc/greetd/dunei.toml`, L1-10, D49) : ReGreet, ou un écran en QML avec Quickshell (`Quickshell.Services.Greetd`) ; ferme la commande libre (F2) de tuigreet, limite acceptée à L1-10 |
| L5-13 | B | Configuré | Amorçage silencieux — habiller aussi l'invite du PIN du chiffrement, écran texte brut à son arrivée (L1-25, D53) |
| L5-14 | B | Écrit | Fenêtre « À propos » — seul lieu d'apparition de l'identité |
| L5-15 | F | Écrit | Vérifier l'absence d'identité partout ailleurs |
| L5-16 | F | Écrit | Catalogue de messages — erreurs |
| L5-17 | F | Écrit | Catalogue — confirmations et actions destructrices |
| L5-18 | F | Écrit | Catalogue — notifications |
| L5-19 | F | Écrit | Libellés de boutons — verbes, jamais « OK » |
| L5-20 | F | Écrit | Vérification des plafonds de longueur |
| L5-21 | F | Configuré | Propager le préfixe `dunei` aux emplacements canoniques |
| L5-22 | A | Écrit | Stratégie de sauvegarde et de restauration |
| L5-23 | A | Écrit | Finaliser le carnet d'installation à partir du réel |
| L5-24 | F | Écrit | Dette documentaire — voir la table ci-dessous |
| L5-25 | F | Écrit | Rédiger le chapitre des écrans système |
| L5-26 | F | Écrit | Mettre à jour le journal des décisions |
| L5-27 | — | Écrit | Vérifications automatiques — étage 1 de la recette |
| L5-28 | — | Écrit | Grille de conformité par écran — étage 2 |
| L5-29 | — | Écrit | Passe de regard complète — étage 3 |
| L5-30 | — | Écrit | Résorber les points ouverts de l'annexe C |
| L5-31 | C | Écrit | Voix de DuneI — remplacer les sons KDE Ocean de L2-68 par une voix propre : une corde ancienne, sablonneuse et brève, enregistrée ou de synthèse modale (quatre tours de Karplus-Strong n'ont pas convaincu, D185). Pistes : cielago, sietch, dunes chantantes, crysknife, bouclier, corne lointaine, variantes du pas sans rythme, espace acoustique unique, jour et nuit, une tonalité par machine, la teinte du thème en note. Maquette et cheminement dans l'atelier, `maquettes/son-notifications/` |

**Volume total : 193 éléments** — 143 écrits, 43 configurés, 5 offerts, 2 mixtes.

Les deux tiers du travail sont de l'écrit, et les trois quarts de cet écrit se concentrent sur la coque et les écrans système. C'est cohérent avec la stratégie retenue, et c'est là que tout le risque se trouve.

### Dette documentaire — détail de L5-24

Relevée à la lecture de la bible v0.4. Aucune n'est bloquante ; toutes sont des pièges pour un lecteur futur.

| Défaut | Constat |
| --- | --- |
| Renvoi au « principe 7 » au chapitre 7 | Le chapitre 1 énonce désormais six principes, le clavier étant le sixième. Le renvoi doit devenir « principe 6 » |
| L'annexe B n'existe pas | Les annexes vont de A à C. Plus rien ne la cite, donc ce n'est plus qu'une lettre manquante — à combler ou à relettrer |
| L'annexe D est périmée | Elle décrit la note de direction comme faisant deux pages et ne mentionne pas ce document |
| Le chapitre des écrans système | Signalé non écrit à l'annexe C. Devient un livrable, rédigé au lot 5 à partir de ce qui aura été construit |

## Définition de terminé et recette

### Pour un élément écrit

Cinq conditions, vérifiables et non négociables. Un élément qui n'en satisfait pas une n'est pas terminé, quel que soit son état apparent.

1. **Rattaché à une primitive existante.** L'annexe E le dit : si un composant semble réclamer une exception, c'est presque toujours qu'il a été mal rattaché. On n'invente pas de primitive.
2. **Aucune valeur en dur.** Couleur, durée, dimension : tout vient des sources de vérité. Une valeur recopiée à la main est un défaut, au même titre qu'un bogue.
3. **Transition nommée** parmi les sept du vocabulaire. Inventer une durée est une faute.
4. **Les six états traités**, et pas seulement ceux qu'on a sous la main au moment de coder. Le sélectionné-inactif est celui qu'on oublie systématiquement, et c'est celui qui fait tout le travail en tuilage.
5. **Sobre en ressources.** Sans budget chiffré, l'usage des ressources est optimisé : une surface qui n'est pas visible en permanence se charge à la demande et se libère à la fermeture, et l'élément est relevé avant sa fusion (processeur au repos, mémoire), pour qu'une dérive se voie à la feature qui la cause (D80).

### Pour un élément configuré

Le contrat minimal du chapitre 10, par ordre d'importance : fond de fenêtre à E1, police d'interface, couleur d'accent. Les trois font l'essentiel de la cohérence perçue. La divergence géométrique est conforme et ne donne jamais lieu à un ticket.

### La recette visuelle

« Magnifique » est la condition d'acceptation. Elle n'est opposable que découpée en trois étages, du plus mécanique au plus humain.

| Étage | Ce qui juge | Contenu |
| --- | --- | --- |
| 1 | La machine | Plafond de gamut, contraste APCA, écart angulaire des teintes catégorielles, absence de valeurs en dur, intégrité des fichiers générés |
| 2 | La grille de conformité | Par écran, la liste des interdits de l'annexe A. Pas une appréciation : un sheen sans dithering est un défaut au même titre qu'un plantage |
| 3 | Le regard | Le seul endroit où le goût opère |

> **Le regard peut refuser. Il ne peut pas ajouter de règle.**

S'il refuse quelque chose de conforme, c'est que la bible est incomplète — et c'est la bible qu'on corrige, pas le composant en particulier. Sans cette règle, les règles se multiplient au fil des humeurs et le système devient invérifiable.

### Le registre des dérogations

Toute dérogation accordée s'écrit dans le journal des décisions, avec sa raison et son périmètre. **Une dérogation non écrite est un défaut.** C'est la parade au risque numéro un.

## Risques

| Gravité | Risque | Parade |
| --- | --- | --- |
| **Élevé** | **L'érosion par exceptions.** Les systèmes de design ne se délitent jamais d'un coup : ils se délitent par accumulation de « juste cette fois » | Grille de conformité à l'étage 2. Registre des dérogations. Règle du regard qui ne peut pas ajouter de règle |
| **Élevé** | **L'oubli des services transverses.** Ils ne se voient dans aucune capture d'écran, et leur absence rend le système inutilisable | Ils sont au backlog nommément, aux lots 2 et 3, avant les éléments visibles qui en dépendent |
| Moyen | **La dérive des valeurs recopiées.** Une valeur recopiée dérive de quelques pour cent sans que personne ne le remarque, jusqu'à ce que le système paraisse vaguement désaccordé | Fichiers générés versionnés mais interdits à l'édition, avertissement en première ligne. Vérification à l'étage 1 |
| Moyen | **La contamination par la machine bricolée.** Une configuration héritée par accident survit indéfiniment et personne ne sait plus pourquoi elle est là | Rien n'entre dans DuneI sans passer par la procédure d'installation du lot 1 |
| Moyen | **L'emprunt qui apporte son design.** Un composant repris embarque ses rayons, ses durées et ses accents, et le conflit ne se voit qu'une fois qu'il est partout | Test d'emprunt : toute valeur en dur remplacée par un token avant intégration |
| Faible | **L'écran de réglages qui gonfle.** Un panneau de contrôle central attire tout ce qui n'a pas trouvé sa place ailleurs | Il grandit panneau par panneau, chacun rattaché à une fonction réelle. Un panneau sans fonction correspondante n'existe pas |

## Décisions du cadrage

À reporter au journal des décisions. Chacune ferme un débat et n'a pas à être rouverte pendant la 1.0.

| # | Décision | Raison |
| --- | --- | --- |
| 1 | La 1.0 est une machine de référence, pas une flotte | La flotte n'exige aucune réécriture : le moteur de thème est déjà paramétré par teinte |
| 2 | La machine principale peut casser ; les trous durables, non | Contrainte de séquencement, pas de périmètre |
| 3 | Le jeu sort de la 1.0 ; un jeu est une fenêtre lambda de couche 2 | Supprime un lot entier sans rien coûter au reste |
| 4 | Le budget de rendu et les paliers matériels sont supprimés | Ajoutait du travail pour rien ; on ne se restreint pas sur l'apparence |
| 5 | Le chantier fonctions système est dissous entre socle et coque | Il confondait le service, qui est offert, et le contrôle, qui est notre travail |
| 6 | Stratégie de coque maison sur socle existant | Seule stratégie qui rend la bible opposable ligne par ligne |
| 7 | L'emprunt de code est autorisé, l'emprunt de design est interdit | Un design tiers entre en conflit silencieux avec la bible |
| 8 | On prend la suite applicative de la famille dominante, pas son bureau | Le bureau est la stratégie 3, écartée. Il introduirait une identité étrangère |
| 9 | L'écran de réglages est écrit par nous, panneau par panneau | L'application de réglages du bureau est trop étrangère, et la moitié de ses panneaux serait inerte |
| 10 | L'impression est la seule exception à un outil tiers visible | Très mauvais investissement pour un écran vu deux fois par mois |
| 11 | Pas de phase de mise en beauté ; la beauté est une condition d'acceptation | La coque naît thématisée, puisqu'elle est écrite au-dessus des tokens |
| 12 | Le regard peut refuser, il ne peut pas ajouter de règle | Sans quoi les règles se multiplient et le système devient invérifiable |

## Points ouverts

Ils ne bloquent pas le démarrage. Chacun se tranche au lot indiqué, sur du réel plutôt qu'à l'aveugle.

| Sujet | Se tranche au | Nature |
| --- | --- | --- |
| Choix nominatif des applications, une fois la grille appliquée | Lot 3 | Décision technique |
| Sort des applications en bac à sable, tributaires d'une teinte approchée | Lot 3 | Arbitrage |
| Recoloration symbolique côté Qt | Lot 4 | Vérification au montage |
| Rendu du bicolore à 16 px | Lot 4 | Vérification sur écran réel |
| Format symbolique de GTK 4 et ses états | Lot 4 | Vérification au montage |
| Dossiers étiquetés et palette catégorielle | Lot 4 | Arbitrage |
| Graisse d'accentuation : 500 ou 600 | Lot 5 | Calibration sur shell réel |
| Seuils de conteneur | Lot 5 | Validation à l'usage |
| Délais d'infobulle et de barre de défilement | Lot 5 | Validation à l'usage |
| Opacité du voile, une fois le flou en place | Lot 5 | Calibration sur shell réel |
| Disposition du clavier : préférence de l'utilisateur ou fait de la machine (D24) ; une machine sans fichier machine, dont la machine virtuelle de recette, retombe sur le clavier américain. La répétition du chiffrement l'a rendu concret : sans fichier machine, le verrou de session attend la phrase tapée en disposition américaine, alors que l'invite du disque la prend en `uk` (`/etc/vconsole.conf`). `caladan`, qui a son fichier, n'est pas touché. Distinct du piège de l'ISO, résolu par `loadkeys uk` (D73) | Lot 1 (L1-25) | Arbitrage |

Le choix de la distribution de base et du compositeur, précédemment ouverts, sont tranchés : Arch Linux et Hyprland. Voir le carnet d'installation du lot 1.

## Historique des versions

| Version | Date | Changement |
| --- | --- | --- |
| 1.90 | 2026-12-02 | L2-29 fait (D290 à D296), recette à l'écran en attente ; L2-52 précisé, la luminosité rejoindra le popover du thème ; ajout de L2-88, présence du matériel dans la recherche des Paramètres ; 197 éléments |
| 1.91 | 2026-12-03 | L2-29 : recette validée ; accélération de la touche tenue (D297) |
| 1.92 | 2026-12-03 | L2-28 : recette validée à l'écran, sauf sur `arrakis-core` |
| 1.93 | 2026-12-03 | L2-88 fait (D298), recette validée à l'écran |
| 1.94 | 2026-12-03 | L2-54 fait (D299), recette validée à l'écran |
| 1.95 | 2026-12-03 | L2-30 fait (D300 à D305), recette à l'écran en attente |
| 1.96 | 2026-12-03 | L2-30 : recette validée à l'écran |
| 1.97 | 2026-12-03 | L2-15 fait (D306 à D314), recette à l'écran en attente ; ajout de L2-89, suites différées de la zone d'état |
| 1.98 | 2026-12-03 | L2-89 : `auClavier` rendu à `PopoverZone` et `MenuZone` ; cotes en dur 14 et 4 de `RangeeZone` ajoutées à la cote 24 |
| 1.99 | 2026-12-03 | Recette de L2-15 validée par Nicolas |
| 2.00 | 2026-12-03 | L2-21 retiré (D315), avec le point (c) de L2-89 |
| 2.23 | 2026-12-17 | L2-38 fait (D376, D377) : avis des mises à jour prêtes, préchargement réparé ; recette validée à l'écran |
| 2.24 | 2026-12-17 | L2-39 fait (D378) : tri hebdomadaire des miroirs par `reflector` ; recette validée |
| 2.26 | 2026-12-18 | L2-49 fait (D379) : thème de plateforme KDE et Breeze pour les applications Qt, paquet local sans portail KDE ; recette validée ; ajout de L2-98, dépôts propres à une machine ; total recompté, 211 éléments |
| 2.27 | 2026-12-18 | L2-98 fait (D380) : dépôts propres à une machine, `multilib` activé par `make paquets` sur `caladan` ; recette validée |
| 2.28 | 2026-12-18 | L2-42 fait (D381 à D384) : encart des pastilles révélé par la gouttière, orange en bascule flottante, vert en agrandissement, barres GTK sans boutons ; recette validée à l'écran ; ajout de L2-99, décorations en Lua de Hyprland 0.58, et de L2-100, suites mineures de la relecture finale ; 213 éléments |
| 2.29 | 2026-12-18 | L2-100 fait (D385) : bandes découpées, événements filtrés par fenêtre, bureau d'un plein écran vrai écarté, repli neutre des jetons ; recette validée à l'écran |
| 2.30 | 2026-12-18 | L2-86 fait (D386, D387) : vague jour/nuit, onde à crête depuis le glyphe après la fin des rechargements ; recette à l'écran en attente |
| 2.31 | 2026-12-18 | L2-86 : recette validée à l'écran, marge de redessin portée à 1 100 ms pour Firefox |
| 2.32 | 2026-12-18 | L1-09 : recette avec écran externe, plantage de la coque à l'ajout d'un écran corrigé (D388) ; ajout de L2-101, fonctionnement à deux écrans |
| 2.33 | 2026-12-18 | L2-101 fait (D389) : navigation à deux écrans, recette validée ; L3-10 avancé au lot 2 (L2-102) |
| 2.34 | 2026-12-19 | L2-102 fait (D390 à D392) : agencement des écrans, recette validée ; ajout de L2-103, suites mineures ; 214 éléments |
| 2.35 | 2026-12-19 | L2-103 fait (D393) : suites mineures de l'agencement des écrans ; 214 éléments |
| 2.36 | 2026-12-19 | Clôture du lot 2 ouverte (D394 à D396) : L2-44, L2-78, L2-79, L2-84 et L2-96 soldés, L2-75 et L2-76 sans objet, huit éléments sortis du lot ; 214 éléments |
| 2.37 | 2026-12-19 | L2-70 fait (D397), recette à l'écran en attente ; 214 éléments |
| 2.38 | 2026-12-19 | L2-52 fait (D398, D399), en page des Paramètres et non plus en popover ; L5-09 en grande partie fait ; ajout de L2-104, course du verrou ; 215 éléments |
| 2.39 | 2026-12-20 | Recette de L2-52 validée à l'écran |
| 2.25 | 2026-12-17 | L2-49 cadré : même langue sous Breeze ; ajout de L4-28, revue complète de Dolphin avec Darkly et sa disposition |
| 2.22 | 2026-12-14 | L2-36 fait (D375) : localiser le pointeur, Ctrl gauche tenu 0,5 s, ondes à l'accent ; recette validée à l'écran |
| 2.21 | 2026-12-14 | Statuts périmés corrigés : recette du mode réduit notée pour L2-06, L2-07 et L2-47 (4 novembre 2026, D115), fusion de L2-11 (PR #42), recette de L2-53 et L2-57 (6 décembre 2026, PR #97) |
| 2.20 | 2026-12-13 | L2-35 fait (D374) : ombre marquée de la fenêtre active, légère des autres ; flou des tuiles translucides clos sans code ; recette validée à l'écran |
| 2.19 | 2026-12-13 | Reliquat de L2-33 : molette de la barre latérale de Paramètres, composant `Molette` (D373) ; L2-56 : recette du 4 novembre 2026 notée, la ligne la disait encore en attente |
| 2.18 | 2026-12-13 | L2-33 fait (D370 à D372), recette validée à l'écran, PR #103 fusionnée |
| 2.17 | 2026-12-08 | L2-97 fait (D368, D369), recette du jour validée à l'écran |
| 2.16 | 2026-12-08 | L2-66 : recette à l'écran validée par Nicolas, sauf le creux du jour, qui devient L2-97 (D367) ; PR #101 fusionnée ; 206 éléments |
| 2.15 | 2026-12-08 | L2-66 écrit (D360 à D366) : page Son de Paramètres, recette à l'écran en attente ; ajout de L2-92 à L2-96, suites de L2-66 ; 205 éléments |
| 2.14 | 2026-12-06 | L2-63 : recette à l'écran validée par Nicolas, PR #100 fusionnée ; 200 éléments |
| 2.13 | 2026-12-06 | L2-63 écrit (D359) : cache de miniatures de la galerie, recette à l'écran en attente ; 200 éléments |
| 2.12 | 2026-12-06 | L2-59 : recette à l'écran validée par Nicolas, PR #99 fusionnée ; 200 éléments |
| 2.11 | 2026-12-06 | L2-59 écrit (D354 à D358) : suites du mouvement, recette à l'écran en attente ; 200 éléments |
| 2.10 | 2026-12-06 | L2-58 : recette à l'écran validée par Nicolas, PR #98 fusionnée ; 200 éléments |
| 2.09 | 2026-12-06 | L2-58 fait (D352, D353) : le cadre des surfaces surgissantes non hébergées se déploie depuis son ancre et leur fenêtre ne disparaît qu'au repos ; L2-06 renvoie à L2-58 ; recette à l'écran en attente ; 200 éléments |
| 2.08 | 2026-12-05 | L2-57 et L2-53 faits (D339 à D351, relecture finale comprise), recette validée le 2026-12-06 ; ajout de L3-27, écouteurs LE Audio à éprouver avec un appareil ; L2-78 reçoit quatre tests instables en parallèle et les scénarios Bluetooth qui touchent l'adaptateur réel ; L2-58 élagué (chevron fait par L2-65, menu du bureau retiré par D331) ; 200 éléments |
| 2.07 | 2026-12-05 | Recette de L2-62, L2-90 (sauf (a) et (h)) et L2-91 validée à l'écran par Nicolas ; PR #96 fusionnée |
| 2.06 | 2026-12-04 | L2-62 fait (D338) ; L2-90 soldé sauf (a), avec un point (h) relevé, et L2-91 soldé (D332 à D337), en attente de recette ; L2-65 et L5-01 notés fusionnés (PR #60) |
| 2.05 | 2026-12-04 | L2-32 fusionné ; L2-20 retiré (D331) |
| 2.04 | 2026-12-04 | Recette de L2-32 (D327 à D330) : navigation validée ; blocage de l'ouverture de Paramètres corrigé à la source (`GroupeClavier`), page par défaut Notifications, recherche Bluetooth au bouton, marque de la jauge et du chevron des dépliants ; L2-90 (a) et L2-91 (a) mis à jour |
| 2.03 | 2026-12-04 | L2-90 allégé après la relecture finale de L2-32 : première touche d'un popover ouvert à la souris qui ne fait que montrer le curseur (D321 amendée), `Maj + Tab` qui le révèle, touches tenues sans répétition, fondu de l'activité des recherches Réseau et Bluetooth, deux propriétaires du curseur levés sur la jauge de luminosité (`marquePropre`) ; restent (a), (b), (d), (e), (f), (g) |
| 2.02 | 2026-12-04 | L2-32, L2-55 et L2-77 faits, recette à l'écran en attente (D317 à D326) ; L2-89 (a) abandonné ; ajout de L2-90 (suites de la navigation clavier) et de L2-91 (marque P2, retouches et hygiène) ; 199 éléments |
| 2.01 | 2026-12-04 | L2-89 : sens de la molette vérifié à l'écran, amplitude au pavé tactile ajoutée en (e) (D316) |
| 1.89 | 2026-12-02 | L2-31 fait : dix copies, pied d'aide retiré (D289), recette validée à l'écran |
| 1.88 | 2026-12-02 | L2-31 fait (D282 à D288), recette à l'écran en attente ; prochaine étape : recette de L2-31 puis L2-29, la suite du lot 2 |
| 1.87 | 2026-12-02 | Ajout de L2-87, fait (D279 à D281) : suite de tests en parallèle ; prochaine étape : la suite du lot 2 |
| 1.86 | 2026-12-01 | L2-08 : la surveillance de `Relance` meurt avec sa coque (D278), correctif des ralentissements périodiques ; prochaine étape : la suite du lot 2 |
| 1.85 | 2026-12-01 | L2-28 fait (D271 à D277), recette à l'écran en attente ; prochaine étape : recette de L2-28 puis la suite du lot 2 |
| 1.84 | 2026-11-30 | L2-26 fait (D261 à D270), forme de la proposition validée à l'écran ; ajout de L2-86, transition jour/nuit en vague ; prochaine étape : L2-28 ; 196 éléments |
| 1.83 | 2026-11-29 | L2-25 fait (D251 à D260), recette validée à l'écran ; prochaine étape : L2-26, le démon de thème |
| 1.82 | 2026-11-29 | Les trois raccourcis de capture enregistrent dans `~/Documents/Images/Captures` (complément de D79) |
| 1.81 | 2026-11-29 | L3-23 en recette sur Caladan (D250). |
| 1.80 | 2026-11-29 | L2-37 fait (D241 à D249), recette validée à l'écran ; prochaine étape : L2-25, le trousseau de secrets ; L2-22 noté recetté (D239, D240) ; 195 éléments |
| 1.79 | 2026-11-28 | L2-22 en voie B (D236 à D238), recette à l'écran en attente ; L2-85 retiré avec la pastille ; 195 éléments |
| 1.78 | 2026-11-26 | L2-22 fait (D226 à D234), recette à l'écran en attente ; ajout de L2-85, pastille sur la date des petits écrans ; 196 éléments |
| 1.77 | 2026-11-24 | L2-24 fait (D222 à D225), recette validée ; 195 éléments |
| 1.76 | 2026-11-24 | L2-48 fait (D220, D221), recette validée ; 195 éléments |
| 1.75 | 2026-11-24 | L2-82 et L2-83 faits (D218, D219), recette de L2-82 validée ; ajout de L2-84, mineurs du calcul ; 195 éléments |
| 1.74 | 2026-11-24 | L2-82 en recette (D218) ; ajout de L2-83, montants répondus en dollars ; 194 éléments |
| 1.73 | 2026-11-24 | L2-74 fait, recette validée ; 193 éléments |
| 1.72 | 2026-11-24 | L2-74 en recette (D216, D217), plus aucune dette ouverte ; ajout de L2-82, réponses inventées par qalc ; 193 éléments |
| 1.71 | 2026-11-24 | L2-81 fait, recette validée ; 192 éléments |
| 1.70 | 2026-11-24 | L2-81 en recette (D215), L2-74 réduit à (a), (c), (e), (f) et (h) ; 192 éléments |
| 1.69 | 2026-11-24 | L2-80 fait, recette validée ; 192 éléments |
| 1.68 | 2026-11-23 | L2-80 en recette (D211 à D214), L2-79 réduit à (a) et (i) avec les mineurs différés de la branche, ajout de L2-81, lanceur sur `Scene` ; 192 éléments |
| 1.67 | 2026-11-23 | L2-23 fait : recette validée, « Déconnexion » devient « Quitter Hyprland » (D210) |
| 1.66 | 2026-11-23 | L2-23 en recette (D204 à D209) ; ajout de L2-80, reprise du sélecteur de fenêtres sur `Scene` ; 191 éléments |
| 1.65 | 2026-11-23 | L2-18 retiré : pas de sélecteur de bureaux (D203) ; 190 éléments |
| 1.0 | 2026-10-12 | Version initiale, 137 éléments |
| 1.64 | 2026-11-21 | L2-79 : la relecture finale de L2-17 règle `Backtab` sans SUPER, les commentaires réglementaires, la tolérance du test, l'action différée du lanceur écrasant le sélecteur, l'icône commune (`Applications.icone`), le relevé des fenêtres à l'ouverture et le double `HoverHandler` ; restent (a), (c), (d), (f), (g), (h), et (i) pour deux tests graphiques instables relevés par `make check` ; 190 éléments |
| 1.63 | 2026-11-21 | L2-17 fait : sélecteur de fenêtres de la coque, geste tenu de `SUPER + Tab`, raccourci global, neutre pur limité à l'image, plaque d'accent sans anneau (D200 à D202) ; ajout de L2-79, dettes des relectures du sélecteur ; 190 éléments |
| 1.62 | 2026-11-21 | L2-73 fait : le curseur dans toute la coque, une marque unique, la plaque d'accent plate, popovers sans plaque autour des petits contrôles (D197 à D199) ; ajout de L2-75 (activité sur la plaque), L2-76 (mini-courbe sur la plaque), L2-77 (focus d'« Actualiser ») et L2-78 (tests sensibles au minutage) ; 189 éléments |
| 1.61 | 2026-11-20 | Ajout de L2-74, dettes du lanceur relevées par la relecture finale de L2-16 (M2 à M6, M9, M10, ligne « warning » de qalc) ; 185 éléments |
| 1.60 | 2026-11-20 | L2-16 fait : lanceur de la coque, wofi retiré (D190 à D196) ; L2-31 précisé « hors du lanceur » ; ajout de L2-71 (recherche de fichiers), L2-72 (sélecteur d'émojis) et L2-73 (revue contre la règle du curseur) ; 184 éléments |
| 1.59 | 2026-11-18 | L2-69 fait : « Ouvrir » propre à DuneI, clic sur la carte qui ouvre (D189) ; ajout de L2-70, croix de fermeture des cartes ; 181 éléments |
| 1.58 | 2026-11-17 | L2-68 fait : voix KDE Ocean, règles de sonnerie, carte « Son » (D185 à D188) ; ajout de L5-31, voix propre de DuneI ; 180 éléments |
| 1.57 | 2026-11-17 | L2-67 : la bascule du panneau est allumée quand les notifications sont actives, cloche ou cloche barrée (D182) ; le panneau mène aux réglages des notifications (D183) ; la page Notifications suit le même sens (D184) |
| 1.56 | 2026-11-17 | L3-26 : serveur de langage Python pour Claude Code, à l'essai (D164) |
| 1.55 | 2026-11-17 | L2-67 fait : cloche à pastille, panneau des notifications en presqu'île latérale, « ne pas déranger » (D176 à D180) |
| 1.54 | 2026-11-16 | L5-01 et L2-65 faits, en attente de fusion : application Paramètres et ses pages Wi-Fi, Filaire et VPN, fenêtre Réseau retirée (D165 à D175) ; L2-66 deviendra une page de l'application ; L2-51 vise désormais la page VPN |
| 1.53 | 2026-11-13 | L2-19 fait : notifications de la coque, dunst retiré (D162) ; L2-66 reportée et L2-65 à refaire de zéro (D163) ; ajout de L2-67 (cloche, historique, « ne pas déranger »), L2-68 (son) et L2-69 (« Ouvrir » de DuneI) ; 179 éléments |
| 1.52 | 2026-11-10 | L2-65 fusionné (PR #54) : recette à l'écran validée (D155 à D157) |
| 1.51 | 2026-11-10 | L2-54 : la saisie IPv4 vit désormais dans `AvancesReseau`, la sous-page de profil ayant disparu (recette 1 de L2-65, D155) |
| 1.50 | 2026-11-09 | L2-65 réduit à la fenêtre Réseau et fait, en attente de fusion (D149 à D154) ; ajout de L2-66 (fenêtre Son, détachée de L2-65, D153) ; 176 éléments |
| 1.49 | 2026-11-08 | L2-12 fusionné (PR #52) ; L2-13 fait : indicateur d'énergie, popover du profil et alerte de la presqu'île (D145 à D148) ; 175 éléments |
| 1.48 | 2026-11-08 | L2-12 fait, en attente de fusion : indicateur audio, popover du son et presqu'île-jauge (D138 à D144) ; ajout de L2-65 (alléger la fenêtre Réseau puis créer la fenêtre Son) ; 175 éléments |
| 1.47 | 2026-11-08 | L2-61 fait : verre propre de la presqu'île et colonne des fenêtres de réglages (D136, D137) ; popovers gardés à 60 % ; 174 éléments |
| 1.46 | 2026-11-07 | L2-60 : correctifs de recette (préchauffage, surface de hauteur constante, D132 et D133) et mémoire de la coque (`MemoryTHP=madvise`, D134) ; gros dossier accepté (D135) ; ajout de L2-63 (cache de vignettes sur disque) et de L2-64 (pages géantes du système) ; 174 éléments |
| 1.45 | 2026-11-07 | L2-60 fait : galerie de fonds dans la presqu'île (D124 à D131) ; L2-48 fait en partie (changement de module) ; 172 éléments |
| 1.44 | 2026-11-06 | L2-27 fait : fond d'écran en calque de la coque (D121 à D123) ; ajout de L2-60 (galerie), L2-61 (verre du jour) et L2-62 (`systemBarHeight`) ; 172 éléments |
| 1.43 | 2026-11-05 | L1-26 : Codex ajouté à l'atelier comme second agent (D119) |
| 1.42 | 2026-11-05 | L1-09 : fenêtre du double appui ramenée à 0,4 s (D120) ; ajout de L1-27, mise à jour du BIOS |
| 1.41 | 2026-11-04 | L2-07, L2-47 et L2-56 faits, L2-06 fait pour les popovers de la barre (D110 à D118), recette validée le 2026-11-04 ; ajout de L2-58 (mouvement des menus, listes, infobulles et chevron) et de L2-59 (suites du mouvement) ; L2-12 et L2-13 héritent du popover hébergé ; recompte du backlog : 168 éléments (119 écrits), les deux lignes de L2-58 et L2-59 s'ajoutant aux 166 lignes déjà présentes, que le décompte annonçait à 164 depuis avant cette branche |
| 1.40 | 2026-11-03 | L2-14 validé à l'écran : appairage, reconnexion automatique, exclusion et fermeture des popovers |
| 1.39 | 2026-11-03 | L2-14 : appairage par `dunei-bluetooth-appairer` après la recette ; ajout de L2-56 (animations entre popovers) et de L2-57 (suites du popover Bluetooth) |
| 1.38 | 2026-11-03 | L2-14 fait, en attente de recette : popover Bluetooth, popovers de la barre exclusifs et fermés au départ de la souris (D107, D108) ; L3-09 réduit à l'appairage à code ; L3-05 annoté |
| 1.37 | 2026-11-02 | L2-50 fait : jour thématisé retiré, trois thèmes, repli d'un couple retiré (D102) |
| 1.36 | 2026-11-02 | L1-09 : double appui du bouton marche pendant la session (D106) |
| 1.35 | 2026-11-02 | Relecture finale de L2-11 : `nm-applet` retiré (décidé, plus à constater) ; ajout de L2-53 (recherche partagée), L2-54 (saisie IPv4 protégée des relectures) et L2-55 (rangées du popover réseau au clavier) ; recompte exact, 164 éléments ; L2-45 reçoit l'ombre non évidée de la presqu'île |
| 1.34 | 2026-11-01 | L2-11 fait (popover D5, fenêtre Réseau D4, VPN minimal), en attente de fusion ; ajout de L2-52 (popover thème et luminosité) ; 161 éléments |
| 1.33 | 2026-11-01 | Ajout de L2-50 (retrait du jour thématisé, D102) et de L2-51 (VPN complet de la fenêtre Réseau : import, identifiants, sous-page), reporté après l'onglet VPN minimal ; 160 éléments |
| 1.32 | 2026-10-31 | L4-12 en cours : première tranche du thème d'icônes DuneI (Phosphor bold) avancée avant L2-11 (D101) ; ajout de L2-49 (thème de plateforme Qt) ; 158 éléments |
| 1.31 | 2026-10-31 | L2-08 reçoit le correctif du masque de saisie de la barre, qui restait sur le Wi-Fi après un réveil, et le survol réservé aux éléments cliquables (D100) |
| 1.30 | 2026-10-31 | L1-09 reçoit la garde du bouton marche au réveil, contre l'appui fantôme qui rendormait la machine (D99) |
| 1.29 | 2026-10-31 | L2-46 et L2-10 faits : la presqu'île, quatre bureaux (D96 à D98) ; ajout de L2-47 (mouvement réduit dans la coque) et de L2-48 (transitions de la presqu'île) ; 157 éléments |
| 1.28 | 2026-10-26 | L2-08 et L2-09 faits : barre système transparente, texte sur bureau, neuf indicateurs, coque de session (D89 à D95) ; L2-10 déplacé vers la presqu'île, nouvelle ligne L2-46 ; correction de `#120601` en `#0f0703` dans L2-27 ; ombre E2 de la barre sans objet (L2-45) ; VPN non éprouvé faute de VPN sur caladan. 155 éléments |
| 1.27 | 2026-10-25 | L2-04 et L2-05 faits : élévation, verre dépoli le jour et opaque la nuit, matière par shader, tramage IGN (D85, D87, D88) ; L2-41 fermé, non retenu (D86) ; ajout de L2-45, reliquats de l'élévation (rendu des liserés et de l'ombre sous le verre, placement des overlays, tests, robustesse du générateur et des outils, consommation non relevée, ombre E2 de la barre non vue, littéraux admis par `test_hyprland`). 154 éléments |
| 1.26 | 2026-10-25 | L2-40 fait : thèmes statiques, famille et moment (D83, D84) ; le bouton jour/nuit et les paramètres appelleront `dunei-theme` ; ajout de L2-44, reliquats des thèmes (contours du compteur et de la jauge, sélection inactive du jour, états du texte du jour thématisé, animation du knob désactivé, pastilles de la planche, test de `theme.json` supprimé). 153 éléments |
| 1.25 | 2026-10-24 | L2-01, L2-02 et L2-03 faits : bibliothèque de composants (D82) ; L2-19 reçoit sa référence visuelle ; ajout de L2-40 (thèmes statiques clair et sombre), L2-41 (matière et texture), L2-42 (décoration des fenêtres) et L2-43 (thème de curseurs) au lot 2 ; le mode clair quitte les exclusions. 152 éléments |
| 1.24 | 2026-10-22 | L2-34 faite : tokens branchés sur Quickshell (D81) |
| 1.23 | 2026-10-22 | Coque en QML sur Quickshell (D80) : L2-01 précisé, L2-06 compte sept transitions, cinquième condition de la définition de terminé (sobriété en ressources) |
| 1.22 | 2026-10-22 | L2-30 : capture provisoire par hyprshot, rôle `capture` à trois variantes (D79) |
| 1.21 | 2026-10-19 | Recette de sortie du lot 1 passée, deux réserves (D78) : écran externe (L1-09), changement de sortie audio rattaché à L3-05 |
| 1.20 | 2026-10-19 | L1-21 fait : crochet, contrôle GitHub et règle de `main` (D77) |
| 1.19 | 2026-10-19 | L1-25 et L1-03 faits : `caladan` réinstallé, chiffré et recetté (D76) |
| 1.18 | 2026-10-19 | Ajout de L2-39, tri et vérification des miroirs, au lot 2 (D75). 148 éléments |
| 1.17 | 2026-10-18 | L1-25 fait, sauf la réinstallation de `caladan` (D66 à D74) : services système par liste blanche, pare-feu allumé, `PATH` par `/etc/profile.d`, `make chiffrement` et `make phrase`, répétition complète en machine virtuelle ; L1-03 reste ouvert sur la racine de `caladan` jusqu'à sa réinstallation ; L1-04 : `sd-encrypt` posé par `make chiffrement` ; point ouvert sur la disposition du clavier précisé par la répétition. 147 éléments |
| 1.16 | 2026-10-17 | L1-26 fait (D61 à D65) : atelier de développement par IA rejouable ; L1-25 réécrit : réinstallation de `caladan` au lieu du chiffrement sur place, écarts de procédure à corriger d'abord (services non activés, `PATH`) ; ajout de L3-26, améliorer l'atelier ; point ouvert sur la disposition du clavier. 147 éléments |
| 1.15 | 2026-10-17 | L1-02 à L1-06 faits, L1-03 sauf l'écart du chiffrement (D53 à D60) ; ajout de L1-25, chiffrement de `caladan`, au lot 1, et de L2-38, avis de mises à jour prêtes dans la barre, au lot 2 ; L5-13 reçoit l'invite du PIN. 145 éléments |
| 1.14 | 2026-10-16 | L1-18 fait (D52) : kitty conservé, instance unique, pager installé ; L3-11 note les candidats terminaux. 143 éléments |
| 1.13 | 2026-10-16 | L1-10 fait (D49 à D51) : greetd, liste blanche du démarrage, verrou initial ; L5-12 note greetd, `dunei.toml`, la piste Quickshell et la fermeture de F2 ; L2-11, L2-24 et L2-27 notent `session.toml`. 143 éléments |
| 1.12 | 2026-10-16 | L1-09 fait, sauf la recette avec écran externe, en attente ; L2-22 note `SUPER + L` déjà lié, le point de remplacement unique et l'esthétique ouverte ; ajout de L2-37, déverrouillage par empreinte, au lot 2 : il touche le verrouilleur (L2-22), l'agent d'authentification (L2-24) et `sudo`, qui s'écrivent là, alors que la conception visuelle reste au lot 5 (D46) ; relecture finale : dépendance de L1-10 à uwsm, clavier en veille en attente. 143 éléments |
| 1.11 | 2026-10-15 | L1-07 fait : réseau vérifié, `wireless-regdb` installé ; L1-09 reçoit l'extinction du rétroéclairage du clavier ; L2-11 reçoit le sort de `nm-applet` |
| 1.10 | 2026-10-15 | L1-08 fait : `alsa-utils` répare la diode du micro ; L2-12 reçoit le niveau du micro ; décompte des natures corrigé (37 configurés, 2 mixtes) ; nature mixte définie |
| 1.9 | 2026-10-15 | L1-16 fait : raccourcis en données, rôles, grammaire, Compose, touches réservées ; L1-08 reçoit le relevé de la diode du micro ; L2-16, L2-22, L2-28, L2-30 notent leur touche ; ajout de L2-36. 142 éléments |
| 1.8 | 2026-10-14 | L1-12 à L1-15 faits : dwindle, plus de bordure, ombre des flottantes, plein écran nu, décorations Qt ; L2-03 précisé ; ajout de L2-35. 141 éléments |
| 1.7 | 2026-10-14 | L1-17 fait : fragment machine, écrans inconnus, échelle 1,25 ; couvercle avec écran externe ajouté à L1-09 |
| 1.6 | 2026-10-14 | L1-19 et L1-20 faits : polices résolues, chaîne de repli, rendu |
| 1.5 | 2026-10-14 | L1-24 terminé : branchement dans la session réelle |
| 1.4 | 2026-10-14 | L1-23 fait ; L1-24 fait pour les deux générateurs |
| 1.3 | 2026-10-12 | L4-03 : fonds sémantiques (D12) |
| 1.2 | 2026-10-12 | L1-22 fait, L1-24 fait côté tokens |
| 1.1 | 2026-10-12 | L1-01 et L1-11 tranchés (Arch, Hyprland en Lua) ; ajout de L1-22 à L1-24 — conformité du générateur, motion manquant, cible Hyprland Lua. 140 éléments |
