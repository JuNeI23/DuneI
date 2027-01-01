# DuneI — Note de direction

Oct 10, 2026 · @JuneI — révisée le 22 octobre 2026

Version 2.73. Historique en fin de document.

*Pour le chef de projet. La bible complète fait treize chapitres, le backlog cent soixante-quinze lignes ; celle-ci dit ce qu'il faut en retenir pour piloter.*

## En une phrase

Un système d'atelier — dense, silencieux, immédiat — qui se met au service de l'outil qu'on y installe.

## Ce qu'est la 1.0

> **Une machine tourne au quotidien sous DuneI, et elle est belle.**

Trois usages doivent être irréprochables : **développement et travail technique**, **web et bureautique**, **communication — visioconférence et messagerie**. Tout le reste est négociable.

`c``a``ladan` est la machine principale. Casser et reconstruire fait partie de la méthode ; **les trous qui durent, non.** C'est une contrainte de séquencement, pas de périmètre : chaque lot doit laisser la machine en état de servir le soir même.

### Ce que la 1.0 ne contient pas

Ces exclusions sont explicites. Aucune n'est un oubli, et aucune ne se rediscute pendant la 1.0.

| Exclu | Renvoyé à |
| --- | --- |
| Le jeu comme usage de premier plan — pilotes dédiés, couche de compatibilité, manettes | 1.1. En 1.0, un jeu est une fenêtre flottante de couche 2, palier D |
| Le provisionnement de flotte — plusieurs machines, identités multiples | 1.1 |
| La création visuelle — retouche, montage, 3D, production sonore | Non planifié |
| Le mode clair | Révisé le 2026-10-23 : des thèmes statiques clair et sombre entrent au lot 2 (L2-40), à la demande de JuneI. La bible garantissait qu'il reste possible sans réécriture |
| Une image d'installation utilisable par un tiers | Non planifié |
| Toute application originale hors de la coque | Non planifié |

## La stratégie de construction

> **La coque est à nous. Les applications sont empruntées. Le socle est rejouable.**

Trois voies étaient possibles. Assembler des composants existants et les thématiser mène vite à un plafond : ces composants n'ont ni nos six états composables, ni notre vocabulaire de mouvement, ni notre modèle d'élévation. On obtient un rice réussi, pas un système — c'est exactement l'état qu'on veut quitter. Partir d'un bureau intégré et le recolorer offre gratuitement toutes les fonctions système, mais engage un bras de fer permanent contre une identité héritée.

**La voie retenue est la troisième :** le compositeur reste un logiciel tiers, et toute la coque — barre, lanceur, overlays, réglages, spectacle du verrouillage, panneau de thème — est écrite par nous, au-dessus des tokens. C'est la seule qui rende la bible opposable ligne par ligne.

**Ce qu'on n'écrit pas :** la suite applicative. Le chapitre 12 désigne une famille dominante coopérative, et cette famille fournit une suite complète — fichiers, terminal, éditeur, archives, visionneuses, capture, calculatrice. On la prend telle quelle, thématisée au palier B. **Le sur-mesure là où il se voit, l'emprunt là où il ne se voit pas.**

### La règle d'emprunt

Le projet est personnel, sans vocation publique ni commerciale. Piocher dans les projets libres existants est encouragé partout où ça accélère.

> **On emprunte du code, ****o****n s****'****i****nspir****e du de****sign****.**

Ce qu'on prend chez un tiers, c'est de la mécanique : comment dialoguer avec le gestionnaire de réseau, comment dessiner une barre, comment structurer un démon de thème. Ce qu'on ne prend jamais, ce sont ses valeurs — ses rayons, ses durées, ses accents. Un rice repris tel quel entre en conflit silencieux avec la bible, et le conflit ne se voit qu'une fois qu'il est partout.

**Test d'emprunt :** si le code repris contient une couleur, une durée ou une dimension écrite en dur, elle est remplacée par un token avant intégration. Sans exception.

## Les cinq partis pris qui engagent le projet

### 1. La beauté est une exigence, pas un bonus

C'est une contrainte de spécification, pas une intention. Elle se traduit en règles vérifiables — matière des surfaces, précision géométrique, physique du mouvement — et non en appréciations. **Un livrable qui fonctionne mais qui est laid n'est pas conforme.**

**Conséquence de planification :** il n'existe pas de phase de mise en beauté. La coque naît thématisée, puisqu'elle est écrite au-dessus des tokens. **La beauté est une condition d'acceptation de chaque lot, pas une étape finale.**

### 2. Un thème est une fonction à trois variables

La teinte de l'accent, son intensité, la teinte des gris. Rien d'autre. Toutes les autres valeurs sont invariantes. Jusqu'au 29 décembre 2026, il n'y en avait que deux, une teinte et un facteur de chroma ; JuneI a voulu régler les gris à part (D455).

**Ce que ça achète :** on peut créer trente thèmes sans jamais refaire d'audit d'accessibilité, parce que le contraste est garanti par construction : `make check` mesure toutes les combinaisons (D456). **Ce que ça coûte :** aucune exception n'est tolérable. Une seule couleur écrite en dur dans le code fait tomber la garantie.

### 3. Une source de vérité, des générateurs

Deux fichiers contiennent toutes les valeurs du système. Six cibles en sont produites automatiquement, dont les feuilles de style de Qt, GTK 3 et GTK 4.

**Conséquence de planification :** prévoir l'étape de génération dans la chaîne de construction dès le départ. Une valeur recopiée à la main est un défaut, au même titre qu'un bogue — c'est écrit dans la bible et ce n'est pas une formule.

**Le fond d'écran est une entrée qui influe dynamiquement sur la coloration.** N'importe quelle image est acceptée ; le système en extrait une teinte et régénère le reste. Et l'extraction n'est qu'un défaut : **la page « Apparence » permet de régler l'accent, son intensité et les gris à la main, sans ouvrir de fichier** (L4-11), et chaque fond d'écran garde ses réglages.

### 4. La curation bat la thématisation

Une session composée majoritairement d'applications d'une même famille est visuellement calme sans qu'on écrive une ligne de style. Une session moitié-moitié ne le sera jamais, quel que soit le travail de thématisation.

> **Les responsables techniques auront l'intelligence de favoriser Qt ou GTK afin d'avoir le plus d'applications qui se ressemblent.**

**Conséquence de planification :** le choix de la famille dominante se fait **avant** de choisir les applications une par une, pas après. Il est fait : c'est la famille coopérative, celle qui lit le schéma de couleurs du système et l'applique à chaud.

### 5. On unifie la couleur et la typographie, pas la géométrie

Forcer les applications GTK et Qt à coïncider au pixel est un puits sans fond qui casse à chaque mise à jour.

> **Les applications ne ressembleront pas au shell, elles s'accorderont avec lui.**

**Conséquence :** ne pas ouvrir de ticket sur « ce bouton n'a pas le même rayon que le nôtre ». C'est conforme.

## Ce qui est décidé, et ne se rediscute pas

| Domaine | Décision |
| --- | --- |
| Mode | Sombre uniquement ; le mode clair reste possible plus tard sans réécriture |
| Couleur | OKLCH, douze échelons de luminosité fixes, contraste validé en APCA |
| Fenêtrage | Hybride à trois couches : tuilage, flottant, superposition système |
| Typographie | Deux familles, deux graisses, corps à 13 px |
| Iconographie | Trois classes ; les icônes-objet suivent le thème machine |
| Applications | Suite par défaut dans la famille qui coopère avec la thématisation |
| Bureau intégré | **Écarté.** On prend les applications de la famille dominante, pas son environnement de bureau |
| Réglages système | **Écrits par nous**, et remplis panneau par panneau au fil des lots |
| Impression | Seule exception tolérée à un outil tiers visible et non thématisé |
| Identité | Une planète et une teinte par machine |
| Performance | **Aucun budget de rendu, aucun palier matériel.** On ne se restreint pas sur l'apparence ; l'usage des ressources est optimisé, sans budget chiffré (D80) |
| Coque | **QML sur Quickshell** (D80) |

## Les cinq lots

L'ordre découle d'une seule règle : **chaque lot laisse la machine en état de servir.** On empile des couches fonctionnelles complètes ; on ne mène pas les chantiers en parallèle pour ne les faire converger qu'à la fin.

| Lot | Contenu | État de la machine à la sortie |
| --- | --- | --- |
| **1 — Socle amorçable** | Distribution de base, procédure d'installation rejouable, compositeur, tuilage nu, un terminal | Spartiate mais vivante. **DuneI se développe désormais depuis DuneI** |
| **2 — Coque vitale** | Barre et ses indicateurs, lanceur, notifications, verrouillage, agent d'authentification, démon de thème, raccourcis | Habitable au quotidien, et belle par construction |
| **3 — La bascule** | Navigateur, portails et partage d'écran, suite applicative, périphériques, impression, visio | **Machine principale.** La version bricolée est abandonnée |
| **4 — Accord visuel** | Thématisation Qt et GTK sur cibles réelles, premier lot d'icônes, fond d'écran, panneau de thème, extraction de teinte | Cohérente de bout en bout, bible opposable partout |
| **5 — Écrans système et voix** | Réglages panneau par panneau, connexion, amorçage, « À propos », catalogue de messages, recette | **1.0** |

Le détail — cent soixante-quinze éléments, chacun rattaché à un chantier, un lot et une nature — vit dans le document de périmètre et de backlog. **Cette note ne s'y substitue pas.**

## Les risques, par ordre de gravité

### Élevé — l'érosion par exceptions

Les systèmes de design ne se délitent jamais d'un coup : ils se délitent par accumulation de « juste cette fois ». Chaque contrainte technique poussera à faire une exception.

**Parade :** l'annexe A de la bible liste les interdits, formulés en négatif. C'est la page à faire relire en revue de code. Et **toute dérogation accordée s'écrit dans le journal des décisions, avec sa raison. Une dérogation non écrite est un défaut.**

### Élevé — l'oubli des services transverses

Portails, agent d'authentification, trousseau de secrets, raccourcis globaux. Ils n'apparaissent dans aucune capture d'écran, personne ne les met spontanément au backlog, et leur absence rend le système inutilisable : sans agent d'authentification, aucune installation de paquet depuis l'interface ; sans portail, pas de partage d'écran en visioconférence — un des trois usages irréprochables.

**Parade :** ils sont au backlog nommément, aux lots 2 et 3, **avant** les éléments visibles qui en dépendent.

### Moyen — la dérive des valeurs recopiées

Chaque sous-système exprime le temps et la couleur dans sa propre unité. Une valeur recopiée à la main dérive de quelques pour cent sans que personne ne le remarque, jusqu'à ce que le système donne une impression vaguement désaccordée sans qu'on sache dire pourquoi.

**Parade :** les fichiers générés sont versionnés mais interdits à l'édition, et portent l'avertissement en première ligne.

### Moyen — la contamination par la machine bricolée

La machine actuelle tourne déjà sur une version un peu bricolée. Une configuration héritée par accident survit indéfiniment, et plus personne ne sait pourquoi elle est là.

**Parade :** rien n'entre dans DuneI sans passer par la procédure d'installation du lot 1. Ce qui survit y survit par décision, jamais par hasard.

### Moyen — l'emprunt qui apporte son design

Un composant repris d'un projet tiers embarque ses rayons, ses durées et ses accents. Le conflit est silencieux : il ne se voit qu'une fois qu'il est partout.

**Parade :** le test d'emprunt. Toute valeur en dur remplacée par un token avant intégration.

## La recette — ce que « magnifique » veut dire

La condition d'acceptation n'est opposable que découpée en trois étages.

1. **Ce que la machine vérifie** — plafond de gamut, contraste APCA, écart angulaire des teintes catégorielles, absence de valeurs en dur, intégrité des fichiers générés. Aucun jugement humain ne s'exerce ici.
2. **La grille de conformité** — par écran, la liste des interdits de l'annexe A. Ce n'est pas une appréciation : un sheen sans dithering est un défaut au même titre qu'un plantage.
3. **Le regard** — le seul endroit où le goût opère.

> **Le regard peut refuser. Il ne peut pas ajouter de règle.**

S'il refuse quelque chose de conforme, c'est que la bible est incomplète — et c'est la bible qu'on corrige, pas le composant isolé. Sans cette règle, les règles se multiplient au fil des humeurs et le système devient invérifiable.

## État d'avancement

**Terminé.** Les chapitres de conception. Le cadrage produit : périmètre, chantiers, séquencement, backlog.

**Ce qui reste sur la chaîne de thème n'est plus de la conception, c'est du branchement** — connecter les cibles générées à des logiciels réels et vérifier le rechargement à chaud sur une session vivante. Lots 2 et 4.

**Prêt à démarrer.** Le lot 1, en commençant par remettre la chaîne de thème en conformité (voir ci-dessus). Point de départ : Arch + Hyprland 0.56 en configuration générique, **configurée en Lua**. La configuration générique reste en place et chaque feature en remplace un morceau — aucun choix logiciel du carnet n'est figé avant sa feature.

**Prêt en parallèle.** Le premier lot d'icônes — une soixantaine de symboles à faire correspondre à une nomenclature normalisée.

**À trancher au lot où c'est utile, pas avant.** La distribution de base et le compositeur sont tranchés : Arch Linux et Hyprland. Le choix des applications se fait au lot 3. Le carnet d'installation énonce les besoins et les critères de sélection ; **il ne présuppose aucun logiciel**, parce que ces choix sont des résultats du travail de design et non son point de départ.

**À calibrer à l'implémentation.** Une poignée de valeurs — graisse d'accentuation, seuils d'adaptation, délais d'infobulle, opacité du voile. Elles se jugent sur le shell réel ; les figer plus tôt reviendrait à les figer à l'aveugle. Elles sont listées à l'annexe C de la bible et rattachées au lot 5.

**Dette documentaire identifiée.** Quatre défauts dans la bible, tous corrigeables au lot 5 : l'annexe B annoncée au plan de lecture mais absente, la numérotation des principes du chapitre 1 — sept annoncés, six énumérés, alors que le chapitre 7 en invoque un septième, la liste des interdits présente en double aux annexes A et E avec des contenus divergents, et le chapitre des écrans système qui reste à écrire — à partir de ce qui aura été construit, pas avant.

Le journal d'avancement suit, du plus ancien au plus récent ; **son dernier paragraphe nomme toujours la prochaine étape**.

**Corrigé le 12 octobre 2026 — la chaîne de thème n'est pas terminée.** Sont dans le dépôt : `tokens.toml`, `generate_tokens.py` (six cibles : CSS, JSON, KDE, GTK 3, GTK 4, portail) et `extract_hue.py`. **Manquent** : `motion.toml` et `generate_motion.py`, ainsi que la cible Hyprland (Lua) dont dépend tout le lot 1. L'audit du générateur relève des écarts avec la bible — rabattement de gamut qui décale la teinte, contraste APCA du corps sous la cible, absence de contrôle APCA, valeurs en dur dans le générateur, nom `DuneOS` au lieu de `DuneI`. Le détail est consigné au journal des décisions ; leur correction est un préalable du lot 1.

**Mise à jour — 12 octobre 2026, fin de journée.** Écarts corrigés (D11) : la chaîne de thème est modulaire (`dunei_theme/`), testée (28 tests, instantanés de référence), conforme à la bible, et produit une septième cible, le module Lua de Hyprland. Reste : le mouvement (`motion.toml`, L1-23), à concevoir.

**Mise à jour — 14 octobre 2026.** Mouvement (L1-23) : `motion.toml` porte les sept transitions réglées au ressenti dans le banc `proto/motion/` ; `generate_motion.py` en vérifie les règles et produit `motion.lua` et `motion.json`. Prochaine étape : brancher `hyprland-tokens.lua` et le mouvement dans la configuration Hyprland réelle, à valider à l'écran.

**Branchement Hyprland — 14 octobre 2026.** La session de `caladan` lit désormais le point d'entrée
DuneI : la configuration générique, renommée `generique.lua`, est chargée en premier, puis les jetons et
le mouvement générés. `make install` déploie et bascule ; chaque feature suivante retire un morceau de
`generique.lua`. Prochaines étapes du lot 1 : L1-19 (`fonts.conf`), puis l'écran et l'échelle.

**Polices — 14 octobre 2026.** Les noms canoniques des jetons sont résolus : `fonts.conf`, généré depuis
`tokens.toml` et déployé par `make install`, mène `Source Sans 3` et `sans-serif` à la version variable,
`Source Code Pro` et `monospace` à la version Nerd Font Mono, puis à la chaîne de repli latin, japonais,
emoji, symboles. Le rendu est en niveaux de gris avec un hinting léger, et la graisse d'accentuation a
été portée à 550 après jugement à l'écran (D22, D23). Prochaine étape du lot 1 : l'écran et l'échelle.

**Écran et échelle — 14 octobre 2026.** Le matériel a sa place : `machines/<nom-d-hôte>.lua`, lu depuis
`/etc/hostname` et chargé en dernier, est le seul endroit où un écran est nommé ; la configuration
commune n'en connaît aucun. Un écran inconnu étend le bureau à droite, vérifié avec une sortie
virtuelle. L'écran de `caladan` passe à l'échelle 1,25 (1536 × 960) : 4/3, préférée à l'écran, a été écartée parce qu'elle
brise la règle des pixels entiers de la bible. Les variables
d'échelle de Qt prévues par le carnet sont retirées : elles sont sans effet sous Wayland (D24 à D27).
Le couvercle avec écran externe rejoint la veille (L1-09).

**Fenêtrage — 14 octobre 2026.** Le tuilage reste en dwindle, scrolling ayant été essayé puis rejeté à
l'usage. Les fenêtres n'ont plus de bordure : sur le modèle de macOS, la fenêtre active se signalera au
lot 2 par le modificateur `inactive` (L2-03), qui devient son seul repère ; d'ici là, rien ne
l'indique. Les fenêtres flottantes portent une ombre, une seule couche faute de mieux dans Hyprland,
réglée à l'écran ; le plein écran n'a ni coins ni ombre ; Qt ne dessine plus de barre de titre. Ces
valeurs viennent des jetons, dont un second fichier généré tire les règles de fenêtre.
`generique.lua` perd toute son apparence (D28 à D31). Prochaine étape du lot 1 : **la feature
raccourcis (L1-16)**, qui rapatrie le clavier, les gestes et les bureaux virtuels de `generique.lua`.

**Raccourcis — 15 octobre 2026.** Le clavier est désormais un chemin complet, versionné et contrôlé :
chaque raccourci et chaque geste est une donnée, avec sa description, dans `donnees/raccourcis.lua`, et
le module `clavier.lua` refuse une table fausse sans rien lier. Les applications se lancent par rôle ;
les logiciels qui tiennent ces rôles restent provisoires jusqu'au lot 3. La grammaire des modificateurs
est inscrite à la bible, AltGr devient la touche Compose pour écrire le français sur le clavier QWERTY,
et les touches du lot 2 (verrouillage, cheatsheet, capture, halo du pointeur) sont réservées. Une
fenêtre agrandie garde désormais ses coins ; seul le vrai plein écran est nu. `generique.lua` ne garde
que les anciennes courbes, `misc` et la taille du curseur. La diode du micro ne suit pas l'état réel :
la cause est relevée et le remède choisi (D33 à D37). Prochaine étape du lot 1 : **L1-08, le pont de la
diode du micro**, puis la vérification audio.

**Audio — 15 octobre 2026.** La diode du micro dit vrai, sans une ligne de code : il manquait
`alsa-utils`, dont `alsactl` exécute au démarrage l'initialisation UCM qui rattache la diode au micro
numérique. WirePlumber la bascule désormais à chaque sourdine, d'où qu'elle vienne ; F4 garde `wpctl`.
Un pont écrit, puis validé à l'écran, a été retiré quand le redémarrage a révélé la vraie cause. Le son,
le micro et les haut-parleurs sont vérifiés. La méthode gagne une règle : chaque techno est choisie sur
repérage, jamais imposée (D38, D39). Prochaine étape du lot 1 : **L1-07, la vérification du réseau**,
puis L1-09, l'énergie et la veille.

**Réseau — 15 octobre 2026.** Le réseau est offert et fonctionne : NetworkManager et `wpa_supplicant`
sont conservés après repérage, et seule la base réglementaire manquait. `wireless-regdb`, installé sans
pays écrit en dur, n'a aucun effet sur la carte de `caladan`, dont le micrologiciel fixe déjà le pays ; il
sert les autres machines. Connexion au démarrage, reconnexion après coupure, touche mode avion et
rétroéclairage du clavier sont vérifiés, sans une ligne de code (D40). Prochaine étape du lot 1 :
**L1-09, l'énergie et la veille**, dont l'extinction du rétroéclairage du clavier à l'inactivité.

**Énergie et veille — 16 octobre 2026.** La machine verrouille avant de dormir et dort d'elle-même. Une
échelle d'inactivité à quatre paliers (atténuation, verrouillage, écran éteint, veille) vit dans
`energie.toml`, avec un jeu de délais pour la batterie et un autre pour le secteur ; `hypridle` la joue,
`hyprlock` verrouille, par un seul point (`verrouilleur`), que le lot 2 a rempli par `dunei-verrou` : `hyprlock` reste emprunté, le spectacle est à DuneI (L2-22). Le bouton marche met
en veille ; le couvercle est confié à logind, et Hyprland n'y gère que l'écran interne. Le premier fichier
système de DuneI est déployé par `make install`, avec `sudo` seulement s'il diffère. Le micrologiciel n'offre
que la veille `s2idle` ; elle tient bien : la nuit du 15 au 16 octobre, le sommeil matériel a
tenu 99,4 % du temps et la décharge est de 0,42 % par heure. L'empreinte devient une feature à part
(L2-37). La recette avec écran externe est en attente, faute d'écran (D41 à D46). Prochaine étape du lot 1 :
**L1-10, le gestionnaire de session et le démarrage automatique** (attention : `hypridle` exige `graphical-session.target` et l'environnement de Hyprland exporté par uwsm, voir le backlog) ; la recette avec écran externe de L1-09
reste à faire dès qu'un écran est disponible.

**Session et démarrage — 16 octobre 2026.** La machine s'ouvre seule et se verrouille aussitôt. greetd et
tuigreet remplacent SDDM : au démarrage, aucun écran de connexion, un fond uni puis le verrou ; après une
sortie de session, un écran de connexion provisoire (L5-12) qui ne propose que DuneI. Le verrou est fermé
par construction : aucun raccourci ordinaire ne répond avant le déverrouillage, son et luminosité restent
actifs, et un verrouilleur qui échoue trois fois ferme la session. Ce qui démarre avec la session est une
liste blanche, `session.toml` (`hypridle`, `nm-applet`, puis `dunei-coque` ; `nm-applet` retiré à L2-11) : l'autostart XDG est masqué, et ajouter un
programme demande une ligne et son unité. Recette passée à l'écran, démarrage de 18,3 s contre 18,9 s avec
SDDM, SDDM désinstallé. Limites acceptées : la commande libre de tuigreet reste ouverte jusqu'à L5-12, et
un `demarrage.lua` cassé ne verrouillerait rien (D49 à D51). Prochaine étape du lot 1 : **L1-18, le terminal
minimal** (foot, proposition à valider par repérage), qui retire kitty du rôle provisoire ; la recette avec
écran externe de L1-09 reste à faire dès qu'un écran est disponible.

**Terminal — 16 octobre 2026.** kitty reste le terminal : après repérage (foot, Konsole, Ghostty), changer
d'outil pour un lot n'apportait rien que le choix définitif, à la grille de L3-11, ne remette en jeu ; kitty y
sera candidat face à Konsole. Sa configuration est désormais versionnée et liée par `make install` (police
canonique, intégration du shell, aucune couleur avant le lot 4), et chaque nouvelle fenêtre s'ouvre dans le
processus déjà lancé, sans délai, tant qu'une fenêtre kitty est ouverte. La vérification a révélé qu'aucun pager n'était installé : `less` et `man-db` le
sont, `git log` se pagine et `man` répond (D52). Prochaine étape du lot 1 : **L1-02, la procédure
d'installation rejouable** — les listes de paquets et les scripts `setup/` que le carnet décrit et que le
dépôt n'a pas encore, qui consignent au passage L1-03 à L1-06 —, puis le point sur L1-21 et la clôture du
lot par l'étiquette `lot1` ; la recette avec écran externe de L1-09 reste à faire dès qu'un écran est
disponible.

**Installation rejouable — 17 octobre 2026.** DuneI s'installe désormais depuis l'ISO, en deux phases
écrites dans le carnet : `archinstall` avec une configuration versionnée, sans disque ni secret, puis le
dépôt (`make paquets`, Claude Code, `make install`). Chaque paquet est déclaré une seule fois, dans
`paquets.toml`, et `make paquets` aligne la machine dessus : il vérifie tout avant d'agir, refuse tout dépôt
tiers, et ne propose aucun retrait quand la détection du matériel est incomplète. Les pilotes et le
microcode se choisissent d'après le matériel détecté, plus d'après le nom de la machine. Sur `caladan`,
`chaotic-aur` est retiré et les paquets explicites passent de 89 à 70, sans changement à l'écran. La mise à
jour tient en une commande, `dunei-maj`, qui fait lire les actualités Arch avant d'installer ; les paquets
sont préchargés chaque jour, sauf sur connexion mesurée, et le cache garde trois versions (D53 à D60). La
recette a passé sur `caladan` et dans une machine virtuelle UEFI munie d'un TPM2 simulé, validée par JuneI
en l'état : le chiffrement n'y a pas été exercé, et la seconde phase n'y a pas été confirmée explicitement.
L1-03 reste ouvert sur un seul point, la racine de `caladan`, toujours en clair.

**Atelier de développement par IA — 17 octobre 2026.** L'atelier qui construit DuneI se réinstalle désormais
avec le reste (L1-26) : `make install` pose rtk, épinglé et vérifié contre deux sommes, et relie à leur place
les réglages et les instructions de Claude Code, les réglages de rtk, la mémoire de Claude et l'identité git,
tirés d'un dépôt **privé**, `dunei-atelier` ; les plugins se posent depuis la liste des plugins activés.
Claude envoie lui-même chaque changement de l'atelier, et `make install` comme `dunei-maj` signalent ce qui
serait resté sur la machine. Un souci de l'atelier ne bloque jamais la pose du bureau, et aucun fichier
n'est perdu : il est mis de côté ou repris dans le clone. Recette sur `caladan` (liens, mémoire relue par
une nouvelle session, `/config` qui écrit à travers le lien) et dans la machine virtuelle, que Claude pilote
désormais par QMP ; elle a trouvé et fait corriger un défaut, le marché des plugins inconnu d'une
installation neuve (D62 à D65). La décision qui précède : `caladan` sera **réinstallé** selon la procédure
plutôt que chiffré sur place, rien n'y étant irremplaçable (D61).

**Chiffrement de `caladan` — 18 octobre 2026.** La procédure sait désormais livrer une racine chiffrée qui
s'ouvre par la puce TPM2 et la phrase de JuneI, avec une clé de secours rangée dans Bitwarden (L1-25).
D'abord les écarts relevés le 17 octobre : `make install` active les services système nommés dans une liste
blanche, `services.toml`, pare-feu allumé compris, et le `PATH` est posé par `/etc/profile.d` au lieu d'être
signalé (D66, D67). Puis `make chiffrement` : une étape par passage, déduite du disque, deux redémarrages,
et aucune voie d'accès retirée avant que la suivante soit prouvée ; la clé de secours est retapée avant
l'inscription de la puce, la puce éprouvée par son jeton avant le retrait de la phrase d'`archinstall`, et
la puce n'est liée à aucun état d'amorçage, si bien qu'aucune mise à jour ne demandera la clé de secours
(D68 à D71). `make phrase` réaligne la phrase du disque sur le mot de passe de session, une seule phrase
servant aux deux (D72, D74). La procédure complète a été répétée de l'ISO à la session dans la machine
virtuelle, puce simulée comprise : deux redémarrages, puce remise à zéro puis ouverture par la clé de
secours, mise à jour du noyau. Elle a trouvé deux pièges d'`archinstall`, qui auraient rendu `caladan`
inaccessible ou l'auraient installé en clair (`loadkeys uk` avant le menu, racine à cocher au chiffrement,
D73), et un défaut de `make phrase` devant systemd 262, corrigé avant toute machine réelle. Le carnet a
désormais sa section « Chiffrement », écrite pour être suivie seul.

**Réinstallation de `caladan` — 19 octobre 2026.** JuneI a réinstallé `caladan` depuis `main`, seul, en
suivant le carnet, et `make chiffrement` a mené ses trois passages jusqu'au bout : la racine s'ouvre par la
puce TPM2 et sa phrase, la clé de secours est dans Bitwarden, la phrase d'`archinstall` est retirée, aucune
unité n'échoue (L1-25 et L1-03 faits, D76). La puce de `caladan` tolère 31 phrases fausses et en oublie une
toutes les 10 minutes. Deux lignes de la recette n'ont pas été forcées : la mise à jour du noyau et
`make phrase` attendent leur première occasion réelle, la machine virtuelle les ayant déjà prouvées. La
réinstallation a laissé deux pièges au carnet : l'identification de git que `gh auth login` n'avait pas
posée, et un miroir retiré en tête de la liste d'`archinstall`, qui fait entrer leur tri au backlog
(L2-39, D75).

**Contrôle de la génération — 19 octobre 2026.** Le point sur L1-21 a montré que la génération était déjà
dans la chaîne : `make install` régénère toujours avant de déployer. Il manquait le verrou que le carnet
promettait. Il existe désormais, en deux étages (D77). Au commit, un crochet versionné, posé par
`make install`, régénère et refuse en 0,3 s tout `generated/` qui diffère des sources ou qui contient un
fichier hors de git. À la fusion, un contrôle GitHub lance `make check` complet dans un conteneur Arch, et
une règle de `main` refuse toute fusion tant qu'il est rouge, ainsi que tout push direct. Seul JuneI peut
passer outre, par `gh pr merge --admin` ; les réglages de Claude Code refusent ce drapeau et toute fusion
par l'API, puisque Claude travaille avec le même compte GitHub. La recette a éprouvé chaque verrou : commit
retouché refusé, PR jetable fausse bloquée, push direct sur `main` refusé.

**Sortie du lot 1 — 19 octobre 2026.** La recette de sortie compte dix-sept lignes, non seize. Quinze
passent sur `caladan` réinstallé ; deux ne passent qu'en partie, faute de matériel, et JuneI a accordé
la dérogation de fermer le lot sans attendre (D78) : la veille avec écran externe, dès qu'un écran sera
disponible, et le changement de sortie audio, qui sera éprouvé par un casque Bluetooth avec L3-05. Les
relevés de veille, de décharge et de capot sont ceux de L1-09, antérieurs à la réinstallation, gardés par
choix. Le dépôt est cloné sur la machine et le développement s'y fait : le lot 1 est fermé, étiquette
`lot1`.

**Capture provisoire — 22 octobre 2026.** Pour constituer le portfolio d'inspiration de la coque, rangé dans
l'atelier privé parce que ses images appartiennent à leurs auteurs, `Print` capture désormais une zone,
`SHIFT + Print` une fenêtre choisie au clic et `CTRL + Print` l'écran actif. L'image est copiée dans le
presse-papiers et, depuis le 29 novembre 2026, enregistrée dans `~/Documents/Images/Captures`. L'outil,
hyprshot, tenait provisoirement le rôle `capture` à trois variantes, que la capture DuneI (L2-30) a reprises (D79, D305).
**Technologie de la coque — 22 octobre 2026.** Le lot 2 s'ouvre sur son choix fondateur : la coque est
écrite en QML sur Quickshell (D80). Le repérage a comparé dix candidats, dont trois voies Rust ; Quickshell
est le seul à fournir d'origine le polkit, les vignettes de fenêtres, le verrouillage et les shaders. Une
maquette jetable, `proto/ilot`, l'a prouvé sur `caladan` : un îlot qui s'étire entre quatre états, suivant
les ressorts de `motion.toml`, à 60 images par seconde même interrompu en vol, flouté par le seul
protocole, pour 0,1 % de processeur au repos. La mémoire, 157 Mio dont 111 de socle Qt et Mesa, est le
point à surveiller : sans budget chiffré, la définition de terminé exige désormais un usage optimisé des
ressources, avec chargement à la demande et relevé à chaque feature.

**Tokens de la coque — 22 octobre 2026.** Les tokens sont branchés sur Quickshell (L2-34, D81). Le générateur
écrit `coque-tokens.json`, déposé sous `~/.config/dunei/` et surveillé par le module QML `coque/Theme` : les
états composés sont précalculés, un changement de teinte bascule toute la coque d'un bloc, un changement
d'état s'anime par un ressort de couleur. Une planche de contrôle, lancée à la demande, montre chaque token et
un bouton d'essai ; JuneI l'a validée à l'écran (couleurs identiques au fond du bureau, anneau de focus à
l'accent autonome, arêtes nettes). Elle consomme 0,0 à 0,1 % de processeur au repos et 232 Mio de PSS, contre
157 Mio pour la maquette de l'îlot : l'écart n'est pas expliqué et reste à suivre au titre de D80.

**Bibliothèque de composants — 24 octobre 2026.** Toute la coque s'assemble désormais à partir du module
`coque/Composants` (L2-01, avec les six états de L2-02 et le modificateur `inactive` de L2-03, D82). Les sept
primitives reposent sur les gabarits sans style de Qt, qui réservent l'anneau de focus au clavier ; chaque
contrôle prend son rôle un cran au-dessus de son conteneur, `controlRaised` sur un dialogue ou un popover ; une
liste ou une barre d'onglets ne compte que pour un arrêt de tabulation ; l'overlay est complète, hors flou et
transitions, et se charge à la demande. JuneI a validé la bibliothèque à l'écran en cinq passes, qui l'ont
menée vers les formes de macOS : coche et radio dessinés, jauge du Centre de contrôle, champ sans anneau,
contrôle segmenté, pastilles de fenêtre, compteur, menu déroulant, infobulle, recherche, section dépliable,
bascule à glyphe, et un indicateur d'activité en trois grains. Il a tranché la question du retour au repos :
le ressort `in`. La planche reste à 0,0 % de processeur au repos ; un indicateur en marche coûte environ 4 %
d'un cœur dans une fenêtre de popover, d'où la règle qu'il ne s'anime que visible. La mémoire résidente ne
redescend pas après un déchargement, l'allocateur gardant la mémoire libérée : c'est le point de D80 à suivre.
Les validations ont fait naître quatre éléments au lot 2 : thèmes statiques clair et sombre (L2-40), matière et
texture (L2-41), décoration des fenêtres (L2-42) et thème de curseurs (L2-43) ; le mode clair quitte donc les
exclusions de la 1.0.

**Thèmes statiques — 25 octobre 2026.** La coque offre quatre thèmes (L2-40, D83, D84) : une famille, thématisée
ou dominante, et un moment, nuit ou jour. Ils sont précalculés dans `coque-tokens.json` et choisis à chaud par la
commande `dunei-theme`, qui écrit `~/.config/dunei/theme.json` ; la coque le surveille et bascule d'un bloc, pour
environ 0,05 s de processeur et zéro au repos. Le contrat du thème est révisé : le contraste est garanti par des
planchers par rôle, mesurés sur la nuit thématisée et tenus dans les quatre thèmes, au lieu d'une luminosité
invariante ; la bible le dit désormais au chapitre 2. Un rôle `knob` unique sert le disque de l'interrupteur et la
poignée du curseur ; un rôle `control-off` donne au jour une piste éteinte grise ; les contrôles blancs du jour sont
cernés d'un pixel et ombrés, parce que « le tout blanc fonctionne sur des items où il y a un contour ». JuneI a
validé en six passes à l'écran : la nuit thématisée moins infusée (chroma neutre 0,014, au prix de la contrainte
« nuit au bit près », les cibles des applications suivant), la nuit dominante plus sombre, et un jour thématisé sur
base colorée (fenêtre `#ffaf78` à la teinte 55). Ce dernier déroge à la règle du corps de texte de la bible (Lc 69
à 76 au lieu de 90) : décision explicite de JuneI, bornée par des planchers propres, consignée en D84. Restent
des reliquats mineurs, regroupés en L2-44 (contour du compteur et de la jauge, sélection inactive du jour, états
du texte du jour thématisé, animation du knob désactivé, pastilles de la planche, test de `theme.json`
supprimé). Le bouton jour/nuit et l'écran de paramètres, qui appelleront `dunei-theme`, n'en font pas partie.

**L'élévation — 25 octobre 2026.** Les surfaces de la coque ont désormais une matière (L2-04, L2-05, D85 à D88).
Un shader unique, compilé par `make shaders` et versionné dans `generated/`, peint le sheen tramé par bruit IGN, les
liserés d'un pixel physique et le creux du champ ; les ombres sont analytiques (`RectangularShadow`). Le jour, la
barre et tout ce qui flotte sont en verre dépoli, teinté par le thème et flouté par des règles de calque Hyprland
générées ; la nuit, ces surfaces sont opaques. C'est le choix de JuneI après avoir comparé les deux rendus à
l'écran : sur fonds sombres, l'opaque est plus beau ; sur fonds clairs, il préfère le verre. Le champ se creuse par
une ombre interne, clair au jour : la bible gagne une règle propre aux modes clairs. Deux recettes à l'écran ont
réglé le reste à la manière de macOS : overlays à un écart sous leur ancre, qui glissent au lieu de se retourner et
que la coque serre elle-même dans l'écran ; menus sans contour de focus ; rangées transparentes au repos sur le
verre ; texte de la coque en niveaux de gris, l'anticrénelage sous-pixel donnant un faux relief sur le verre. L2-41
est fermé sans suite : aucune texture visible, « un effet de flou n'est pas du bruit ». Le banc d'essai du verre
(`coque/outils/verre/`) reste comme outil de développement. Les reliquats mineurs sont regroupés en L2-45, dont la
mesure chiffrée de la consommation de la coque avec le verre.

**La barre système — 26 octobre 2026.** La coque tourne enfin dans la session de JuneI (L2-08, L2-09, D89 à D95). La
barre est transparente, sans fond, sans verre et sans capsule, sur le modèle de la barre des menus de macOS : elle
remplace la ligne de la bible qui la voulait opaque la nuit et en verre le jour. À gauche, le logo Arch et la date ; à
droite, notifications, batterie, jour/nuit, Wi-Fi, VPN, Bluetooth et paramètres. Le texte suit la luminance du fond
réel du bureau, lue dans `~/.config/dunei/bureau.json` et recalculée sur événement seulement ; au survol un élément
cliquable s'assombrit un peu, appuyé il prend l'orange d'accent. Un état coupé prend une forme barrée ; le VPN n'apparaît
que connecté ; ce qui manque à la machine disparaît sans trou. Seul le bouton jour/nuit répond au clic. La recette à
l'écran a ramené la barre de 32 à 28 px et réglé les tailles (icônes à 16 px, logo à 20 px, texte à 15 px) ; elle a
aussi fait trouver un défaut utile à retenir : poser une sous-propriété de `font` sur une instance supplante la liaison
du composant (D95). La coque démarre par `dunei-coque.service`, déclarée dans `session.toml` ; elle pèse 158,8 Mio de
mémoire proportionnelle et 0,0 % de processeur au repos. Le VPN n'est pas éprouvé, aucun n'étant configuré sur
caladan. L'indicateur de bureaux virtuels (L2-10) quitte la barre pour la presqu'île, nouvelle ligne L2-46, dont le
namespace est déjà réservé.

**La presqu'île — 31 octobre 2026.** La seconde surface de la coque est livrée (L2-46, L2-10, D96 à D98). C'est une
encoche continue au centre du haut de l'écran, de 28 px comme la barre, en couche haute (le plein écran la recouvre), en
matière E3. Elle montre quatre points identiques, un par bureau, et une pilule d'accent discret sur le bureau courant ;
la pilule se déplace à ressort, y compris en rafale, grise quand le bureau spécial est ouvert, et la souris la pilote
(clic par quart de largeur, molette bornée, survol). DuneI n'a plus que quatre bureaux : le nombre vient d'un jeton
unique, `Super+5` est inerte, et ni le balayage ni la molette n'en créent un cinquième. La presqu'île se compose de trois
parties indépendantes : la surface, la forme et des modules de contenu, dont `Bureaux` est le premier ; sa taille suit un
ressort numérique, `Ressort`. Les transitions d'apparition et le mouvement réduit de la coque sont reportés (L2-47,
L2-48). La recette à l'écran du 2026-10-31 a tout validé et n'a demandé que la hauteur, ramenée de 34 à 28 px. La coque
pèse désormais 178,3 Mio de mémoire proportionnelle (environ 19,5 Mio de plus) et 0,0 % de processeur au repos.

Le 2026-10-31, un correctif de L1-09 (D99) a mis fin aux rendormissements en boucle après un réveil par le bouton
marche : la machine reçoit parfois un appui fantôme quelques secondes après la reprise, et une garde,
`dunei-garde-reveil.service`, tirée par chaque mise en veille, bloque désormais le bouton marche pendant environ 10 s
après le réveil ; la recette attend le prochain fantôme constaté.

Le même jour, un correctif de L2-08 (D100) a rendu la barre à nouveau sensible après un réveil : son masque de
saisie, qui nommait l'interrupteur jour/nuit, ne suivait pas la rangée quand l'icône du Wi-Fi apparaissait après coup,
et restait posé sur le Wi-Fi. Il se calcule désormais rangée par rangée, et le survol est réservé aux éléments
cliquables. Les deux bugs relevés ce jour-là sont corrigés ; il reste à les constater, l'un au prochain appui
fantôme, l'autre après un vrai réveil.

Le même jour, une première tranche de L4-12 (D101) a été avancée avant L2-11, parce que JuneI voulait que le
popover réseau soit dessiné avec ses vraies icônes. Le thème d'icônes DuneI est livré : 50 noms freedesktop en deux
variantes (`-symbolic` et `-fill-symbolic`), tirés de Phosphor 2.1.1 (MIT) par une table de correspondance, avec les SVG
versionnés dans le dépôt (`make phosphor` les rafraîchit, seul accès au réseau), déployés pour GTK 3, GTK 4 et
`gsettings`, et lus par les cinq coques. MacTahoe, thème façon macOS, a été envisagé puis écarté par JuneI : Phosphor
suffit et suit la bible ; SF Symbols est exclu par sa licence. JuneI a jugé la graisse regular trop fine face aux
boutons pleins et a retenu bold à l'écran, pour toutes les tailles ; le trait n'est pas calé au pixel aux tailles de la
barre, écart qu'il a accepté. La barre et le sélecteur de fichiers GTK de Firefox sont validés ; la coque pèse 186,4 Mio
de mémoire proportionnelle (178,3 Mio au relevé précédent) et 0,1 % de processeur au repos. Qt reste hors périmètre :
JuneI veut à terme un thème de plateforme Qt pour toute la session, nouvelle ligne L2-49.

Le 2026-11-01, L2-11 est livrée et validée à l'écran (D103 à D105). Le popover réseau suit l'essai D5 : 288 px, sur
le verre de E3 à 60 % jour et nuit, réseau joint dans l'en-tête, mot de passe sans plaque, actions en texte seul, icône
de la barre pleine tant qu'il est ouvert. La fenêtre Réseau est refaite sur la direction D4 : une barre latérale à trois
onglets (Wi-Fi, Filaire, VPN), des cartes de réglages, une sous-page par profil enregistré, et un onglet VPN minimal
(liste et interrupteur par connexion) ; l'import d'un fichier, les identifiants et la sous-page d'un VPN sont reportés
en L2-51, faute d'accès VPN pour tester. Les formes sont des jetons (`Theme.reglages.*`, D104) et le motif entre dans la
bible comme modèle de toute fenêtre de réglages. Le changement d'onglet est passé de 300 à 600 ms à moins de 10 ms
(pages gardées vivantes, balayage Wi-Fi demandé une fois pour toute la vie de la fenêtre). Le jour thématisé et les
couleurs de la fenêtre restent renvoyés au lot 4 (D102) ; JuneI a ajouté l'idée d'un popover dédié au thème et à la
luminosité (L2-52, à peser avec L2-29 et L2-50). `nm-applet` est retiré de la session (`session.toml`, `retires`) ; `nm-connection-editor` reste le recours.

L2-11 est fusionnée. Le 2026-11-02, un appui fantôme du bouton marche a de nouveau mis la machine en veille, cette
fois 1 min 41 s après le réveil, hors de la garde de D99 : ces appuis viennent du même bouton que les vrais, celui que
pilote le contrôleur embarqué, et peuvent arriver plusieurs minutes après la reprise. D106 confie donc le bouton à
Hyprland pendant la session : `dunei-bouton-marche.service` tient le verrou `handle-power-key` de logind, et la veille
demande deux appuis à moins d'une seconde d'intervalle ; un appui isolé ne fait plus rien. Hors session, logind et la
garde de D99 restent en place.

D106 est fusionnée. L2-50 retire le jour thématisé (D102) : la coque ne compose plus que trois thèmes,
thématisée nuit, dominante nuit et dominante jour. Le couple retiré se déclare dans `theme.exclus` de `tokens.toml`,
que `model.themes` et `model.theme_data` respectent ; ses surcharges et la dérogation de contraste de D84 sont
supprimées, et les trois autres thèmes restent identiques au bit près. Une demande qui nomme un couple retiré garde
son moment et prend la première famille qui l'offre, dans `dunei-theme` comme dans `Theme.qml` : `bascule` depuis la
thématisée nuit mène à la dominante jour, et un ancien `theme.json` resté sur le jour thématisé s'affiche en dominante
jour.

Prochaine étape : **valider L2-50 à l'écran** (planche en thématisée nuit, `dunei-theme bascule` vers la dominante
jour), fusionner `feat/retrait-jour-thematise`, puis choisir l'élément suivant du lot 2 dans le backlog ; L2-52, le
popover thème et luminosité, a désormais un sens fixé pour « moment ».

**L2-14, popover Bluetooth (D107, D108).** Le Bluetooth avait été remis en marche en urgence le 2026-11-02 : le casque
de JuneI (Bose NC 700) a été appairé par `bluetoothctl`, la pile système (bluez, PipeWire, WirePlumber) étant déjà
complète. Le popover qui suit en est l'interface : un clic sur l'icône de la barre ouvre, sous elle, la bascule de la
radio, « Mes appareils » (connecter, déconnecter, oublier par le chevron) et « Appareils à proximité » (recherche,
appairage sans code, puis confiance et connexion). C'est une copie adaptée du popover réseau, sans base commune, à la
demande de JuneI. Deux comportements rejoignent le code partagé et valent pour tous les popovers de la barre : un
seul ouvert à la fois, et la fermeture 1,5 s après le départ de la souris, retenue pendant une saisie. L'appairage d'un
appareil à code reste en L3-09.

La recette a révélé que l'appairage par Quickshell ne marche pas : sans agent, BlueZ refuse l'authentification, et un
appareil double (classique et LE) s'appaire en LE, sans audio. L'appairage passe donc par `dunei-bluetooth-appairer`
(agent le temps de l'appairage, Bluetooth classique pour l'audio, profil audio attendu), et le popover ne dit un casque
« Connecté » que si PipeWire a sa sortie. Recette validée le 2026-11-03 : radio, oubli, appairage, reconnexion
automatique, exclusion des popovers, fermeture au départ de la souris.

**Mouvement des popovers de la barre (L2-06, L2-07, L2-47, L2-56 ; D110 à D117), 2026-11-04.** Les popovers de la barre
ne paraissent plus d'un coup : l'icône descend de 3 px et le cadre de verre naît sous elle, y retourne, et passe d'un
popover à l'autre en se transformant sans se fermer. Tous les popovers d'une barre partagent une seule fenêtre
permanente (`HotePopovers`, réduite à une ligne au repos, D109), dont le cadre et le contenu vivent dans `CadrePopovers`.
Le verre n'est jamais estompé, car le calque coupe son flou sous `ignore_alpha` ; le contenu est construit une fois au
démarrage et remis à neuf à la fermeture. Le ressort `overlay` passe à 1, 600, 50, validé à l'écran, calques de
Hyprland compris, et la table `[popover]` porte les trois valeurs propres au mouvement. Le mouvement réduit tient dans
une préférence unique (`dunei-mouvement`, `mouvement.json`), lue à chaud par la coque et par Hyprland. Sur `caladan`, 906
images mesurées sur 37 mouvements donnent une première image à 34 ms au plus et cinq images au-delà de 33 ms (dont une
de 87 ms, de cause non identifiée) : le budget n'est pas tenu à la lettre, écart accepté. JuneI a validé la recette à l'écran le 2026-11-04.
Les menus, listes déroulantes et infobulles passent à L2-58, et les reliquats à L2-59.

Le 2026-11-05, deux appuis fantômes du bouton marche, à 0,501 s d'écart, ont mis la machine en veille malgré le double
appui de D106. Le journal montre que les fantômes suivent un pas de 0,25 s et se suivent à 0,5 s au moins, alors que les
doubles appuis volontaires relevés tiennent en 0,33 s au plus : D120 ramène la fenêtre à 0,4 s. Un écart d'un seul pas,
jamais observé, tromperait encore le script ; SUPER + bouton marche reste la parade en réserve, et L1-27 porte la mise à
jour du BIOS, sans promesse sur ce défaut.

JuneI a validé le correctif à l'écran le 2026-11-05.

Codex rejoint l'atelier comme second agent de JuneI, pour ses autres sujets (L1-26, D119) : il ne développe pas
DuneI, et ses instructions globales lui interdisent d'installer sur le système sans passer par `paquets.toml`.

DuneI a maintenant un fond d'écran (L2-27, D121 à D123) : un calque de la coque, sans démon, choisi par `dunei-fond`. La
nouvelle image monte du bas de l'écran au ressort `spectacle`, le verre de la barre et de la presqu'île la laisse passer,
et le texte de la barre suit la couleur de la bande qu'il recouvre. JuneI a validé la recette à l'écran le 2026-11-06 ;
l'écran externe reste à éprouver. L'extraction de teinte reste à L4-06 : pour ce besoin, JuneI a écarté toute teinte
prélevée, la couleur venant de ce qui est derrière le verre.

La presqu'île change maintenant de contenu (L2-60, et la part de L2-48 qui touche au changement de module ; D124 à
D131). SUPER + W y ouvre une galerie des images de `~/Documents/Images/Wallpapers` : les points des bureaux s'effacent
pendant que la forme s'étire, la bande paraît en fondu, et Entrée ou un clic appliquent l'image par `dunei-fond`, après
que les autres vignettes se sont effacées. Cette séquence vaut pour tout module à venir. La surface de la presqu'île
couvre désormais toute la largeur et ne change plus de taille pendant le mouvement, ce qui a supprimé le décalage à
l'ouverture et la saccade de la rétractation. À la recette, JuneI a voulu un `navigate` posé, d'environ 0,35 s et sans
rebond, pour la bande comme pour la bascule des bureaux. Il a validé la recette à l'écran le 2026-11-07. Des correctifs sont venus après cette première recette : la première ouverture est préchauffée, et la surface de la
presqu'île a une hauteur constante, ce qui a supprimé le rebond de l'encoche 0,5 s après la fermeture (D132, D133).
La mémoire de la coque, qui ne redescendait pas, avait pour cause les pages géantes transparentes du noyau : avec
`MemoryTHP=madvise` sur l'unité de la coque, la PSS de la coque réelle passe de 971 à 160 Mo après redémarrage (D134 ;
`make install` puis redémarrage du service). JuneI accepte le retard des vignettes sur un gros dossier et renvoie le
cache de miniatures à L2-63, le passage de tout le système en pages géantes `madvise` à L2-64 (D135). Le plein
écran et le démarrage de la coque restent à L2-48.

Le verre du jour est réglé (L2-61, D136, D137). La presqu'île a son propre verre, à 82 % le jour et 60 % la nuit, et
se détache mieux du fond d'écran. La colonne des fenêtres de réglages est désormais une bande pleine hauteur, sans
plateau détaché : du verre à 90 % le jour, opaque la nuit, à côté d'un contenu opaque, ce qui sépare nettement la
navigation de la page. Les popovers gardent leur verre à 60 %. JuneI a validé à l'écran le 2026-11-08.

L'indicateur audio et son popover sont faits (L2-12, D138 à D144), fusionnés le 2026-11-08 (PR #52). Un clic sur l'icône de la barre
ouvre un popover où JuneI règle le volume et le micro, choisit la sortie et l'entrée, coupe ou rétablit l'un et
l'autre. Surtout, la presqu'île est devenue la jauge du son : elle s'élargit et se remplit d'accent au rythme du niveau,
sans à-coups, à chaque appui de F2 ou F3 comme à chaque bouton du Bose ; F1 et F4 l'ouvrent sur « Coupé » et « Son
actif », « Micro coupé » et « Micro actif » ; l'allumage et l'extinction du Bose y annoncent le nouvel appareil. Le son
ne se rétablit que par F1 ou l'icône de la jauge, et la presqu'île reste muette au démarrage et popover ouvert. Les
lecteurs viennent du module PipeWire de Quickshell, sans `wpctl` ni sondage. JuneI a validé l'ensemble à l'écran le
2026-11-08. Deux vérifications restent ouvertes : la lisibilité de « Son actif » de jour à bas volume, et le silence de
la presqu'île au réveil de veille. La fenêtre Son, vers laquelle pointe « Réglages du son… », naîtra de
L2-65, qui allège d'abord la fenêtre Réseau.

L'indicateur d'énergie et son popover sont faits (L2-13, D145 à D148). Un clic sur la batterie de la barre ouvre un
popover qui répond d'un coup d'œil à « combien de temps ? » : le pourcentage, suivi du temps restant sur batterie ou du
temps jusqu'au plein en charge, puis le choix du profil d'énergie, Économie, Équilibré ou Performance. Le profil ne change
que par ce choix, et l'économie ne touche pas aux animations : l'idée réservée par D117 est écartée. Sur batterie, la
presqu'île avertit une fois à 20 % (« Batterie faible », en orange) et une fois à 5 % (« Branchez le chargeur », en
rouge) ; une alerte tombée en plein écran ou derrière la galerie attend qu'on en sorte. Les seuils vivent dans
`energie.toml`. La recette a mis au jour trois défauts corrigés avant la fusion : le temps jusqu'au plein, absent du
périphérique d'affichage d'UPower et lu désormais sur la batterie ; des segments jamais peints sous la construction
asynchrone des popovers ; un scintillement au clic de tout contrôle segmenté. JuneI a validé l'ensemble à l'écran le
2026-11-08.

La fenêtre Réseau allégée est fusionnée (L2-65, PR #54, D149 à D157). Elle se ferme dès le clic (76 à 85 ms visibles
au lieu de 650 à 830), et sa page Wi-Fi s'ouvre sur la liste : la recherche, le réseau joint replié dont le nom ressort,
les autres réseaux, puis les réseaux connus repliés en fin de page. Déplié, le réseau joint montre sa courbe de débit
vivante, trois tuiles (adresse IP, routeur, connecté depuis) et ses réglages courants ; les réglages avancés (signal,
bande, IPv4, détail de la connexion) se déplient dans ce même dépliant, et la sous-page de profil a disparu (D155,
D156). La recette à l'écran de JuneI a fait animer chaque changement d'état : sections dépliables, interrupteurs,
pastilles de fenêtre et couleur de l'onglet choisi passent par un ressort (D157). Hyprland n'a demandé aucune
correction, et JuneI a accepté le gel résiduel de la coque (73 à 135 ms) plutôt que de garder la fenêtre cachée (D80
maintenu). La fenêtre Son, détachée de L2-65, devient L2-66 (D153).

Les notifications de la coque sont faites (L2-19, D162). La coque est désormais le serveur
`org.freedesktop.Notifications` et dunst est retiré. Les cartes, de verre e3, s'empilent en haut à droite de l'écran
actif : cinq au plus, une file sans perte derrière, un clic qui ferme avec une sortie animée, des actions en texte au
survol, un titre rouge pour l'urgence. Une notification qui porte une étiquette de pile remplace la précédente au lieu
de s'ajouter, les popovers passent au-dessus, et les cartes attendent la fin d'un plein écran, plus une seconde. La
recette à l'écran a fait centrer l'icône, passer le titre à 15 px et figer la position d'une carte sortante ; JuneI
a validé l'ensemble le 2026-11-13. La coque garde ses notifications en mémoire quand elle se recharge (`keepOnReload`).

JuneI reporte à plus tard la fenêtre Son (L2-66) et toute feature qui ouvre une fenêtre comme la fenêtre Réseau ;
cette dernière (L2-65) ne le satisfait pas et sera refaite de zéro, pas maintenant (D163).

Le 2026-11-14, JuneI rouvre le sujet : la fenêtre Réseau est refaite de zéro, et remplacée par une **application
Paramètres** unique, inspirée des Réglages d'iOS et de macOS, qui accueillera toutes les pages de réglages (L5-01,
L2-65, D165 à D175). Ses priorités, dans l'ordre : l'expérience d'usage, les animations, le dessin. L'application vit
dans le processus de la coque et se construit au clic (ouverture en 57 à 59 ms en médiane) : une barre latérale avec
recherche et vignettes en verre, des pages inscrites à un registre, des sous-pages empilées, un défilement lissé. La
page Wi-Fi montre cinq réseaux puis un dépliant, garde l'ordre de la liste pendant une connexion (« Connexion… » sur
place, puis le réseau rejoint glisse en tête) et reconnaît le partage de connexion du téléphone, placé parmi « Mes
réseaux ». Les pages Filaire et VPN reprennent leur contenu dans la nouvelle disposition. Le popover de la barre suit
la même règle des cinq et ouvre l'application ; les trois points d'activité suivent une horloge commune. L'ancienne
fenêtre Réseau est retirée. Ajouter une page de réglages revient désormais à l'inscrire au registre et à écrire son
fichier : la fenêtre Son (L2-66) deviendra une page « Son ».

Le 2026-11-17, la **cloche des notifications** est faite (L2-67, D176 à D180). La cloche de la barre porte le
nombre de notifications à traiter, ou une boule rouge dès qu'une critique attend ; sous « ne pas déranger », elle est
barrée et ne porte rien. Elle ouvre le panneau des notifications, une presqu'île latérale collée au bord droit : les
notifications encore vivantes, groupées par application, y attendent qu'on les traite, sauf les éphémères et les
applications qu'on a retirées ; « Tout effacer » les écarte en cascade. « Ne pas déranger » se bascule du panneau, du
clic droit sur la cloche ou de la page Notifications de Paramètres ; seules les critiques font alors paraître une
carte. À la recette, JuneI a voulu un libellé unique qui dise l'état présent, une cloche sans nombre ni boule sous
« ne pas déranger », et des chiffres mieux centrés. L'ouverture d'une application au clic sur son entrée reste à
éprouver sur un vrai courriel ; on y reviendra au besoin. Après la fusion, JuneI a retourné le sens de la bascule
du panneau : allumée, elle dit que les notifications sont actives, sous la cloche ; éteinte, « ne pas déranger », sous
la cloche barrée (D182), et voulu que le panneau mène aux réglages : son pied porte « Réglages des notifications… »
(D183). La page Notifications de Paramètres suit le même sens, son interrupteur passant dans l'en-tête (D184).

Le son de notification (L2-68) est fait. Une notification sonne quand le panneau la garderait : d'une voix brève,
Arrivée, pour une normale, et d'une voix plus longue, Urgence, pour une critique, toutes deux tirées du thème sonore
KDE Ocean. JuneI les a inversées à l'écoute, la plus longue donnant davantage envie d'aller voir (D185). Une mise
à jour ne sonne qu'après une minute ou en devenant critique ; une rafale ne sonne qu'une fois ; « ne pas déranger »
et le plein écran font taire les normales. La lecture passe par `pw-play`, au volume du système, sans jamais
enregistrer de volume pour le rôle Notification de tout le système (D186) ; la capacité « sound » n'est pas
annoncée, mais l'indice `suppress-sound` est respecté (D187). La page Notifications de Paramètres gagne la carte
« Son ». Quatre tours de synthèse d'une corde ancienne, sablonneuse, n'ont pas convaincu : la voix propre à DuneI
est renvoyée au lot 5 (L5-31), avec sa maquette, gardée dans l'atelier. En recette, JuneI a vu qu'un repli finissait
en deux temps, sur la carte Son comme dans le dépliant du réseau Wi-Fi : le contenu remonte désormais sous la tête,
et le ressort ne traîne plus sur ses derniers pixels (D188).

L'« Ouvrir » propre à DuneI (L2-69) est fait : une notification dont l'application n'envoie pas d'action `default`
propose tout de même « Ouvrir », si la coque identifie l'application avec certitude ; la fenêtre la plus récemment
utilisée de l'application est amenée, bureau compris, ou l'application est lancée par `uwsm app` (D189). Le module
`coque/Applications` qui trouve, amène et lance une application servira tel quel au lanceur. En recette, JuneI a
perdu une notification d'un clic malencontreux : un clic sur la carte ouvre désormais l'application, et sans rien à
ouvrir la notification passe au panneau au lieu d'être perdue. La croix de fermeture au survol devient L2-70.

Le lanceur d'applications (L2-16) est fait et validé à l'écran en trois recettes (D190 à D196). `SUPER + R` ouvre le
lanceur de la coque et non plus wofi, désinstallé : accueil de « Fréquentes » et de « Suggestions », scission
liste-aperçu, fenêtres ouvertes comme actions, commandes DuneI, calculs et conversions par `qalc`, « Nouvelle fenêtre »
pour toute application. Les recettes ont fixé une règle pour toute la coque : l'accent de sélection n'appartient qu'à
l'élément sous le curseur, et une vue montre le curseur d'une seule façon (D191, bible 0.40) ; les autres modules ne
l'ont pas encore subie, d'où L2-73. Le calque d'attention apparaît en fondu par le compositeur (D192), le cadre monte
depuis le bas au ressort de Paramètres (D193), les actions partent après le retrait du calque (D194). La recherche de
fichiers (L2-71) et le sélecteur d'émojis (L2-72) entrent au backlog, la recherche de fichiers n'ayant pas de lot.

La revue de la coque contre la règle du curseur (L2-73) est faite et validée à l'écran par JuneI le 21 novembre
(D197 à D199). Partout, le curseur se montre d'une seule façon, à la souris comme au clavier : la plaque d'accent plate
du lanceur. Chaque fenêtre et chaque popover porte un arbitre, `VueCurseur`, qui garantit une seule plaque par vue ;
l'anneau de focus orange a disparu ; les boutons orange au repos sont devenus neutres, les actions destructrices
rouges ; les indicateurs (popover ouvert, appareil actif, réseau connecté, contrôle allumé) gardent leur accent sans
jamais prendre la forme de la plaque. Les contrôles isolés reçoivent la plaque par `ZoneCurseur`, et un contrôle
allumé s'inverse sur la plaque. La recette a corrigé un excès : dans les popovers et le panneau des notifications, une
plaque autour d'un petit glyphe, d'une bascule ou d'une jauge était lourde et masquait le contrôle ; ils n'en portent
plus, au prix d'un focus clavier invisible sur ces seuls contrôles, et « Tout effacer » redevient un lien rouge. La règle
vit désormais dans les composants partagés : le sélecteur de fenêtres l'aura d'office. Quatre défauts mineurs entrent au
backlog : l'indicateur d'activité et la mini-courbe des débits gardent leurs couleurs sur la plaque (L2-75, L2-76),
« Actualiser » perd le focus clavier pendant une recherche (L2-77), et des tests sensibles au minutage sont instables
sous charge (L2-78).

Le sélecteur de fenêtres (L2-17) est fait et validé à l'écran par JuneI le 21 novembre, sans correction de recette
(D200 à D202). `SUPER + Tab` ne saute plus à l'aveugle : SUPER tenu, chaque Tab avance d'une vignette, `Maj + Tab`
recule, le relâchement de SUPER amène la fenêtre choisie après le retrait du calque, et Échap ou un clic sur le voile
annulent. Un tap bref ramène à la fenêtre précédente sans rien montrer : le calque prend le clavier dès le premier Tab
mais reste invisible pendant 150 ms. Un essai sur caladan a écarté la sous-carte de Hyprland, qui ne voit pas le
relâchement d'une touche de modification, au profit du calque de la coque ; chaque Tab arrive par un raccourci global
de Quickshell, mesuré à 6 ms de médiane contre 24 à 33 ms pour `qs ipc` (D200). Le geste tenu est une dérogation
consignée à la grammaire « `SUPER` agit ou va », `SUPER + SHIFT + Tab` reste libre hors du geste, et le neutre pur des
vignettes vise l'image seule (D201). Les vignettes figées des bureaux 1 à 4 portent la plaque d'accent plate sous la
vignette choisie, sans arbitre `VueCurseur` : la plaque suit la sélection, que le survol écrit ; la vignette du lanceur
est devenue un composant partagé (D202). Le sélecteur pose le moule des overlays d'attention à venir. Les mineurs des
relectures entrent au backlog en L2-79.

Le sélecteur de bureaux (L2-18) est retiré à la demande de JuneI, qui n'en veut pas (D203) : `SUPER + 1…4` suffit.

Le menu de déconnexion (L2-23) est fait (D204 à D210). Un clic sur le logo de la barre ou
`SUPER + Échap` ouvre un overlay d'attention de cinq boutons en verre : Verrouiller, Veille, Quitter Hyprland, Redémarrer,
Éteindre. La maquette a été refaite deux fois : JuneI a rejeté la plaque d'accent (« le fond orange » l'insupporte),
et le bouton sous le curseur est désormais agrandi de 1,15 et teinté d'accent, les autres étant gris ; l'accent est la
seule couleur. Les trois actions destructrices s'arment au premier appui (bouton en `error`, « Confirmer ») et
s'exécutent au second ; les touches répétées sont filtrées. Le menu apparaît depuis le centre de l'écran, sans monter.
Il est le premier client du socle `Scene`, tiré du lanceur et du sélecteur. Le lanceur l'ouvre armé pour « Redémarrer »
et « Éteindre » et perd sa confirmation ; `SUPER + ALT + M` reste l'issue de secours.

JuneI a validé la recette à l'écran : `SUPER + Échap`, animations, clavier, souris, double appui, jour et nuit. Elle a
révélé que le logo de la barre et l'engrenage des Réglages manquaient au masque de saisie, si bien que leur clic partait
au bureau ; un test exige désormais une région de masque pour chaque élément cliquable. « Déconnexion » est devenue
« Quitter Hyprland », avec le logo de Hyprland (D210), JuneI n'ayant jamais plusieurs sessions utilisateur.

Le sélecteur de fenêtres est repris sur `Scene` (L2-80, D211 à D214) ; JuneI a validé la recette à l'écran le 24 novembre. Il n'a plus de
cadre ni de plaque de verre : la rangée et sa légende sont posées sur le voile, comme le menu de déconnexion, avec un
écart de 32. La vignette choisie grandit à 1,15 en pleine image et les autres sont grisées à 0,5 d'opacité, ce qui
assouplit D201 (D211). Les vignettes sont nettes par un filtrage par paliers de la capture native, sans ralentir
l'ouverture, mesurée à environ 145 ms avant comme après (D212) ; le titre long est coupé par « … » sans déplacer la
rangée. Chaque client de `Scene` a son propre namespace de calque (D213), ce qui règle pour lui le `closelayer` d'un
autre calque, et `Scene` porte le délai d'affichage du geste tenu (D214). La recette a corrigé les coins des captures
claires, restés pointus, et un liseré clair qui apparaissait autour des captures sombres pendant l'agrandissement ; le
titre de la légende a pris la taille des libellés du menu de déconnexion (complément de D212).

Le lanceur est à son tour repris sur `Scene` (L2-81, D215), sans aucun changement visible ; JuneI a validé la recette à l'écran le 24 novembre : il a son propre namespace
de calque, `dunei-attention-lanceur`, et reste au tiers haut de l'écran grâce à une fonction de placement que `Scene`
accepte désormais de chacun de ses clients. `FenetreLanceur.qml` disparaît ; trois dettes de L2-74 sont réglées au
passage : les touches pendant le fondu de sortie (b), les fenêtres suivies lanceur fermé (d) et le `closelayer` partagé
avec la galerie (g). Les trois attentions plein écran, menu de déconnexion, sélecteur et lanceur, n'ont plus qu'un seul
mécanisme d'ouverture et de sortie.

Les dernières dettes du lanceur sont réglées (L2-74 a, c, e, f et h, D216 et D217) et JuneI a validé la recette à
l'écran le 24 novembre : la sélection suit le résultat visé, et non sa position, sauf un calcul arrivé en tête tant
que rien n'a bougé ; les fenêtres quittent le relevé d'usage et se rangent par titre ; les grandeurs écrites en dur
sont devenues des jetons, sans changer de valeur ; le médaillon ne crée son icône en couleur que s'il en a une ; un
avertissement de qalc ne passe plus pour la réponse. Les réponses que qalc invente (« 5 asdfg ») sont notées L2-82.

Le lanceur ne calcule que ce qu'il comprend (L2-82, D218), recette validée par JuneI le 24 novembre : un vocabulaire propre à DuneI, unités françaises
comprises, fait autorité ; un mot inconnu, une saisie inachevée ou deux grandeurs différentes font taire le calcul au
lieu de laisser qalc inventer ; qalc ne lit ni n'écrit plus les réglages du terminal.

Un montant garde désormais sa monnaie, « 3 * 5 € » répondant en euros (L2-83, D219).

La presqu'île glisse désormais hors du bord haut au démarrage et à la sortie d'un plein écran, et y rentre à l'entrée
(L2-48, D220), recette validée par JuneI le 24 novembre ; la coque ne confond plus une fenêtre agrandie avec un plein
écran (D221).

Les demandes de droits d'administrateur passent désormais par la coque (L2-24, D222 à D225), recette validée par JuneI le
24 novembre : une île sort de la presqu'île, dit ce qui est demandé et prend le mot de passe ; une annulation ne compte plus
comme un échec, et le compte tolère cinq mots de passe faux.

Le verrouillage est écrit en voie B (L2-22, D236 à D238) et attend sa recette à l'écran. La première version gardait
`hyprlock` comme verrouilleur ; JuneI y a vu deux coutures, deux horloges superposées pendant la cession puis le passage
d'un rendu à l'autre au déverrouillage. La coque verrouille donc elle-même (`WlSessionLock` et `PamContext`), seule à
dessiner de la chute à la remontée ; `hyprlock` n'est plus qu'un secours. Un bloc à l'image du fond tombe du haut vers le
bas et cache la session ; l'horloge monumentale arrive en recul, puis la date, puis le média en cours s'il y en a un ; il
n'y a plus ni pastille ni nom, et le champ du mot de passe reste caché jusqu'à la première touche. Le lanceur
`dunei-verrou` commande la coque et garde le verrou : une coque qui plante revient (`Restart=always`) et reprend le verrou
derrière un calque opaque, un rideau couvre la session si elle tarde, et `hyprlock` ne la remplace qu'en dernier recours.
Éprouvé au banc imbriqué : aucune image de la session sur vingt cycles complets, deux écrans d'échelles différentes, ni
quand la coque tombe verrou tenu. Une limite connue, dite à JuneI : si la coque plante pendant la chute, avant tout
verrou, la session se voit 8 à 13 images. Un `make install` pendant un verrou ne s'applique qu'au changement de fichier
suivant. L2-85 (pastille sur les petits écrans) tombe avec la pastille.

La recette à l'écran a fait trois retouches, validées par JuneI le 28 novembre 2026 : l'horloge passe en Fraunces
variable (D239), seule troisième famille de polices, livrée dans le dépôt et posée par `make install` ; un mauvais mot de
passe ne s'annonce plus par un message, ses points passent en rouge pendant la secousse puis le champ se referme ; les
points ne sont plus recréés à chaque frappe.

Le doigt déverrouille désormais la machine (L2-37, D241 à D249), recette validée à l'écran par JuneI le 29 novembre 2026.
Le lecteur Goodix ouvre le verrou de la coque, où un second `PamContext` écoute le doigt en parallèle du mot de passe, puis
l'îlot d'autorisation (« Doigt ou mot de passe »), `sudo` et le secours `hyprlock`, toujours avec repli sur le mot de passe ;
l'attente du doigt est de dix secondes. Un doigt refusé ne compte pas pour `faillock`, et un abandon non plus : la recette a
montré que l'ouverture de `hyprlock` au doigt, comme un Ctrl+C à l'invite de `sudo`, comptait comme un mot de passe faux
(`authtok_err`), si bien que cinq ouvertures auraient bloqué le compte ; les piles de `hyprlock` et de `sudo` sont donc
écrites en toutes lettres avec un écart sur `pam_unix`, que le contrôle de dérive compare à `system-auth`. Le verrou ne dit
rien du doigt au repos et montre un glyphe d'empreinte rouge sous la date à un refus. Conséquence à connaître : `make
install` reprend `/etc/pam.d/sudo` et `/etc/pam.d/hyprlock` quand ils sont intacts, et les mises à jour d'Arch de ces deux
paquets arriveront en `.pacnew`, à examiner. Le doigt ne déverrouille jamais le disque. Limites connues : la reprise après
veille n'est pas câblée en propre (une touche ou le pointeur relancent l'écoute), et `hyprlock` comme la coque peuvent
réclamer le lecteur au démarrage de session.

L3-23 est en recette sur Caladan. Code - OSS ouvre le projet de recette, et Next.js a répondu en local
avec les versions du Dockerfile. La navigation TypeScript à l’écran reste à confirmer (D250).

Le trousseau de secrets est en place (L2-25, D251 à D260), recette validée à l'écran par JuneI le 29 novembre 2026.
`gnome-keyring` sert l'API Secret Service ; ses invites passent par un pont Python (`dunei-trousseau-prompter`, D-Bus brut
faute d'une liaison PyGObject fiable, JSON sur stdio) jusqu'à l'îlot d'autorisation, qui dit « Ouvrir le trousseau », « Créer le
trousseau » (bouton « Créer ») ou « Ouvrir la clé ». Le trousseau « login » se crée au premier verrou suivi d'un déverrouillage
au mot de passe, le démon étant démarré dès `make install` par sa socket. Une demande polkit passe devant celle du trousseau,
pour qu'une action invisible ne soit jamais accordée en silence par un doigt. L'agent SSH, l'aide `git`, les drapeaux
Electron et `gh` (par `gh auth login`) s'y branchent. Limites connues : un mot de passe de session changé n'est pas suivi par
« login », et la fenêtre GTK de `gcr-prompter` paraît si la coque ne tourne pas.

Le démon de thème est en place (L2-26, D261 à D270) ; la forme de la proposition de teinte et toute la recette
(carnet, section L2-26) sont validées à l'écran par JuneI le 30 novembre 2026. Une unité `.path` surveille `theme.json` et
`bureau.json` et lance un service `oneshot` qui régénère les sorties et recharge Hyprland, GTK3, le portail, GTK4, KDE et kitty
dans un ordre fixe, puis s'éteint : rien ne vit au repos. Un tour dure environ 0,5 s, contre 3,5 s avant que la liste des teintes
permises soit gardée sur disque. Chaque fond d'écran garde sa teinte ; un fond inconnu fait proposer la sienne dans la
presqu'île (coche pour adopter, croix pour garder, `dunei-theme reproposer` pour y revenir). 22 teintes sur 72 font tomber un
plancher de contraste et sont interdites : la bible garantit désormais le plancher pour toute teinte permise. La coque anime la
bascule de thème (révision de D83), `coque-tokens.json` et `hyprland-tokens.lua` appartiennent au démon, et `make install` ne
les recopie plus. Une transition jour/nuit en vague est acceptée comme feature à part (L2-86).

L'aide-mémoire des raccourcis est en place (L2-28, D271 à D277) : `SUPER + /` ouvre, au bord bas, une encoche de verre qui montre les
raccourcis globaux lus en direct dans `hyprctl binds -j`, rangés par groupe en quatre colonnes, touches en capuchons (Super en quatre
carrés dessinés). Chaque entrée de la table porte un groupe obligatoire ; sur `arrakis-core`, la touche est `SUPER + SHIFT + code:60`,
Hyprland lisant le symbole sans modificateur. Une prise du clavier demandée dans le tour de l'ouverture était levée par Hyprland au
commit du calque exclusif : elle attend désormais que la fenêtre soit active (D274). JuneI a validé la recette à l'écran le
3 décembre 2026 ; seule la touche d'`arrakis-core` attend une session sur cette machine.

Les ralentissements périodiques de `caladan` (vidéo saccadée, frappe figée toutes les cinq à dix minutes) venaient de 1 610
`nmcli monitor` orphelins, laissés par les coques d'essai que les tests tuent d'un SIGKILL ; tous se réveillaient à chaque
événement de NetworkManager. `Relance.qml` lance désormais sa surveillance par `setpriv --pdeathsig TERM`, que le noyau termine avec
la coque (D278).

La suite de tests tourne désormais en parallèle (L2-87, D279 à D281) : `make test` passe de 29 min 30 à 2 min 30 environ, relances comprises. Une unité qui échoue sous la charge est relancée seule et nommée « instable » au bilan, pour être mesurée et corrigée à part. `test_barre.IconesTest.test_element_disparait_sans_contenu` échoue tant que le paquet `quickshell`, compilé contre Qt 6.12.0, n'est pas recompilé pour Qt 6.12.1 : qs l'écrit lui-même au journal, que le test veut sans avertissement.

L'historique du presse-papiers est en place (L2-31, D282 à D288) : `SUPER + SHIFT + V` ouvre, au bord gauche et à mi-hauteur, une encoche de verre qui montre les dix dernières copies (D289, après une première recette à cinq), texte et images, la plus récente en tête. `cliphist` tient l'historique dans `$XDG_RUNTIME_DIR`, donc en mémoire seulement et vidé au redémarrage ; un unique script, `dunei-presse-papiers`, porte toutes ses commandes, et deux veilleurs `wl-paste` y confient les copies. Entrée remet la copie choisie comme copie courante, sans simuler de collage ; Suppr l'oublie et, sur la copie de tête, vide aussi le presse-papiers. Bitwarden ne marque pas ses copies sensibles : JuneI a accepté ce risque avec ce garde-fou (D286). La version 0.7.0 de `cliphist` n'offre ni champs de liste ni plafond de taille réglable, contrairement à la fiche : le plafond fixe de 5 Mo suffit, une capture de l'écran entier pesant 756 Kio (D284). JuneI a validé la recette à l'écran le 2 décembre 2026, après le passage à dix copies et le retrait du pied d'aide (D289).

Le contrôle de la luminosité est en place (L2-29, D290 à D296). La coque devient maîtresse de la luminosité : les touches l'appellent par IPC, avec un repli sur `brightnessctl` quand elle est absente, et elle écrit par logind (`SetBrightness`, environ 6 ms), un seul écrivain à la fois. La courbe passe d'un exposant 4, dont le dernier pas couvrait près d'un cinquième de la luminosité, à un exposant 2,2 sur une grille de 5, plancher affiché « 0 % » ; chaque pas glisse au ressort `reflow`. La presqu'île montre la luminosité dans la jauge du volume, avec deux soleils, et signale une butée par un bref élargissement de l'encoche, symétrique alors que la fiche le voulait « vers le bord poussé ». Le volume rebondit de même, grâce au script `dunei-volume`, qui décide la butée sur la valeur lue avant le réglage pour éviter une course avec PipeWire. Les Paramètres gagnent une page « Écran » : la jauge de luminosité, dont l'icône muette solde la promesse de D144, et le rétroéclairage du clavier en contrôle segmenté. JuneI a écarté un popover propre : la luminosité rejoindra celui du thème (L2-52). Reste une limite inscrite au backlog (L2-88) : la recherche des Paramètres propose ces réglages même sans le matériel. Le fondu, le rebond et les icônes n'ont pas encore été vus à l'écran : la veille avait éteint l'écran pendant la vérification de la coque redémarrée, qui s'est limitée à l'IPC.

Les restes du lot 2 se soldent avant L2-30. La recette de l'aide-mémoire des raccourcis (L2-28) est validée, sauf la touche d'`arrakis-core`. Quickshell, compilé contre Qt 6.12.0, est recompilé sur place pour Qt 6.12.1 : `test_barre` repasse, ainsi que `test_autorisation` et `test_selecteur`, rouges à la fusion de L2-29, et le carnet décrit la procédure, à suivre sur le disque et sous plafond de mémoire, une première compilation dans `/tmp` ayant figé `caladan`. La recherche des Paramètres suit désormais le matériel et le réseau (L2-88, D298) : les services déclarent leurs conditions, et la page Wi-Fi, qui seule déclarait le réseau joint une fois visitée, ne le fait plus. Les cartes de la page « Écran » paraissent et disparaissent au ressort. JuneI a validé la recette à l'écran le 3 décembre 2026.

La saisie IPv4 des réglages avancés d'un réseau survit aux relectures du profil (L2-54, D299). Une relecture suit toute écriture, même celle d'un interrupteur : elle effaçait la passerelle en cours de saisie après la validation de l'adresse, et ramenait sur Automatique un Fixe choisi mais pas encore écrit. Désormais, un champ changé par JuneI garde son texte tant qu'une lecture ne lui rend pas ce même réglage, et Fixe tient jusqu'au clic sur Automatique. À sa demande, une adresse refusée par nmcli reste dans son champ, à corriger, l'erreur dessous. JuneI a validé la recette à l'écran le 3 décembre 2026.

La capture d'écran DuneI remplace hyprshot (L2-30, D300 à D305). `Print`, `SHIFT + Print` et `CTRL + Print` appellent le script `dunei-capture` : les deux premières ouvrent le calque de la coque (`coque/Capture/`), l'écran se fige, l'extérieur de la sélection s'assombrit sans flou au jeton `render.scrim` (D303), et une zone ou une fenêtre s'enregistre ; la troisième capture l'écran actif sans calque, et sans coque les deux premières se replient sur l'écran entier plutôt que de perdre la capture (D302). L'image est celle de l'écran figé : un `grabToImage` du `ScreencopyView` entier, rogné en pixels réels par Pillow, parce que la relecture a mesuré que Qt arrondit la taille demandée à l'échelle 1,25 (252 px devenaient 253, D300). Le fichier s'appelle `Capture_AAAA-MM-JJ_HH-MM-SS.png`, sans espace (D301), va dans `~/Documents/Images/Captures` et dans le presse-papiers, et la notification propose « Ouvrir » et « Dossier ». La liste des fenêtres vient de `hyprctl`, figée avec l'image (D304) ; `hyprshot` quitte les paquets provisoires et `xdg-utils` rejoint la base (D305). JuneI a validé la recette à l'écran le 3 décembre 2026, sur les trois gestes, la notification et ses deux actions ; l'épreuve au pixel tient : une zone de 1448 × 544 pixels réels, comparée à l'écran entier enregistré par `grim`, ne diffère d'aucun pixel. hyprshot est désinstallé de `caladan`.

La zone d'état des applications tierces est écrite (L2-15, D306 à D314). La coque tient désormais le veilleur StatusNotifierItem par `Quickshell.Services.SystemTray` : les icônes de Steam et de Bitwarden, qui n'avaient nulle part où s'inscrire, forment une rangée à gauche des indicateurs, séparée de la cloche par un filet. Chaque icône reste intacte, à 82 % d'opacité au repos et avec une ombre légère tirée d'un jeton `tierce` ; une demande d'attention allume la boule de la cloche. Un clic, gauche ou droit, ouvre toujours le menu de l'application : Steam refuse `Activate`, relevé à l'épreuve, et une règle « clic gauche = activer » n'aurait rien fait. Ce menu est rendu par la coque, dans un popover DuneI à la plaque d'accent de la `Liste`, avec ses sous-menus en pile, et non par le menu natif de Qt. Chaque icône porte son popover, et `CadrePopovers`, passé à un modèle synchronisé, suit désormais une ancre déplacée par l'arrivée ou le départ d'une voisine. Les essais tournent sur un bus de session privé, face à un élément SNI factice. Le carnet consigne l'installation de Steam et de Bitwarden (`multilib`, l'option « Enable tray icon ») et la règle d'ordre : une application lancée à l'ouverture de session doit l'être après la coque. Restent au backlog (L2-89) l'ouverture d'une icône au clavier, le signe de la molette et les infobulles, avec L2-21. JuneI a validé la recette et demandé la fusion le 3 décembre 2026.

Les infobulles (L2-21) sont retirées avant toute conception (D315). Le composant `Infobulle` existait déjà et ne sert qu'à quatre endroits ; JuneI ne s'est jamais trouvé devant un élément de DuneI sans savoir ce qu'il fait, et ne veut donc pas de bulles ailleurs, pas même sur les icônes tierces, dont le point (c) de L2-89 tombe avec elles.

La navigation au clavier est écrite (L2-32, avec L2-55 et L2-77 ; D317 à D326). Tout ce qui se clique dans les popovers, Paramètres, le lanceur, le panneau des notifications et la capture se fait désormais au clavier, sans réglage à activer. Un composant partagé, `GroupeClavier`, n'occupe qu'un arrêt de tabulation et laisse les flèches circuler entre ses membres ; chaque surface ordonne ses arrêts en lecture d'écran et la tabulation boucle (il a été nommé ainsi pour ne pas masquer la section visuelle `Reseau/Groupe`, D318). La marque du curseur est unique pour toute la coque (P2, D317) : une plaque neutre, le gris de survol existant, avec l'accent en touche sur la seule icône sous le curseur, et plus jamais d'aplat orange ; l'inversion des contrôles sur la plaque est retirée (D319). Les jauges et les bascules d'en-tête, qui n'ont pas de plaque dans un popover, se marquent par leur glyphe à l'accent, et le disque d'une bascule allumée passe à l'accent autonome (D320). Un popover ouvert à la souris reste nu : son premier focus est silencieux et le premier Tab le révèle (D321). La barre et la presqu'île restent hors du clavier, et L2-89 (a) est abandonné (D322). Le panneau des notifications garde son modèle propre, faute de pouvoir loger plusieurs contrôles secondaires par carte dans un `GroupeClavier` (D323) ; dans la capture, le choix d'une fenêtre se fait au clavier, la sélection d'une zone au glisser reste à la souris, par exception (D324). `SUPER + Home` ouvre Paramètres ou va vers sa fenêtre, `Home` seul n'étant jamais lié (D325), et « Actualiser » garde son focus pendant la recherche Wi-Fi (D326). Les mineurs différés sont rangés en L2-90 et L2-91. La recette à l'écran de JuneI, en jour et en nuit, est en attente : plaque K2 contre la sélection neutre de Paramètres, disque des bascules allumées, glissade d'« Actualiser », marques de « N autres » et des actions du panneau, choix de fenêtre au clavier, focalisation de Paramètres depuis un autre bureau.

La recette de JuneI, le 4 décembre 2026, valide la navigation et appelle quatre retours, soldés aussitôt (D327 à D330). Paramètres mettait des secondes à s'ouvrir et à se fermer, et les pages et popovers Wi-Fi et Bluetooth saccadaient : `GroupeClavier` relançait un parcours complet de ses membres à chaque délégué créé ou détruit et à chaque image d'une ligne qui glisse, si bien qu'ouvrir Paramètres sur Wi-Fi bloquait la coque 11,9 s ; il ne recense plus qu'une fois par tour de boucle et relit l'ordre à la flèche (0,3 s, moins de 0,1 s à la fermeture). Paramètres s'ouvre désormais sur Notifications, le groupe « Système » passant avant « Réseau » ; la recherche Bluetooth ne part qu'au bouton et s'arrête d'elle-même, comme le balayage Wi-Fi ; la jauge se marque au clavier par sa partie remplie à l'accent pressé, et le chevron des dépliants passe à l'accent sous le curseur. Le rouge destructeur, le médaillon des réglages et les icônes d'application gardent leurs couleurs.

L2-32 est fusionnée le 4 décembre 2026 (PR #94). Le menu contextuel du bureau (L2-20) est retiré avant toute conception (D331) : un clic droit sur le bureau continue de ne rien faire. JuneI n'en voit aucun intérêt, toutes les actions qu'il aurait réunies (terminal, fichiers, navigateur, capture, fonds d'écran, Paramètres, aide des raccourcis) passant déjà par le clavier ; sous tuilage, le fond ne se voit d'ailleurs que sur un bureau vide.

Avant l'élément suivant, les reliquats de L2-32 sont soldés sur une branche à part, avec L2-62 (D332 à D338). Sous le curseur, le filet de jour du bouton se fond dans la plaque, comme celui de l'onglet ; la croix d'écart du panneau des notifications passe à l'accent quand le pointeur la vise elle-même ; « Actualiser » ne prend plus de plaque au survol pendant une recherche Wi-Fi, mais garde sa marque au clavier ; quand l'élément qui a le focus disparaît d'une liste, le focus va à son voisin d'écran. Les actions d'un toast restent hors du clavier, et JuneI n'a pas voulu de raccourci pour le panneau des notifications (D334). Le premier focus d'un popover est donné une fois par ouverture, ce qui corrige une course où la première touche agissait au lieu de montrer le curseur (D337). La hauteur de la barre n'a plus qu'un jeton, à 28 px, lu par la barre et par `dunei-fond` (D338). La coque en service lisant le dépôt par un lien, ce jeton neuf a d'abord porté la barre à 32 px, la valeur encore installée, jusqu'au `make install`. Le reste est de l'hygiène : en-têtes périmés, lignes trop longues, essais qui affirment ce qu'ils vérifient, attentes sur condition au lieu de pauses fixes.

JuneI a validé ces reliquats à l'écran le 5 décembre 2026 (croix d'écart, filet de jour sous le curseur, « Actualiser » pendant une recherche, réouverture rapide d'un popover, barre à 28 px), et la PR #96 est fusionnée. Prochaine étape : les suites Bluetooth et Wi-Fi, choisies par JuneI le 4 décembre 2026 : L2-57 (appairage, écouteurs LE Audio, micro, erreur au journal) avec L2-53 (recherche Wi-Fi partagée).

Les suites du popover Bluetooth et la recherche Wi-Fi partagée sont écrites (L2-57, L2-53 ; D339 à D351). L'aspect des popovers ne change qu'en deux points : un échec d'appairage ou de connexion s'écrit désormais en rouge d'erreur, et non plus en orange d'avertissement (D345), et, pendant une recherche, les grains du bouton de recherche sont en sourdine hors du curseur, dans le popover Bluetooth comme dans le popover réseau, pour que l'accent reste la marque du seul curseur, comme JuneI l'a décidé (D348). L'exécutable d'appairage accepte une adresse en minuscules, vit dans son propre groupe de processus, le nettoie sur INT, TERM et HUP et le fait achever par un veilleur s'il est tué net (D339) ; la coque le lance lié à sa propre mort, comme la surveillance du réseau (D340). Les deux listes du popover se figent ensemble tant que le pointeur survole leur zone, en-tête intermédiaire compris et bouton de recherche excepté, pour qu'une ligne ne glisse jamais sous lui (D346) ; le bouton de recherche reste au Tab pendant la recherche (D347). Oublier un appareil efface son échec et purge son suivi de connexion (D345). Un micro Bluetooth se dit connecté par son entrée PipeWire, sous le glyphe `microphone`, ce qui n'est éprouvé que sur des appareils simulés, faute de matériel (D349). L'état suit les appareils par l'`ObjectModel` de l'adaptateur et les indexe par adresse : la mesure ne montre aucun gain de vitesse, le tri dominant le coût, et le changement vaut pour la justesse du suivi (D341). `Activite` se garde d'un objet nul quand sa ligne est détruite en pleine animation, bien que l'avertissement relevé le 3 novembre n'ait pas été reproduit. La relance du balayage Wi-Fi n'est plus écrite qu'une fois, dans `Jonction`, sans changement visible (D342). Les écouteurs LE Audio seuls passent en L3-27, à éprouver avec un appareil (D343), et la recherche Bluetooth partagée entre écrans est close sans code, un seul popover étant ouvert à la fois (D344). La relecture finale a fait corriger trois défauts : à chaque fin normale, le veilleur de l'exécutable laissait un `sleep` orphelin jusqu'à la déconnexion (D339) ; oublier un appareil pendant la phase de connexion de son appairage laissait l'exécutable continuer, au risque de réappairer l'appareil et d'afficher « Connexion impossible », et l'arrête désormais sans message (D350) ; un appareil qui disparaissait pendant le gel refermait sa ligne sous le pointeur, qui reste désormais en place, inerte, jusqu'au départ du pointeur, l'en-tête « Mes appareils » suivant les lignes montrées (D351). La liaison de l'exécutable à la mort de la coque est maintenant éprouvée de bout en bout par un test (D340).

JuneI a validé L2-57 et L2-53 à l'écran le 6 décembre 2026, avec les deux arbitrages de Claude qui lui étaient montrés : une ligne dont l'appareil disparaît pendant le gel reste inerte jusqu'au départ du pointeur (D351), et l'oubli d'un appareil pendant son appairage arrête l'appairage sans message (D350) ; la PR #97 est fusionnée. Une réserve demeure : le micro Bluetooth n'est éprouvé que sur des appareils simulés. Prochaine étape : L2-58, confirmée par JuneI le 6 décembre 2026, l'élément ouvert qui suit dans l'ordre du lot 2 : le mouvement des menus contextuels de la zone d'état, des listes déroulantes et des infobulles (suite de L2-06). Sa ligne du backlog est élaguée de deux points périmés : le chevron de la section dépliable pivote au ressort depuis L2-65 (D157), et le menu contextuel du bureau est retiré (D331).


Le mouvement des surfaces surgissantes est fait (L2-58, D352, D353). Le repérage a réduit la ligne : les menus de la zone d'état étaient déjà animés par le cadre des popovers depuis L2-15, et la liste déroulante n'est posée sur aucun écran. Restaient les quatre infobulles gardées par D315. Une mesure au banc imbriqué, un Hyprland lancé à part sur une sortie sans écran et filmé au-dessus d'un fond rayé, a montré que Hyprland ne fond jamais leur apparition, mais qu'il fond leur fermeture en coupant le flou dès la première image : les raies se voyaient nettes à travers le verre. JuneI ne l'avait jamais remarqué et a confié la fiche, le plan et leur exécution à Claude. Désormais, la fenêtre d'une infobulle, d'une liste déroulante ou d'un menu ouvert au point de clic garde sa taille, et son cadre se déploie depuis son ancre au ressort `reveal` ou `overlay`, sans jamais estomper son verre, comme celui des popovers (D111), puis s'y replie ; la fenêtre n'est détruite qu'après avoir présenté une image vide, si bien que le fondu de Hyprland ne montre plus rien. En mouvement réduit, le cadre entier s'efface en fondu court (D115). En chemin, trois défauts ont été corrigés : une fenêtre ouverte puis fermée dans le même tour restait affichée, l'overlay fermé, parce que le chargeur suivait une liaison ; le contenu était inactif à la naissance du cadre ; et Hyprland fondait la trace d'un cadre presque replié. `forme.js` passe de la barre à la bibliothèque des composants. Le banc ne filme pas la cadence ; la fluidité, relevée côté Qt à une image toutes les 17 ms, a été jugée à l'écran : JuneI a validé la recette le 2026-12-06, sur les bulles « Rechercher les réseaux » et « Rechercher les appareils » en jour et en nuit, les deux boutons de la proposition de teinte et la liste déroulante de la planche, et la PR #98 est fusionnée. Prochaine étape : L2-59 (suites du mouvement), l'élément ouvert qui suit dans l'ordre du lot 2, à confirmer par JuneI.

Les suites du mouvement sont écrites (L2-59, D354 à D358), sur le périmètre confirmé par JuneI le 6 décembre 2026 après une vérification des onze points de la ligne contre le code d'après L2-58. Trois sauts disparaissent. Une surface qui se ferme, popover, infobulle ou liste déroulante, finit sa sortie dans le mode de mouvement où elle a commencé, même si la préférence change entre-temps : un objet du module `Theme`, `MouvementFige`, la retient (D354). En mouvement réduit, une ligne qui sort des popovers Réseau et Bluetooth fond avant de rendre sa place, au lieu de disparaître net, par une fonction `place()` de `Ressort` (D355). Le disque d'une bascule retenu pendant un passage reste retenu si l'on rouvre pendant la fermeture (D356). `dunei-mouvement` et `dunei-theme` écrivent en 0644, et Hyprland lit la préférence même si d'autres clés s'ajoutent au fichier (D357). Les tests gagnent les cas limites de `forme.js` et des bornes de `motion.toml`, le défilement de « Autres appareils », un sens forcé indépendant des valeurs de `motion.toml`, et perdent deux doublons. La largeur figée du cadre, sans effet tant que les contenus ont une largeur fixe, et l'image isolée de 87 ms, jamais reproduite, sont closes sans code (D358). JuneI a validé la recette à l'écran le 6 décembre 2026 (un popover et une infobulle en mouvement normal puis réduit, et, en mouvement réduit, les lignes Réseau et Bluetooth qui disparaissent), et la PR #99 est fusionnée. Prochaine étape : l'élément suivant, à choisir par JuneI : L2-63 (cache de vignettes de la galerie), qui suit dans l'ordre du lot 2, ou L2-66 (fenêtre Son), le prochain élément de priorité B.

JuneI a choisi L2-63, et l'approche d'un cache propre à DuneI, le 6 décembre 2026. Le cache de miniatures de la galerie est écrit (D359). Un script, `dunei-vignettes`, fabrique hors de la coque, une fois par image, une miniature WebP redressée et recadrée au double des dimensions des jetons, dans `~/.cache/dunei/vignettes`. Son nom est un md5 qui porte le nom, la date et la taille de l'image : une image modifiée ou remplacée change donc de miniature, et la coque calcule ce nom elle-même, sans lire le disque. Une miniature qui manque fait se replier la vignette sur l'image d'origine, comme avant. L'ouvreuse lance le script au démarrage de la coque, au rechargement des jetons et à chaque ouverture, une exécution à la fois, et il efface les miniatures orphelines, sauf si le dossier est vide, absent ou illisible, pour qu'un disque démonté ne vide pas le cache. Sur la coque en service, une ouverture ne lit plus que cinq miniatures de quelques kilo-octets, aucune image du dossier, et la galerie ne change pas à l'œil. Le cache freedesktop, qui garderait une miniature périmée faute de pouvoir lire sa date depuis QML, et un cache tenu dans la coque, qui y laisserait le décodage pleine taille, sont écartés. La relecture finale a fait corriger deux cas : un dossier vide ne vide plus le cache, et un nom de fichier qui n'est pas de l'UTF-8 n'arrête plus le script. JuneI a validé la recette à l'écran le 6 décembre 2026 (la galerie s'ouvre comme avant, sans différence visible), et la PR #100 est fusionnée. Prochaine étape : L2-66, la page « Son » de Paramètres, le prochain élément de priorité B, à confirmer par JuneI.

La page « Son » de l'application Paramètres est écrite (L2-66, D360 à D366), d'après la maquette que JuneI a validée le 7 décembre 2026. Le lien « Réglages du son… » du popover, inactif depuis sa livraison, l'ouvre ; elle s'inscrit entre Notifications et Écran. Elle porte, sous sa carte d'en-tête, trois sections choisies par JuneI : « Sortie » et « Micro », avec le volume, la sourdine et le choix de l'appareil, et « Applications », une rangée par flux de lecture avec son volume et sa sourdine, ce qui rend enfin le mixage par application promis par le périmètre. Chaque jauge de volume dessine en direct le niveau de ce qu'elle règle, d'après une crête passée en décibels qui retombe en une seconde ; une épreuve sur un puits nul a montré que la bande se calcule de la même façon pour la sortie et pour un flux, et elle se cache à volume nul. Les écoutes ne sont ouvertes que pour ce qui est montré et que page visible : une page ouverte en coûte une, dix flux six, une page fermée aucune. Un micro Bluetooth n'a pas de bande de niveau, parce que son niveau n'est pas mesurable et qu'enregistrer basculerait le casque en qualité d'appel ; les sorties Bluetooth, elles, en ont une. La palette catégorielle gagne une sixième teinte, à −30°, et la règle qu'une page de Paramètres a sa teinte à elle. Un geste fait dans la page n'est pas annoncé par la presqu'île, alors que les touches de volume le sont toujours. Une application ne paraît qu'après 500 ms de présence, une rangée qui part sous le pointeur reste en place jusqu'au départ de celui-ci, et le repli « Afficher les N autres… » ne commence qu'à sept applications, ce qui s'écarte de la fiche et que JuneI validera. La relecture finale a fait corriger deux défauts : un texte long passait sur deux lignes, et une rangée présente à l'ouverture se dépliait au lieu de paraître. Restent au backlog l'égaliseur et les effets, le profil d'une carte, la balance et la sortie multiple (L2-92 à L2-95), et des suites techniques (L2-96). JuneI a validé la page à l'écran le 8 décembre 2026 (D367) : le repli à partir de sept applications, l'ordre des micros tel que PipeWire le donne et la teinte de la page qui tourne avec l'accent sont acceptés, et les noms d'appareils restent ceux de PipeWire pour l'instant (L2-96). Seul le mode jour pèche : le fond de la jauge, comme celui de tout contrôle qui se creuse, prend le jour la couleur de la carte et se lit blanc sur blanc ; le défaut, qui touchait déjà la page Écran, appartient au système entier et devient une feature à part, L2-97. Prochaine étape : L2-97, le creux du jour, choisi par JuneI le 8 décembre 2026 avant L2-33 : le fond des contrôles qui se creusent suivrait la couleur du texte à faible opacité, à la manière des couleurs « fill » de macOS et des filets posés sur le verre (D103), sur tout le système à la fois.

Le creux du jour est fait (L2-97, D368, D369). Le jour, la piste éteinte des contrôles n'est plus un gris plein mais la couleur du texte à faible opacité, comme les couleurs « fill » de macOS et le filet posé sur le verre (D103) : interrupteur et bascule éteints, rail des onglets, barre de la jauge, piste du curseur et de la barre de progression partagent un seul remplissage, qui reproduit sur une carte blanche le gris d'avant et fonce le verre d'un popover au lieu de s'en détacher en plus clair. La jauge des pages Son et Écran se lit donc enfin sur sa carte. Les champs de saisie gardent leur fond clair creusé (D87), la vignette neutre du menu de déconnexion son gris opaque, et la nuit son creux sombre. Le ressort de couleur mélange désormais en couleurs prémultipliées, si bien qu'un interrupteur qu'on allume ne fonce plus à mi-course et que les fondus depuis le transparent ne grisent plus. JuneI a validé le jour à l'écran le 8 décembre 2026 ; la recette a retiré la plaque qui débordait autour des jauges des Paramètres (l'exception des popovers, D199, s'y étend), supprimé le retard de la couleur de survol de la jauge, dû à deux ressorts en chaîne, et fait foncer toute la barre de la jauge au survol, le jour, au pas d'un interrupteur éteint. Prochaine étape : L2-33, la barre de défilement superposée, que JuneI avait placée juste après L2-97 le 8 décembre 2026.

La barre de défilement superposée est écrite (L2-33, D370 à D372). Aucune vue de la coque ne disait jusqu'ici qu'elle avait une suite ; JuneI a validé le 12 décembre 2026, dans un essai jetable de la page Son, une barre à la façon de macOS, devenue le composant `BarreDefilement`. Invisible au repos, elle paraît dès que la vue défile, à la molette, au clavier ou par programme, et quand une surface qui dépasse s'ouvre ou que Paramètres change de page, puis s'efface en fondu après 800 ms sans mouvement. Dans Paramètres et le panneau des notifications, c'est une barre complète : le pointeur qui approche du bord l'élargit de 8 à 12 px et fait paraître une piste, on la tire, et un clic dans la piste avance ou recule d'une page ; sa zone ne déborde jamais de la marge libre, si bien qu'elle ne recouvre aucun contrôle. Dans le lanceur, les popovers Réseau et Bluetooth et la barre latérale de Paramètres, c'est un témoin, la pilule seule, qui ne prend jamais le pointeur. JuneI a préféré ce composant à la barre de Qt, qui resterait invisible à la molette de Paramètres et du panneau, dont la vue défile par une animation (D371). Ses cotes et son délai sont des jetons. Un constat reste à arbitrer, hors de la feature : la liste des pages de la barre latérale ne défile pas à la molette, et quand elle dépassera, seul le clavier y descendra (D372). JuneI a validé la recette à l'écran le 13 décembre 2026, et la PR #103 est fusionnée. Prochaine étape : l'élément suivant du lot 2, à choisir par JuneI.

Le constat laissé par D372 est soldé avant l'élément suivant, sur une branche à part, à la demande de JuneI (D373) : les listes de la barre latérale de Paramètres, pages et résultats de recherche, défilent désormais à la molette, lissée comme la page, et au pixel au pavé tactile, sans se tirer au pointeur. La molette lissée, jusqu'ici écrite deux fois, dans la page de Paramètres et dans le panneau des notifications, devient un composant, `Molette`, dont ces quatre vues se servent ; la page et le panneau ne changent pas à l'œil. La relecture finale a fait corriger deux défauts : après la molette, une flèche ouvrait la page suivante sans ramener son entrée dans la vue, et une animation encore en cours pouvait emporter une liste qui raccourcit au-delà de sa fin ; `Molette` reborne désormais sa course, pour toutes les vues qui s'en servent. En chemin, la ligne de L2-56 du backlog, qui disait encore la recette en attente, est corrigée : JuneI l'avait validée le 4 novembre 2026. JuneI a validé la recette à l'écran le 13 décembre 2026 (résultats de recherche à la molette et aux flèches, liste qui raccourcit pendant le défilement, page et panneau inchangés), et la PR #104 est fusionnée. Prochaine étape : L2-35, choisi par JuneI le 13 décembre 2026 : montrer, sous tuilage, quelle fenêtre reçoit le clavier, par une ombre dans la gouttière autour de la fenêtre active, le flou des tuiles translucides restant à trancher au repérage.

La fenêtre active se voit désormais sous tuilage (L2-35, D374). Rien ne disait jusqu'ici quelle tuile reçoit le clavier : la bordure a été retirée au lot 1, et le modificateur `inactive` ne touche que le chrome des applications de DuneI. JuneI a choisi la manière de macOS, essayée à chaud sur deux kitty et validée à l'écran : la fenêtre active, tuile ou flottante, porte l'ombre des fenêtres flottantes, inchangée, qui fonce sa gouttière ; toutes les autres portent la même ombre, noire à 8 %, si bien qu'une flottante inactive garde son relief. Le passage d'une fenêtre à l'autre s'anime, et le plein écran reste nu. Tout tient dans la configuration générée depuis les jetons : un jeton `inactive_opacity`, borné par l'opacité de l'ombre active, et une section renommée `[window.shadow]`. Une limite est connue : sur un fond d'écran sombre, le repère s'efface presque, une ombre noire ne se voyant pas sur du noir. L'autre volet de L2-35, le flou des tuiles translucides, est clos sans code : aucune tuile n'est translucide, et le flou de Hyprland s'appliquerait d'office à celle qui le deviendrait. JuneI a validé la recette à l'écran le 13 décembre 2026 : deux tuiles, le passage animé de l'ombre, une flottante inactive qui garde une ombre légère, le plein écran nu ; il a validé du même coup les décisions de Claude, le renommage de la section, la borne de l'ombre inactive et la clôture du flou. Prochaine étape : l'élément suivant du lot 2, à choisir par JuneI.

Avant l'élément suivant, six statuts périmés du backlog sont corrigés, sans code. Trois lignes du mouvement, L2-06, L2-07 et L2-47, disaient encore leur recette en attente : celle du mode réduit a été validée par JuneI le 4 novembre 2026 (D115), et la recette finale du vocabulaire de mouvement s'est faite avec celles de L2-58 et L2-59, le 6 décembre 2026. L2-11 se disait encore en attente de fusion, alors que la PR #42 l'est depuis le 2 novembre 2026, et L2-53 et L2-57 en attente de recette, alors que JuneI les a validés le 6 décembre 2026. La recette de L1-09 avec un écran externe reste la seule en attente, faute d'écran. Prochaine étape : L2-36, localiser le pointeur, choisi par JuneI le 14 décembre 2026 : un halo autour du pointeur quand Ctrl gauche est tenu une seconde, la touche étant réservée depuis L1-16 (D35).

La localisation du pointeur est écrite (L2-36, D375). Ctrl gauche, tenu seul une demi-seconde, fait partir trois ondes à l'accent autour de la pointe du pointeur, sur l'écran où il se trouve, au-dessus de tout ; elles s'élargissent et s'éteignent en un peu moins d'une seconde. JuneI a choisi les ondes à l'accent parmi trois maquettes animées, contre la recommandation de Claude, qui proposait un anneau qui se resserre, et un halo figé : le suivre demanderait d'interroger Hyprland une soixantaine de fois par seconde. Le délai est celui de l'appui long de Hyprland, qui suit la répétition du clavier, ramenée de 600 à 500 ms : toute touche tenue se répète donc un dixième de seconde plus tôt, et la seconde que prévoyait D35 devient une demi-seconde. Ctrl passe toujours aux applications et aux raccourcis ; tenu plus d'une demi-seconde avant un clic ou une molette, il fait paraître le halo, ce que JuneI accepte tant que tout reste fluide. La coque lit la position du pointeur à l'appel et dessine les ondes sur un calque par écran, posé une fois, que les clics traversent. En mouvement réduit, un seul anneau fixe paraît et s'efface. La relecture finale a relevé qu'un `CTRL + Print` tapé lentement aurait imprimé le halo dans la capture : la règle de Hyprland qui cache un calque des captures noircissant tout l'écran, `dunei-capture` éteint désormais le halo avant de photographier l'écran, ce que JuneI a choisi de limiter à cette touche. Pendant l'exécution, JuneI a déjà tenu Ctrl lui-même : les ondes ont paru autour de son pointeur, et un clic a traversé le calque. Sur un fond noir, comme celui d'un terminal, les anneaux restent nets mais plus discrets. JuneI a validé la recette à l'écran le 14 décembre 2026 (fond clair et sombre, jour et nuit, plein écran, relance, mouvement réduit, frappe ordinaire et raccourcis à Ctrl, capture sans halo), et la PR #107 est fusionnée. Prochaine étape : l'élément suivant du lot 2, à choisir par JuneI.

L'avis des mises à jour prêtes est écrit (L2-38, D376, D377). Rien ne disait jusqu'ici à JuneI que des paquets préchargés l'attendaient. Un paquet à pastille paraît désormais avant la cloche, dès qu'un paquet sensible attend (noyau, microcode, `glibc`, `systemd`) ou après quatre jours sans mise à jour complète, délai choisi par JuneI ; un clic ouvre `dunei-maj` dans un terminal flottant centré, qui monte du bas comme Paramètres, ou ramène celui déjà ouvert sur son bureau. Le système tient un fichier d'état, après chaque préchargement et chaque transaction pacman, que la coque surveille sans jamais interroger. Le repérage a montré que le préchargement échouait presque chaque jour, parti au réveil avant le Wi-Fi : il attend désormais le réseau, se relance en cas d'échec et garde sa base. La relecture finale a fait corriger deux défauts : l'attente venait après le contrôle de connexion mesurée, qui laissait passer un partage de téléphone revenu au réveil, et un `-Syu` abandonné pouvait être compté comme réussi. JuneI a validé la recette à l'écran le 17 décembre 2026 (172 paquets en attente, « 99+ » avant la cloche), PR #108 ; le préchargement au réveil reste à relever au journal. Prochaine étape : l'élément suivant du lot 2, à choisir par JuneI.

Les miroirs de pacman sont triés chaque semaine (L2-39, D378). La liste était encore l'instantané d'`archinstall` : 89 miroirs rangés par ordre alphabétique, dont un déjà retiré (D75). JuneI a choisi un tri automatique et rare, et confié le reste à Claude, la feature étant purement technique. `reflector`, l'outil officiel, la réécrit chaque semaine d'après l'état publié par archlinux.org, sans mesurer le débit, pour un demi-mégaoctet : dix miroirs HTTPS de France, d'Allemagne et de Suisse, complets et synchronisés depuis moins de douze heures, rangés au score. Il attend le réseau, épargne une connexion mesurée et se relance comme le préchargement ; `make install` fait le premier tri d'une machine neuve, et une règle pacman supprime le `mirrorlist.pacnew` qui n'aurait rien à fusionner. Sur `caladan`, le premier tri a pris une seconde, et une synchronisation passe ensuite sans erreur. JuneI a validé la recette le 17 décembre 2026 (en-tête de `reflector`, dix miroirs, minuteur prévu le lundi suivant), PR #109. Prochaine étape : l'élément suivant du lot 2, à choisir par JuneI.

Les applications Qt parlent désormais la langue de DuneI (L2-49, D379). Dolphin s'ouvrait en Breeze clair quel que soit le thème : aucune session ne posait de thème de plateforme Qt, et KDE ne lit plus `kdeglobals` sans lui. JuneI a voulu une base réaliste, la même langue sans toucher à la disposition de Dolphin, dont la refonte avec le style Darkly devient L4-28. Après essai sur `caladan`, où `qt6ct` n'a pas tenu, la session pose le thème de plateforme de KDE avec le style Breeze : les applications Qt lisent les couleurs, la police et les icônes que le démon de thème écrit, suivent à chaud le jour, la nuit et la teinte, et ouvrent le dialogue de fichiers de KDE ; la coque, qui dessine tout elle-même, s'en tient à l'écart. Pour ne pas tirer Plasma, un paquet local vide, `dunei-sans-portail-kde`, tient lieu du portail KDE ; `make paquets` sait désormais construire et poser un tel paquet. La recette a fait corriger trois défauts : une taille de police en pixels lue comme des points, un format de police de Qt 5 qui mettait tout le texte en gras, et des icônes restées blanches en jour, faute de la clé qui demande leur recoloration. Elle a aussi montré que `make paquets` refuse `caladan` depuis l'activation de `multilib` pour Steam (D314) ; le paquet local a été posé à la main, et ce cas devient L2-98. JuneI a validé la recette à l'écran le 18 décembre 2026, Dolphin ouvert depuis le lanceur compris, PR #110. Prochaine étape : L2-98, les dépôts propres à une machine dans `paquets.toml`, pour que `make paquets` serve de nouveau sur `caladan` ; le préchargement au réveil de L2-38 reste à relever au journal.

`make paquets` sert de nouveau sur `caladan` (L2-98, D380). Il refusait la machine depuis l'activation à la main du dépôt `multilib` pour Steam (D314), seuls `core` et `extra` étant admis. JuneI a voulu que l'outil fasse tout lui-même et confié le reste à Claude, la feature étant purement technique. La section d'une machine, dans `paquets.toml`, peut désormais admettre des dépôts de plus : `caladan` y déclare `multilib`, avec Steam, Bitwarden et les deux paquets graphiques 32 bits. Si le dépôt manque à `/etc/pacman.conf`, `make paquets` l'active avant tout autre geste, en décommentant la section que pacman livre, puis lance une mise à jour complète, une synchronisation seule laissant une mise à jour partielle ; `--dry-run` se contente de l'annoncer. Une autre machine continue de refuser `multilib`. Le premier passage sur `caladan` montre en excédent `7zip`, `arduino-ide-bin`, `azahar`, `nano`, `npm` et `qt6ct`, plus 17 orphelins, surtout des outils de compilation. À la recette du 18 décembre 2026, `make paquets` a passé sur `caladan`, marqué les deux paquets et, sur l'accord de JuneI, retiré les 24 paquets et leurs dépendances, 53 en tout pour 2,4 Go ; le plan suivant ne laisse que `graphviz` et `ninja`, orphelins libérés par ce retrait. JuneI a validé la recette, PR #111. Prochaine étape : l'élément suivant du lot 2, à choisir par JuneI ; le préchargement au réveil de L2-38 reste à relever au journal.

Les fenêtres portent désormais les pastilles de DuneI (L2-42, D381 à D384). Sous tuilage, aucune fenêtre tierce n'en avait, et fermer, détacher ou agrandir ne passait que par le clavier. Quand le pointeur entre dans la gouttière qui borde le coin haut gauche d'une fenêtre, un encart de verre paraît à ce coin, avec les trois pastilles à la place qu'elles ont dans Paramètres ; il s'efface quand le pointeur s'en va, et se cache aussitôt dès que la fenêtre bouge ou que le bureau change. JuneI a choisi cette révélation par la gouttière, qui ne cache jamais le contenu, et une bande en L de 8 px hors du coin pour les flottantes, la seule place où quelques pixels d'une fenêtre voisine cessent de répondre au pointeur. Le rouge ferme, l'orange bascule la fenêtre entre flottante et tuile, avec un glyphe qui dit l'état, et le vert l'agrandit comme `SUPER + M` ; Paramètres prend les mêmes rôles. Firefox et les applications GTK ont perdu leurs boutons de fenêtre, pour un seul geste partout ; l'accueil, le plein écran et les fenêtres de la coque n'ont pas d'encart. La voie de la coque a été préférée à un greffon de Hyprland, qui réserverait une bande ou se recompilerait à chaque version ; les décorations en Lua de Hyprland 0.58 seront réévaluées à leur sortie (L2-99). La recette a fait corriger un défaut : une fenêtre agrandie prend le pointeur jusque dans les gouttières, si bien que ses pastilles devenaient inaccessibles ; les fenêtres agrandies ont désormais leur bande, comme les flottantes. JuneI a validé la recette à l'écran le 18 décembre 2026. Le relevé du préchargement de L2-38 est fait : quatre passages réussis depuis le correctif, les 16 et 17 décembre au matin, le 17 au soir et le 18 à 9 h 34, tous après un démarrage à froid ; aucun encore après une sortie de veille, qui reste à observer.

Les suites mineures de l'encart des pastilles sont soldées (L2-100, D385), avant la transition jour/nuit en vague que JuneI a choisie pour la suite. Une flottante plus récente qui couvrait une partie de la bande d'une plus ancienne y perdait quelques pixels de pointeur : la bande est désormais découpée, et sa partie libre garde son rôle, comme JuneI l'a voulu. L'encart ne se cache plus au moindre événement de Hyprland, mais seulement quand la fenêtre visée est fermée, déplacée, basculée, mise en plein écran, ou quand son bureau cesse d'être affiché ; un changement de bureau sur l'autre écran le laisse en place. Un essai dans un Hyprland imbriqué a montré que sous un plein écran vrai le calque Top ne reçoit plus le pointeur : rien n'était volé, mais tout le bureau est écarté, par sûreté. Enfin, les valeurs de repli recopiées des jetons ont disparu au profit d'un repli neutre. JuneI a validé la recette à l'écran le 18 décembre 2026, PR #113. Prochaine étape : la transition jour/nuit en vague (L2-86).

Le passage entre le jour et la nuit se fait désormais d'un seul geste, par une vague (L2-86, D386, D387). Jusqu'ici, la coque glissait ses couleurs mais les applications suivaient en désordre, l'une après l'autre, pendant près d'une seconde. À l'appui sur le glyphe jour/nuit, ou sur « Thème jour » et « Thème nuit » du lanceur, chaque écran est figé, le thème bascule à l'abri dessous, puis une onde partie du glyphe révèle l'écran déjà passé à l'autre moment, sa crête soulevant l'ancienne image sous une frange à l'accent. JuneI a choisi cette onde après une veille, aucun rice ne figeant l'écran pour basculer le thème, et sur deux maquettes animées tournant sur de vraies captures de son écran ; il a voulu que l'onde attende la fin des rechargements, environ 0,8 s, plutôt que de partir aussitôt, et qu'une règle nouvelle de la bible permette à `spectacle` une courbe à durée fixe, 1 000 ms sur la courbe de swww. Claude a tranché la conduite : saisie et clavier pris pendant la vague sauf le glyphe, qui l'interrompt, fondu sous mouvement réduit, écrans en plein écran écartés, capture d'écran qui termine la vague. La coque reste à 0 % de processeur au repos. À la recette, Firefox basculait d'un coup derrière l'onde : il ne se redessine qu'environ 0,9 s après le signal de fin. La marge passe donc à 1 100 ms, la crête respirant autour du glyphe pendant l'attente, et JuneI a validé la vague à l'écran le 18 décembre 2026. Prochaine étape : à choisir par JuneI dans le backlog.

La recette de L1-09 avec écran externe, en attente depuis le lot 1, s'est faite le 18 décembre 2026, un écran étant enfin branché à `caladan`. Capot fermé sur batterie, l'écran interne s'éteint sans veille et revient à la réouverture ; la veille et le réveil passent écran branché, et le rétroéclairage du clavier s'éteint pendant la veille. Au réveil, l'écran externe se déconnecte puis revient de lui-même après quelques secondes, ce que DuneI ne commande pas. Deux défauts sont apparus. La coque plantait à chaque écran ajouté, écran interne rallumé ou externe revenu : la vague, le halo et la capture créaient leur calque par écran depuis un composant que le ramasse-miettes de JavaScript finissait par détruire, défaut entré avec le halo le 14 décembre ; prouvé dans un Hyprland imbriqué, il est corrigé sur une branche à part (D388). Capot fermé, ensuite, les bureaux de l'écran interne passent bien sur l'écran externe, mais derrière le sien, si bien que les fenêtres semblent rester sur l'écran éteint. JuneI veut reprendre depuis le début le fonctionnement à deux écrans. Prochaine étape : L2-101, la conception du fonctionnement à deux écrans, qui reprendra le cas du capot fermé.

La navigation à deux écrans est écrite (L2-101, D389). Le contrôle suit le pointeur, sans écran principal : `SUPER + n`, `SUPER` + molette et les points de la presqu'île changent le bureau de l'écran sous le pointeur, et si l'autre écran l'affiche, les deux échangent leurs bureaux, ce que Hyprland fait seul. JuneI avait d'abord voulu le même bureau sur deux écrans ; la recopie de Hyprland, éprouvée sur un Hyprland imbriqué, rend l'écran copié inatteignable au pointeur, et l'échange couvre le besoin. Capot fermé, l'écran externe affiche aussitôt le bureau de l'écran interne, au lieu de le ranger derrière le sien : JuneI a d'abord voulu retirer cette reprise, mais la transition qu'il trouvait laide venait du plantage de la coque, et il l'a gardée. La recette a aussi validé à l'écran la correction du plantage de la coque (D388, PR #115), fusionnée. JuneI a validé la navigation et le capot à l'écran le 18 décembre 2026. Prochaine étape : L2-102, l'agencement des écrans, avancé du lot 3 parce que DuneI ira sur une machine à deux écrans.

L'agencement des écrans est écrit (L2-102, D390 à D392). Dans Paramètres, la page Écran montre les écrans sur un plan où l'on fait glisser leurs vignettes, qui s'aimantent l'une à l'autre, et règle pour chacun l'allumage, la résolution, la fréquence, l'échelle et la rotation ; « Identifier » affiche un grand numéro sur chaque écran. Les places sont retenues pour chaque ensemble d'écrans branchés. Un déplacement vaut aussitôt ; tout autre réglage s'essaie 15 s derrière un dialogue, et revient seul s'il n'est pas confirmé, même si la coque tombe. La relecture finale a trouvé un retour qui pouvait tarder d'une minute et des écrans empilés après un réglage capot fermé, corrigés avant la recette. Au passage, le rétroéclairage du clavier, dont les choix étaient rangés à l'envers dans Paramètres, est réparé. JuneI a validé l'ensemble à l'écran le 19 décembre 2026. Prochaine étape : à choisir par JuneI dans le backlog.

Les deux suites mineures de l'agencement des écrans sont faites (L2-103, D393). Un fichier d'état retouché à la main n'est plus perdu : la coque le relit avant d'écrire et copie ce qu'elle ne sait pas lire. Deux écrans dont la description de l'un commence celle de l'autre ne reçoivent plus la même règle. Prochaine étape : à choisir par JuneI dans le backlog.

JuneI a choisi de finir le lot 2 avant d'ouvrir le lot 3, dont les portails (L3-01 à L3-04) seront la première feature. Le tri du 19 décembre 2026 (D396) sort du lot huit éléments de confort ou qui dépendent du lot 3. Le nettoyage technique est écrit : le calcul du lanceur comprend davantage de français (D394), deux `SUPER + Tab` rapides reviennent à la fenêtre de départ, les appareils audio internes ont un nom lisible et les tests instables sont corrigés (D395, D396). JuneI a validé l'ensemble à l'écran le 19 décembre 2026. Prochaine étape : L2-70, la croix de fermeture des notifications ; viendront ensuite L2-52 (popover thème et luminosité), L2-43 (curseurs), L2-72 (émojis) et la recette de sortie du lot 2, qui posera l'étiquette `lot2`.

Les cartes de notification ont leur croix (L2-70, D397) : au survol, elle prend la place de l'heure et efface la notification pour de bon, sans ouvrir l'application ni passer par le panneau. JuneI l'a validée à l'écran le 19 décembre 2026. Prochaine étape : L2-52, le popover thème et luminosité ; suivront L2-43 (curseurs), L2-72 (émojis) et la recette de sortie du lot 2.

Le thème a sa page dans les Paramètres (L2-52, D398 et D399). JuneI a écarté le popover prévu : le bouton de la barre garde sa bascule en un clic, et la page « Apparence » réunit le choix du jour ou de la nuit par deux vignettes, la nuit thématisée, le fond d'écran et le mouvement réduit. Un défaut est corrigé au passage : la nuit thématisée n'est plus oubliée quand on passe par le jour. Une règle de JuneI entre dans la bible, les pages d'un même groupe ont des teintes voisines. JuneI a validé la page à l'écran le 20 décembre 2026 et la PR #121 est fusionnée. Prochaine étape : L2-43 (curseurs), puis L2-72 (émojis) et la recette de sortie du lot 2.

Le système a son curseur (L2-43, D400 et D401). JuneI a choisi Bibata Modern pour toutes les formes, sauf l'attente, empruntée à macOS : la roue tourne dans l'anneau de Bibata. Le curseur suit le moment, flèche noire liserée de blanc le jour (Bibata Classic), flèche blanche liserée de noir la nuit (Bibata Ice), à la taille 24. DuneI fabrique lui-même ses deux thèmes depuis les sources épinglées, sans paquet tiers, sous un nom stable que toute application lancée ensuite retrouve. JuneI a jugé disgracieux le curseur qui changeait sous l'image figée, avant l'onde : il change désormais quand le front de la vague passe sous le pointeur. Seuls les clients XWayland déjà ouverts gardent l'ancien curseur jusqu'à leur relance, limite acceptée. JuneI a validé l'ensemble à l'écran le 20 décembre 2026 . La PR #123 est fusionnée.

Le sélecteur d'émojis est construit (L2-72, D402 à D406) : `SUPER + F12`, la touche étoile de `caladan`, ouvre dans la presqu'île une bande compacte à la hauteur de la galerie. Elle montre d'abord les émojis habituels de JuneI, classés par fréquence et récence, et une recherche trouve les autres sans se soucier des accents ni des ligatures ; Entrée ou un clic copie l'émoji, que JuneI colle lui-même. Les données viennent d'emojibase-data 18.0.0, épinglées dans le dépôt et générées sans réseau. La presqu'île y gagne une ouvreuse de module généralisée, dont la galerie hérite, et les deux modules se remplacent sans repasser par les bureaux. La recette à l'écran a corrigé deux défauts : la recherche traînait à chaque lettre, parce que le moteur JavaScript de QML recalculait le catalogue entier avec des allocations coûteuses (environ 115 ms par lettre, ramenés à 9 ms), et les émojis agrandis ou réduits par une échelle devenaient flous, une police d'émojis en couleur étant une image ; la taille de police suit désormais l'animation. JuneI a validé le sélecteur à l'écran le 21 décembre 2026 et la PR #124 est fusionnée. Prochaine étape : la recette de sortie du lot 2, qui posera l'étiquette `lot2`.

Avant la recette de sortie du lot 2, deux lignes restaient hors du tri du 19 décembre. Le test du verrou qui échouait environ une fois sur quarante (L2-104, D407) cachait un vrai défaut du lanceur : l'échéance de hyprlock, lue deux fois dans un même tour de garde, pouvait tomber entre le relais et le kill, et hyprlock était alors tué au lieu d'être relayé à une coque qui tient. Elle est désormais lue une seule fois par tour. JuneI a reporté en entier au lot 4 les reliquats de l'élévation (L2-45, D408). Il a aussi fixé la forme de la recette : l'installation sera rejouée depuis le carnet dans une machine virtuelle Arch neuve, puis la recette visuelle sera passée sur `caladan`. Prochaine étape : écrire la liste de la recette de sortie du lot 2 dans le carnet, la faire valider par JuneI, puis la passer et poser l'étiquette `lot2`.

JuneI a validé la liste de la recette de sortie le 22 décembre 2026, et demandé cinq retouches avant de la passer (L2-105, D409 à D412). Le bouton marche, qui porte le lecteur d'empreinte et rendormait la machine quand il y posait le doigt, est sans effet. Au démarrage, un fond nu remplace l'écran de secours le temps que la coque se charge, et la coque n'est plus relancée pour rien. fprintd, que la veille laissait bloqué, est remis à neuf à chaque réveil. L'heure est relue chaque seconde, et le glyphe du doigt refusé est agrandi. JuneI a validé ces retouches sur `caladan` le jour même, après un redémarrage et une veille, et la PR #127 est fusionnée. À sa demande, le projet entier l'appelle désormais « JuneI » (D413). Prochaine étape : la recette de sortie du lot 2, en commençant par la machine virtuelle.

La moitié en machine virtuelle de la recette de sortie est passée du 22 au 24 décembre 2026 : onze lignes sur treize. Elle a trouvé un défaut de la phase 2, `claude` absent du `PATH` avant le redémarrage (D414), des essais qui supposaient le matériel de `caladan` (D415), et une invite de la puce changée par systemd 263, que `make chiffrement` décrivait à tort (D416) ; tout est corrigé. Prochaine étape : JuneI décide si les deux lignes restantes sont réservées ou rejouées depuis zéro, puis passe sur `caladan` la recette visuelle, qui mène à l'étiquette `lot2`.

JuneI a choisi de rejouer l'installation depuis zéro : les treize lignes de la moitié en machine virtuelle passent, le 25 décembre 2026. Cette seconde passe a trouvé trois autres défauts, corrigés : la coque relancée à tort au démarrage (D417), la recompilation de Quickshell bloquée par une archive amont réemballée (D418), et l'écran de verrouillage qui n'acceptait plus le mot de passe après un passage en console (L2-106, D419). Prochaine étape : JuneI redémarre `caladan` sous systemd 263, puis la recette visuelle s'y passe groupe par groupe, en commençant par la barre, et mène à l'étiquette `lot2`.

Le lot 2 est clos le 25 décembre 2026 (D420). JuneI a validé en entier la recette sur `caladan` sans la rejouer : chaque fonction avait déjà été éprouvée à sa livraison, et la coque lui sert au quotidien. L'étiquette `lot2` est posée. Prochaine étape : ouvrir le lot 3, la bascule, par les portails de bureau et le partage d'écran (L3-01 à L3-04), dont dépendent le navigateur et la visioconférence.

Le lot 3 est ouvert par les portails de bureau et le partage d'écran (L3-01 à L3-04, D421 à D425). Quand une application demande à partager, JuneI choisit une fenêtre, un écran ou une zone dans la coque, sur des vignettes, et une icône de la barre montre tout partage en cours, avec de quoi l'arrêter. Si la coque ne répond pas, la fenêtre d'origine du portail prend le relais, et tout doute vaut un refus. La recette a corrigé deux points : l'onglet « Zone » ouvre désormais le tracé d'un seul clic, et le pointeur se voit dans l'image partagée. Le choix de fichiers et l'apparence restent au portail GTK. JuneI a validé l'ensemble à l'écran le 27 décembre 2026. Prochaine étape : le navigateur (L3-20), puis la visioconférence (L3-21), qui reposent sur cette base.

Firefox porte désormais les couleurs de DuneI (L3-20, D426 à D428). Onglets, barre, menus et pages internes suivent le moment et la teinte en direct, sans relancer le navigateur, parce que ses deux feuilles de style ne nomment que des couleurs du système. Une politique posée par `make install` porte ses réglages et installe les quatre extensions de JuneI, si bien qu'une machine neuve les retrouve ; seul le thème « Default » reste à choisir à la main si un autre était actif. JuneI a validé l'ensemble dans son Firefox le 27 décembre 2026. Prochaine étape : le client de visioconférence (L3-21), qui repose sur le partage d'écran et sur ce navigateur.

La visioconférence passe par Firefox (L3-21, D429). JuneI tient déjà ses appels professionnels dans Google Meet, ouvert depuis Google Agenda, et n'y a jamais rencontré de problème : aucune application dédiée n'est installée, et cet usage vaut recette. Prochaine étape : le client de messagerie (L3-22).

La messagerie passe elle aussi par Firefox (L3-22, D430). JuneI ne voit pas ce qu'une application dédiée apporterait de plus pratique : rien n'est installé, et cet usage vaut recette. Prochaine étape : confirmer à l'écran la navigation TypeScript de l'environnement de développement (L3-23), seul point qui y reste ouvert, puis ouvrir la suite applicative par le terminal (L3-11).

L'environnement de développement est fait (L3-23, D250). JuneI a confirmé à l'écran, le 27 décembre 2026, la navigation TypeScript
de Code - OSS sur le projet de recette : le survol d'un import donne son type, et le saut ouvre sa définition. Prochaine étape :
le terminal (L3-11), kitty face à Konsole, par la grille de sélection de la bible (chapitre 12).

Le terminal est définitivement kitty (L3-11, D432). JuneI le garde face à Konsole parce qu'il est simple, épuré et configurable
par des fichiers texte ; rien ne change à l'écran, et ses seize couleurs ANSI arrivent au lot 4. Prochaine étape : le gestionnaire
de fichiers (L3-12), par la même grille.

Dolphin est le gestionnaire de fichiers (L3-12, D433 à D435). Sa barre est réduite à l'essentiel, `Espace` ouvre l'aperçu, et ses icônes
sont nettes et à la teinte du fond d'écran, jusqu'aux dossiers qui montrent des miniatures (ce dernier point éprouvé au banc seulement).
JuneI l'a validé le 27 décembre 2026, et a formulé deux demandes : unifier le style des petites fenêtres de fichiers de Firefox (L3-29), et pouvoir choisir
l'accent à la main quand celui du fond ne lui plaît pas (L4-11, prévu au lot 4). Prochaine étape : les fenêtres de fichiers GTK (L3-29),
sauf si JuneI fait passer L4-11 devant.

Les fenêtres de fichiers GTK ont le style de Dolphin (L3-29, D436) : même police, dossiers à la teinte du fond d'écran, lieux pleins à
l'accent. Une fenêtre ouverte suit un changement de teinte. Ce style vaut pour toutes les applications GTK, et la police gagne aussi
l'interface de Firefox. À la demande de JuneI, ces fenêtres flottent au centre et n'occupent plus que 60 % de l'écran au maximum. JuneI a
validé l'ensemble à l'écran le 28 décembre 2026. Prochaine étape : l'éditeur de texte (L3-13), par la grille du chapitre 12.

L'éditeur de texte est KWrite (L3-13, D437). Il remplace LibreOffice Writer à l'ouverture d'un fichier texte, avec une barre réduite et une
coloration syntaxique à la teinte du fond d'écran, qu'une fenêtre ouverte suit à chaud. JuneI l'a validé à l'écran le 28 décembre 2026.
Prochaine étape : la visionneuse d'images (L3-14), par la même grille.

La visionneuse d'images est Gwenview (L3-14, D438). La molette zoome, les flèches passent à l'image voisine et `I` ouvre les métadonnées. Le
fond est celui du thème actif, à la demande de JuneI, qui écarte le pourtour gris neutre de la bible. JuneI l'a validée à l'écran
le 28 décembre 2026. Prochaine étape : le lecteur de documents (L3-15), par la même grille.

Le lecteur de documents est Firefox (L3-15, D439) : JuneI ne fait que lire ses PDF, et aucune application dédiée n'est installée. Leur
association est désormais fixée par DuneI. Prochaine étape : le gestionnaire d'archives (L3-16), par la grille du chapitre 12.

Le gestionnaire d'archives est Ark (L3-16, D440). Un double-clic montre le contenu d'une archive, un second l'aperçu d'un de ses fichiers, et
Dolphin l'extrait au clic droit. JuneI l'a validé à l'écran le 29 décembre 2026. Prochaine étape : le lecteur multimédia (L3-17), par la
même grille.

Le lecteur multimédia est retiré du périmètre (L3-17, D441) : JuneI n'a aucun fichier vidéo ou audio à ouvrir. Prochaine étape : la
calculatrice (L3-18), par la même grille.

La calculatrice est le lanceur (L3-18, D442) : il calcule et convertit déjà, et aucune application dédiée n'est installée. Prochaine étape :
le moniteur système (L3-19), par la grille du chapitre 12.

Le moniteur système est `htop` (L3-19, D443), déjà installé ; toutes les catégories d'applications du chapitre 12 ont désormais leur choix.
Prochaine étape : l'impression, service et outil ensemble (L3-06 et L3-24).

L'impression est reportée (L3-06 et L3-24, D444) : JuneI n'a pas d'imprimante. Prochaine étape : les volumes amovibles, montage et interface
d'éjection ensemble (L3-07 et L3-08).

Les clés USB s'annoncent par une notification (L3-07 et L3-08, D445, D446) : elle les ouvre, les retire une fois tout écrit, et les formate en
exFAT après confirmation. Elle change sur place, dans le panneau comme en carte. JuneI l'a validée à l'écran le 29 décembre 2026. Prochaine
étape : le « Coup d'œil », aperçu d'un fichier à la barre d'espace (L3-28).

Le « Coup d'œil » est retiré (L3-28, D447) : JuneI n'y voit pas d'intérêt. Prochaine étape : la recherche de fichiers dans le lanceur
(L2-71).

Le lanceur trouve les fichiers et les dossiers personnels par un bout de leur nom (L2-71, D448), et les ouvre. JuneI l'a validé à l'écran le
29 décembre 2026 et pense s'en servir plus que de Dolphin. Prochaine étape : le recensement des applications que DuneI ne peut pas
thématiser (L3-25), dernier préalable à la recette de sortie du lot 3 qui ne demande aucun appareil.

Steam, Bitwarden et ColbertI gardent leurs couleurs ; Code - OSS prend celles de DuneI, à chaud (L3-25, D450, D451), validé à l'écran le
29 décembre 2026.

La vérification du Bluetooth avec le Bose NC 700 (L3-05) a révélé un défaut : le casque refuse parfois le canal musique à sa connexion, et tout
le son passe alors en qualité d'appel. La coque redemande désormais ce canal (D452). La bascule en mode appel et son retour fonctionnent.
JuneI a validé la recette le même jour : casque éteint puis rallumé, et voix captée par son micro. Le texte du cadre de Firefox passe aussi à
15 px, à sa demande (D453).

Le lot 3 est clos le 29 décembre 2026 (D454), sans recette de sortie : JuneI n'en voulait une que s'il manquait quelque chose, et la revue du
backlog n'a trouvé aucune fonction manquante. L'étiquette `lot3` est posée. Une réserve demeure : l'installation depuis zéro n'a pas été
rejouée avec les ajouts du lot 3 ; elle le sera à la sortie du lot 4. Prochaine étape : ouvrir le lot 4, l'accord visuel, par le choix de
l'accent à la main dans la page « Apparence » (L4-11), demandé par JuneI le 27 décembre 2026.

Le lot 4 est ouvert le 29 décembre 2026 par ce choix (L4-11, D455 à D458). La carte « Fond d'écran » de la page « Apparence » règle l'accent,
parmi les 72 teintes, son intensité et la teinte des gris de la nuit thématisée ; chaque fond d'écran retient les trois et les rend à son retour.
Les 22 teintes interdites jusque-là sont permises. JuneI a validé la recette le même jour, après un élargissement des zones de clic
(D458).

Le texte de la barre se choisit aussi pour chaque fond d'écran, blanc ou noir (L4-29, D459) ; l'automatique, dont le seuil était trop bas,
prend désormais le plus lisible des deux. JuneI l'a validé le même jour. Prochaine étape : la revue des lignes du lot 4 que le démon de thème couvre déjà (L4-01 à L4-07, L4-09 et L4-10), pour ne garder que ce qui manque vraiment.

Avant cette revue, JuneI a demandé deux améliorations, faites le 29 décembre 2026. Le lecteur d'empreinte écoute dès le
réveil et dès le chargement de la coque (L4-30, D460). Toutes les listes se marquent comme celles des popovers, sur place, sans plaque qui glisse
(L4-31, D461).

Le lanceur extrait aussi les archives (L4-32, D462) : par `Ctrl + Entrée` sur celle qu'on a trouvée, ou en tapant « extraire ». JuneI a
validé ces trois améliorations à l'écran le 31 décembre 2026. Prochaine étape : la revue des lignes du lot 4 que le démon de thème couvre déjà.

La revue du lot 4 est faite le 31 décembre 2026 (D464) : treize lignes étaient déjà couvertes, cinq sont retirées, dont les icônes-objet, que
Breeze fournit. Restent le contraste des fonds d'erreur GTK (L4-03), les icônes d'action et de dialogue (L4-16 et L4-18, qui closent L4-12),
l'icône sur une rangée sélectionnée (L4-20), le fond d'écran original (L4-23), les dossiers étiquetés (L4-27) et Dolphin (L4-28), gardé pour la fin.
Prochaine étape : le texte illisible des boutons destructifs et des bandeaux d'erreur GTK, la nuit (L4-03).

L4-03 est clos le même jour (D465) : JuneI a comparé trois rendus et garde les couleurs actuelles des fonds d'erreur GTK. Prochaine étape :
les icônes d'action et de dialogue qui manquent encore (L4-16 et L4-18), pour clore L4-12.

L4-16 et L4-18 sont faits le même jour (D466), ce qui clôt L4-12 : les applications GTK ont les vingt actions et les cinq dialogues de DuneI,
les dialogues aux couleurs sémantiques. Prochaine étape : la lisibilité d'une icône sur une rangée sélectionnée (L4-20).

L4-20 est fait le 1er janvier 2027 (D467) : seul Ark était en défaut, et les applications KDE montrent désormais les types de fichiers en
feuilles à toute taille. Prochaine étape : le fond d'écran original (L4-23).

L4-23 est fait le même jour (D468) : DuneI a son image, une seule grande dune à la crête en S, neutre et chaude, sur laquelle une machine
neuve s'ouvre avant de recevoir son ambiance propre. Prochaine étape : le traitement des dossiers étiquetés (L4-27).

## Historique des versions

| Version | Date | Changement |
| --- | --- | --- |
| 1.84 | 2026-12-02 | L2-29 fait (D290 à D296), recette à l'écran en attente ; prochaine étape : recettes de L2-29 et de L2-28, puis L2-30 |
| 1.85 | 2026-12-03 | L2-29 fusionné, recette validée ; prochaine étape : recette de L2-28, puis L2-30 |
| 1.86 | 2026-12-03 | L2-28 : recette validée, sauf sur `arrakis-core` ; prochaine étape : restes du lot 2 (Quickshell, L2-88, L2-54), puis L2-30 |
| 1.87 | 2026-12-03 | Quickshell recompilé ; L2-88 fait (D298) ; recette validée ; prochaine étape : L2-54, puis L2-30 |
| 1.88 | 2026-12-03 | L2-54 fait (D299), recette validée ; prochaine étape : L2-30 |
| 1.89 | 2026-12-03 | L2-30 fait (D300 à D305), recette à l'écran en attente ; prochaine étape : recette de L2-30 avec JuneI, puis l'élément suivant du backlog |
| 1.90 | 2026-12-03 | L2-30 : recette validée, épreuve au pixel tenue, hyprshot désinstallé ; prochaine étape : choix du prochain élément du lot 2 |
| 1.94 | 2026-12-04 | L2-32 fait (D317 à D326), recette à l'écran en attente ; prochaine étape : recette puis L2-20 |
| 1.95 | 2026-12-04 | Recette de L2-32 : navigation validée, retours soldés (D327 à D330) ; prochaine étape : vérification de l'ouverture express, fusion, puis L2-20 |
| 1.96 | 2026-12-04 | L2-32 fusionné ; L2-20 retiré (D331) ; prochaine étape : choix de l'élément suivant du lot 2 |
| 2.14 | 2026-12-14 | L2-36 fait (D375) : localiser le pointeur, Ctrl gauche tenu 0,5 s, ondes à l'accent ; recette validée à l'écran, PR #107 fusionnée ; prochaine étape : l'élément suivant du lot 2, à choisir par JuneI |
| 2.15 | 2026-12-17 | L2-38 fait (D376, D377) : avis des mises à jour prêtes, préchargement réparé ; recette validée à l'écran ; prochaine étape : l'élément suivant du lot 2, à choisir par JuneI |
| 2.16 | 2026-12-17 | L2-39 fait (D378) : tri hebdomadaire des miroirs par `reflector` ; recette validée, PR #109 ; prochaine étape : l'élément suivant du lot 2, à choisir par JuneI |
| 2.17 | 2026-12-18 | L2-49 fait (D379) : thème de plateforme KDE et Breeze pour les applications Qt ; recette validée, PR #110 ; prochaine étape : L2-98, dépôts propres à une machine |
| 2.18 | 2026-12-18 | L2-98 fait (D380) : dépôts propres à une machine, `make paquets` de nouveau utilisable sur `caladan` ; recette validée |
| 2.19 | 2026-12-18 | L2-42 fait (D381 à D384) : encart des pastilles révélé par la gouttière ; recette validée à l'écran ; relevé du préchargement de L2-38 ; prochaine étape : l'élément suivant du lot 2, à choisir par JuneI |
| 2.20 | 2026-12-18 | L2-100 fait (D385), recette validée à l'écran ; prochaine étape : L2-86 |
| 2.21 | 2026-12-18 | L2-86 fait (D386, D387) : transition jour/nuit en vague ; prochaine étape : recette de L2-86 |
| 2.22 | 2026-12-18 | L2-86 : recette validée à l'écran, marge portée à 1 100 ms pour Firefox ; prochaine étape à choisir par JuneI |
| 2.23 | 2026-12-18 | L1-09 : recette avec écran externe, plantage de la coque à l'ajout d'un écran corrigé (D388) ; prochaine étape : L2-101, fonctionnement à deux écrans |
| 2.24 | 2026-12-18 | L2-101 fait (D389), navigation à deux écrans validée ; prochaine étape : L2-102, agencement des écrans |
| 2.25 | 2026-12-19 | L2-102 fait (D390 à D392), agencement des écrans validé ; prochaine étape à choisir par JuneI |
| 2.26 | 2026-12-19 | L2-103 fait (D393), suites de l'agencement des écrans ; prochaine étape à choisir par JuneI |
| 2.27 | 2026-12-19 | Clôture du lot 2 : tri et nettoyage technique (D394 à D396) ; prochaine étape : recette, puis L2-70 |
| 2.28 | 2026-12-19 | L2-70 fait (D397) ; prochaine étape : recette, puis L2-52 |
| 2.29 | 2026-12-19 | L2-52 fait (D398, D399) ; prochaine étape : recette, puis L2-43 |
| 2.30 | 2026-12-20 | Recette de L2-52 validée, PR #121 fusionnée ; prochaine étape : L2-43 |
| 2.31 | 2026-12-20 | L2-43 fait (D400, D401), recette validée à l'écran, PR à fusionner ; prochaine étape : L2-72 |
| 2.32 | 2026-12-21 | PR #123 (curseurs) fusionnée ; L2-72 construit (D402 à D406), recette à l'écran en attente ; prochaine étape : recette de L2-72, puis recette de sortie du lot 2 |
| 2.33 | 2026-12-21 | L2-72 validé à l'écran après deux corrections (recherche, netteté), PR #124 fusionnée ; prochaine étape : recette de sortie du lot 2 |
| 2.34 | 2026-12-21 | L2-104 corrigé (D407), L2-45 reporté au lot 4 (D408) ; forme de la recette de sortie fixée (machine virtuelle, puis `caladan`) ; prochaine étape : liste de la recette de sortie du lot 2 |
| 2.35 | 2026-12-22 | Liste de la recette de sortie validée ; L2-105 écrit (D409 à D412), recette à l'écran en attente |
| 2.36 | 2026-12-22 | Le prénom de JuneI est remplacé par « JuneI » dans tout le dépôt (D413) |
| 2.37 | 2026-12-22 | L2-105 : recette validée, PR #127 fusionnée ; prochaine étape : la recette de sortie du lot 2, en machine virtuelle |
| 2.38 | 2026-12-24 | Recette de sortie du lot 2 : moitié en machine virtuelle passée, onze lignes sur treize ; prochaine étape : décision sur les deux lignes restantes, puis recette sur `caladan` |
| 2.39 | 2026-12-25 | Recette de sortie du lot 2 : moitié en machine virtuelle passée en entier, L2-106 fait (D417 à D419) ; prochaine étape : redémarrage puis recette sur `caladan` |
| 2.40 | 2026-12-25 | Lot 2 clos (D420), étiquette `lot2` ; prochaine étape : le lot 3, par les portails de bureau (L3-01 à L3-04) |
| 2.41 | 2026-12-27 | Lot 3 ouvert : portails et partage d'écran faits (L3-01 à L3-04, D421 à D425) ; prochaine étape : le navigateur (L3-20) |
| 2.42 | 2026-12-27 | Navigateur fait (L3-20, D426 à D428) ; prochaine étape : la visioconférence (L3-21) |
| 2.43 | 2026-12-27 | Visioconférence faite (L3-21, D429) : Firefox retenu ; prochaine étape : la messagerie (L3-22) |
| 2.44 | 2026-12-27 | Messagerie faite (L3-22, D430) : Firefox retenu ; prochaine étape : solder L3-23, puis le terminal (L3-11) |
| 2.45 | 2026-12-27 | L3-23 fait (D250), navigation TypeScript confirmée à l'écran ; prochaine étape : le terminal (L3-11) |
| 2.46 | 2026-12-27 | L3-11 fait (D432) : kitty retenu définitivement ; prochaine étape : le gestionnaire de fichiers (L3-12) |
| 2.47 | 2026-12-27 | L3-12 fait (D433 à D435) : Dolphin ; prochaine étape : les fenêtres de fichiers GTK (L3-29) |
| 2.48 | 2026-12-27 | L3-29 fait (D436), recette à l'écran en attente ; prochaine étape : cette recette, puis l'éditeur de texte (L3-13) |
| 2.49 | 2026-12-28 | L3-29 : recette validée ; prochaine étape : l'éditeur de texte (L3-13) |
| 2.60 | 2026-12-29 | L2-71 fait (D448) ; prochaine étape : le recensement du palier D (L3-25) |
| 2.63 | 2026-12-29 | L3-05 (D452) et texte de Firefox (D453) validés ; prochaine étape : la recette de sortie du lot 3 |
| 2.64 | 2026-12-29 | Lot 3 clos sans recette de sortie (D454), étiquette `lot3` ; prochaine étape : le lot 4, par le choix de l'accent (L4-11) |
| 2.65 | 2026-12-29 | Lot 4 ouvert : couleurs du fond d'écran (L4-11, D455 à D458) ; parti pris n° 2 à trois variables ; prochaine étape : la couleur du texte de la barre |
| 2.66 | 2026-12-29 | Texte de la barre par fond d'écran (L4-29, D459) ; prochaine étape : la revue des lignes déjà couvertes du lot 4 |
| 2.67 | 2026-12-29 | L4-30 et L4-31 faits (D460, D461), recette en attente ; prochaine étape : cette recette, puis la revue du lot 4 |
| 2.68 | 2026-12-31 | L4-32 fait (D462) ; recettes de L4-30 à L4-32 validées ; prochaine étape : la revue du lot 4 |
| 2.69 | 2026-12-31 | Revue du lot 4 (D464) ; prochaine étape : les fonds d'erreur GTK (L4-03) |
| 2.70 | 2026-12-31 | L4-03 clos sans changement (D465) ; prochaine étape : les icônes d'action et de dialogue (L4-16, L4-18) |
| 2.71 | 2026-12-31 | Icônes d'action et de dialogue faites (D466) ; prochaine étape L4-20 |
| 2.72 | 2027-01-01 | Icônes lisibles sur une sélection (D467) ; prochaine étape L4-23 |
| 2.73 | 2027-01-01 | Fond d'écran original (D468) ; prochaine étape L4-27 |
| 2.62 | 2026-12-29 | L3-05 : canal musique du casque redemandé par la coque (D452) ; prochaine étape : sa recette |
| 2.61 | 2026-12-29 | L3-25 fait (D450, D451), recette validée ; prochaine étape : le Bluetooth avec le casque (L3-05) |
| 2.59 | 2026-12-29 | L3-28 retiré (D447) ; prochaine étape : la recherche de fichiers (L2-71) |
| 2.58 | 2026-12-29 | L3-07 et L3-08 faits (D445, D446) ; prochaine étape : le « Coup d'œil » (L3-28) |
| 2.57 | 2026-12-29 | L3-06 et L3-24 reportés (D444) ; prochaine étape : les volumes amovibles (L3-07, L3-08) |
| 2.56 | 2026-12-29 | L3-19 fait (D443) ; prochaine étape : l'impression (L3-06, L3-24) |
| 2.55 | 2026-12-29 | L3-18 fait (D442) ; prochaine étape : le moniteur système (L3-19) |
| 2.54 | 2026-12-29 | L3-17 retiré (D441) ; prochaine étape : la calculatrice (L3-18) |
| 2.53 | 2026-12-28 | L3-16 fait (D440), recette validée à l'écran ; prochaine étape : le lecteur multimédia (L3-17) |
| 2.52 | 2026-12-28 | L3-15 fait (D439) ; prochaine étape : le gestionnaire d'archives (L3-16) |
| 2.51 | 2026-12-28 | L3-14 fait (D438), recette validée à l'écran ; prochaine étape : le lecteur de documents (L3-15) |
| 2.50 | 2026-12-28 | L3-13 fait (D437), recette validée à l'écran ; prochaine étape : la visionneuse d'images (L3-14) |
| 2.13 | 2026-12-14 | Six statuts périmés du backlog corrigés (L2-06, L2-07, L2-47, L2-11, L2-53, L2-57) ; prochaine étape : L2-36, choisi par JuneI |
| 2.12 | 2026-12-13 | L2-35 fait (D374) : ombre marquée de la fenêtre active, légère des autres ; flou des tuiles translucides clos sans code ; recette validée à l'écran ; prochaine étape : l'élément suivant du lot 2, à choisir par JuneI |
| 2.11 | 2026-12-13 | Reliquat de L2-33 (D373) : recette validée à l'écran, PR #104 fusionnée ; prochaine étape : L2-35 |
| 2.10 | 2026-12-13 | Reliquat de L2-33 : molette de la barre latérale de Paramètres, composant `Molette` (D373) ; prochaine étape : sa recette, puis L2-35, choisi par JuneI |
| 2.09 | 2026-12-13 | L2-33 fait (D370 à D372), recette validée à l'écran, PR #103 fusionnée ; prochaine étape : l'élément suivant du lot 2, à choisir par JuneI |
| 2.08 | 2026-12-08 | L2-97 fait (D368, D369), recette du jour validée ; prochaine étape : L2-33 |
| 2.07 | 2026-12-08 | L2-66 : recette à l'écran validée par JuneI, PR #101 fusionnée ; le creux du jour devient L2-97 (D367) ; prochaine étape : L2-97 |
| 2.06 | 2026-12-08 | L2-66 écrit (D360 à D366) : page Son de Paramètres ; prochaine étape : recette à l'écran, puis L2-33, à confirmer par JuneI |
| 2.05 | 2026-12-06 | L2-63 : recette à l'écran validée par JuneI, PR #100 fusionnée ; prochaine étape : L2-66, à confirmer par JuneI |
| 2.04 | 2026-12-06 | L2-63 écrit (D359) : cache de miniatures de la galerie ; prochaine étape : recette à l'écran, puis L2-66, à confirmer par JuneI |
| 2.03 | 2026-12-06 | L2-59 : recette à l'écran validée par JuneI, PR #99 fusionnée ; prochaine étape : L2-63 ou L2-66, au choix de JuneI |
| 2.02 | 2026-12-06 | L2-59 écrit (D354 à D358) : suites du mouvement ; prochaine étape : recette à l'écran, puis L2-63 ou L2-66, au choix de JuneI |
| 2.01 | 2026-12-06 | L2-58 fait : recette à l'écran validée par JuneI, PR #98 fusionnée ; prochaine étape : L2-59, à confirmer par JuneI |
| 2.00 | 2026-12-06 | L2-58 écrit (D352, D353) : cadre des surfaces surgissantes déployé depuis l'ancre, fenêtre détruite au repos, mesure au banc imbriqué ; prochaine étape : recette à l'écran, puis L2-59, à confirmer par JuneI |
| 1.99 | 2026-12-05 | L2-57 et L2-53 faits (D339 à D351, relecture finale comprise), recette validée le 2026-12-06, PR #97 fusionnée ; prochaine étape : L2-58, élagué de ses points périmés, confirmée par JuneI |
| 1.98 | 2026-12-05 | Recette des reliquats de L2-32 et de L2-62 validée, PR #96 fusionnée ; prochaine étape : L2-57 avec L2-53 |
| 1.97 | 2026-12-04 | Reliquats de L2-32 et L2-62 soldés (D332 à D338) ; prochaine étape : leur recette, puis L2-57 avec L2-53 |
| 1.93 | 2026-12-03 | L2-21 retiré (D315) ; prochaine étape : élément suivant du lot 2 |
| 1.92 | 2026-12-03 | Recette de L2-15 validée par JuneI, fusion demandée ; prochaine étape : élément suivant du lot 2 |
| 1.91 | 2026-12-03 | L2-15 fait (D306 à D314), recette à l'écran en attente ; prochaine étape : recette de L2-15 avec JuneI, puis l'élément suivant du lot 2 |
| 1.83 | 2026-12-02 | L2-31 : dix copies et pied d'aide retiré (D289), recette validée à l'écran |
| 1.82 | 2026-12-02 | L2-31 fait (D282 à D288), recette à l'écran en attente ; prochaine étape : recette de L2-31 puis L2-29 |
| 1.81 | 2026-12-02 | L2-87 fait (D279 à D281) : suite de tests en parallèle ; prochaine étape : la suite du lot 2 |
| 1.80 | 2026-12-01 | Correctif des ralentissements périodiques : la surveillance de `Relance` meurt avec sa coque (D278) ; prochaine étape : la suite du lot 2 |
| 1.79 | 2026-12-01 | L2-28 fait (D271 à D277), recette à l'écran en attente ; prochaine étape : recette de L2-28 |
| 1.78 | 2026-11-30 | L2-26 fait (D261 à D270), forme de la proposition et recette validées à l'écran ; ajout de L2-86, transition jour/nuit en vague ; prochaine étape : L2-28 |
| 1.77 | 2026-11-29 | L2-25 fait (D251 à D260) et recetté à l'écran : le trousseau, son pont et l'îlot ; prochaine étape : L2-26, le démon de thème |
| 1.76 | 2026-11-29 | Les trois raccourcis de capture enregistrent dans `~/Documents/Images/Captures` (complément de D79) |
| 1.75 | 2026-11-29 | L3-23 en recette sur Caladan (D250). |
| 1.74 | 2026-11-29 | L2-37 fait (D241 à D249) et recetté à l'écran : le doigt déverrouille la coque, l'îlot, `sudo` et `hyprlock` ; prochaine étape : L2-25, le trousseau |
| 1.73 | 2026-11-28 | L2-22 recetté et validé à l'écran : horloge en Fraunces (D239), échec en points rouges sans message ; prochaine étape : L2-37 |
| 1.72 | 2026-11-28 | L2-22 en voie B (D236 à D238) : la coque verrouille, `hyprlock` en secours ; recette à l'écran en attente, puis L2-37 |
| 1.71 | 2026-11-26 | L2-22 écrit (D226 à D235), recette à l'écran en attente ; `hyprlock` emprunté, spectacle à DuneI ; prochaine étape : la recette, puis L2-37 |
| 1.70 | 2026-11-24 | L2-24 fait (D222 à D225), recette validée ; prochaine étape inchangée |
| 1.69 | 2026-11-24 | L2-48 fait (D220, D221), recette validée ; prochaine étape à proposer : L2-57 à L2-59, L2-62, L2-70, défauts L2-75 à L2-79, L2-84 |
| 1.68 | 2026-11-24 | L2-82 et L2-83 faits (D218, D219) ; prochaine étape à proposer : le reste de L2-48 |
| 1.67 | 2026-11-24 | L2-82 en recette (D218) ; prochaine étape : sa recette, puis L2-83 |
| 1.66 | 2026-11-24 | L2-74 fait (recette validée) ; prochaine étape : L2-82, les réponses inventées par qalc |
| 1.65 | 2026-11-24 | L2-74 en recette (D216, D217), ajout de L2-82 ; prochaine étape : la recette à l'écran, puis la fusion |
| 1.64 | 2026-11-24 | L2-81 fait (recette validée) ; prochaine étape : le reste de L2-74, dettes du lanceur |
| 1.63 | 2026-11-24 | L2-81 en recette (D215) ; prochaine étape : la recette à l'écran, puis la fusion |
| 1.62 | 2026-11-24 | L2-80 fait (recette validée, coins arrondis, liseré ôté, titre plus grand) ; prochaine étape : L2-81, le lanceur sur `Scene` |
| 1.61 | 2026-11-23 | L2-80 en recette (D211 à D214) ; prochaine étape : la recette à l'écran, puis la fusion, puis L2-81, le lanceur sur `Scene` |
| 1.60 | 2026-11-23 | L2-23 fait (recette validée, D210) ; prochaine étape : la reprise du sélecteur de fenêtres sur `Scene` (L2-80) |
| 1.59 | 2026-11-23 | L2-23 construit, en recette (D204 à D209) ; prochaine étape : la recette, puis la reprise du sélecteur (L2-80) |
| 1.58 | 2026-11-23 | L2-18 retiré (D203) ; prochaine étape : L2-23, menu de déconnexion |
| 1.0 | 2026-10-10 | Version initiale |
| 1.57 | 2026-11-21 | L2-17 fait : sélecteur de fenêtres de la coque, geste tenu de `SUPER + Tab`, raccourci global, neutre pur limité à l'image (D200 à D202) ; ajout de L2-79 ; prochaine étape : L2-18 |
| 1.56 | 2026-11-21 | L2-73 fait : le curseur dans toute la coque, une seule marque, la plaque d'accent plate, popovers sans plaque autour des petits contrôles (D197 à D199) ; ajout de L2-75 à L2-78 ; prochaine étape : L2-17 |
| 1.55 | 2026-11-20 | L2-16 fait : lanceur de la coque, wofi retiré, règle du curseur de sélection pour toute la coque (D190 à D196) ; ajout de L2-71 à L2-73 ; prochaine étape : L2-73 puis L2-17 |
| 1.54 | 2026-11-18 | L2-69 fait : « Ouvrir » propre à DuneI, clic sur la carte qui ouvre (D189) ; ajout de L2-70 ; prochaine étape : L2-16 |
| 1.53 | 2026-11-17 | L2-68 fait : voix KDE Ocean et ses règles, carte « Son », repli d'un seul geste (D185 à D188) ; voix propre renvoyée au lot 5 (L5-31) ; prochaine étape : L2-69 |
| 1.52 | 2026-11-17 | L2-67, retour après fusion : la bascule du panneau est allumée quand les notifications sont actives (D182), le panneau mène aux réglages (D183), la page suit le même sens (D184) ; principe du son de notification arrêté (L2-68) |
| 1.51 | 2026-11-17 | L2-67 fait : cloche à pastille, panneau des notifications, « ne pas déranger » (D176 à D180) ; prochaine étape : L2-68 |
| 1.50 | 2026-11-16 | L5-01 et L2-65 faits, en attente de fusion : application Paramètres (coquille, pages Wi-Fi, Filaire et VPN), popover réseau à la règle des cinq, fenêtre Réseau retirée (D165 à D175) ; prochaine étape inchangée : L2-67 |
| 1.49 | 2026-11-13 | L2-19 fait : notifications de la coque, dunst retiré (D162) ; L2-66 reportée, L2-65 à refaire de zéro (D163) ; prochaine étape : la cloche avec pastille, l'historique et « ne pas déranger » (L2-67) |
| 1.48 | 2026-11-10 | L2-65 fusionné (PR #54) : recette à l'écran validée après une première série de corrections (D155 à D157) ; prochaine étape : L2-66 |
| 1.47 | 2026-11-09 | L2-65 fait, en attente de fusion : fenêtre Réseau allégée (D149 à D154) ; fenêtre Son détachée en L2-66 (D153) ; prochaine étape : recette de L2-65, puis L2-66 |
| 1.46 | 2026-11-08 | L2-12 fusionné (PR #52) ; L2-13 fait : indicateur d'énergie, popover du profil, alerte de la presqu'île (D145 à D148), recette validée à l'écran ; prochaine étape : L2-65 |
| 1.45 | 2026-11-08 | L2-12 fait, en attente de fusion : indicateur audio, popover du son, presqu'île-jauge (D138 à D144), recette validée à l'écran ; ajout de L2-65 (fenêtre Son) ; prochaine étape : L2-13 |
| 1.44 | 2026-11-08 | L2-61 fait : verre propre de la presqu'île, colonne des fenêtres de réglages pleine hauteur (D136, D137) ; prochaine étape : L2-12 |
| 1.43 | 2026-11-07 | L2-60 : correctifs de recette, mémoire de la coque en `MemoryTHP=madvise` (971 à 160 Mo), gros dossier accepté, L2-63 et L2-64 au backlog (D132 à D135) ; prochaine étape inchangée : L2-61 |
| 1.42 | 2026-11-07 | L2-60 fait : galerie de fonds dans la presqu'île, changement de module de L2-48 (D124 à D131), recette validée, mesures soumises à JuneI ; prochaine étape : le verre du jour (L2-61) |
| 1.41 | 2026-11-06 | L2-27 fait : fond d'écran en calque de la coque (D121 à D123) ; prochaine étape : la galerie (L2-60) |
| 1.40 | 2026-11-05 | Codex ajouté à l'atelier (L1-26, D119) ; prochaine étape : l'élément suivant du lot 2 |
| 1.39 | 2026-11-05 | Fenêtre du double appui du bouton marche ramenée à 0,4 s (D120) ; prochaine étape : Codex, puis le lot 2 |
| 1.38 | 2026-11-04 | Mouvement des popovers de la barre (L2-06, L2-07, L2-47, L2-56 ; D110 à D118), recette validée ; backlog recompté à 168 éléments (l'écart de 2 avec les 164 annoncés datait d'avant cette branche) ; prochaine étape : après la fusion, l'élément suivant du lot 2 |
| 1.37 | 2026-11-03 | L2-14 validé à l'écran après les correctifs de recette (appairage par agent et transport, audio exigé) ; prochaine étape : l'élément suivant du lot 2 |
| 1.36 | 2026-11-03 | L2-14 : popover Bluetooth, popovers de la barre exclusifs et fermés au départ de la souris (D107, D108) ; prochaine étape : sa validation à l'écran, puis l'élément suivant du lot 2 |
| 1.35 | 2026-11-02 | L2-50 : jour thématisé retiré, trois thèmes, couples retirés dans `theme.exclus`, repli sur la première famille qui offre le moment (D102) ; prochaine étape : valider L2-50 à l'écran, puis choisir l'élément suivant du lot 2 |
| 1.34 | 2026-11-02 | Bouton marche au double appui pendant la session (D106), après un appui fantôme hors de la garde de D99 ; prochaine étape : sa validation, puis L2-50 |
| 1.33 | 2026-11-02 | Corrections de la relecture finale de L2-11 : recompte du backlog (164 éléments), sort de `nm-applet` tranché (retiré) |
| 1.32 | 2026-11-01 | L2-11 livrée et validée à l'écran (popover D5, fenêtre Réseau D4, VPN minimal ; D103 à D105) ; L2-50, L2-51 et L2-52 ajoutées ; relecture finale : trois lignes ajoutées au backlog (L2-53 recherche partagée, L2-54 saisie IPv4 protégée des relectures, L2-55 rangées du popover réseau au clavier), soit 164 éléments ; prochaine étape : fusion de L2-11, puis L2-50 en branche à part |
| 1.31 | 2026-10-31 | Première tranche du thème d'icônes DuneI (L4-12, D101) livrée et validée à l'écran, graisse bold ; L2-49 ajoutée (thème de plateforme Qt) ; prochaine étape : L2-11, l'indicateur réseau et son popover |
| 1.30 | 2026-10-31 | Masque de saisie de la barre calculé rangée par rangée (L2-08, D100) : les deux bugs de la coque sont corrigés ; prochaine étape : popover du réseau ou prochain module de la presqu'île |
| 1.29 | 2026-10-31 | Garde du bouton marche au réveil (L1-09, D99) contre l'appui fantôme ; prochaine étape : le bug 2 de la coque (barre inerte au survol et au clic gauche après un réveil), puis le popover du réseau ou le prochain module |
| 1.28 | 2026-10-31 | La presqu'île (L2-46, L2-10, D96 à D98) livrée et validée à l'écran : quatre bureaux, forme, modules ; prochaine étape : popover du réseau ou prochain module |
| 1.27 | 2026-10-26 | La barre système (L2-08, L2-09, D89 à D95) validée à l'écran : barre transparente de 28 px, texte sur bureau, neuf indicateurs, coque de session ; VPN non éprouvé ; L2-10 déplacé vers la presqu'île (L2-46) ; prochaine étape : choisir entre la presqu'île et le popover réseau |
| 1.26 | 2026-10-25 | L'élévation (L2-04, L2-05, D85 à D88) validée à l'écran en deux recettes : verre dépoli le jour, opaque la nuit, matière par shader, champ creusé, placement des overlays, menus sans contour, texte en niveaux de gris ; L2-41 non retenu ; reliquats en L2-45 ; prochaine étape : choisir l'élément suivant du lot 2, la barre système en candidate |
| 1.25 | 2026-10-25 | Thèmes statiques (L2-40, D83, D84) validés à l'écran en six passes : famille et moment, `dunei-theme`, planchers de contraste par rôle, dérogation du corps de texte dans le jour thématisé ; reliquats regroupés en L2-44 ; décompte du backlog porté à cent cinquante-trois ; prochaine étape : choisir l'élément suivant du lot 2 dans le backlog |
| 1.24 | 2026-10-24 | Bibliothèque de composants (L2-01 à L2-03, D82) validée à l'écran en cinq passes, retour au repos sur `in` ; mode clair retiré des exclusions ; décompte du backlog porté à cent cinquante-deux ; prochaine étape : thèmes statiques clair et sombre (L2-40) |
| 1.23 | 2026-10-22 | Prochaine étape reformulée : L2-34 terminée, chaque primitive de L2-01 lit `Theme` ; question ouverte du ressort de sortie au retour au repos |
| 1.22 | 2026-10-22 | Tokens branchés sur Quickshell (L2-34, D81) ; planche de contrôle validée à l'écran ; prochaine étape : L2-01 |
| 1.21 | 2026-10-22 | Coque en QML sur Quickshell (D80), prouvée par la maquette `proto/ilot` ; sobriété en ressources sans budget chiffré ; prochaine étape : L2-01, ouverte par L2-34 |
| 1.20 | 2026-10-22 | Capture d'écran provisoire (D79) ; la prochaine étape reste l'ouverture du lot 2 |
| 1.19 | 2026-10-19 | Lot 1 fermé (D78) : recette de sortie à dix-sept lignes, quinze passées, deux réservées faute de matériel (écran externe, changement de sortie audio) ; décompte du backlog corrigé (148) ; prochaine étape : ouverture du lot 2, technologie de la coque (L2-01) |
| 1.18 | 2026-10-19 | Génération verrouillée (L1-21, D77) : crochet au commit, contrôle GitHub exigé sur `main`, contournement réservé à JuneI ; prochaine étape : recette de sortie du lot 1 et étiquette `lot1` |
| 1.17 | 2026-10-19 | `caladan` réinstallé, chiffré et recetté (L1-25, L1-03, D76) ; tri des miroirs au backlog (L2-39, D75) ; prochaine étape : L1-21 |
| 1.16 | 2026-10-18 | Chiffrement de `caladan` prêt (L1-25, sauf la réinstallation) : services système par liste blanche, pare-feu allumé, `PATH` par `/etc/profile.d`, `make chiffrement` et `make phrase`, répétition complète en machine virtuelle ; prochaine étape : réinstallation de `caladan` par JuneI selon le carnet, puis recette, clôture de L1-25 et L1-03, L1-21 et l'étiquette `lot1` (D66 à D74) |
| 1.15 | 2026-10-17 | Atelier de développement par IA fait (L1-26) : rtk épinglé, dépôt privé `dunei-atelier`, mémoire, plugins, envoi par Claude, machine virtuelle pilotée par QMP ; `caladan` réinstallé plutôt que chiffré sur place ; prochaine étape : L1-25, écarts de procédure puis réinstallation chiffrée répétée en machine virtuelle (D61 à D65) |
| 1.14 | 2026-10-17 | Installation rejouable faite (L1-02 à L1-06, L1-03 sauf le chiffrement) : deux phases, `paquets.toml`, `dunei-maj`, recette sur `caladan` et en machine virtuelle ; backlog à 145 éléments ; prochaine étape : L1-25, chiffrement de `caladan` répété d'abord en machine virtuelle, puis L1-21 et l'étiquette `lot1` (D53 à D60) |
| 1.13 | 2026-10-16 | Terminal fait (L1-18) : kitty conservé, instance unique, pager installé ; prochaine étape : L1-02 (D52) |
| 1.12 | 2026-10-16 | Session et démarrage faits (L1-10) : greetd, liste blanche, verrou initial, recette passée, SDDM retiré ; prochaine étape : L1-18 (D49 à D51) |
| 1.11 | 2026-10-16 | Énergie et veille faites (L1-09), sauf la recette avec écran externe ; décharge en veille mesurée ; backlog à 143 éléments ; prochaine étape : L1-10 (D41 à D46) ; relecture finale : `hypridle` silencieux (D43), dépendance à uwsm consignée, date et historique corrigés |
| 1.10 | 2026-10-15 | Réseau vérifié, base réglementaire installée (D40) ; prochaine étape : L1-09 |
| 1.9 | 2026-10-15 | Audio fait (L1-08) : `alsa-utils` répare la diode du micro, son et micro vérifiés ; règle de repérage des technos ; décompte de l'en-tête corrigé (cent quarante-deux) ; prochaine étape L1-07 |
| 1.8 | 2026-10-15 | Raccourcis faits (L1-16) ; diode du micro renvoyée à L1-08, prochaine étape ; décomptes à 142 éléments |
| 1.7 | 2026-10-14 | Fenêtrage fait (L1-12 à L1-15) ; reste les raccourcis et les bureaux (L1-16). Paragraphes permanents de l'état d'avancement placés avant le journal, pour que le dernier paragraphe nomme la prochaine étape ; décomptes à 141 éléments |
| 1.6 | 2026-10-14 | Écran et échelle faits (L1-17), échelle 1,25 ; reste le fenêtrage |
| 1.5 | 2026-10-14 | Polices résolues (L1-19, L1-20), graisse d'accentuation 550 ; reste l'écran et l'échelle |
| 1.4 | 2026-10-14 | Session branchée sur DuneI ; configuration générique chargée en premier |
| 1.3 | 2026-10-14 | Mouvement écrit et vérifié ; reste le branchement dans Hyprland |
| 1.2 | 2026-10-12 | Chaîne de thème conforme ; reste le mouvement |
| 1.1 | 2026-10-12 | État réel de la chaîne de thème corrigé (motion et cible Hyprland manquants, écarts relevés) ; distribution et compositeur tranchés ; configuration Hyprland en Lua ; méthode « générique remplacée feature par feature » |
