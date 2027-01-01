# DuneI — Carnet d'installation, lot 1

Oct 12, 2026 · @JuneI

Version 2.40. Historique en fin de document.

Socle amorçable.

Ce carnet produit une machine spartiate et vivante : elle démarre, elle tuile, elle a un terminal. Aucune barre, aucun lanceur, aucune notification — tout cela est du lot 2. À la sortie de ce carnet, DuneI se développe depuis DuneI.

### La règle qui gouverne tout le carnet

> **Rien de la machine bricolée n'entre dans DuneI par copie.**

Ce qui doit survivre est redéclaré dans le dépôt, jamais recopié depuis l'ancien dossier de configuration. Si une valeur mérite d'être reprise, elle est relue, comprise, et réécrite.

La machine part d'une feuille blanche, donc la règle ne coûte rien ici : la procédure se construit sans tentation.

### Point de départ réel — 12 octobre 2026

Relevé sur `caladan` avant tout développement. **Aucun choix logiciel de ce carnet n'est figé** : les paquets nommés plus bas (`foot`, `greetd`…) sont des **propositions**, validées une à une au moment où la feature qui les porte est développée.

| Élément | État constaté | Statut |
| --- | --- | --- |
| Distribution | Arch Linux, noyau 7.2 | Acquis |
| Compositeur | Hyprland 0.56, **configuration en Lua** (`hyprland.lua`) | Acquis |
| Configuration | Fichier générique autogénéré par Hyprland, non modifié | Renommé `generique.lua` par `make install`, chargé en premier par le point d'entrée DuneI et réduit feature après feature |
| Gestionnaire de connexion | `sddm`, activé | Remplacé par greetd à la feature session (L1-10, D49) ; SDDM désinstallé après la recette |
| Terminal | `kitty` | Conservé à la feature terminal (L1-18, D52) : configuration versionnée, instance unique ; choix définitif (L3-11, D432) |
| Fenêtrage | dwindle, bordure dégradée, flou, ombre sur toutes les fenêtres | Tranché à la feature fenêtrage (D28 à D31) : `general`, `decoration`, dispositions et règles de fenêtre retirés de `generique.lua` |
| Échelle d'affichage | `auto` → 1,5 | Tranchée à la feature écran : 1,25, soit 1536 × 960 (D27) ; la règle générique est retirée de `generique.lua` |
| Réseau, audio, énergie | NetworkManager, PipeWire + WirePlumber, power-profiles-daemon | Acquis |

**La méthode : la configuration générique reste en place, et chaque feature en remplace un morceau.** Une feature terminée = un morceau de `hyprland.lua` générique remplacé par un module du dépôt, documenté et validé. La machine reste utilisable entre deux features.

## Profil matériel

ThinkPad T14s Gen 3, Ryzen 6000, dalle WUXGA, lecteur d'empreinte.

| Composant | Conséquence |
| --- | --- |
| Graphique Radeon intégré | Une seule branche de pilotes, aucun propriétaire. **Le risque sur le partage d'écran par portail disparaît** |
| Dalle 1920 × 1200 en 14 pouces | Environ 162 points par pouce. Impose une décision d'échelle |
| Veille moderne uniquement | Pas de sommeil profond. La décharge en veille devient un critère de recette |
| Lecteur d'empreinte | Chemin d'authentification nouveau, absent de la bible |
| Trackpoint et pavé tactile | Deux périphériques de pointage à configurer, pas un |
| Touches Fn ThinkPad | Dont sourdine micro à diode, qui demande un traitement explicite |

## Le dépôt

Le carnet n'est pas une suite de commandes à retaper : il décrit ce que contient le dépôt et dans quel ordre on le déroule.

Le dépôt `DuneI` est la racine : les dossiers ci-dessous vivent à côté de `docs/`.

```
DuneI/
├── docs/                   # bible, note de direction, backlog, carnet, journal, specs et plans
├── setup/
│   ├── archinstall.json    # phase 1 : configuration d'archinstall, sans disque ni secret (L1-02)
│   ├── github/regle-main.json  # règle de main : contrôle « controle » exigé avant fusion (L1-21)
│   └── vm.sh               # machine virtuelle de recette : QEMU/KVM, UEFI, TPM2 simulé
├── .githooks/pre-commit    # crochet : refuse un commit dont generated/ diffère des sources (L1-21)
├── .github/workflows/      # contrôle GitHub : make check sur chaque PR (L1-21)
├── paquets.toml            # chaque paquet déclaré une fois : groupes, provisoires, matériel, machines
├── paquets.py              # make paquets : aligne la machine sur paquets.toml
├── chiffrement.py          # make chiffrement et make phrase : puce + phrase, clé de secours (L1-25)
├── chiffrement/            # fragment mkinitcpio de l'amorçage systemd, posé par make chiffrement seul
├── services.toml           # liste blanche des unités système activées par make install (L1-25)
├── atelier.toml            # rtk épinglé et carte des liens de l'atelier privé (L1-26)
├── atelier.py              # destinations rtk et atelier de make install, relevé d'état (L1-26)
├── .claude/settings.json   # mémoire de Claude pour DuneI : ~/dunei-atelier/memoire (L1-26)
├── config/                 # écrit à la main, lié par make install
│   ├── bin/                # exécutables liés dans ~/.local/bin (dunei-maj, dunei-theme)
│   ├── hypr/
│   │   ├── hyprland.lua    # point d'entrée : ne fait que des require (L1-24)
│   │   ├── modules/        # un module par feature (clavier, écrans, couvercle, démarrage…)
│   │   ├── donnees/        # tables de données : raccourcis, rôles (L1-16)
│   │   ├── machines/       # un fichier par machine, choisi par nom d'hôte
│   │   └── scripts/        # scripts de la session (atténuation, verrou initial…)
│   ├── kitty/kitty.conf    # terminal (L1-18, L3-11)
│   └── systemd/user/       # unités de session (dunei-coque, surcharge de hypridle)
├── systeme/etc/            # fichiers système copiés sous /etc par make install (greetd, logind, pacman, profile.d, systemd)
├── tokens.toml             # source du thème
├── motion.toml             # source du mouvement (L1-23)
├── energie.toml            # échelle d'inactivité (L1-09)
├── session.toml            # liste blanche du démarrage de session (D50)
├── generate_tokens.py      # point d'entrée ; la logique vit dans dunei_theme/
├── dunei_theme/            # color, model, checks, emitters/ (une cible par module)
├── generate_motion.py      # point d'entrée ; la logique vit dans dunei_motion/
├── dunei_motion/           # spring, hyprland, model, checks, emitters/
├── generate_energie.py     # point d'entrée ; la logique vit dans dunei_energie/
├── dunei_energie/
├── extract_hue.py
├── deploy.py               # make install : une destination par logiciel (hypr, fontconfig, applis, bin, crochets, maj…)
├── proto/motion/           # prototypes QML des transitions
├── tests/                  # unittest + instantanés de référence (tests/golden/)
├── Makefile
└── generated/              # produit, jamais édité
```

**Les paquets sont déclarés dans un fichier, pas tapés en ligne de commande.** C'est ce qui rend la procédure rejouable : la machine suivante installe le même ensemble, et une addition se voit dans un diff. `paquets.toml` est la seule liste (D59) ; un paquet ne s'ajoute jamais par un `pacman -S` seul, car `make paquets` propose de retirer ce qui n'est pas déclaré.

### Déploiement vers `~/.config`

| Source | Méthode | Raison |
| --- | --- | --- |
| `config/` (écrit à la main) | **Lien symbolique** | On édite le dépôt, l'effet est immédiat, aucune dérive possible entre dépôt et machine |
| `generated/` | **Copie** par `make install` | Un fichier généré ne s'édite pas ; la copie matérialise l'étape de génération |

`make install` régénère `generated/`, puis lance `deploy.py`. Le script connaît une liste de
destinations, une par logiciel : `hypr` (`~/.config/hypr`), `fontconfig`
(`~/.config/fontconfig/conf.d/50-dunei.conf`) et `applis`, qui lie la configuration de chaque
application à sa place (`~/.config/kitty/kitty.conf`) et exige qu'elle soit installée. `bin` lie chaque exécutable de `config/bin/` dans `~/.local/bin`, et `maj` exige les outils de mise à jour et active le préchargement (voir « Mises à jour — L1-05 »). `rtk` et `atelier` posent l'atelier de développement (voir « Atelier de développement — L1-26 »). `socle` active les unités système de `services.toml` et allume le pare-feu (voir « Services système »). Il les vérifie toutes avant d'agir : un fichier qu'il
n'a pas posé lui-même, ou un lien qui pointe ailleurs, l'arrête avec un message, sans rien modifier
nulle part. `python3 deploy.py --dry-run` affiche les actions prévues.

Dans `~/.config/fontconfig/conf.d`, dossier partagé avec d'autres réglages, `50-dunei.conf` est
reconnu comme posé par DuneI à son avertissement de génération, en deuxième ligne, la première étant
réservée à la déclaration XML ; s'il est absent, la copie est refusée. Les copies vers
`~/.config/hypr/generated/`, dossier qui n'appartient qu'à DuneI, ne font pas ce contrôle.

**La bascule, une seule fois.** Au premier passage, le `hyprland.lua` générique de la machine reçoit le
nom `generique.lua`, puis il est remplacé, de façon atomique, par le lien vers le point d'entrée DuneI.
Celui-ci charge `generique.lua` en premier, puis les fichiers générés : la machine garde tout ce que la
configuration générique faisait, et DuneI remplace ce qu'il couvre. Chaque feature suivante retire de
`generique.lua` le morceau qu'elle remplace (D21). Les raccourcis font exception à l'empilement : deux liaisons
sur une même touche se déclencheraient toutes deux, et `modules/clavier.lua` retire donc toute liaison
antérieure de chaque touche qu'il déclare (`hl.unbind`). Sur une machine neuve, les gestes et les
touches du générique que DuneI ne déclare pas restent actifs jusqu'à ce qu'on les retire de
`generique.lua` (D34).

**Rechargement.** Hyprland surveille les fichiers de sa configuration eux-mêmes, et non leurs noms. La
bascule conserve le fichier générique sous un autre nom : elle ne déclenche donc aucun rechargement, et
la première installation se termine par `hyprctl reload`, que `deploy.py` rappelle. Ensuite, chaque
`make install` remplace les copies de `generated/` et Hyprland recharge seul.

**Retour arrière**, en un seul renommage, qui remplace le lien de façon atomique et déclenche le
rechargement ; `hyprctl reload` sert de recours si rien ne change :

    mv ~/.config/hypr/generique.lua ~/.config/hypr/hyprland.lua

Ne jamais supprimer le lien avant le renommage : Hyprland pourrait recharger pendant l'absence de
`hyprland.lua` et rester sur une configuration en erreur.

**La session suit la copie de travail du dépôt.** `~/.config/hypr/hyprland.lua`, `modules/`, `machines/` et `donnees/` pointent
vers `~/DuneI` : la copie de travail doit toujours rester sur une branche qui contient les fichiers liés,
sinon le lien n'a plus de cible au prochain rechargement. `make install` refuse de s'exécuter depuis un
arbre de travail secondaire (`git worktree`), dont la suppression laisserait des liens sans cible.

**Après la fusion d'une PR** — faite par Claude dès que la relecture finale est propre et que JuneI
a validé à l'écran (D32) —, on met `main` à jour sans le sortir, puis on bascule dessus :

    gh pr merge <n> --merge            # sans --delete-branch, qui passerait par l'ancien main
    git fetch origin main:main && git switch main
    git branch -d feat/<sujet> && git push origin --delete feat/<sujet>

Un `git switch main` suivi d'un `git pull` passe d'abord par l'ancien `main`. Si un fichier lié n'y
existe pas encore, il disparaît quelques secondes : Hyprland recharge pendant ce trou, affiche
« cannot open … hyprland.lua », puis ne voit pas le fichier revenir, car il surveillait le fichier
supprimé. La bannière reste alors affichée alors que la configuration est intacte ; `hyprctl reload`
l'efface.

**Machine installée directement en DuneI.** Sans configuration générique, la session a tout de même
tous ses raccourcis : ils viennent de `donnees/raccourcis.lua` (L1-16). `make install` refuse aussi une machine qui
n'aurait qu'un ancien `hyprland.conf`, que Hyprland ignorerait au profit du point d'entrée DuneI.

### Ce qui est propre à une machine

**Tout ce qui dépend du matériel vit dans `config/hypr/machines/<nom-d-hôte>.lua`, et nulle part ailleurs** : nom de sortie (`eDP-1`), facteur d'échelle, disposition du clavier, périphériques d'entrée nommés. Le point d'entrée charge le fichier qui correspond au nom d'hôte ; la configuration commune ne connaît aucun matériel. Une nouvelle machine = un nouveau fichier, rien d'autre ne change.

**Machines déclarées** : `caladan` (Lenovo 14 pouces, 1920 × 1200, échelle 1,25, clavier `gb`) et `arrakis-core`
(AMD Mendocino, 15,6 pouces, 1920 × 1080, échelle 1,25, clavier `fr`, D158).

**Installer sur une machine qui porte déjà une configuration primitive** (cas d'`arrakis-core`). Avant la phase 2,
sauvegarder `~/.config/hypr` (`cp -a ~/.config/hypr ~/hypr.sauvegarde`), puis en retirer tout fichier homonyme d'un
fichier posé par DuneI (`hyprland.lua`, `hyprland.conf`, `hypridle.conf`, `hyprlock.conf`, `scripts/`) : `make install`
refuse ce qu'il n'a pas posé, et la configuration primitive ferait tourner ses programmes de démarrage à côté de la
coque. Commenter aussi tout dépôt autre que `core`, `extra` et ceux que la section de la machine déclare dans
`paquets.toml` (L2-98), après avoir vérifié qu'aucun paquet n'en vient (`pacman -Sl multilib | grep installed`). `python3 paquets.py --dry-run` et
`python3 deploy.py --dry-run` montrent ensuite le plan sans rien modifier.

Le mécanisme (D24) : `config/hypr/modules/machine.lua` lit `/etc/hostname` au démarrage de Hyprland — l'API `hl` n'expose pas le nom d'hôte, mais la bibliothèque standard de Lua est chargée — et charge `machines/<nom>.lua` en dernier, pour qu'il l'emporte sur tout ce qui précède. Le nom n'est accepté que s'il ne contient que des lettres, des chiffres et des tirets : un point ou une barre oblique casserait la résolution du module. Une machine sans fichier, ou au nom refusé, applique les seules règles communes. Une erreur dans un fichier machine existant n'est **pas** avalée : elle remonte dans Hyprland, comme toute erreur de configuration. `make install` lie `config/hypr/machines` sous `~/.config/hypr/machines`, comme `modules`.

## Installation — L1-02 à L1-05

L'installation tient en deux phases (D59). La première ne livre qu'un Arch amorçable, chiffré, en réseau,
avec de quoi cloner le dépôt ; tout le reste vient du dépôt, et la seconde phase se rejoue à volonté.
`make install` exige les paquets dont il dépend : l'ordre est imposé par ses messages, pas par la mémoire.

### Phase 1, depuis l'ISO — une fois par machine

L'ISO Arch se vérifie avant usage : somme `sha256` conforme, puis signature par `pacman-key -v`, la
signature `.sig` étant prise sur archlinux.org. Depuis l'ISO démarrée :

    loadkeys uk                                         # d'abord : la console de l'ISO est en disposition américaine
    iwctl station wlan0 scan                            # Wi-Fi seulement : recherche des réseaux
    iwctl station wlan0 connect "<SSID>"                # Wi-Fi seulement : demande la clé du réseau ; un câble suffit sans rien taper
    curl -fsSLO https://raw.githubusercontent.com/JuNeI23/DuneI/main/setup/archinstall.json
    archinstall --config archinstall.json

**`loadkeys uk` avant `archinstall`, sans exception.** Le `kb_layout` du fichier ne règle que la disposition
du système installé : `archinstall` ne change pas celle de la console de l'ISO, qui reste américaine. Sans
`loadkeys`, la phrase de chiffrement et le mot de passe saisis au menu sont enregistrés en interprétation
américaine (`"` et `@` échangés, entre autres), puis refusés au premier démarrage, où la console est en `uk`
(constaté en machine virtuelle le 2026-10-18, D73). Pour vérifier avant de lancer `archinstall` : taper
`"@#` à l'invite, sans valider : les caractères affichés doivent être ceux gravés sur les touches ; Ctrl + U
efface la ligne.

`loadkeys` vient aussi avant `iwctl`, pour que la clé du Wi-Fi soit tapée comme elle est gravée. Le nom de
la carte (`wlan0`) se lit par `iwctl device list` ; `ping -c 3 archlinux.org` confirme le réseau.

`setup/archinstall.json` (`archinstall` 4.5) préremplit le menu : systemd-boot avec images unifiées,
noyaux `linux` et `linux-lts`, swap `zram` (`zstd`), `en_US.UTF-8` et clavier `uk`, fuseau `Europe/Paris`,
miroirs de France, d'Allemagne et de Suisse, NetworkManager, PipeWire, synchronisation de l'heure, et, pour tout
paquet supplémentaire, `git`, `make` et `python`. Il ne contient ni disque, ni chiffrement, ni nom d'hôte, ni
utilisateur, ni secret ; le fichier d'identifiants d'`archinstall` n'entre jamais dans le dépôt.

**Ce qu'on choisit au menu :**

| Choix | Valeur |
| --- | --- |
| Disque | Disk configuration → Partitioning → « Use a best-effort default partition layout » → le disque interne (NVMe sur `caladan`, coché par la barre d'espace), entièrement effacé |
| Disposition | Système de fichiers `ext4` : ESP de 1 Go sur `/boot`, le reste en racine, **sans `/home` séparé** (D54) ; pour `ext4`, `archinstall` ne pose pas la question d'un `/home` séparé |
| Chiffrement | Disk encryption → Encryption type `LUKS` → Encryption password, puis **Partitions : cocher la racine** (barre d'espace, puis Entrée). L'aperçu doit afficher « Partitions: 1 selected », et le résumé final « "LUKS" encryption ». Sans partition cochée, ou sans mot de passe, `archinstall` revient en silence à « No Encryption » et installe en clair (D73). « Iteration time » reste à 10000 ms : le disque met une dizaine de secondes à s'ouvrir avec cette phrase, ce qui ne dure que jusqu'à `make chiffrement` |
| Phrase de chiffrement | **La phrase définitive**, celle qui ouvrira le disque chaque jour et déverrouillera la session (D74) : une seule phrase pendant toute l'installation |
| Nom d'hôte | Lettres, chiffres et tirets seulement (D24) : il choisit `config/hypr/machines/<nom>.lua` et la section `machines.<nom>` de `paquets.toml` |
| Utilisateur | Authentication : mot de passe root laissé vide ; le compte de JuneI, superutilisateur « Yes » (les droits `sudo` que toute la phase 2 demande), avec **la même phrase** pour mot de passe |
| Profil | Laissé vide : la session vient du dépôt |

Le menu propose le disque et le chiffrement sans que le fichier contienne de `disk_config` : constaté en
machine virtuelle. Le résumé, avant l'installation, annonce « Bootloader : Systemd-boot, UKI "enabled" ».
L'installation dure cinq minutes et demie en machine virtuelle. Une installation interrompue (machine
éteinte pendant l'installation des paquets) laisse un système incomplet, sans `fstab` ni fuseau : on la
reprend de zéro.

**Premier démarrage.** L'invite est celle de l'amorçage d'origine : « A password is required to access the
root volume: », puis « Enter passphrase for /dev/nvme0n1p2: » (nom de la partition selon le disque). On tape la
phrase, puis on se connecte en console, `tty1`, avec le compte créé et la même phrase. **Sans cette invite
au démarrage, le disque n'est pas chiffré : refaire la phase 1 maintenant**, avant d'y avoir rien mis.
Ce que pose
`archinstall`, relevé en machine virtuelle : LUKS2 sur la racine, volume ouvert sous le nom `root`, images
unifiées `arch-linux.efi` et `arch-linux-lts.efi`, `KEYMAP=uk` dans `/etc/vconsole.conf`.

La phrase d'`archinstall` n'est qu'une première serrure : `make chiffrement`, en fin de phase 2, passe le
disque à la puce TPM2 avec la phrase, plus une clé de secours, puis retire cette première inscription (voir
« Chiffrement »).

### Phase 2, depuis le dépôt — rejouable

Après le redémarrage, connecté en console avec le compte créé :

    nmcli --ask device wifi connect "<SSID>"            # Wi-Fi seulement : le réseau de l'ISO n'est pas repris
    git clone https://github.com/JuNeI23/DuneI ~/DuneI && cd ~/DuneI
    make paquets                                        # paquets.toml → système
    curl -fsSL https://claude.ai/install.sh | bash      # Claude Code, hors pacman
    export PATH="$HOME/.local/bin:$PATH"                # claude joignable dès maintenant, pour make install
    gh auth login -s workflow                           # HTTPS, gh comme aide d'identification de git
    make install                                        # configuration, fichiers système, services, atelier
    reboot                                              # greetd et le PATH prennent effet
    claude                                              # dans la session, SUPER + Q : connexion au compte, confiance accordée à ~/DuneI
    make chiffrement                                    # en console, Ctrl + Alt + F3 : puce + phrase, clé de secours, deux redémarrages

Le Wi-Fi rejoint depuis l'ISO n'est pas repris par le système installé : `archinstall` y pose
NetworkManager sans profil, et `git clone` échouerait. `nmcli --ask` demande la clé du réseau (option placée
avant `device`) ; NetworkManager la garde, et la connexion revient seule aux démarrages suivants. Avec un
câble, rien à faire. `nmtui` fait la même chose par menus.

**`export PATH` avant `make install`** (D414). L'installateur pose `claude` dans `~/.local/bin`, que le `PATH` de cette
première console ne contient pas : sans cette ligne, `make install` ne pose pas les plugins de Claude Code et
le signale (« claude est absent du PATH »). Elle ne sert qu'à cette console ; après le redémarrage,
`/etc/profile.d/dunei-bin.sh` prend le relais.

**`gh auth login`** pose quatre questions, la réponse par défaut convenant à chacune : GitHub.com, navigateur, HTTPS,
puis « Set up gh as your Git credential helper ». La console n'a pas de navigateur : gh affiche un code, que l'on
saisit sur `github.com/login/device` depuis un autre appareil, dans le quart d'heure environ.

**`claude` se lance après le redémarrage** (D414), dans un terminal de la session : la connexion passe par une longue
adresse, que Firefox ouvre de lui-même et qu'il faudrait recopier à la main en console.

`git clone` prend `main`. `make install` refuse les arbres de travail secondaires : le dépôt vit dans
`~/DuneI`.

**`make chiffrement` vient en dernier**, une fois `claude` quitté, après un redémarrage, comme dans la
répétition en machine virtuelle : `make install`, puis redémarrage ; greetd ouvre la session, verrouillée,
que la phrase déverrouille ; `Ctrl + Alt + F3`, connexion avec le compte, `cd ~/DuneI`, puis
`make chiffrement`. Rien de la phase 2 ne dépend de lui, et la répétition l'a lancé sur un système complet.
Il se relance après chaque redémarrage jusqu'à « Chiffrement terminé » : voir « Chiffrement ».

**Quickshell et Qt, à contrôler après le redémarrage.** Arch ne reconstruit pas toujours Quickshell après une montée de Qt.
Si cette commande affiche une ligne, suivre « Quickshell après une montée de Qt » (section « Les tokens de la coque »),
après un `dunei-maj` si l'installation date de plus d'un jour :

    journalctl --user -u dunei-coque -b | grep 'built against'

**`make paquets`** (`paquets.py`) lit `paquets.toml`, vérifie tout avant d'agir, puis installe le manquant
et marque comme explicite ce qui est déclaré mais installé en dépendance. Il affiche ensuite
l'excédent et pose deux questions, réponse « non » par défaut : marquer l'excédent requis comme dépendance,
retirer l'excédent libre et les orphelins. Hors terminal interactif, la réponse est toujours « non ».
`python3 paquets.py --dry-run` affiche le plan sans rien modifier (`make paquets --dry-run` ne convient pas :
`make` prendrait l'option pour lui).

**Dépôts propres à une machine (L2-98, D380).** Seuls `core` et `extra` sont admis partout. La section d'une machine
peut en admettre d'autres par sa clé `depots` : `caladan` déclare `multilib`, avec Steam, Bitwarden et les `lib32-*`.
Si un tel dépôt manque à `/etc/pacman.conf`, `make paquets` l'active avant tout autre geste : il décommente la section
que pacman livre en commentaire (`#[multilib]` et sa ligne `#Include`), ou l'ajoute en fin de fichier avec la liste
de miroirs, la pose par `sudo install`, puis lance `sudo pacman -Syu`, une synchronisation seule laissant une mise à
jour partielle. `--dry-run` annonce le dépôt sans l'activer, et les noms de la section ne sont vérifiés qu'une fois
le dépôt configuré. Un dépôt déclaré pour une autre machine, ou étranger à `paquets.toml`, reste refusé.

Sur une installation neuve, `make paquets` commence par poser `fakeroot`, puis construit et pose le paquet local
`dunei-sans-portail-kde` : deux premières confirmations « Proceed with installation? [Y/n] » (Entrée). La ligne
« libfakeroot internal error: payload not recognized! » qui peut y paraître est sans conséquence. `pacman` pose
ensuite deux questions pour le reste des paquets : le fournisseur
de `qt6-multimedia-backend` (« 1) qt6-multimedia-ffmpeg 2) qt6-multimedia-gstreamer », Entrée choisit le
premier), puis « Proceed with installation? [Y/n] » (Entrée). La transaction dure plusieurs minutes, et
`sudo` peut redemander son mot de passe pour les questions qui suivent. L'excédent affiché vient
d'`archinstall` : en machine virtuelle, `libpulse` en excédent requis, `efibootmgr`, `gst-plugin-pipewire`,
`pipewire-alsa` et `pipewire-jack` en excédent libre. Répondre « non » ne casse rien, et la question revient
à chaque `make paquets`.

Ce qu'il refuse, sans rien modifier : un dépôt configuré autre que `core` et `extra` (D56), un nom inconnu
de ces dépôts, un groupe `pacman` à la place d'un paquet, un nom déclaré deux fois, une clé inconnue de
`paquets.toml`. Ce qu'il signale : le matériel détecté, une machine sans section, un fabricant sans liste.
**Un seul avertissement de détection suffit à supprimer la question de retrait** : une détection incomplète
ne fait jamais proposer le retrait de pilotes qu'elle n'a pas vus (D59).

**Claude Code** passe par l'installateur officiel d'Anthropic et se met à jour seul (D56). Son binaire se
vérifie contre le manifeste de sa version, signé par la clé de publication d'Anthropic (documentation
d'installation de Claude Code, section « Binary integrity and code signing ») :

    curl -fsSL https://downloads.claude.ai/keys/claude-code.asc | gpg --import
    gpg --fingerprint security@anthropic.com      # attendu : 31DD DE24 DDFA B679 F42D  7BD2 BAA9 29FF 1A7E CACE
    VERSION=$(claude --version | cut -d' ' -f1)
    curl -fsSLO "https://downloads.claude.ai/claude-code-releases/$VERSION/manifest.json"
    curl -fsSLO "https://downloads.claude.ai/claude-code-releases/$VERSION/manifest.json.sig"
    gpg --verify manifest.json.sig manifest.json  # attendu : « Good signature from "Anthropic Claude Code Release Signing" »
    sha256sum ~/.local/share/claude/versions/$VERSION
    grep -A3 '"linux-x64"' manifest.json          # la somme doit être celle de platforms.linux-x64.checksum

Deux vérifications sur `caladan`. Le 2026-10-16, à la bascule vers l'installateur, le binaire 2.1.301 :
signature GPG du manifeste valide, somme `sha256` conforme. Le 2026-10-17, le binaire 2.1.302, que la mise
à jour automatique avait installé entre-temps : ces commandes exactement, lancées dans un `GNUPGHOME`
temporaire, ont rendu l'empreinte attendue et « Good signature from "Anthropic Claude Code Release
Signing" », et la somme du binaire était celle du champ `checksum` du manifeste. Ce second essai valide
les commandes telles qu'écrites. La mise à jour automatique change la version : `VERSION` se relit à
chaque vérification, et le manifeste se télécharge pour cette version.

**Première lecture des actualités.** `informant`, installé par `make paquets`, bloque toute installation ou
mise à jour tant qu'une actualité Arch n'est pas lue : sur `caladan`, trois restaient non lues juste
après son installation. La transaction suivante échoue alors, et `make paquets` rappelle la commande. On lit par
`sudo informant read` — sans `sudo`, la lecture n'est pas enregistrée et le blocage reste — puis on relance.
`dunei-maj` commence par cette lecture.

**Le `PATH`.** `make install` lie `dunei-maj` dans `~/.local/bin` (`$XDG_BIN_HOME` s'il est défini), et pose
`/etc/profile.d/dunei-bin.sh` (destination `systeme`), qui ajoute ce dossier en fin de `PATH`, une seule
fois, à chaque connexion (D67). `/etc/profile` le lit en console ; uwsm le reprend pour la session
graphique, et kitty en hérite. Il prend effet à la connexion suivante : sur une machine neuve,
`make install` finit par « attention : /home/<utilisateur>/.local/bin n'est pas encore dans le PATH de cette
session : /etc/profile.d/dunei-bin.sh l'y met à la prochaine connexion », note sans conséquence (`export PATH`
l'évite). Une seconde note, « login.keyring manque », est normale elle aussi : le trousseau naît au premier
déverrouillage de la session par la phrase (L2-25). Une troisième l'est aussi, « settings.json existait déjà :
conservé sous le nom settings.json.avant-dunei » : Claude Code écrit ce fichier quand `make install` pose ses
plugins, juste avant que le lien de l'atelier ne prenne sa place. Un `make install` relancé recopie toujours les mêmes fichiers
générés, à l'identique, et réapplique le thème : ces lignes ne signalent aucun changement. Relevé
en machine virtuelle : le dossier figure une fois dans le `PATH` de kitty et dans celui d'une console.

**Services système.** `services.toml` est la liste blanche des unités système que DuneI active, sur le
modèle de `session.toml` pour la session (D66) : `ufw.service`, `power-profiles-daemon.service`,
`bluetooth.service`, `cups.socket` (l'impression démarre à la demande) et `fstrim.timer`. La destination
`socle` de `make install` active et démarre, par `sudo`, chaque unité qui ne l'est pas, puis allume le
pare-feu (voir « Pare-feu »). Une unité inconnue de systemd refuse tout `make install`, avec un message qui
demande de déclarer son paquet dans `paquets.toml`. `bluetooth` reste inactif sur une machine sans
contrôleur Bluetooth, comme la machine virtuelle : c'est normal. **Ajouter une unité** : une ligne dans
`unites` (nom en `.service`, `.socket` ou `.timer`), son paquet dans `paquets.toml`, puis `make paquets` et
`make install`. Retirer une ligne ne désactive rien : `sudo systemctl disable --now <unité>` reste à faire.
Pour vérifier : `systemctl is-enabled` et `systemctl is-active` suivis des noms de la liste.

### Chiffrement

`make chiffrement` (`chiffrement.py`, L1-25) fait passer la racine de la phrase d'`archinstall` à deux voies
d'accès : **la puce TPM2 avec la phrase**, chaque jour, et **une clé de secours** rangée dans Bitwarden
(D68 à D71). La puce n'est liée à aucun état d'amorçage (`--tpm2-pcrs=` vide) : une mise à jour du
micrologiciel, du noyau, de `mkinitcpio` ou de systemd ne demande jamais la clé de secours. Seules une puce
remise à zéro ou une autre carte mère la demandent (voir plus bas).

**Une étape par passage.** La commande lit l'état du disque (métadonnées LUKS, ligne de commande du noyau,
fragment de `mkinitcpio`), fait l'étape suivante, puis s'arrête. Elle se relance sans danger à tout moment,
même après un Ctrl-C : l'état du disque dit où reprendre. Aucune voie d'accès n'est retirée avant que la
suivante soit prouvée. `python3 chiffrement.py --etat` affiche les voies et l'étape sans rien modifier :

    disque : /dev/nvme0n1p2 (volume root)
    phrase d'origine : emplacement(s) 0
    clé de secours : emplacement(s) aucun
    puce : aucune
    étape : amorcage

Dans les commandes de cette section, `<disque>` est le périphérique de la ligne « disque ».

**Où la lancer.** Dans une console texte : depuis la session, `Ctrl + Alt + F3`, connexion avec le compte,
puis `cd ~/DuneI`. La console a la disposition de l'invite du démarrage
(`KEYMAP` de `/etc/vconsole.conf`, `uk`) : la phrase s'y tape comme au démarrage. Jamais en root (`sudo` est
demandé au besoin), jamais derrière une redirection, ni sous `script` ou un terminal qui enregistre sa
sortie : la clé de secours ne doit s'écrire nulle part.

**Ce qu'elle vérifie avant d'agir**, sans rien modifier en cas de refus : la racine est en LUKS2, une puce
TPM2 version 2 est présente, `tpm2-tss` est installé, `/etc/vconsole.conf` définit `KEYMAP`, et aucun fichier
ne lierait la puce à un état d'amorçage (politique `pcrlock.json`, clé publique de PCR).

#### Les trois passages et les deux redémarrages

**1. Amorçage systemd.** La commande annonce « Amorçage systemd : étapes de l'initramfs, ligne de commande
du noyau, image refaite. L'image actuelle reste au menu de démarrage sous « arch-linux-avant-dunei ». », puis
demande « Poser l'amorçage systemd ? [o/N] » : `o`. Dans une console neuve, `sudo` demande son mot de passe
(« [sudo] password for <compte>: ») dès la lecture de l'état, avant cette annonce et ce « o » ; il ne le
redemande qu'après cinq minutes sans `sudo`. La commande garde une fois pour
toutes la ligne d'origine (`/etc/kernel/cmdline.avant-dunei`) et l'image d'origine
(`/boot/EFI/Linux/arch-linux-avant-dunei.efi`, entrée de secours au menu), pose
`/etc/mkinitcpio.conf.d/10-dunei-chiffrement.conf` (étapes `systemd`, `sd-vconsole`, `sd-encrypt`), réécrit
`/etc/kernel/cmdline` (`rd.luks.name=<UUID>=root`, `rd.luks.options=<UUID>=tpm2-device=auto,discard`,
`root=/dev/mapper/root`), puis refait les deux images par `mkinitcpio -P`, qui annonce « Using drop-in
configuration file: '10-dunei-chiffrement.conf' ». Fin : « Amorçage systemd posé. Redémarre ; ta phrase est
demandée en disposition uk. Puis relance make chiffrement. » Un échec ou un Ctrl-C pendant `mkinitcpio`
déclenche le retour : fragment retiré, ligne d'origine rétablie, images refaites ; la sortie de
`mkinitcpio` défile, puis « Amorçage systemd non posé, état d'avant rétabli : relance make chiffrement. »

**Premier redémarrage.** Au menu de systemd-boot, **laisser l'entrée par défaut**, la première, surlignée ;
`arch-linux-avant-dunei` n'est qu'un recours si elle ne démarre pas. L'invite devient « Please enter
passphrase for disk root: (press TAB for no echo) » : la phrase, en `uk`. Puis greetd ouvre la session,
verrouillée ; on la déverrouille avec la même phrase, et `Ctrl + Alt + F3`. Relancée avant ce
redémarrage, ou après un démarrage sur l'entrée de secours, la commande répond seulement : « L'amorçage
systemd n'a pas encore servi : redémarre en laissant l'entrée par défaut du menu, puis relance make
chiffrement. »

**2. Clé de secours, puis puce.** Avoir Bitwarden ouvert sur un autre appareil.

1. « Clé de secours : elle s'affiche une seule fois et n'est écrite nulle part. Range-la dans Bitwarden. »,
   puis « Bitwarden est-il ouvert pour la ranger ? [o/N] » : `o`.
2. « Please enter current passphrase for disk <disque>: » : la phrase.
3. La clé s'affiche après « A secret recovery key has been generated for this volume: », suivie de « New
   recovery key enrolled as key slot 1. ». La recopier dans Bitwarden, caractère par caractère, et
   l'enregistrer.
4. « Entrée quand elle est rangée dans Bitwarden ; l'écran sera effacé. » : Entrée, une fois la clé
   enregistrée. L'écran s'efface, clé comprise.
5. « Retape la clé de secours, en la lisant dans Bitwarden. », puis « Enter passphrase for <disque>: » : la
   taper **en la lisant dans Bitwarden** : c'est la copie de Bitwarden que la vérification prouve.
   Réponse : « Clé de secours vérifiée. »
6. Sans s'arrêter : « Puce : ouvre avec ta phrase actuelle, puis choisis la phrase de chaque démarrage
   (tapée en disposition uk). », puis « Please enter current passphrase for disk <disque>: » : la phrase.
7. « Argon2id benchmark… » (quelques secondes), puis « Please enter TPM2 PIN: » et sa répétition : **la même
   phrase** (D74). Réponse : « New TPM2 token enrolled as key slot 2. »
8. « Chaque phrase fausse compte : la puce se bloque après quelques échecs. », « Vérification : tape ta
   phrase de démarrage. », puis « Token 1 requires PIN. Enter token 1 PIN: » : la phrase. Réponses :
   « Key slot 2 unlocked. Command successful. », « La puce et ta phrase ouvrent le disque. », puis
   « La puce est inscrite. Redémarre ; la puce et ta phrase doivent ouvrir le disque. Puis relance make
   chiffrement. »

Les numéros d'emplacement et de jeton peuvent différer ; seul compte le texte. Si la clé retapée n'ouvre
pas le disque (`cryptsetup` donne trois essais) : « Cette clé n'ouvre pas le disque. », puis « Retirer cette
clé de secours pour en inscrire une nouvelle ? [o/N] » : `o` retire la clé fausse (la phrase d'origine
reste), et le passage suivant en inscrit une autre. Un Ctrl-C ou une erreur de `cryptsetup` n'est pas une
clé fausse : « erreur : vérification de la clé de secours interrompue ou en échec (code N) : rien n'est
fait. », sans proposition de retrait ; relancer. Si la vérification de la puce échoue, rien n'est
retiré : « La vérification sans redémarrage n'a pas abouti : le redémarrage fera foi, ta phrase d'origine
reste en place. »

**Second redémarrage.** L'invite devient **« Please enter TPM2 PIN: (press TAB for no echo) »** (« Please enter LUKS2
token PIN » avant systemd 263, D416) : c'est la puce, qui attend la phrase. Le disque met une vingtaine de secondes à s'ouvrir (la phrase est
durcie par Argon2id : 24 s et 1,9 Gio de mémoire en machine virtuelle). Une phrase mal tapée fait revenir
la même invite, mais **chaque phrase fausse compte contre la puce**, qui finit par se bloquer : voir
« Verrouillage de la puce ». Si la bonne phrase est refusée elle aussi, la puce n'a pas ouvert le disque : aller jusqu'à
une autre invite, ouvrir par la phrase d'origine, et répondre « non » au passage suivant. Si l'invite est au contraire
« Please enter passphrase for disk root », la puce n'a pas ouvert le disque : taper la phrase, démarrer, et
répondre « non » au passage suivant.

**3. Retrait de la phrase d'origine.** « Il resterait deux voies : la puce avec ta phrase, et la clé de
secours. Au démarrage, la puce demande un PIN (« Please enter TPM2 PIN », ou « Please enter LUKS2 token PIN »
avant systemd 263) ; « Please enter passphrase for disk root » est la phrase d'origine. », puis « Au dernier
démarrage, l'invite était-elle celle de la puce (un PIN) ? [o/N] » : `o` seulement si c'était le cas. La commande éprouve encore la puce (« Chaque phrase
fausse compte : la puce se bloque après quelques échecs. », « Vérification : tape ta phrase de démarrage. »,
« Token 1 requires PIN. Enter token 1 PIN: », la phrase) et refuse de continuer si elle n'ouvre pas le
disque. Puis elle fait retaper la clé de secours : « Retape la clé de secours, en la lisant dans Bitwarden :
elle doit ouvrir le disque avant le retrait de la phrase d'origine. », « Enter passphrase for <disque>: » :
la clé, **lue dans Bitwarden** ; elle n'est plus à l'écran depuis le passage 2, c'est la vraie preuve de sa
copie. Si elle est refusée (trois essais) : « erreur : la clé de secours n'ouvre pas le disque ; la phrase
d'origine reste. Vérifie la clé rangée dans Bitwarden et relance make chiffrement ; si elle est perdue, voir
la section chiffrement du carnet. » ; interrompue, rien n'est retiré non plus (D69). Puis « Wiped slot
0. », et la commande retire la marque
`/var/lib/dunei/chiffrement-puce`, la ligne et l'image d'origine. Fin : « Phrase d'origine retirée.
Chiffrement terminé : la puce avec ta phrase, ou la clé de secours, ouvrent le disque. Pour changer ta
phrase : make phrase. » L'entrée `arch-linux-avant-dunei` disparaît du menu au démarrage suivant.
`python3 chiffrement.py --etat` dit alors « phrase d'origine : emplacement(s) aucun » et « étape :
termine ».

**Les étapes de `--etat`.**

| Étape | Ce que fait `make chiffrement` |
| --- | --- |
| `amorcage` | Passage 1 |
| `redemarrer-amorcage` | Rien : redémarrer sur l'entrée par défaut |
| `secours` | Passage 2, depuis l'inscription de la clé de secours |
| `verifier-secours` | Passage 2, depuis la clé retapée (passage interrompu après l'inscription de la clé) |
| `redemarrer-puce` | Rien : redémarrer |
| `retirer-phrase` | Passage 3 |
| `termine` | Rien : le chiffrement est fini |
| `incoherent` | Rien : état que la commande ne sait pas poursuivre (voir les refus) |

**Ce que la commande possède.** Le fragment `/etc/mkinitcpio.conf.d/10-dunei-chiffrement.conf` et
`/etc/kernel/cmdline` n'appartiennent qu'à `make chiffrement` (D70) : `make install` n'y touche pas, et on
ne les modifie pas à la main. Les mises à jour du noyau refont les images avec eux ; vérifié en machine
virtuelle par `mkinitcpio -P` suivi d'un redémarrage, sur `linux` comme sur `linux-lts`. Le volume laisse
passer les *discards*, ce qui donne son effet à `fstrim.timer` (D71) ; avant `make chiffrement`, la racine
les refuse.

**Lignes rouges au démarrage.** Avant `make chiffrement`, une machine à puce TPM affiche « [FAILED] Failed to start
Early TPM SRK Setup. », et sous systemd 263 deux autres unités échouent (`systemd-pcrproduct`, `systemd-pcrlogin@1000`).
Leurs mesures ne s'initialisent que dans un initramfs systemd, que l'amorçage d'origine n'a pas ; le passage 1 le pose.
Ces lignes peuvent encore revenir à certains démarrages, quand systemd 263 interroge la puce avant qu'udev l'ait
préparée (« udev has not processed the TPM2 device yet »), puis manquer au suivant. L'ouverture du disque n'est pas
touchée, et il n'y a rien à faire (relevé en machine virtuelle les 24 et 25 décembre 2026).

#### Changer la phrase — `make phrase`

Quand JuneI change son mot de passe de session (`passwd`), la phrase du disque ne suit pas : `make phrase`
la réaligne, une fois le chiffrement terminé (D72). Avec systemd 262, inscrire la nouvelle phrase retire
d'elle-même l'ancienne : la clé de secours est donc éprouvée d'abord, et sert de filet.

1. « Retape d'abord la clé de secours rangée dans Bitwarden : l'ancienne phrase cessera d'ouvrir le disque
   dès l'inscription de la nouvelle. », puis « Enter passphrase for <disque>: » : la clé de secours, lue
   dans Bitwarden. Refusée (trois essais) : « erreur : la clé de secours n'ouvre pas le disque ; rien n'a
   changé. Vérifie la clé rangée dans Bitwarden et relance make phrase ; si elle est perdue, voir la section
   chiffrement du carnet. » (voir « Remplacer la clé de secours »). Interrompue : « erreur : vérification de
   la clé de secours interrompue ou en échec (code N) : rien n'est fait. » Dans les deux cas, rien n'est fait.
2. « Tape ton ancienne phrase, puis choisis la nouvelle. », « 1re invite : l'ancienne phrase ; ensuite la
   nouvelle, deux fois. », « Chaque phrase fausse compte : la puce se bloque après quelques échecs. »,
   « Automatically discovered security TPM2 token unlocks volume. », « Please enter TPM2 PIN: » :
   **l'ancienne** phrase.
3. « Argon2id benchmark… », puis « Please enter TPM2 PIN: » et sa répétition : **la nouvelle**. La même
   invite sert aux deux : la ligne « Argon2id benchmark » les sépare. Réponses : « New TPM2 token enrolled
   as key slot … », puis « Wiped slot … » : l'ancienne inscription est déjà retirée.
4. « Chaque phrase fausse compte : la puce se bloque après quelques échecs. », « Vérification : tape ta
   phrase de démarrage. », « Token … requires PIN. Enter token … PIN: » : la nouvelle. Fin : « Nouvelle
   phrase inscrite et éprouvée ; l'ancienne n'ouvre plus le disque. »

Si l'ancienne phrase est refusée (ou Ctrl-C à son invite) : « Ouvrir plutôt avec la clé de secours ? [o/N] »
; `o`, puis « 1re invite : la clé de secours ; ensuite la nouvelle phrase, deux fois. » et « Please enter
current passphrase for disk <disque>: » attend la clé de secours ; l'étape 3 suit. Toute erreur après
l'inscription ne retire rien et finit par « La clé de secours ouvre toujours le disque ; relance make
phrase. Si la bonne phrase a été refusée, la puce est peut-être bloquée : ouvre par la clé de secours et
attends, sans relancer en boucle (voir la section chiffrement du carnet). » : relancer une fois au plus,
puis voir « Verrouillage de la puce ». Puis `passwd`, avec la même nouvelle phrase, pour le verrou de
session.

#### Secours : la puce ne reconnaît plus le disque

Une mise à jour du BIOS qui efface la puce, un effacement de la puce dans le BIOS (« Clear Security Chip » sur
un ThinkPad), un changement de carte mère, ou le disque déplacé dans une autre machine. Au démarrage :
« Please enter TPM2 PIN » ; la phrase est refusée, et la même invite revient. Après cinq refus au total (relevé en
machine virtuelle sous systemd 263 ; deux suffisaient sous systemd 262), vient enfin **« Please enter recovery key for disk root: (press TAB for no echo) »** : la clé de secours, lue dans
Bitwarden. Le disque s'ouvre ; le journal dit « TPM key integrity check failed. Key enrolled in superblock
most likely does not belong to this TPM. »

Les mêmes invites viennent d'une puce **bloquée** par trop de phrases fausses (voir « Verrouillage de la
puce ») : après l'ouverture, `sudo journalctl -b | grep -i tpm` tranche. « TPM key integrity check failed »
dit une puce qui ne reconnaît plus le disque, et la suite de cette section s'applique ; « TPM is in
dictionary attack lock-out mode » dit une puce bloquée, et rien n'est à réinscrire.

Réinscrire la puce par `make phrase`, depuis une console (`Ctrl + Alt + F3`), la phrase restant la même ou
non. C'est le chemin par la clé de secours, celui que la répétition a fait à la main : ouverture par la clé,
inscription de la nouvelle puce, retrait par systemd de l'ancienne inscription.

1. La clé de secours, lue dans Bitwarden, comme à l'étape 1 de `make phrase`.
2. « Please enter TPM2 PIN: » est l'ancienne puce, qui ne peut plus répondre : Ctrl-C, sans taper de phrase.
   Si `systemd-cryptenroll` échoue de lui-même sans l'afficher, même suite.
3. « Ouvrir plutôt avec la clé de secours ? [o/N] » : `o`. Puis « 1re invite : la clé de secours ; ensuite
   la nouvelle phrase, deux fois. », « Please enter current passphrase for disk <disque>: » : la clé de
   secours ; « Please enter TPM2 PIN: » et sa répétition : la phrase.
4. « New TPM2 token enrolled as key slot … », puis « Wiped slot … » : l'ancienne inscription est retirée.
   L'épreuve de la nouvelle puce suit, comme à l'étape 4 de `make phrase` ; fin : « Nouvelle phrase inscrite
   et éprouvée ; l'ancienne n'ouvre plus le disque. »

`make phrase` inscrit la puce avec `--tpm2-pcrs=` et `--tpm2-pcrlock=` vides : sans eux, elle serait liée à
l'état d'amorçage, et chaque mise à jour du micrologiciel redemanderait la clé de secours. Au redémarrage,
« Please enter TPM2 PIN » revient. Ce chemin sur une puce remise à zéro reste à répéter en machine
virtuelle (voir « Recette »).

#### Verrouillage de la puce

La puce compte les phrases fausses, au démarrage comme aux invites de `cryptsetup` et de
`systemd-cryptenroll` pendant `make chiffrement` et `make phrase` (trois essais par invite). Passé un seuil
(3 sur la puce simulée de la machine virtuelle ; 31 sur `caladan`, une puce Nuvoton qui oublie un échec
toutes les 10 minutes et dont le déblocage manuel est protégé par le micrologiciel, `lockoutAuthSet` à 1 :
seule l'attente débloque), elle se bloque,
et **la bonne phrase est refusée comme une fausse**. Ce n'est ni le disque ni la phrase qui sont cassés.
Rien ne l'affiche : seul le journal dit « TPM is in dictionary attack lock-out mode ».

- **Au démarrage**, le seul signe est la bonne phrase refusée : « Please enter TPM2 PIN » revient à
  l'identique, sans message. Continuer à valider jusqu'au cinquième refus : vient alors l'invite de la clé de
  secours, lue dans Bitwarden (« Please enter recovery key for disk root »), et le disque s'ouvre (relevé en
  machine virtuelle le 24 décembre 2026, systemd 263, puce bloquée). Avant le passage 3, la phrase d'origine
  existe encore et ouvre aussi le disque. Avant le passage 3, répondre ensuite « non » à « Au dernier démarrage, l'invite
  était-elle celle de la puce (un PIN) ? ».
- **Le blocage s'use seul, machine allumée seulement** : la puce oublie un échec par délai écoulé sous
  tension (1000 s sur la puce simulée), jamais machine éteinte. Ne pas relancer `make chiffrement` ou `make
  phrase` en boucle : chaque essai recompte.
- **Le débloquer aussitôt**, depuis une console, si la puce n'a pas de mot de passe de verrouillage
  (`lockoutAuthSet: 0`) :

      sudo pacman -S tpm2-tools                         # le temps des commandes
      sudo tpm2_getcap properties-variable              # lockoutAuthSet, inLockout, TPM2_PT_LOCKOUT_COUNTER
      sudo tpm2_dictionarylockout --clear-lockout       # seulement si lockoutAuthSet: 0
      sudo pacman -Rns tpm2-tools

  `TPM2_PT_LOCKOUT_COUNTER` revient à 0 et `inLockout` à 0. Avec `lockoutAuthSet: 1`, attendre, machine
  allumée.

#### Remplacer la clé de secours

Quand la clé de Bitwarden est perdue ou fausse, la nouvelle est inscrite et éprouvée **avant** que
l'ancienne soit retirée : deux voies à chaque instant (D69). Une fois la puce inscrite (avant, le passage 2
s'en charge), depuis une console :

    sudo systemd-cryptenroll --recovery-key --unlock-tpm2-device=auto <disque>
    sudo cryptsetup open --test-passphrase --key-slot <nouveau> <disque>
    sudo systemd-cryptenroll --wipe-slot=<ancien> <disque>

La première commande ouvre par la puce (« Please enter TPM2 PIN: » : la phrase ; elle compte contre la
puce), affiche la nouvelle clé et finit par « New recovery key enrolled as key slot <nouveau>. » : la
ranger dans Bitwarden, puis `clear`. La deuxième la fait retaper, lue dans Bitwarden : elle doit rendre la
main sans message d'erreur (`echo $?` affiche `0`) ; sinon, ne pas aller plus loin. La troisième retire
l'ancienne clé ; `<ancien>` est l'autre emplacement de type `recovery` de
`sudo systemd-cryptenroll <disque>`. `python3 ~/DuneI/chiffrement.py --etat` montre ensuite une seule clé
de secours.

#### Refus et état incohérent

Chaque refus laisse le disque tel qu'il était. On relit l'état avec `python3 chiffrement.py --etat` et la
liste des emplacements avec `sudo systemd-cryptenroll <disque>` (types `password`, `recovery`, `tpm2`).
**Règle de toute intervention à la main : ne retirer un emplacement (`--wipe-slot=<n>`) qu'après avoir
éprouvé une autre voie** : la phrase ou la clé de secours par
`sudo cryptsetup open --test-passphrase --key-slot <n> <disque>`, la puce par
`sudo cryptsetup open --test-passphrase --token-only --token-id <jeton> <disque>`.

| Message | Ce qu'on fait |
| --- | --- |
| « la racine n'est pas chiffrée par LUKS » | La partition n'était pas cochée au menu d'`archinstall` : refaire la phase 1 |
| « la racine est en LUKS1 » | Refaire la phase 1 avec `archinstall` 4.5 ou plus récent, qui pose LUKS2 |
| « aucune puce TPM2 détectée » | BIOS : Security → Security Chip activé ; `cat /sys/class/tpm/tpm0/tpm_version_major` doit afficher `2` |
| « tpm2-tss absent » | `make paquets` : il est dans `socle` |
| « KEYMAP absent de /etc/vconsole.conf » | `sudo localectl set-keymap uk`, puis relancer |
| « … existe : la puce serait liée à un état d'amorçage » | DuneI ne pose aucun de ces fichiers : `pacman -Qo <fichier>` dit qui l'a posé ; ne le déplacer qu'après l'avoir compris |
| « image unifiée (default_uki= …), /etc/kernel/cmdline ou UUID LUKS introuvable » | L'installation n'a pas d'images unifiées (« UKI "enabled" » au résumé d'`archinstall`) : refaire la phase 1 |
| « attention : le retour n'a pas abouti » | Relancer `make chiffrement` ; au redémarrage, choisir `arch-linux-avant-dunei` si l'entrée par défaut ne démarre pas |
| « plusieurs clés de secours » | Éprouver la clé de Bitwarden sur chaque emplacement de type `recovery` ; garder celui qu'elle ouvre, retirer l'autre |
| « C'est la seule voie d'accès : elle reste » | Ne pas redémarrer : le système ouvert reste utilisable. Revérifier la copie de Bitwarden ; à défaut, sauvegarder puis réinstaller |
| « puce introuvable après l'inscription » | La phrase d'origine reste : relancer `make chiffrement` |
| « Rien n'a été retiré. Si la puce n'a pas ouvert le disque… » (passage 3, réponse « non ») | D'abord écarter le verrouillage (« Verrouillage de la puce ») : une puce bloquée refuse même la bonne phrase, et la réinscrire ne ferait que recompter les échecs. Éprouver la puce par son jeton, puis redémarrer et regarder l'invite. Si « Please enter passphrase for disk root » revient, retirer l'emplacement de la puce (la phrase d'origine et la clé de secours restent) et relancer : le passage 2 la réinscrit |
| « la puce et ta phrase n'ont pas ouvert le disque » (passage 3) | Rien n'est retiré. D'abord écarter le verrouillage (« Verrouillage de la puce ») : une puce bloquée refuse même la bonne phrase, et la réinscrire ne ferait que recompter les échecs. Redémarrer, vérifier l'invite, relancer ; si la puce échoue encore, retirer son emplacement (la phrase d'origine et la clé de secours restent) et relancer : le passage 2 la réinscrit |
| « l'ancienne inscription (emplacement …) n'a pas été retirée » (`make phrase`) | Éprouver la nouvelle puce, puis `sudo systemd-cryptenroll --wipe-slot=<emplacement> <disque>` |
| « la clé de secours n'ouvre pas le disque » (passage 3 ou `make phrase`) | Rien n'est retiré. Revérifier la copie de Bitwarden et relancer : une faute de frappe est la cause la plus probable. Si la clé est perdue : « Remplacer la clé de secours », jamais en retirant l'ancienne d'abord |
| « vérification de la clé de secours interrompue ou en échec (code N) » | Rien n'est fait : Ctrl-C ou erreur de `cryptsetup`, pas une clé fausse. Relancer |
| « la puce est peut-être bloquée » (`make phrase`) | Relancer une fois au plus ; si la bonne phrase est encore refusée, « Verrouillage de la puce » |
| « métadonnées LUKS inattendues » | Message de la lecture de l'état, avant toute action : rien n'est modifié. Garder la sortie de `--etat` pour une session avec Claude |

**État `incoherent`.** La commande affiche l'état et s'arrête. Quatre causes possibles :

- **Deux puces, ou une puce non conforme** (liée à un état, ou sans phrase) : éprouver la bonne, retirer
  l'autre par son emplacement ; une puce non conforme se retire dès qu'une autre voie est éprouvée, et
  `make chiffrement` en réinscrit une conforme.
- **Une puce sans le fragment ou sans `rd.luks.name` dans `/etc/kernel/cmdline`** : réglages d'amorçage
  défaits à la main. **Ne pas redémarrer** avant de les rétablir : `sudo install -D -m 644
  ~/DuneI/chiffrement/10-dunei-chiffrement.conf /etc/mkinitcpio.conf.d/10-dunei-chiffrement.conf` ;
  `/etc/kernel/cmdline` (`sudoedit`) doit finir par `rd.luks.name=<UUID>=root rd.luks.options=<UUID>=tpm2-device=auto,discard
  root=/dev/mapper/root`, sans `cryptdevice=` (UUID lu par `sudo cryptsetup luksUUID <disque>`) ; puis
  `sudo mkinitcpio -P`.
- **Une puce sans la marque `/var/lib/dunei/chiffrement-puce`, la phrase d'origine encore là** : la marque a
  été effacée, et la preuve du second redémarrage manque. Redémarrer, constater l'invite « Please enter
  TPM2 PIN », puis `echo redemarre | sudo tee /var/lib/dunei/chiffrement-puce` et relancer : le
  passage 3 éprouve encore la puce avant tout retrait.
- **Aucune voie d'accès** : impossible sur un système démarré ; relire `--etat`.

#### Recette

- [x] Répétition complète en machine virtuelle, disque neuf (ISO `archlinux-2026.10.01`, systemd 262) :
  phase 1, phase 2, trois passages et deux redémarrages, puce remise à zéro puis ouverture par la clé de
  secours, mise à jour du noyau simulée sur `linux` et `linux-lts` — 2026-10-18
- [x] `make phrase` dans sa forme corrigée, en machine virtuelle : code 0, l'ancienne phrase refusée au
  démarrage, la nouvelle acceptée ; une clé de secours fausse refusée à l'étape 1 sans rien changer — 2026-10-18
- [x] Corrections de la relecture finale, en machine virtuelle : écran effacé avant la clé retapée (passage
  2), clé de secours retapée au passage 3, `make phrase` par la clé de secours sur une puce remise à zéro
  — fait le 2026-10-19 : `--unlock-tpm2-device=auto` montre l'invite du PIN avant d'échouer, systemd retire
  seul l'inscription morte ; seuil de la puce simulée : 3 échecs, 1000 s pour en oublier un
- [x] `caladan` : phase 1 avec `loadkeys uk` et la racine cochée ; LUKS2 relevé (`Version: 2`) — 2026-10-19
- [x] `caladan` : phase 2, Wi-Fi par `nmcli` avant `git clone` ; `ufw` actif, unités de `services.toml`
  actives, `~/.local/bin` dans le `PATH` — 2026-10-19 ; `gh auth login` n'avait pas posé l'identification de
  git, réparée par `gh auth setup-git` (voir les pièges de l'atelier)
- [x] `caladan`, avant `make chiffrement` : `sudo tpm2_getcap properties-variable` et `sudo tpm2_getcap
  properties-fixed` relevés (`tpm2-tools` posé le temps du relevé) : seuil `TPM2_PT_MAX_AUTH_FAIL`, délai
  `TPM2_PT_LOCKOUT_INTERVAL` (en secondes, affiché en hexadécimal), `lockoutAuthSet`, fabricant — relevé
  après le premier passage, sans effet sur la mesure : seuil `0x1F` (31), intervalle `0x258` (600 s),
  `TPM2_PT_LOCKOUT_RECOVERY` `0x15180` (24 h), `lockoutAuthSet` 1, fabricant « NTC » (Nuvoton) ; compteur à 0
- [x] `caladan` : `make chiffrement` jusqu'à `termine` ; clé de secours dans Bitwarden, retapée ; invites
  conformes à cette section — 2026-10-19 ; au second redémarrage, une première phrase refusée par la puce
  (« Bad password », erreur TPM `0x98e`), la seconde acceptée ; disque ouvert en 24 s
- [x] `caladan` : `systemctl --failed` relevé, dont « Early TPM SRK Setup » : aucune unité en échec — 2026-10-19
- [ ] `caladan` : mise à jour du noyau par `dunei-maj`, puis démarrage par la puce sans clé de secours —
  non éprouvé : aucun noyau à mettre à jour le jour de la recette ; couvert en machine virtuelle, se vérifie
  à la première mise à jour réelle (D76)
- [ ] `caladan` : `make phrase`, puis démarrage avec la nouvelle phrase — non éprouvé : aucune phrase à
  changer ; couvert en machine virtuelle, se vérifie au premier changement réel (D76)
- [x] `caladan` : bureau, atelier et paquets retrouvés ; session de Claude restaurée par l'atelier —
  2026-10-19 ; `paquets.py --dry-run` : rien à installer, l'excédent attendu d'`archinstall` seul

Non couvert : Secure Boot à ses propres clés (ajout possible plus tard, sans réinstaller, D53) ; l'habillage
de l'invite (L5-13) ; l'empreinte, qui ne déverrouillera jamais le disque (L2-37).

### Atelier de développement — L1-26

L'atelier qui construit DuneI (Claude Code, ses réglages, rtk, les plugins, la mémoire de Claude) se pose
par `make install` (D62 à D64). Le dépôt public porte la façon de le poser ; un dépôt **privé**,
`JuNeI23/dunei-atelier`, porte le contenu.

| Contenu | Dans `dunei-atelier` | Posé à |
| --- | --- | --- |
| Réglages globaux de Claude Code | `claude/settings.json` | lien `~/.claude/settings.json` |
| Instructions globales | `claude/CLAUDE.md`, `claude/RTK.md` | liens sous `~/.claude/` |
| Instructions globales et crochet rtk de Codex | `codex/AGENTS.md`, `codex/hooks.json` | liens sous `~/.codex/` |
| Instructions du dossier personnel | `maison/CLAUDE.md` | lien `~/CLAUDE.md` |
| Réglages de rtk | `rtk/config.toml` | lien `~/.config/rtk/config.toml` |
| Mémoire de Claude pour DuneI | `memoire/` | désignée par `autoMemoryDirectory` dans `.claude/settings.json` de DuneI |
| Identité git | `git/gitconfig` | inclus par `~/.gitconfig` (`[include] path`) |

Secrets, historique, sessions et caches ne quittent jamais la machine. Les liens donnent aux fichiers les
droits du clone (0644) au lieu de 0600 : aucun ne contient de secret.

**rtk** est épinglé dans `atelier.toml` (version, archive, somme de l'archive, somme du binaire, D63).
L'archive est téléchargée dans `~/.cache/dunei/` pendant l'inspection, `--dry-run` compris, et une somme
fausse refuse tout `make install`. Monter de version : changer les quatre valeurs d'`atelier.toml`, sommes
relevées sur la publication GitHub, puis `make install`.

**Codex** vient du paquet `openai-codex` du dépôt `extra`, déclaré dans le groupe `outils` de `paquets.toml`, et
se met à jour avec le système (D119). La connexion reste un geste de JuneI : `codex login`, qui écrit
`~/.codex/auth.json` hors de l'atelier. `~/.codex/config.toml` n'est pas relié, car Codex y note les dossiers
auxquels il accorde sa confiance ; il garde donc ses réglages par défaut. Le crochet `rtk hook codex` doit être approuvé
une fois dans Codex, avec `/hooks` : sans cela, Codex ne l'exécute pas et ses sorties ne sont pas condensées.

**glab**, le client GitLab en ligne de commande, vient du paquet `glab` du dépôt `extra`, déclaré dans le groupe
`outils` de `paquets.toml` ; JuneI s'en sert pour un projet professionnel hébergé sur GitLab. La connexion reste son
geste : `glab auth login`, qui écrit ses jetons dans `~/.config/glab-cli/`, hors de l'atelier et hors du dépôt.

**Ce que fait la destination `atelier`.**

- `gh` non connecté, compte sans accès, clone en échec, ou `~/dunei-atelier` qui existe sans être un dépôt
  git : l'atelier est sauté avec une note qui dit quoi faire, le reste de `make install` continue. Un
  `~/dunei-atelier` qui n'est pas un dépôt git se **déplace** (par exemple en `~/dunei-atelier.avant-dunei`),
  ne se supprime pas : il peut contenir la mémoire.
- Clone absent : `gh repo clone`. Un fichier déjà présent à la place d'un lien (fichier par défaut posé par
  un outil) est gardé sous `<nom>.avant-dunei`, puis lié.
- Clone présent et lien devenu fichier : le fichier est repris dans le clone, puis le lien est remis ; une
  modification non validée du clone est d'abord mise de côté. La différence se lit dans
  `git -C ~/dunei-atelier status`.
- Plugins : ceux de `enabledPlugins`, après déclaration de leur marché (`extraKnownMarketplaces`) ; un échec
  devient une note.
- Serveurs de langage : `pyright-lsp` donne à Claude l'outil LSP sur le Python de DuneI (définition,
  références, type) ; son binaire, `pyright`, vient de `paquets.toml`. Les diagnostics de pyright arrivent
  dans le contexte après chaque édition. Le QML, le Lua, le shell et le TOML n'en ont pas (D164).
- `~/.gitconfig` : l'inclusion de `git/gitconfig` est ajoutée si elle manque ; les lignes de `gh` restent.

**Changements non envoyés.** `make install` et `dunei-maj` finissent par le relevé de
`python3 atelier.py --etat` : fichiers modifiés, commits non envoyés, lien devenu fichier. Claude valide et
envoie lui-même chaque changement de l'atelier (règle écrite dans `claude/CLAUDE.md` de l'atelier, D64).

**Constats de recette (2026-10-17).**

- Claude Code écrit **à travers** le lien de `settings.json` (`/config` testé sur `caladan`), mais réordonne
  ses clés à son premier lancement et à l'installation d'un plugin. Après une installation neuve, le
  relevé signale donc `claude/settings.json` : valider cette réécriture une fois, sans changement de
  contenu.
- `claude-plugins-official` n'est connu de Claude Code qu'après son premier lancement interactif : sa
  déclaration dans `extraKnownMarketplaces` permet de poser les plugins avant.
- `gh auth login` lance un navigateur et attend qu'il se ferme avant de vérifier le code : valider le code
  sur une autre machine, puis fermer ce navigateur.
- Si `gh auth login` n'a rien écrit dans `~/.gitconfig` (identification de git refusée ou sautée), le
  clone et `gh` fonctionnent, mais `git push` échoue (« could not read Username »). `gh auth setup-git` répare
  (relevé à la réinstallation de `caladan`, le 2026-10-19).
- Sans la permission `workflow`, GitHub refuse tout push qui crée ou modifie un fichier de
  `.github/workflows/` (« refusing to allow an OAuth App to create or update workflow »). `gh auth login`
  ne la demande pas d'office, d'où `-s workflow` ; sur un jeton déjà posé, `gh auth refresh -h github.com
  -s workflow` l'ajoute (relevé le 2026-10-19, L1-21).
- Le premier miroir de la liste d'`archinstall` peut avoir été retiré : `pacman -Syu` affiche alors une
  erreur 404 par dépôt puis passe au suivant (D75). `make install` remplace désormais cette liste par celle de
  `reflector` (L2-39, D378) ; avant lui, mettre la ligne en commentaire dans `/etc/pacman.d/mirrorlist`.
- La première session de Claude Code dans `~/DuneI` demande la confiance accordée au dossier : sans elle,
  `autoMemoryDirectory` n'est pas lu.

### Éditeur de développement — L3-23

Le groupe `outils` déclare `code` (Code - OSS, dépôt Arch `extra`). Après `make paquets`,
`pacman -Q code` confirme la pose et `code /chemin/du/projet` ouvre le dossier dans l’éditeur.

Pour un projet web, suivre les versions et les commandes de son dépôt. Pour le projet de recette, le Dockerfile
en vigueur lors de la recette utilise Node 22 et npm 12.0.2. Avec ces versions disponibles dans le
terminal du projet, `npm ci` installe les dépendances verrouillées et génère le client Prisma.
`npm run dev -- --hostname 127.0.0.1` démarre le serveur local. La recette sur Caladan a utilisé
un runtime temporaire et a obtenu une réponse HTTP 307 sur la racine.

Code - OSS dispose de la navigation TypeScript, recette validée à l'écran par JuneI le 27 décembre 2026 : le survol
d'un import affiche son type, `Ctrl + clic` ou `F12` ouvre sa définition. Si nécessaire, utiliser **TypeScript: Select
TypeScript Version** pour sélectionner la version du projet. Les recommandations d’extensions
et les réglages propres à chaque projet sont dans son dossier `.vscode`.

### Machine virtuelle de recette

`setup/vm.sh` lance une machine QEMU/KVM avec micrologiciel UEFI (OVMF, sans Secure Boot) et puce TPM2
simulée par `swtpm` ; `qemu-desktop`, `edk2-ovmf` et `swtpm` sont dans le groupe `outils`. Son état (disque
de 40 Go, variables UEFI, état du TPM) vit dans `~/.cache/dunei-vm`, jamais dans le dépôt.

    setup/vm.sh ~/.cache/dunei-vm/archlinux-<date>-x86_64.iso   # premier démarrage, sur l'ISO
    setup/vm.sh                                                  # ensuite, sur le disque

L'ISO reste branchée après la phase 1 : on ferme la fenêtre et on relance `setup/vm.sh` sans argument. Le
script refuse de démarrer sans KVM, QEMU, `swtpm` ou OVMF, en nommant le paquet à installer, et arrête un
`swtpm` resté d'une exécution précédente. La feature de chiffrement y répète la procédure avant de toucher
`caladan`.

**Piloter la recette (D65).** `setup/vm.sh` ouvre le canal de contrôle QMP `~/.cache/dunei-vm/qmp.sock`.
Claude y envoie des touches (`send-key`, codes de touches physiques : la disposition de l'invité compte) et
lit l'écran en capturant la fenêtre QEMU avec grim. La capture native (`screendump`) ne fonctionne qu'en
console : en session graphique, l'affichage accéléré répond « no surface ». Pour taper soi-même dans la
machine virtuelle, Ctrl + Alt + G capture le clavier, raccourcis à `SUPER` compris ; sans capture, ils vont à
l'Hyprland de `caladan` (`SUPER + C` y ferme la fenêtre QEMU). La machine virtuelle n'ayant pas de fichier
machine, son clavier est américain ; `hyprctl eval 'hl.config({input={kb_layout=[[gb]]}})'` le passe en
britannique pour la session (point ouvert du backlog).

Quand l'écran de `caladan` se verrouille, grim ne capture plus que le verrou. La répétition du chiffrement
(2026-10-18) a donc lancé la machine sans fenêtre, par une copie de `setup/vm.sh` qui ne change que
l'affichage (`-display egl-headless,rendernode=/dev/dri/renderD128 -vnc 127.0.0.1:5`), l'écran se lisant
par VNC local ; dans ce mode, QEMU finit par une erreur de segmentation à chaque extinction de l'invité,
sans conséquence.

### Mises à jour — L1-05

**Une commande : `dunei-maj`** (D57). Elle affiche les actualités Arch non lues (`sudo informant read`),
lance `sudo pacman -Syu`, liste les `.pacnew` et `.pacsave` par `pacdiff -o` sans rien fusionner (la fusion
se fait par `sudo pacdiff`), puis écrit « Noyau mis à jour : redémarre. » si le noyau en cours n'a plus ses
modules. Une étape qui échoue arrête le script avec son code. Aucune mise à jour ne se fait sans
surveillance.

**Le préchargement.** `dunei-precharge.timer`, posé et activé par `make install`, lance chaque jour
`dunei-precharge.service`, avec un délai aléatoire d'une heure au plus, et rattrape au démarrage suivant un
jour manqué. Le service lance `checkupdates -d` à priorité minimale : les mises à jour sont calculées sur une
base temporaire et téléchargées dans le cache de `pacman`, sans toucher à la base du système. `dunei-maj`
installe ensuite depuis le cache : 16 s, sur `caladan`, pour la mise à jour qui apportait le noyau 7.2.10. `checkupdates`
exige `fakeroot`, déclaré dans `socle`.

**Abstention sur connexion mesurée.** Le service ne se lance pas si NetworkManager déclare la connexion
mesurée ou probablement mesurée (le partage de connexion du téléphone de JuneI l'est, par estimation de
NetworkManager) ; le journal dit
alors « Skipped due to 'exec-condition' ». Pour l'essayer : `nmcli connection modify <connexion>
connection.metered yes`, puis retour à `unknown`.

**Le cache.** La règle `pacman` `dunei-cache.hook` lance, après chaque transaction, `paccache -rk3` puis
`paccache -ruk0` : trois versions de chaque paquet installé, aucune d'un paquet retiré. C'est, avec
`linux-lts`, le retour arrière après une mauvaise mise à jour (D54). Au premier passage sur `caladan`, le
cache est passé de 2,5 Go à 2,3 Go.

**Le réveil (D377).** Le service attend une connexion active deux minutes au plus (`nm-online`), avant de
juger si elle est mesurée : rattrapé à la sortie de veille, il partait autrefois avant le retour du Wi-Fi et
échouait presque chaque jour. Un échec se relance à délais croissants, d'une minute à trente, six fois au plus
en deux heures. Sa base de synchronisation vit dans `/var/lib/dunei/checkup-db` et survit au redémarrage.

**L'avis dans la barre (L2-38, D376).** Après chaque préchargement réussi et chaque transaction `pacman`
(règle `dunei-maj-etat.hook`), `/usr/local/lib/dunei/dunei-maj-etat` écrit `/var/lib/dunei/maj.json` : les
paquets en attente et la date de la dernière mise à jour complète réussie. La coque le surveille et montre un
paquet à pastille avant la cloche dès qu'un paquet sensible attend, ou après quatre jours sans mise à jour
complète ; un clic ouvre `dunei-maj --attendre` dans un terminal flottant centré, qui attend Entrée à la fin.
Le délai, les motifs sensibles et la taille du terminal sont dans la section `[maj]` de `tokens.toml`.

**Bloquer un paquet cassé.** Le 26 décembre 2026, `linux-firmware-atheros` 20261224-1 a coupé la carte Wi-Fi de `caladan` (Qualcomm
QCNFA765, pilote `ath11k_pci`). JuneI est revenu à la 20261124-1 par `sudo pacman -U` sur le fichier du cache. Pour qu'aucune mise à jour ne le
repose, le nom du paquet s'inscrit à la main dans `/etc/pacman.conf`, propre à la machine : `IgnorePkg = linux-firmware-atheros`. `pacman`
bloque un nom et non une version : à la parution d'une version suivante, retirer la ligne, puis mettre à jour en gardant l'ancien fichier sous la
main. `pacman -Qu` montre le paquet avec la mention `[ignored]`.

**Les miroirs (L2-39, D378).** `reflector.timer`, activé par `make install`, réécrit chaque semaine
`/etc/pacman.d/mirrorlist` d'après l'état des miroirs publié par archlinux.org (environ 0,5 Mo, sans mesure de
débit) : dix miroirs HTTPS de France, d'Allemagne et de Suisse, complets et synchronisés depuis moins de douze
heures, rangés au score. La configuration est `/etc/xdg/reflector/reflector.conf` ; le complément
`reflector.service.d/10-dunei.conf` reprend l'attente du réseau, l'abstention sur connexion mesurée et les
relances du préchargement, ses deux conditions tournant hors du bac à sable du service. Le minuteur est rattrapé
au démarrage et décalé au hasard de douze heures au plus. Tant que la liste ne porte pas l'en-tête « generated by
Reflector », `make install` lance un premier tri sans l'attendre : sur `caladan`, le 17 décembre 2026, il a
remplacé les 89 miroirs alphabétiques d'`archinstall` en une seconde. Si l'état est injoignable ou qu'aucun miroir
ne passe les filtres, `reflector` échoue sans toucher la liste. La règle `dunei-miroirs.hook` supprime le
`mirrorlist.pacnew` qu'une mise à jour de `pacman-mirrorlist` laisserait, il n'y a rien à fusionner ; tant que
`reflector` n'a jamais réussi, elle le garde, puisqu'il est alors la liste la plus fraîche. Pour
retrier à la main : `sudo systemctl start reflector.service`.

Pour vérifier : `systemctl list-timers dunei-precharge.timer reflector.timer`, `journalctl -u dunei-precharge`,
`journalctl -u reflector`, `head /etc/pacman.d/mirrorlist`,
`du -sh /var/cache/pacman/pkg`, `cat /var/lib/dunei/maj.json`.

### Pare-feu

`ufw` est dans `socle` (D60), et `make install` l'allume (D66) : `ufw.service` figure dans `services.toml`,
et la destination `socle` lance `sudo ufw --force enable` tant que `/etc/ufw/ufw.conf` ne porte pas
`ENABLED=yes`. Règles d'origine, relevées à la recette par `sudo ufw status verbose` : entrant refusé,
sortant permis, routage désactivé, journalisation basse, aucune règle ; relevé identique sur une
installation neuve en machine virtuelle, le 2026-10-18 (« Status: active »). Rien n'est versionné tant
qu'aucune règle ne s'ajoute.

### Annexe — installation manuelle, si `archinstall` fait défaut

Équivalent de la phase 1, **non exercé** : à relire contre le guide d'installation d'Arch du jour avant
usage. Le disque `/dev/nvme0n1` est un exemple (`lsblk` pour le vérifier) ; il est entièrement effacé.

    loadkeys uk
    sgdisk --zap-all /dev/nvme0n1
    sgdisk -n1:0:+1G -t1:ef00 -c1:ESP -n2:0:0 -t2:8309 -c2:racine /dev/nvme0n1
    mkfs.fat -F32 /dev/nvme0n1p1
    cryptsetup luksFormat --type luks2 /dev/nvme0n1p2
    cryptsetup open /dev/nvme0n1p2 racine
    mkfs.ext4 /dev/mapper/racine
    mount /dev/mapper/racine /mnt
    mount --mkdir /dev/nvme0n1p1 /mnt/boot
    pacstrap -K /mnt base linux linux-lts linux-firmware mkinitcpio amd-ucode sudo vim \
        networkmanager zram-generator git make python
    genfstab -U /mnt >> /mnt/etc/fstab
    arch-chroot /mnt

Dans le système installé (`amd-ucode` ou `intel-ucode` selon le processeur) :

    ln -sf /usr/share/zoneinfo/Europe/Paris /etc/localtime && hwclock --systohc
    echo 'en_US.UTF-8 UTF-8' >> /etc/locale.gen && locale-gen
    echo 'LANG=en_US.UTF-8' > /etc/locale.conf
    echo 'KEYMAP=uk' > /etc/vconsole.conf
    echo '<nom-d-hôte>' > /etc/hostname
    printf '[zram0]\n' > /etc/systemd/zram-generator.conf

- `/etc/mkinitcpio.conf` : ajouter `encrypt` entre `block` et `filesystems` dans `HOOKS`, après `keyboard`
  et `keymap`, pour que la phrase de passe se tape en `uk` ;
- `/etc/kernel/cmdline` :
  `cryptdevice=UUID=<UUID de /dev/nvme0n1p2>:racine root=/dev/mapper/racine rw` (UUID lu par
  `blkid -s UUID -o value /dev/nvme0n1p2`) ;
- `/etc/mkinitcpio.d/linux.preset` et `linux-lts.preset` : décommenter `default_uki`, chemin sous
  `/boot/EFI/Linux/`, et commenter `default_image`.

Puis :

    mkinitcpio -P
    bootctl install
    useradd -m -G wheel <utilisateur> && passwd <utilisateur>
    EDITOR=vim visudo                  # décommenter la ligne %wheel ALL=(ALL:ALL) ALL
    systemctl enable NetworkManager systemd-timesyncd

systemd-boot trouve seul les images unifiées de `/boot/EFI/Linux/`. On sort du `chroot`, on redémarre, et
la phase 2 reprend telle quelle.

## Graphique, énergie, veille et entrée

### Graphique — L1-06

**Les pilotes se choisissent d'après le matériel détecté, jamais d'après le nom de la machine** (D58).
`make paquets` lit le fabricant du processeur dans `/proc/cpuinfo` et celui de chaque carte graphique dans
`/sys/class/drm/card*/device/vendor`, puis ajoute la liste `materiel.*` correspondante de `paquets.toml` :

| Détecté | Identifiant | Paquets |
| --- | --- | --- |
| Processeur AMD | `AuthenticAMD` | `amd-ucode` |
| Processeur Intel | `GenuineIntel` | `intel-ucode` |
| Carte AMD | `0x1002` | `vulkan-radeon` |
| Carte Intel | `0x8086` | `vulkan-intel`, `intel-media-driver` |
| Carte NVIDIA | `0x10de` | aucun : avertissement, aucun pilote n'est décidé |
| Carte inconnue (machine virtuelle) | autre | rien |

`mesa` est dans `session` : Hyprland en a besoin sur tout matériel. `libva-mesa-driver` est fourni par
`mesa` lui-même. Les pilotes X (`xf86-video-*`) ne sont installés nulle part : Wayland et XWayland n'en ont
pas besoin. Une machine à deux cartes reçoit les deux listes. Ce qui ne se détecte pas va dans la section
`machines.<nom-d-hôte>`, facultative (pour `caladan` : `sof-firmware`, `alsa-utils`, `fprintd`).

Sur `caladan` (Ryzen, Radeon intégré), la détection retient le processeur AMD et la carte AMD. Les pilotes Intel,
`nouveau` et X ont été retirés le 2026-10-16 ; la session est inchangée, le son de Firefox sort sans
`gst-plugin-pipewire` ni `pipewire-alsa`, et une fenêtre XWayland reste légèrement floue à l'échelle 1,25,
comme D25 l'accepte. `libvpl` reste installé en dépendance, `ffmpeg` le requiert. Les listes Intel ne sont
prouvées sur aucun matériel réel ; la détection l'est par les tests unitaires.

### Réseau — L1-07

```
wireless-regdb iw
```

NetworkManager est acquis, avec `wpa_supplicant` comme moteur Wi-Fi : c'est lui que l'indicateur réseau
du lot 2 (L2-11) interrogera sur D-Bus. Le moteur `iwd` a été écarté : NetworkManager le déclare
expérimental, et il faudrait convertir les réseaux enregistrés pour un gain de vitesse de connexion
marginal. NetworkManager écrit lui-même `/etc/resolv.conf`, sans service intermédiaire. `nm-applet`
démarre par l'autostart XDG ; sans barre, il ne montre que ses notifications. Son sort se décide à L2-11.

`wireless-regdb` (22 Ko) apporte la base réglementaire que le noyau charge au démarrage : sans elle, il
journalise `failed to load regulatory.db` et applique le domaine « monde » (`00`), le plus restrictif.
Sur `caladan`, l'effet est nul : la carte Qualcomm (`ath11k`) est *self-managed*, son micrologiciel fixe
lui-même le pays (FR, règles ETSI, bande 6 GHz comprise). Le paquet sert les machines dont la carte suit
le noyau. Aucun pays n'est écrit dans `/etc/conf.d/wireless-regdom` : le noyau prend celui qu'annonce le
point d'accès, ce qui reste juste en voyage (D40). `iw` sert aux relevés : `iw reg get`, `iw dev`.

**Vérification du 2026-10-15** : après un redémarrage, la base est chargée, sans erreur ; connexion
automatique 12 s après le démarrage du noyau ; puissance d'émission inchangée (17 dBm). Radio coupée
puis rallumée par `nmcli radio wifi`, reconnexion au même réseau en 8,6 s, connectivité complète. La
touche mode avion (F8) agit sans aucun raccourci : le noyau bloque la radio, NetworkManager le voit et
reconnecte au déblocage.

### Audio — L1-08

```
alsa-utils
```

PipeWire et WirePlumber sont acquis : le son sort, et WirePlumber garde volumes, sourdines et sortie
choisie dans `~/.local/state/wireplumber/`. `alsa-utils` (2,5 Mo, dépendances déjà présentes) apporte
`alsactl`, qui s'active seul à l'installation, sans `systemctl enable` : à l'apparition de chaque carte,
la règle udev `90-alsa-restore.rules` lance `alsactl restore`, qui exécute l'initialisation du profil
UCM et restaure l'état des mélangeurs matériels ; `alsa-restore.service`, tiré par `sound.target`, le
sauvegarde à l'extinction dans `/var/lib/alsa/asound.state`. Le paquet apporte aussi `amixer`, `arecord`
et `speaker-test`, qui servent aux relevés (D38).

**La diode du micro dépend de ce paquet.** Pour un micro numérique ACP sur un codec HDA, le profil UCM
d'`alsa-ucm-conf` (`HDA/HDA.conf`, `HDA/HiFi-acp.conf`) crée, à son initialisation, un interrupteur
virtuel, `Mic ACP LED Capture Switch`, y rattache la diode, l'en détache du `Capture Switch` analogique,
et le déclare comme interrupteur de sourdine du micro numérique. WirePlumber le bascule alors à chaque
sourdine, d'où qu'elle vienne : F4, une application, un futur indicateur. La règle udev prévoit ce cas
nommément : quand le micro numérique `acp6x` apparaît, elle relance `alsactl` sur la carte HDA. Sans
`alsa-utils`, cette initialisation ne s'exécute pas, et la diode reste attachée à l'interrupteur
analogique, que personne ne touche. F4 garde donc `wpctl` seul, et DuneI n'ajoute aucun code.

**Vérification du 2026-10-15** : après un redémarrage, la diode suit `wpctl` seul, sans délai ; micro
rétabli, enregistrement de quatre secondes à 23 % de niveau moyen (crête à 100 %, voix saturée par
moments) ; micro coupé, silence total ; haut-parleurs gauche et droit justes ; la diode du son suit la
sourdine.

### Énergie — L1-09

```
hypridle hyprlock upower brightnessctl
```

`power-profiles-daemon` et non un gestionnaire d'économie classique. La raison est architecturale : **il expose les profils sur D-Bus, donc c'est à lui que parlera l'indicateur d'énergie du lot 2** (L2-13). Un outil qui ne s'adresse qu'en ligne de commande obligerait à écrire une interface contre des fichiers, ce qui est fragile et laid. Les deux ne s'installent pas ensemble : ils se disputent le contrôle. `upower` et `brightnessctl` sont déjà présents sur `caladan`, mais ils sont nécessaires à l'échelle (sans UPower, `dunei-sur-batterie` répond « batterie »).

`hypridle` 0.1.8-2 et `hyprlock` 0.9.6-3, dépôt officiel, installés par `sudo pacman -S --needed hypridle hyprlock` (D41, D42). `hypridle` joue l'échelle d'inactivité ; `hyprlock` est le verrouilleur, auquel L2-22 a donné son spectacle : voir « Le verrouillage (L2-22) » plus bas.

**La source : `energie.toml`.** Comme `motion.toml`, un fichier à la racine du dépôt donne les délais, en secondes depuis le début de l'inactivité. `make energie` (aussi appelée par `make check` et `make install`) lance `generate_energie.py`, qui vérifie les délais, puis écrit `generated/hypridle.conf`, où chaque palier existe une fois par alimentation. Depuis L2-13 (version 0.2.0 de la source), la section `[alerte]` porte aussi les seuils d'alerte de la batterie, `faible = 20` et `critique = 5`, en pourcentage, entiers de 1 à 99, le critique strictement sous le faible ; ils partent dans `generated/energie.json`, lu par la coque. Changer un seuil demande `make install`, puis un redémarrage de la coque (`systemctl --user restart dunei-coque`). Pour éprouver l'alerte sans vider la batterie, on relève temporairement les seuils au-dessus du pourcentage courant, on installe et on redémarre la coque : l'alerte part au démarrage ; on rétablit ensuite 20 et 5. Une source fautive est refusée avec le nom du palier en cause : délais entiers et strictement positifs, ordre strict, un palier présent exige ceux qui le précèdent (aucune veille sans verrouillage), niveau d'atténuation entre 1 et 100. `hypridle.conf` est copié sous `~/.config/hypr/hypridle.conf`, où `hypridle` le cherche.

**L'échelle** (D43). Une alimentation absente veut dire « jamais » ; les paliers se retentent toutes les 5 s, si bien que brancher ou débrancher le secteur pendant l'inactivité change d'échelle dans les 5 s.

| Palier | Effet | Batterie | Secteur |
| --- | --- | --- | --- |
| Atténuation | Écran à 10 %, clavier éteint ; rétablis au premier geste, sans mot de passe | 150 s | 300 s |
| Verrouillage | `loginctl lock-session` | 300 s | 600 s |
| Écran éteint | Écran éteint, rallumé au premier geste | 330 s | 630 s |
| Veille | `systemctl suspend`, après verrouillage | 900 s | jamais |

Une vidéo en lecture plein écran suspend l'échelle : Firefox demande le blocage par D-Bus, `hypridle` le compte et le relâche à chaque pause. `inhibit_sleep = 3` fait attendre la veille que la session soit verrouillée, quelle qu'en soit l'origine (échelle, couvercle, bouton marche).

**Les scripts** (`config/hypr/scripts/`, liés sous `~/.config/hypr/scripts/`).

- `dunei-sur-batterie` : code de sortie 0 sur batterie, 1 sur secteur, d'après `OnBattery` d'UPower. UPower injoignable : réponse « batterie », pour verrouiller et dormir plus tôt plutôt que vider la machine.
- `dunei-attenuer [--restaurer]` : enregistre les luminosités de l'écran et du clavier dans `$XDG_RUNTIME_DIR/dunei/`, atténue l'écran, éteint le clavier (repéré par `*::kbd_backlight` ; une machine sans rétroéclairage passe sans erreur) ; `--restaurer` les rétablit. Il ne sauvegarde jamais une valeur déjà atténuée.

**`hypridle` silencieux** (D43). Une surcharge d'unité, `config/systemd/user/hypridle.service.d/10-dunei.conf`, copiée par `make install` sous `~/.config/systemd/user/`, lance `hypridle --quiet` ; `make install` lance `systemctl --user daemon-reload` puis redémarre le service quand elle change. Pour déboguer : arrêter le service (`systemctl --user stop hypridle.service`) et lancer `hypridle -v` à la main. `make install` refuse aussi de déployer sans `hyprlock` et démarre `hypridle` s'il est activé mais arrêté.

**Dépendance à uwsm.** `hypridle` (L1-09) exige `graphical-session.target` et l'environnement de Hyprland exporté au gestionnaire utilisateur (uwsm) ; sans eux, il ne démarre plus et la veille n'est plus précédée du verrouillage. À relire en premier à L1-10.

**Rétroéclairage du clavier pendant la veille.** Le pilote `thinkpad_acpi` l'éteint à la mise en veille (`kbdlight_suspend`, `led_classdev_suspend`) ; constat visuel à l'écran en attente.

**`hyprlock.conf`, repli** (D41, D236). Configuration minimale, liée sous `~/.config/hypr/` : curseur masqué, saisie vide ignorée, fond uni, champ de saisie, empreinte activée (D248, L2-37). Aucun choix esthétique : ses couleurs sont figées et ne suivent pas le thème. Depuis L2-22, ce n'est plus la configuration normale mais le repli du lanceur, statique et sans image, quand la coque est absente, muette ou n'a pas pris le verrou à l'échéance, et à l'ouverture de session, le temps que la coque prenne le relais. `SUPER + L` lance `loginctl lock-session` ; `energie.toml` est le seul endroit qui nomme le verrouilleur (`verrouilleur`, désormais `dunei-verrou`, nommé par son chemin complet `"${XDG_CONFIG_HOME:-$HOME/.config}/hypr/scripts/dunei-verrou"`, car les scripts de Hyprland ne sont pas dans le PATH). `misc.allow_session_lock_restore` est vrai : un `hyprlock` planté se relance depuis un autre terminal, avec authentification.

**Le verrouillage (L2-22, D236 à D239).** La coque est le verrouilleur : `WlSessionLock` et `PamContext` de Quickshell, dans `coque/Verrou/`, un seul dessinateur de la chute à la remontée. `SUPER + L`, le menu de déconnexion, le lanceur et l'échelle d'inactivité passent par `loginctl lock-session`, qui appelle `dunei-verrou` (clé `verrouilleur` de `energie.toml`). Ce lanceur, un script POSIX de `config/hypr/scripts/`, lié sous `~/.config/hypr/scripts/` et non dans `~/.local/bin`, est nommé par son chemin complet : `hypridle` (`lock_cmd`) et `dunei-verrou-initial` l'exécutent par `sh -c`, qui développe `${XDG_CONFIG_HOME:-$HOME/.config}`, comme pour `dunei-attenuer` ; un nom nu rendait 127, sans verrou. Il ne dessine plus rien : il se place dans sa propre unité transitoire (`systemd-run --user`), pour qu'un redémarrage d'`hypridle` ne le tue pas, demande à la coque de faire tomber le bloc sous un numéro d'ordre, puis surveille le verrou. La coque pose le bloc, prend le verrou derrière lui et joue l'apparition dans sa propre surface. Si la session n'est pas tenue 1,5 s après l'appel, ou si la coque est absente ou muette, il lance `hyprlock` avec le repli. La seule vérité du verrou est `hyprctl -j locked`. La variante `dunei-verrou --sec` (clé `verrouilleur_initial`, verrou de l'ouverture de session) et la mise en veille posent le verrou sans chute ni apparition. **Police de l'horloge (D239) :** Fraunces, variable, livrée dans `polices/` avec sa licence OFL ; `make install` la copie dans `~/.local/share/fonts/dunei/` (ou `$XDG_DATA_HOME/fonts/dunei/`) et rafraîchit le cache par `fc-cache` ; `fc-list | grep Fraunces` doit la nommer. Le paquet AUR `otf-fraunces` n'est pas utilisé : il n'est pas variable. Sans la police, l'horloge retombe sur la police du système.

**Reprise et relais** (D237). `dunei-coque.service` est en `Restart=always` : une coque qui plante ou quitte sous le verrou revient, repose son bloc et reprend le verrou (`misc.allow_session_lock_restore`, vrai). Si elle n'est pas revenue 3 s après sa disparition, le lanceur pose un petit rideau (`coque/Rideau/`, lancé par `qs -p`, un calque opaque par écran) puis lance `hyprlock`, et retire le rideau une fois `hyprlock` au verrou. Quand `hyprlock` tient le verrou (secours, ouverture de session) et que la coque tient le sien, le lanceur termine `hyprlock` par `SIGTERM`, jamais par `SIGUSR1`, qui déverrouillerait toute la session. Un `hyprlock` qui a supplanté la coque est reconnu et la coque est relancée.

**Pile PAM.** La coque vérifie le mot de passe sur `/etc/pam.d/hyprlock` : même politique et même `faillock` que le secours, rien de plus à installer (D238). Une vérification sans réponse au bout de 10 s est abandonnée (« Vérification impossible »).

**Limite connue.** Si la coque plante pendant la chute, avant qu'aucun verrou ne soit tenu, aucun écran mort ne couvre la session : elle se voit 8 à 13 images, jusqu'à la première image de `hyprlock`, lancé aussitôt. La fenêtre dure une centaine de millisecondes ; elle ne se produit que sur un plantage de la coque, et un rideau n'y changerait rien (D236).

**Rechargement à chaud et `make install` pendant un verrou.** Tant que la coque tient le verrou, la surveillance des fichiers de Quickshell (`watchFiles`) est coupée : un rechargement rendrait le verrou. Un `make install` lancé pendant un verrou ne s'applique donc qu'au changement de fichier suivant (ou au redémarrage de la coque) ; les changements faits entre-temps ne sont pas rejoués à la fin du verrou (D237).

**Dépendances.** `pgrep`, du paquet `procps-ng` (déjà présent sur Arch par `base`), sert à chercher le lanceur et `hyprlock` ; `hyprctl`, `systemd-run`, `busctl` et `qs` (Quickshell) sont déjà requis. **`make install` est à lancer avant la recette** : il dépose le lanceur, bascule `energie.toml` sur `dunei-verrou`, redéploie l'unité de la coque (`Restart=always`) et les jetons dont le repli dépend ; la coque doit ensuite être redémarrée (`qs` neuf : un module de coque ou une icône neufs ne se rechargent pas à chaud). Le dossier `~/.local/state/dunei/verrou/` et les images produites pour `hyprlock` n'existent plus (D236).

**Fichier système et déploiement** (D45). `systeme/etc/systemd/logind.conf.d/10-dunei.conf` reproduit l'arborescence de `/etc` et porte la marque DuneI. `make install` le compare à `/etc/systemd/logind.conf.d/10-dunei.conf` : identique, rien ; absent ou différent, copie par `sudo install -m 644` puis `systemctl reload systemd-logind` ; présent sans marque, refus. `sudo` n'est demandé que si une copie est prévue. Ordre des destinations : `hypr`, `fontconfig`, `services`, `systeme` ; `hypridle.service` est activé puis redémarré quand sa configuration change, avant tout `sudo`.

**Couvercle et bouton marche** (D44). logind décide de la veille, Hyprland n'affiche que l'écran.

| Événement | Qui agit | Effet |
| --- | --- | --- |
| Couvercle fermé, sans écran externe | logind (`HandleLidSwitch`, `HandleLidSwitchExternalPower` : `suspend`) | Verrouillage, puis veille |
| Couvercle fermé, écran externe actif | logind ignore (`HandleLidSwitchDocked=ignore`) ; `config/hypr/modules/couvercle.lua` | Écran interne désactivé, pas de veille ; à la réouverture, la règle machine le rétablit |
| Bouton marche, appui court | logind (`HandlePowerKey=ignore`) | Aucun ; il réveille seulement la machine (D409) |
| Bouton marche, appui long | Micrologiciel | Arrêt forcé, inchangé |
| Batterie à 5 % | — | Rien au lot 1 ; notification avec L2-13 |
| Batterie à 2 % | UPower | Extinction, inchangée |

`couvercle.lua` lit l'état du couvercle auprès de logind (`LidClosed`) ; limite connue : à la réouverture, les bureaux ne reviennent pas d'eux-mêmes sur l'écran interne.

**Piège consigné (2026-10-15).** Toute valeur inconnue de `hl.dsp.dpms({ action = ... })` fait basculer l'écran : Hyprland 0.56.2 passe par `parseToggleStr`, et une sonde `action = "zzz"` a éteint l'écran. Ne jamais sonder la session réelle avec un répartiteur ; lire le code source.

**Bouton marche sans effet** (D409, 2026-12-22). Le lecteur d'empreinte est logé dans le bouton : poser le doigt pouvait l'enfoncer, et la machine se rendormait. logind l'ignore (`HandlePowerKey=ignore`) et Hyprland ne le lie plus. La garde de D99 et le double appui de D106 sont retirés ; `make install` désactive et supprime `dunei-bouton-marche.service`. L'ancienne unité système n'est plus tirée par rien et s'efface une fois à la main sur une machine déjà installée :

```
sudo rm -f /etc/systemd/system/dunei-garde-reveil.service && sudo systemctl daemon-reload
```

**Lecteur d'empreinte au réveil** (D411, 2026-12-22). Une lecture en cours à l'entrée en veille laisse fprintd bloqué. `systeme/etc/systemd/system/dunei-empreinte-reveil.service`, tiré par `sleep.target.d/10-dunei.conf`, arrête `fprintd.service` à chaque réveil. `dunei-reveil`, lancé par `hypridle` (`after_sleep_cmd`), rallume l'écran, attend la fin de cet arrêt, puis demande à la coque une lecture neuve (IPC `verrou reveil`, D460). Au démarrage, `dunei-verrou-initial` éveille fprintd et la coque écoute le doigt dès son chargement. Le délai se lit au journal, entre « PM: suspend exit » et « Place your finger » : `journalctl -b -o short-precise | grep -E 'suspend exit|Place your finger'`. Pour vérifier :

```
systemctl show sleep.target -p Wants          # contient dunei-empreinte-reveil.service
journalctl -b -u dunei-empreinte-reveil.service -u fprintd --since -10min
```

**Vérification** (échelle jouée avec une source temporaire aux délais courts, jamais commitée).

- [x] Paquets installés ; `hypridle.service` actif (« found 7 rules ») — 2026-10-15
- [x] `make install` pose le fichier logind avec `sudo` et recharge logind ; les passages suivants ne demandent plus `sudo` — 2026-10-15
- [x] `SUPER + L` : `hyprlock` s'affiche, le mot de passe déverrouille — 2026-10-15
- [x] Échelle sur secteur : atténuation, restauration au premier geste, verrouillage, écran éteint, rallumage — 2026-10-15
- [x] Échelle sur batterie jusqu'à la veille `s2idle` et au réveil, écran rallumé et luminosité rétablie — 2026-10-16
- [x] Bascule secteur vers batterie pendant l'inactivité — validée par JuneI, 2026-10-16
- [x] Vidéo plein écran : aucune action de l'échelle pendant la lecture ; reprise après pause constatée par JuneI — 2026-10-16
- [x] Veille puis réveil par le bouton marche (2026-10-15 et 2026-10-16) et par le couvercle (2026-10-15) : retour sur `hyprlock`, sans image du bureau
- [x] Garde du réveil : verrou `handle-power-key` tenu, un appui réel pendant la garde est journalisé sans mise en veille — 2026-10-31
- [ ] Couvercle fermé avec un écran externe : écran interne éteint, pas de veille, retour à la réouverture, débranchement capot fermé — *en attente* (aucun écran externe)
- [ ] Comportement de `hl.on` et des liaisons au rechargement de Hyprland, couvercle fermé — *en attente* (aucun écran externe)

**Recette du verrouillage (L2-22, voie B)**, à l'écran par JuneI, après `make install` et le redémarrage de la coque. Le mot de passe est tapé par lui seul ; **Claude annonce le risque `faillock` avant qu'il tape le vrai mot de passe** : une demande annulée ou un mot de passe faux compte, et cinq échecs en quinze minutes ferment le compte dix minutes (D224). Jamais d'essai PAM de Claude sur le compte réel.

- [ ] `SUPER + L` : le bloc tombe du haut vers le bas, sans flou, la presqu'île pendue sous son bord ; l'horloge arrive en recul, puis la date ; aucune image de la session entre-temps, aucune couture ni second dessin à la prise du verrou
- [ ] Menu de déconnexion (`SUPER + Échap`), bouton « Verrouiller » : même chute
- [ ] Inactivité : le verrou de l'échelle (300 s sur secteur) joue la chute
- [ ] Veille (couvercle fermé puis rouvert) : retour sur le verrou déjà celui de la coque, sans image du bureau, sans animation pendant la veille
- [ ] Ouverture de session : le verrou initial est sec, sans chute ; un fond nu bref (`hyprlock-ouverture.conf`, D410), puis la coque prend le relais sans saut, et la remontée se joue après le déverrouillage
- [ ] Horloge : en Fraunces léger aux empattements doux (`fc-list | grep Fraunces` la nomme après `make install`), pas en Source Sans ; la date, le média et le champ restent en Source Sans 3
- [ ] Champ caché : rien tant qu'aucune touche n'est tapée, ni pastille ni nom ; la première touche l'ouvre depuis un rond avec son point ; Retour arrière jusqu'à vide, Échap ou 8 s sans frappe le referment
- [ ] Mot de passe faux (tapé par JuneI, risque annoncé) : les points passent en rouge et le champ secoue, sans aucun message ; il se vide et se referme après 0,9 s ; puis le mot de passe juste déverrouille, le contenu se retire et le bloc remonte sans couture
- [ ] Média qui joue : une ligne sous la date, pochette, titre, « · artiste » ; mis en pause ou arrêté, la ligne disparaît ; un changement de morceau fond d'un titre à l'autre ; aucun contrôle
- [ ] Nuit puis jour : les heures, les minutes et le média restent lisibles, la presqu'île revient au verre une fois le bloc remonté
- [ ] Mouvement réduit : le bloc apparaît et disparaît en fondu, le contenu aussi, la presqu'île ne change pas de matière
- [ ] Un `make install` pendant un verrou : rien ne se recharge (la surveillance est coupée) ; il ne s'applique qu'au changement suivant

### Veille — le point le plus fragile de cette machine

La veille moderne maintient une partie du système alimentée. Mal réglée, elle vide la batterie en une nuit. Le critère de recette change donc de nature : « ça se réveille » ne suffit plus.

**Le micrologiciel n'offre que la veille moderne.** `/sys/power/mem_sleep` vaut `[s2idle]` et le noyau journalise `ACPI: PM: (supports S0 S4 S5)` : il n'existe pas de « sommeil profond » (S3) sur cette machine, et il n'y a donc pas de réglage à choisir. L'hibernation est refusée faute de swap sur disque (seul `zram` existe).

- [x] Mise en veille, réveil immédiat — trois fois (couvercle, 2026-10-15 à 22:26 et 22:32 ; bouton marche, 22:26 et 2026-10-16 à 08:09 ; échelle, 2026-10-16 à 08:15). Chaque réveil revient sur `hyprlock`, le sommeil matériel est atteint à chaque fois
- [ ] Mise en veille avec écran externe branché, réveil — une fois — *en attente* (aucun écran externe)
- [x] Décharge mesurée sur quatre heures de veille au moins — 2026-10-15 au 2026-10-16, 9 h 38 min : **0,42 % par heure**, sommeil matériel 99,4 % (D43)
- [x] Fermeture du capot puis réouverture — 2026-10-15 et 2026-10-16, sans écran externe

**Relevé de décharge, nuit du 15 au 16 octobre**, capot fermé, sur batterie : 22:33 à 08:11, de 51,36 à 49,29 Wh sur 51,43 Wh, soit 2,07 Wh ou 4,0 %. Sommeil matériel : 34 480 s sur 34 680 s. Quatre réveils brefs capot fermé (IRQ 9, ACPI SCI, contrôleur embarqué), chacun suivi d'une remise en veille par logind environ 27 s plus tard, sont compris dans la mesure. Le noyau journalise au réveil `ACPI BIOS Error (bug): Could not resolve symbol [\_SB.PCI0.GPP5]` : défaut du micrologiciel, sans effet constaté.

**Refaire la mesure**, avec deux commandes lancées avant la veille puis au réveil, et une soustraction :

```bash
cat /sys/class/power_supply/BAT*/energy_now /sys/class/power_supply/BAT*/energy_full   # énergie en µWh
cat /sys/power/suspend_stats/total_hw_sleep                                              # sommeil matériel, en µs
```

Certaines batteries n'exposent que `charge_now` et `charge_full` (µAh) : même calcul. Pour le pourcentage par heure : (énergie avant − énergie après) ÷ `energy_full` ÷ durée en heures. Le temps de sommeil matériel est la différence des deux lectures de `total_hw_sleep`, à comparer à la durée de la veille. Au-delà de quelques pour cent par heure, le réglage est à reprendre.

Si la décharge reste mauvaise après mise à jour du firmware, c'est un sujet matériel à documenter dans le journal des décisions, pas un défaut à corriger au lot 2.

### Entrée

Fait (L1-16, D36). Les réglages communs vivent dans `config/hypr/modules/entree.lua` ; seules les
valeurs différentes des défauts de Hyprland y sont écrites :

```lua
hl.config({
    input = {
        touchpad = { natural_scroll = true, clickfinger_behavior = true },
    },
})
```

Restent aux défauts, non écrits : le focus suit la souris, le pavé est coupé pendant la frappe, toucher
vaut clic, accélération adaptative, vitesses du TrackPoint et du pavé à 0. La disposition dépend du
clavier physique, la touche Compose aussi (D160) : `machines/caladan.lua` déclare `kb_layout = "gb"` et
`kb_options = "compose:rctrl"`, qui fait de Ctrl droit, redondant avec Ctrl gauche, la touche Compose ;
AltGr garde ainsi son troisième niveau (`AltGr + 4` donne `€`). `machines/arrakis-core.lua` n'en déclare
aucune, l'AZERTY portant les accents et AltGr ses symboles. `hl.config` fusionne la table `input`, les
déclarations coexistent.

**Accents (caladan).** Ctrl droit relâché, puis deux touches ; la majuscule ne porte que sur la dernière, et le
Verrouillage majuscules fonctionne. Les séquences viennent de la table Compose de la locale
(`/usr/share/X11/locale/en_US.UTF-8/Compose`) ; DuneI n'en définit aucune.

| Séquence après Ctrl droit | Résultat |
| --- | --- |
| `^` puis voyelle | â ê î ô û |
| `` ` `` puis `a`, `e`, `u` | à è ù |
| `'` puis `e` | é |
| `"` puis `e`, `i`, `u` | ë ï ü |
| `,` puis `c` | ç |
| `o` puis `e` · `<` `<` · `>` `>` | œ « » |

### Touches matérielles

Les touches de luminosité et de volume sont câblées dès le lot 1, parce que sans barre ni indicateur
elles sont le seul moyen d'agir. Elles sont déclarées dans `donnees/raccourcis.lua`, actives écran
verrouillé (`locked`) ; volume et luminosité se répètent quand on les tient.

| Touche | Lot 1 | Plus tard |
| --- | --- | --- |
| Sourdine, volume −/+ | `wpctl`, ±5 %, plafond 100 % ; depuis L2-29, volume −/+ par `dunei-volume bas`, `dunei-volume haut`, qui prévient la coque d'une butée (D295) | Indicateur audio, L2-12 ; rebond de butée, L2-29 |
| Sourdine micro | `wpctl` sur la source par défaut ; la diode suit (L1-08) | Indicateur audio, L2-12 |
| Luminosité −/+ | Lot 1 : `brightnessctl -e4 -n2`, ±5 %. Depuis L2-29 : la coque (`qs -c dunei ipc call luminosite monter`, ou `baisser`), repli `brightnessctl -e2.2 -n2 set 5%+` (ou `5%-`) sans coque (D290, D291) | Fait, L2-29 : fondu, presqu'île et page « Écran » (voir « Le contrôle de la luminosité — L2-29 ») |

Les touches Lecture, Suivant et Précédent ne sont pas liées : le T14s ne les a pas (D37). F7 (écran)
et F9 à F12 restent libres.

Deux touches agissent sans aucun raccourci DuneI, vérifié le 2026-10-15 (L1-07) :

| Touche | Qui agit | Plus tard |
| --- | --- | --- |
| Mode avion (F8) | Le noyau bloque la radio ; NetworkManager déconnecte, puis reconnecte au déblocage | Indicateur réseau, L2-11 |
| Rétroéclairage du clavier (Fn + Espace) | Le micrologiciel, trois niveaux ; `systemd-backlight` garde le niveau d'un démarrage à l'autre | Éteint à l'atténuation et rallumé au premier geste (L1-09, `dunei-attenuer`) |

**La diode de sourdine micro mérite sa ligne.** Une diode qui ne correspond pas à l'état réel du micro est un défaut de confiance, pas un défaut cosmétique — c'est exactement le genre de détail que le principe 3 vise : un signal qui porte une information doit être juste.

**Elle ne suivait pas, relevé du 2026-10-15 (D37).** `platform::micmute` suivait le contrôle 7 de la
carte 1 (codec Realtek ALC257, micro analogique) ; la source par défaut est le micro numérique `acp6x`,
et `wpctl` coupe en logiciel. Cause trouvée à L1-08 (D38) : `alsa-utils` manquait, et avec lui
l'initialisation UCM qui rattache la diode au micro numérique. Le paquet installé, elle suit — voir la
section Audio.

## Session et compositeur — L1-10 à L1-17

### Paquets

Propositions — chaque ligne est validée à la feature qui la porte. `greetd` et `greetd-tuigreet` sont validés (L1-10, D49) ; `sddm` est retiré. `foot` est écarté : `kitty` reste le terminal (L1-18, D52). Depuis L1-02, la liste qui fait foi est le groupe `session` de `paquets.toml` : `qt5-wayland` en est absent et a été retiré de `caladan` (D59).

```
hyprland
xdg-desktop-portal-hyprland xdg-desktop-portal-gtk
qt6-wayland qt5-wayland
```

**Lancement par `uwsm`** : c'est le lancement recommandé par la documentation Hyprland actuelle, et il déplace les variables d'environnement vers ses propres fichiers. Fait établi depuis L1-10 : Hyprland est lancé par `uwsm start -e -D Hyprland hyprland.desktop`, depuis greetd (voir « Session et démarrage — L1-10 »).

`greetd` avec `tuigreet` est **délibérément laid et provisoire** : l'écran de connexion thématisé est L5-12. Installer maintenant un gestionnaire graphique lourd reviendrait à habiller un écran qu'on remplacera, et à traîner une dépendance du bureau intégré qu'on a écarté.

### Session et démarrage — L1-10

```
greetd greetd-tuigreet
```

`greetd` 0.10.3-2 et `greetd-tuigreet` 0.11.1-2 (le binaire se déclare 0.11.0), dépôt officiel, installés le 2026-10-16 par `sudo pacman -S --needed greetd greetd-tuigreet` (D49) ; `greetd-agreety` vient en dépendance. `make install` refuse de déployer si `greetd` ou `tuigreet` manque.

**Fichiers posés.**

| Fichier du dépôt | Destination | Rôle |
| --- | --- | --- |
| `systeme/etc/greetd/dunei.toml` | `/etc/greetd/dunei.toml` | Configuration de greetd : session automatique (`initial_session`) et écran de connexion (`default_session`) |
| `systeme/etc/greetd/sessions/dunei.desktop` | `/etc/greetd/sessions/dunei.desktop` | Seule session proposée par le menu F3 de tuigreet |
| `systeme/etc/systemd/system/greetd.service.d/10-dunei.conf` | `/etc/systemd/system/greetd.service.d/` | Surcharge de `ExecStart` : `greetd --config /etc/greetd/dunei.toml` ; le `config.toml` du paquet reste intact |
| `session.toml` | lu par `deploy.py` | Liste blanche du démarrage de la session (D50) |
| `config/systemd/user/nm-applet.service` | `~/.config/systemd/user/` | Unité de l'applet réseau, première de la liste à être écrite par DuneI |
| `config/hypr/modules/demarrage.lua` | `~/.config/hypr/modules/` (lien) | Verrou initial (D51) |
| `config/hypr/scripts/dunei-verrou-initial` | `~/.config/hypr/scripts/` (lien) | Trois tentatives du verrouilleur, puis `uwsm stop` |
| `config/hypr/scripts/dunei-verrou` | `~/.config/hypr/scripts/` (lien) | Lanceur du verrou (L2-22), nommé par son chemin complet dans `energie.toml` |
| `generated/energie.lua` | `~/.config/hypr/generated/` | Commande du verrouilleur, tirée d'`energie.toml` |

*Depuis L2-11, cette unité n'est plus posée : `session.toml` la retire (`retires`), voir « Le réseau : popover et fenêtre — L2-11 ».*

**Ce que fait `make install`.** Dans l'ordre : `hypr`, `fontconfig`, `services`, `systeme`, `connexion`.
- `{utilisateur}` est rempli avec l'utilisateur qui lance la commande, avant comparaison et copie ; lancé en root, `make install` refuse.
- `services` copie les unités du dépôt, pose le masque `~/.config/systemd/user/wayland-session-xdg-autostart@.target` → `/dev/null`, recharge systemd, puis active et démarre chaque service de `session.toml`. Une unité accrochée à `graphical-session.target` hors de la liste est signalée, jamais désactivée.
- `systeme` copie les fichiers de `/etc` avec `sudo install -D -m 644` et lance `daemon-reload` quand l'un d'eux est sous `etc/systemd/system/`. `sudo` n'est demandé que si une copie est prévue.
- `connexion` exécute `sudo systemctl enable --force greetd.service` si `display-manager.service` ne désigne pas déjà greetd. La bascule prend effet au démarrage suivant, jamais en pleine session. Une seule commande : pas de fenêtre sans gestionnaire entre un `disable` et un `enable`.
- `make install` refuse aussi un script de `config/hypr/scripts/` non exécutable : sans `dunei-verrou-initial`, le clavier resterait bloqué sans verrou.

**Comportement.** Au démarrage, greetd ouvre la session de JuneI sans écran de connexion, une seule fois (fichier témoin `/run/greetd.run`) ; Hyprland affiche un fond uni (`surface-base`) et lance `hyprlock` ; tant qu'il n'est pas déverrouillé, aucun raccourci ordinaire ne répond, mais son, micro et luminosité répondent. `SUPER + Alt + M` quitte la session (`uwsm stop`, D37) et affiche tuigreet : la session ouverte par là n'est pas verrouillée d'office. Le menu des sessions (F3) ne propose que DuneI ; la commande libre (F2) reste ouverte, limite acceptée, close à L5-12.

**Ajouter un programme à la session.** Une ligne dans `session.toml` et son unité (celle du paquet, ou une unité écrite dans `config/systemd/user/`). Une case « lancer au démarrage » d'application reste sans effet : l'autostart XDG est masqué (D50).

**Vérification.**

```
systemctl --user list-dependencies graphical-session.target   # hypridle, nm-applet, rien d'autre
systemctl --user is-active hypridle.service nm-applet.service
pgrep -x print-applet                                          # aucune sortie
readlink /etc/systemd/system/display-manager.service           # greetd.service
cat ~/.local/state/dunei/verrou-initial                        # identifiant du démarrage courant
journalctl -t dunei-verrou-initial                             # échecs du verrouilleur, s'il y en a
```

**Recette du 2026-10-16**, après redémarrage, validée à l'écran par JuneI.
- Aucun écran de connexion : fond uni puis verrou, aucun bureau visible avant le verrou (constat visuel ; l'intervalle n'est pas mesurable, le journal de Hyprland n'horodate pas la pose du verrou). Touches de volume et de luminosité actives sous le verrou.
- greetd lance la session automatique à 6,6 s après le noyau ; l'état `~/.local/state/dunei/verrou-initial` contient l'identifiant du démarrage courant.
- Plantage simulé, `pkill -9 hyprlock` depuis `tty2`, trois fois : échecs journalisés à 60 s, 98 s et 101 s, session reverrouillée entre deux, puis fermeture de la session et tuigreet à 102 s. Connexion par tuigreet à 126,9 s : session sans verrou, mode `default`.
- `SUPER + Alt + M` ramène tuigreet ; reconnexion normale.
- `nm-applet` et `hypridle` actifs ; `print-applet` absent ; `loginctl lock-session` verrouille toujours (état du 2026-10-16 ; `nm-applet` est retiré depuis L2-11).
- Démarrage complet de 18,3 s (micrologiciel 8,2 + chargeur 3,3 + noyau 4,5 + espace utilisateur 2,3), contre 18,9 s avec SDDM.
- Avant le redémarrage : le mode bloquant avec `hyprlock` sur la session courante, et la maquette de tuigreet (`--mock`, menu F3 ne proposant que DuneI), validés par JuneI. Le fond `surface-base` (#120601 à la teinte 55°) est validé comme bureau provisoire jusqu'à L2-27.

**Recours.** `Ctrl + Alt + F2` ouvre une console texte. Le verrou initial dépend de `demarrage.lua` : cassé, aucun verrou ne part et la session s'ouvre déverrouillée. Si la configuration casse avant `clavier`, les raccourcis de secours de Hyprland peuvent manquer. Un `hyprlock` qui échoue trois fois ferme la session et affiche tuigreet (mot de passe).

**Avertissement : modules liés et fichiers générés neufs.** `config/hypr/modules` est lié au dépôt et Hyprland recharge toute modification. Un module qui exige un nouveau fichier de `generated/` casse la session vivante (fragment machine et couvercle non appliqués) jusqu'au `make install` suivant ; constaté à l'écriture de `demarrage.lua`, qui lit `generated/energie.lua`. Réparation : copier le fichier sous `~/.config/hypr/generated/`, puis `hyprctl reload`.

**Bascule.** Elle suit la copie des fichiers système : greetd ne peut jamais démarrer sans `dunei.toml` ni sa surcharge. Un échec de `sudo` avant elle laisse l'ancien gestionnaire en place ; relancer `make install` reprend la procédure.

**Désinstallation de SDDM**, faite après la recette : `sudo pacman -Rns sddm`. Retirés : `sddm` 0.21.0-7, `xorg-xauth`, `libxmu`, `xorg-server` 21.1.25-2, `xf86-input-libinput`. `xorg-xwayland` 24.1.14 reste, XWayland étant actif.

Les portails sont installés dès maintenant mais configurés au lot 3. Les avoir présents évite une session qui se comporte différemment entre les deux lots.

### Terminal — L1-18

```
kitty less man-db
```

kitty, déjà présent, reste le terminal du lot 1 (D52) ; foot, proposé par la version précédente de ce
carnet, est écarté après repérage. kitty est le terminal définitif depuis L3-11,
face à Konsole (D432).

- `config/kitty/kitty.conf`, lié sous `~/.config/kitty/` par `make install` : `font_family monospace`
  (Source Code Pro Nerd Font Mono par `fonts.conf`) et `shell_integration enabled`. Aucune couleur avant le
  lot 4. Les autres fichiers de `~/.config/kitty/` sont laissés en place ; un `kitty.conf` étranger arrête
  le déploiement.
- Rôle `terminal = "kitty -1"` : instance unique. Une fenêtre ouverte alors qu'aucune fenêtre kitty
  n'existe lance kitty (~0,5 s) ; les suivantes s'ouvrent dans le même processus, qui se termine avec sa
  dernière fenêtre. Un plantage ferme toutes les fenêtres. Garder une instance de fond
  (`kitty -1 --start-as=hidden` dans `session.toml`) supprimerait ce délai : non retenu à ce stade.
- `less` est le pager attendu par git, systemd et kitty (`Ctrl + Shift + G` rouvre la sortie de la dernière
  commande, grâce à l'intégration du shell) ; `man-db` fournit `man`.
- Vérifié le 2026-10-16 : police par `kitty --debug-font-fallback`, deuxième fenêtre sans nouveau
  processus, `git log` paginé, `Ctrl + Shift + G` ; validé à l'écran par JuneI.
- Message au lancement, sans effet : `No such interface org.freedesktop.portal.Settings`. Le portail
  `Settings` arrive à L3-04.

### Variables d'environnement

```lua
-- config/hypr/modules/env.lua
hl.env("QT_WAYLAND_DISABLE_WINDOWDECORATION", "1")
```

**`QT_WAYLAND_DISABLE_WINDOWDECORATION=1` porte L1-14.** Elle supprime les barres de titre dessinées par les applications Qt ; Hyprland n'en dessine aucune de lui-même, la fenêtre n'a donc plus de décoration. Vérifiée dans l'environnement des clients et sur Dolphin (2026-10-14). Seuls les clients lancés après le chargement de la configuration voient la variable.

**C'est la seule variable posée par DuneI à ce stade.** Une version antérieure de ce carnet en prévoyait quatre autres. `XDG_CURRENT_DESKTOP` et `XDG_SESSION_TYPE` sont posées par Hyprland, `MOZ_ENABLE_WAYLAND` est déjà présente dans la session, qui est lancée par `uwsm`, et `QT_QPA_PLATFORM` est inutile en Qt 6, qui choisit Wayland seul. Elles relèvent de la feature session (L1-10).

**Aucune variable d'échelle de Qt n'est définie** (D26). Une version antérieure de ce carnet mettait `QT_ENABLE_HIGHDPI_SCALING` et `QT_AUTO_SCREEN_SCALE_FACTOR` à zéro ; la documentation de Qt 6 (doc.qt.io/qt-6/highdpi.html) réserve la première aux tests et la dit sans effet sous Wayland, et la seconde n'existe plus en Qt 6. Qt 6.12 implémente `wp_fractional_scale_v1` et suit seul l'échelle du compositeur. Aucune variable `GDK_SCALE` non plus : elle ne servirait qu'aux applications GTK passées par XWayland, que `force_zero_scaling` laisse en pixels réels (D161) ; aucune n'est en usage aujourd'hui.

### La configuration lit les fichiers générés

C'est le point d'architecture du lot, et il conditionne tout le projet.

Depuis la version 0.5x, Hyprland se configure **en Lua** (`hyprland.lua`, API `hl.*`). L'ancienne syntaxe hyprlang (`source = …`, blocs `general { }`) n'est plus la référence.

```lua
-- ~/.config/hypr/hyprland.lua → lien vers config/hypr/hyprland.lua
pcall(require, "generique")                        -- configuration générique, réduite feature après feature
hl.config(require("generated.hyprland-tokens"))    -- table produite par generate_tokens.py
require("modules.motion").apply(false)             -- ressorts de generate_motion.py ; apply(true) pour le mouvement réduit
require("modules.env").apply()                     -- variables transmises aux clients
require("modules.fenetres").apply()                -- disposition dwindle
require("modules.regles").apply()                  -- règles de fenêtre générées, puis de comportement
require("modules.ecrans").apply()                  -- écrans inconnus et XWayland, aucun matériel nommé
require("modules.entree").apply()                  -- touche Compose, pavé tactile
require("modules.clavier").apply()                 -- raccourcis et gestes de donnees/, contrôlés puis liés
require("modules.machine").load()                  -- machines/<nom-d-hôte>.lua, chargé en dernier
```

Depuis la feature raccourcis (L1-16), `generique.lua` ne garde que les anciennes courbes et
animations, le bloc `misc` et `XCURSOR_SIZE`.

Les générateurs produisent donc des **modules Lua**, et non plus des fragments `.conf`. Le module **retourne une table** et n'appelle pas `hl.config` lui-même : rien ne se passe au chargement, la configuration choisit quand l'appliquer, un fragment machine peut surcharger ensuite, et le fichier se vérifie avec un interpréteur Lua nu. Le Lua apporte aussi les ressorts natifs (`hl.curve({ type = "spring", … })`), qui servent directement le principe 5.

**Aucune couleur, aucune durée, aucun rayon n'est écrit dans `hyprland.lua` ni dans `modules/`.** Tout vient des fragments produits par les générateurs. C'est la condition 2 de la définition de terminé, appliquée au compositeur.

### Échelle d'affichage — la décision de cette version

```lua
-- config/hypr/machines/caladan.lua — le seul endroit où eDP-1 est nommé
hl.monitor({ output = "eDP-1", mode = "1920x1200@60", position = "0x0", scale = 1.25 })  -- surface logique de 1536 × 960
```

À 162 points par pouce, l'échelle 1 rend le corps de 13 px à environ 60 % de sa taille physique de référence. L'échelle est donc obligatoire. Trois valeurs fractionnaires ont été retenues comme candidates ; chacune donne une surface logique en pixels entiers, condition imposée par Hyprland. La bible (chapitre 3) ajoute une règle plus stricte : le facteur doit faire tomber tout multiple de 4 sur un pixel entier, ce que font 1, 1,25, 1,5 et 2.

| Échelle | Surface logique | Jugement |
| --- | --- | --- |
| 1 | 1920 × 1200 | Écartée d'office : texte trop petit, et la bible interdit de relever l'échelle typographique pour compenser |
| **1,25** | 1536 × 960 | **Retenue** (D27) par JuneI, essayée à l'écran. Pixels entiers pour toute la base de 4 ; 129,6 points par pouce logiques, au-dessus de la cible de 113 — dérogation consignée au journal |
| 4/3 | 1440 × 900 | Essayée à l'écran et jugée « parfaite » par JuneI, puis écartée : hors des facteurs de la bible, elle fait tomber 4 sur 5,33 pixels et 8 sur 10,67, d'où des gouttières et des bordures possiblement irrégulières |
| 1,5 | 1280 × 800 | Non essayée dans cette feature ; c'était l'échelle `auto` de la configuration générique, sur laquelle JuneI travaillait jusque-là |

Un changement d'échelle dans le fichier machine s'applique à chaud, sans redémarrer la session.

**Les écrans inconnus** (D25) relèvent de la règle commune de `config/hypr/modules/ecrans.lua`, qui ne nomme aucun matériel : `output = ""`, mode préféré, position `auto-right`, échelle `auto`. Hyprland n'applique cette règle qu'aux sorties qu'aucune autre règle ne vise ; entre deux règles qui correspondent, la dernière déclarée l'emporte. Un écran de passage — vidéoprojecteur, salle de réunion — étend donc le bureau à droite, à sa résolution native. Le contrôle suit le pointeur (L2-101, D389) : `SUPER + n` et les points de la presqu'île amènent le bureau sur l'écran sous le pointeur, `hl.dsp.focus({ workspace, on_current_monitor = true })`, et l'échangent avec l'autre écran s'il l'affiche. La recopie est écartée : l'écran copié devient inatteignable. L'agencement se règle dans Paramètres (L2-102, D390, voir « L'agencement des écrans — L2-102 ») ; le couvercle fermé avec un écran externe est traité avec la veille (L1-09) : `couvercle.lua` donne à l'écran externe le bureau que montrait l'écran interne, Hyprland rangeant sinon ce bureau derrière le sien ; à la réouverture, Hyprland rend un bureau à l'écran interne, et les deux écrans peuvent se retrouver échangés. Un écran externe fixe se déclare dans le fichier machine, **par sa description** (`desc:<marque> <modèle>`, comparée au début de la description), jamais par son port : le même écran peut changer de prise.

Au débranchement, Hyprland renvoie les bureaux de l'écran perdu sur un écran restant, et les rend au rebranchement **sur le même port**.

**XWayland** passe à `force_zero_scaling = true` dans `ecrans.lua` (D161, qui remplace ce point de D25) : les applications X11 voient les pixels réels de l'écran et sont nettes. Mises à l'échelle par le compositeur, elles étaient floues, et RimWorld, jeu Unity, recevait en plein écran ses clics décalés : les boutons s'enfonçaient sans rien déclencher (constaté sur `arrakis-core`, 2026-11-10). La contrepartie est une taille réglée par chaque application : Steam reçoit `STEAM_FORCE_DESKTOPUI_SCALING`, égale à l'échelle de l'écran, dans chaque fichier machine ; un jeu se règle à la résolution native dans ses propres options. Le réglage ne vaut que pour les applications lancées après lui.

**Vérification d'un écran inconnu sans écran externe**, avec une sortie virtuelle :

```bash
hyprctl output create headless DUNEI-TEST
hyprctl -j monitors | python3 -c 'import json,sys; [print(m["name"], m["width"], m["height"], m["x"], m["y"], m["scale"]) for m in json.load(sys.stdin)]'
hyprctl dispatch 'hl.dsp.workspace.move({ workspace = "3", monitor = "DUNEI-TEST" })'
hyprctl output remove DUNEI-TEST
hyprctl -j workspaces | python3 -c 'import json,sys; [print(w["id"], w["monitor"], w["windows"]) for w in json.load(sys.stdin)]'
```

Relevé du 2026-10-14, à l'échelle 1,25 alors en vigueur : la sortie s'est placée à x = 1536, la largeur logique de `eDP-1`, y = 0, échelle automatique 2 (sortie sans taille physique) ; le bureau 3 et sa fenêtre sont revenus sur `eDP-1` à la suppression. En 0.56, `hyprctl dispatch` prend une expression Lua (`hl.dsp.…`), non plus le nom d'un répartiteur.

**Ce que l'échelle fractionnaire coûte.** Elle rend flou tout ce qui n'implémente pas le protocole d'échelle fractionnaire de Wayland. Qt 6.5 et suivants l'implémentent ; GTK 3 (3.24.52 sur `caladan`) n'implémente pas ce protocole : il rend à l'entier supérieur et le compositeur réduit l'image, d'où un léger flou. **C'est un argument de plus pour la famille Qt comme famille dominante** — argument qu'on n'avait pas vu venir en décidant, et qui conforte le choix.

Les applications encore en X11 traduit restent floues. C'est un critère supplémentaire pour la curation du lot 3 : à qualité égale, préférer le natif Wayland.

### Géométrie — et le piège des gouttières

La bible impose une gouttière de 8 px entre fenêtres et un rayon de 12.

```lua
-- generated/hyprland-tokens.lua — PRODUIT par generate_tokens.py (extrait, teinte 55)
return {
    general = { gaps_in = 4, gaps_out = 8, border_size = 0 },   -- gouttière / 2, marge, window.border_width
    decoration = {
        rounding = 12,                                          -- radii.window
        shadow = { enabled = true, range = 16, render_power = 2, offset = { 0, 4 }, color = "rgba(0000005c)" },
    },
}
```

Dans l'API Lua, `rounding` vit sous `decoration`, pas sous `general`.

**`gaps_in` vaut 4, pas 8.** Hyprland applique cette valeur de chaque côté de chaque fenêtre : deux fenêtres voisines produisent donc un intervalle de 8 px. Écrire 8 donnerait 16, et l'écart ne se verrait qu'en comparant à la maquette. C'est le prototype du défaut que la règle « aucune valeur en dur » existe pour empêcher — ces valeurs viennent du fragment généré, où le doublement est calculé, pas retapé.

**Et ces valeurs sont en pixels logiques**, donc déjà multipliées par 1,25 à l'affichage. La gouttière mesure 10 pixels physiques sur une capture et un rayon de 12 en fait 15. La vérification de recette se fait en unités logiques, pas sur la capture.

**Disposition (D28).** `config/hypr/modules/fenetres.lua` fixe dwindle et `preserve_split` ; une nouvelle fenêtre s'ouvre du côté du pointeur. scrolling a été essayé et rejeté à l'usage.

**L'ombre des fenêtres (D30, D374).** Hyprland ne dessine qu'une ombre par fenêtre, d'une seule géométrie pour toutes, et une règle peut la retirer mais pas l'ajouter. L'ombre est donc activée globalement, avec les valeurs de `[window.shadow]` (section nommée `[window.floating_shadow]` avant L2-35) : la fenêtre active, tuile ou flottante, la porte en noir à 36 % (`decoration.shadow.color`, opacité `shade_opacity`), toutes les autres en noir à 8 % (`decoration.shadow.color_inactive`, jeton `window.shadow.inactive_opacity`, borné entre 0 et `shade_opacity`). Le passage de l'une à l'autre suit l'animation `fadeShadow`. Depuis que `elevation.e1.shadow` vaut vrai, la règle `couche-1-sans-ombre` n'est plus écrite, et le second fichier généré ne retire l'ombre qu'au plein écran :

```lua
-- generated/hyprland-rules.lua — PRODUIT par generate_tokens.py
return {
    { name = "plein-ecran-nu", match = { fullscreen_state_internal = 2 }, no_shadow = true, rounding = 0 }, -- radii.fullscreen ; une fenêtre agrandie (état 1) garde ses coins
}
```

`config/hypr/modules/regles.lua` applique ces règles, puis trois règles de comportement : `sans-agrandissement` (une application ne peut pas s'agrandir d'elle-même) et `glisser-xwayland` (correctif du glisser-déposer XWayland), reprises du générique, et `fenetre-parametres`, qui fait flotter la fenêtre de Paramètres de la coque au centre. L'ordre compte : entre deux règles qui correspondent, la dernière l'emporte. Si `elevation.e1.shadow` repassait à faux, la règle `couche-1-sans-ombre` serait écrite avant `plein-ecran-nu`, pour que le plein écran prime sur toute règle plus générale.

**Vérifier l'ombre sur la session** (après `make install` et `hyprctl reload`) : `hyprctl getoption decoration:shadow:color` donne `5c000000` et `decoration:shadow:color_inactive` donne `14000000` ; `hyprctl getprop address:<adresse> no_shadow` rend faux pour une tuile et vrai pour une fenêtre en plein écran, dont `rounding` vaut 0. Relevé le 13 décembre 2026.

**Le flou** est laissé aux défauts de Hyprland : il ne s'applique que derrière une surface transparente, et toutes les fenêtres sont opaques. Le flou des tuiles translucides est clos sans code (D374) : le flou global (`ignore_opacity` faux) s'appliquerait d'office à une tuile qui deviendrait translucide ; celui des surfaces de la coque passe par les règles de calque générées.

### Fenêtre active et inactive

**Aucune bordure n'est tracée autour des fenêtres** (D29) : `window.border_width = 0`. La bible faisait de la bordure accentuée l'indicateur de la fenêtre active ; JuneI l'a retirée, sur le modèle de macOS, et la bible a été modifiée en conséquence. Une lueur intérieure essayée à sa place a été rejetée.

Le repère de la fenêtre active revient au modificateur de conteneur de la bible : la fenêtre inactive perd le chroma de ses accents, sans que son contenu soit terni. Il appartient à la bibliothèque de composants, donc au lot 2 (L2-03). **Au lot 1, rien n'indique la fenêtre active**, et c'est assumé. Depuis L2-35 (D374), la fenêtre active porte l'ombre des fenêtres et toutes les autres une ombre légère : le repère vaut pour toutes les applications, au-delà du chrome de celles de DuneI.

Constat fait avant le retrait : à l'échelle 1,25, la bordure de 2 px logiques était rendue sur 3 pixels physiques pleins, sans flou. Le point « bordure à 2,5 pixels » laissé par D27 était donc sans objet.

### Bureaux et raccourcis

Fait (L1-16, D33 à D37). Le lot 1 n'a ni lanceur ni barre : le clavier est le seul chemin, et le
principe 6 dit qu'il doit être complet.

**Où ça vit.** `config/hypr/donnees/raccourcis.lua` décrit chaque raccourci et chaque geste comme une
donnée : combinaison, action, description obligatoire, drapeaux. `config/hypr/donnees/roles.lua` dit
quel logiciel tient chaque rôle. `config/hypr/modules/clavier.lua` contrôle la table (combinaison vide,
description manquante, action, rôle ou direction inconnus, combinaison déjà prise) et ne lie rien si
elle est fausse ; l'erreur s'affiche dans la bannière de Hyprland. Ajouter un raccourci, c'est ajouter
une ligne à la table ; changer de terminal, c'est changer une ligne de `roles.lua`. Le pas de
redimensionnement vient du jeton `window.resize_step` (48), par `generated/hyprland-binds.lua`.

**Grammaire** (bible, ch. 7) : `SUPER` agit ou va ; `SUPER + Maj` emporte la fenêtre active ;
`SUPER + Ctrl` redimensionne ; `SUPER + Alt` porte les actions rares ou système.

Quatre bureaux (D96), sans nom ni teinte — le sélecteur de bureaux qui devait les colorer est retiré (D203) — et un
bureau spécial, `accueil`, qui s'affiche par-dessus le bureau courant.

| Raccourci | Action |
| --- | --- |
| `SUPER + C` / `SUPER + Alt + C` | Fermer la fenêtre / tuer l'application |
| `SUPER + M` | Agrandir, gouttières et coins gardés ; rendre à sa tuile |
| `SUPER + V` | Flottante ou tuilée |
| `SUPER + J` | Changer le sens de découpe |
| `SUPER + Alt + P` | Épingler une flottante sur tous les bureaux |
| `SUPER + flèches` | Focus dans la direction |
| `SUPER + Tab` | Choisir une fenêtre (sélecteur de la coque, L2-17) : SUPER tenu, chaque Tab avance, `Maj + Tab` recule, le relâchement amène la fenêtre ; un tap bref ramène à la précédente |
| `SUPER + Maj + flèches` | Déplacer la fenêtre |
| `SUPER + Ctrl + flèches` | Redimensionner, par pas de 48 px logiques |
| `SUPER + 1…4` | Aller au bureau 1 à 4 |
| `SUPER + Maj + 1…4` | Envoyer la fenêtre au bureau, sans la suivre |
| `SUPER + S` / `SUPER + Maj + S` | Afficher ou masquer l'accueil / y ranger la fenêtre |
| `SUPER + Q`, `E`, `F`, `R` | Terminal, fichiers, navigateur, lanceur (kitty, Dolphin, Firefox ; le lanceur est celui de la coque, L2-16) |
| `Print`, `SHIFT + Print`, `CTRL + Print` | Capturer une zone, une fenêtre choisie au clic, l'écran actif : rôle `capture`, tenu par `dunei-capture` et le calque de la coque (L2-30) ; image dans `~/Documents/Images/Captures` et dans le presse-papiers (D79, D300) |
| `SUPER + W` | Ouvrir ou refermer la galerie de fonds d'écran dans la presqu'île de l'écran actif (L2-60) |
| `SUPER + F12` ou `SUPER + XF86Favorites` | Ouvrir ou refermer le sélecteur d'émojis dans la presqu'île de l'écran actif (L2-72) |
| `SUPER + L` | Verrouiller : `loginctl lock-session`, qui lance `dunei-verrou` (L1-09, L2-22) |
| `SUPER + Échap` | Ouvrir ou fermer le menu de déconnexion (coque, L2-23) |
| `SUPER + SHIFT + V` | Ouvrir ou fermer l'historique du presse-papiers, encoche du bord gauche de la coque (L2-31, D287) |
| `SUPER + /` | Ouvrir ou fermer l'aide-mémoire des raccourcis (coque, L2-28) ; `SUPER + SHIFT + code:60` sur `arrakis-core` (D273) |
| `SUPER + Alt + M` | Quitter la session (`uwsm stop`), issue de secours gardée en un appui |
| `SUPER + Alt + R` | Recharger la configuration (`hyprctl reload`) |
| `SUPER + clic gauche / droit` glissé | Déplacer / redimensionner à la souris |
| Ctrl gauche tenu seul 0,5 s | Montrer le pointeur : trois ondes à l'accent autour de sa pointe, par la coque (L2-36) ; hors de l'aide-mémoire, Ctrl passe toujours aux applications |
| `SUPER + molette` | Bureau occupé suivant ou précédent, sans jamais en créer un cinquième |
| Pavé, trois doigts à l'horizontale / vers le bas | Changer de bureau / afficher ou masquer l'accueil |

Le nombre de bureaux vient de `[bureaux_virtuels] nombre` dans `tokens.toml`. Le balayage à trois doigts ne crée pas de
bureau au-delà du dernier : `gestures.workspace_swipe_create_new = false` dans `modules/entree.lua`.

**Touches réservées** : aucune depuis L2-36, qui a lié la dernière, Ctrl gauche (voir « La localisation du pointeur »,
D375). Pas de raccourci pour la veille, ni pour éteindre ou redémarrer : le terminal, d'ici
le menu de déconnexion du lot 2.

**Les applications se lancent par `uwsm app --`**, chacune dans sa propre unité systemd, et non comme
processus enfants du compositeur (documentation d'uwsm).

**Ne jamais coder en dur un nom de sortie dans la configuration commune.** `eDP-1` vit dans `config/hypr/machines/<nom-d-hôte>.lua`, et nulle part ailleurs.

## Typographie et chaîne de génération — L1-19 à L1-21

### Paquets

Depuis L1-02, ces paquets sont déclarés dans `paquets.toml` (D59) ; `fontconfig` y vient en dépendance.

```
fontconfig
noto-fonts noto-fonts-cjk noto-fonts-emoji
```

Outils de développement de la chaîne de thème : `make`, `python-pillow`, `python-numpy` (extraction de teinte et ses tests), `lua` (vérification des modules générés), `shellcheck` (analyse des scripts de `config/hypr/scripts/`,
lancée par `make test` ; le test est sauté si l'outil manque). `shellcheck` vient du dépôt officiel et tire
ses bibliothèques Haskell d'exécution, `ghc-libs` et `haskell-*` : 55 paquets, environ 207 Mio, sans
compilateur (D48).

Plus les deux familles du système, **depuis les dépôts officiels Arch** — aucune police n'est versionnée dans notre dépôt :

```
adobe-source-sans-fonts      # Source Sans 3, interface ; famille employée : SourceSans3VF (variable)
ttf-sourcecodepro-nerd       # Source Code Pro patchée Nerd Font ; famille employée : SauceCodePro Nerd Font Mono
```

Nerd Fonts ne patche que la version statique de Source Code Pro : le monospace n'a pas de graisse
intermédiaire, et une graisse de 550 y est rendue en 600 (D23).

### L'indirection

`fonts.conf` fait correspondre les noms canoniques des tokens aux noms réellement installés. La bible signale le piège : **une feuille de style qui demande un nom introuvable retombe silencieusement sur la police système, sans aucun message d'erreur.** Le défaut ne se voit pas, il se devine. Avant cette feature, `Source Code Pro` était servi par Noto Sans Mono sans le moindre message.

Le fichier est **généré** par `make tokens` depuis `[type]`, `[type.installed]` et `[type.rendering]` de `tokens.toml` (D22), puis copié par `make install` vers `~/.config/fontconfig/conf.d/50-dunei.conf`. Fontconfig le lit à la position 50, avant les préférences d'Arch (`60-latin.conf`) ; `~/.config/fontconfig/fonts.conf` reste libre pour des réglages personnels. Les familles génériques `sans-serif` et `monospace` mènent aux familles DuneI ; `serif` n'est pas touché.

Aucun `fc-cache` n'est nécessaire : une règle de configuration ne touche pas le cache des polices. Les applications lancées après `make install` lisent la règle ; celles déjà ouvertes doivent être relancées.

D'où une vérification qui n'est pas optionnelle. `make test` la fait sans toucher la session (`tests/test_fontconfig_match.py`) ; sur la machine, après `make install` :

```bash
fc-match "Source Sans 3"; fc-match sans-serif        # SourceSans3VF
fc-match "Source Code Pro"; fc-match monospace       # SauceCodePro Nerd Font Mono
fc-match -f '%{family[0]}\n' "Source Sans 3:charset=3042"    # Noto Sans CJK JP
fc-match -f '%{family[0]}\n' "Source Sans 3:charset=1f600"   # Noto Color Emoji
fc-match -f '%{antialias} %{hintstyle} %{rgba}\n' "Source Sans 3"   # True 1 5
```

Si la réponse n'est pas la police attendue, l'indirection est fausse — et tout le projet sera construit sur une typographie qui n'est pas la bonne.

**Pour juger une graisse, ne jamais se fier à `firefox --headless`** : ce mode ignore les graisses des polices variables et affiche tout en Regular. Seule une fenêtre réelle fait foi (D23).

### Chaîne de repli

Déclarée dans `fonts.conf` : `Noto Sans` → `Noto Sans CJK JP` → `Noto Color Emoji` → `Noto Sans Symbols 2`. Sans elle, carrés vides à la première ouverture d'un fichier en japonais. La variante japonaise sert par défaut ; un texte balisé avec sa langue garde la sienne.

### Rendu à 162 points par pouce

L'antialiasage sous-pixel et le hinting appuyé sont des compensations pour écrans peu denses. À cette densité, ils nuisent : **antialiasage en niveaux de gris, hinting léger ou nul.** Valeur retenue : `hintslight`, `rgba = none`, dans `[type.rendering]` de `tokens.toml`. À l'échelle 1,25, un corps de 13 px fait plus de 16 pixels physiques et le hinting n'y change presque rien ; le passage à `hintnone` reste un point de l'annexe C.

La graisse d'accentuation a été calibrée à l'écran à **550** : 500 était trop discret (D23).

### La chaîne de génération — L1-21

```bash
make tokens              # tokens.toml  → generated/
make motion              # motion.toml  → generated/
make energie             # energie.toml → generated/
make shaders             # chaque shader de la coque (materiau.frag, vague.frag) → generated/<nom>.qsb et son empreinte, si la source a changé
make generes             # tokens, motion, energie et shaders, puis refuse si generated/ diffère de l'index ou contient un fichier hors de git
make test                # tests unitaires et de non-régression
make check               # generes + test
make golden              # régénère les instantanés après un changement de sortie VOULU
make install             # régénère, puis generated/ et config/ → ~/.config ; pose aussi core.hooksPath
```

**Les fichiers de `generated/` sont versionnés et interdits à l'édition.** Ils portent l'avertissement en première ligne, ou en deuxième pour `fonts.conf`, dont la première ligne est la déclaration XML. Les versionner permet de voir dans un diff ce qu'un changement de token produit réellement — la meilleure protection contre une modification de source aux effets inattendus. `make install` régénère toujours avant de déployer : aucune valeur n'atteint la session sans passer par les générateurs.

**Un fichier généré retouché à la main, ou une source changée sans sa régénération, n'entre pas dans
`main`.** Le contrôle a deux étages (D77).

**1. Le crochet, au commit.** `.githooks/pre-commit` exporte l'index dans un dossier jetable, y vide
`generated/`, le régénère depuis les sources indexées, puis compare (0,3 s, sans les tests). Le commit est
donc jugé sur ce qu'il contient : un commit partiel cohérent passe, une source indexée sans sa
régénération est refusée, un fichier orphelin de `generated/` apparaît comme supprimé, et l'arbre de
travail n'est jamais touché. À la moindre différence, il affiche les fichiers en cause puis :

```
commit refusé : generated/ indexé diffère de ce que produisent les sources indexées (L1-21).
generated/ ne s'édite pas à la main : régénérer (make tokens motion energie shaders), git add generated/,
puis recommencer le commit.
```

Une génération qui échoue sur les sources indexées est refusée à part, sortie des générateurs à l'appui.

`make install` l'active en posant `core.hooksPath = .githooks` dans la configuration du dépôt ; une autre
valeur déjà présente est refusée. Le chemin est relatif : les arbres secondaires des sous-agents sont
couverts sans geste. Le crochet n'est qu'une alerte précoce : `git commit --no-verify` le saute, et Claude
y est autorisé.

**2. Le contrôle GitHub, à la fusion.** `.github/workflows/controle.yml` lance `make check` complet sur
chaque PR vers `main`, dans un conteneur `archlinux:latest`, sous un compte ordinaire (`deploy.py` refuse
root). Les tests de polices et de session s'y sautent, faute de `fc-match` et de `hyprctl`. La règle de
`main` (*ruleset*), versionnée dans `setup/github/regle-main.json`, exige la tâche `controle` avant toute
fusion et refuse tout push direct sur `main` ; les étiquettes ne sont pas visées. Elle vit sur GitHub :
une réinstallation ne la perd pas. Pour la créer, puis pour la mettre à jour après un changement du
fichier :

```bash
gh api -X POST repos/JuNeI23/DuneI/rulesets --input setup/github/regle-main.json
id=$(gh api repos/JuNeI23/DuneI/rulesets --jq '.[] | select(.name | startswith("main :")) | .id')
gh api -X PUT "repos/JuNeI23/DuneI/rulesets/$id" --input setup/github/regle-main.json
```

**Une PR sans code saute `make check`** (D431). Quand elle ne touche que des fichiers `.md`, la tâche `controle` passe au vert
sans rien lancer. Tout autre fichier, une erreur de git ou un lancement à la main mènent au contrôle complet.

**Passer outre est réservé à JuneI** : `gh pr merge <n> --merge --admin`, administrateur, par PR
seulement. Claude ne le fait jamais ; ses réglages (`dunei-atelier`, `claude/settings.json`) refusent
`gh pr merge` portant `--admin` et toute commande `gh api` qui contient `merge`. Le motif vaut pour le texte
entier d'une commande composée : y citer ces mots suffit à la faire refuser.

**Recette du 2026-10-19.** `make install` a posé `core.hooksPath` ; une retouche de `generated/tokens.css`
a été refusée au commit, `HEAD` inchangé. La relecture finale a fait juger le crochet sur l'index plutôt que
sur l'arbre de travail, qui laissait passer un commit dont la source indexée n'était pas régénérée. Le contrôle passe en 46 s (506 tests, 7 sautés). Il a d'abord
échoué sur 13 tests : il installait `luajit`, sans `math.type` ; il installe `lua` 5.5, l'interpréteur de
Hyprland. Règle appliquée (identifiant 25405488). Une PR jetable au fichier généré retouché, validée avec
`--no-verify`, a eu son contrôle rouge et sa fusion refusée (« the base branch policy prohibits the
merge ») ; un push direct d'un commit vide sur `main` a été refusé (GH013). Les deux refus de Claude Code
ont arrêté leurs commandes avant tout envoi, essayés sur une PR inexistante.

## Les tokens de la coque — L2-34

La coque du lot 2 est écrite en QML sur Quickshell (D80). Ses éléments prennent leurs valeurs de design dans
un fichier généré, jamais dans le QML (D81).

**Quickshell après une montée de Qt.** Quickshell se sert d'interfaces internes de Qt, qui changent d'une version mineure
à l'autre : compilé contre une version et lancé sous une autre, il l'écrit au journal à chaque démarrage, ce qui fait
échouer `test_barre`, et risque de planter. Tant qu'Arch n'a pas recompilé le paquet, on le recompile sur place, sur le
disque et non dans `/tmp`, qui tient en mémoire vive, avec quatre compilations à la fois sous un plafond de mémoire : le
3 décembre 2026, douze compilations parallèles dans `/tmp` ont figé `caladan`.

```sh
git clone https://gitlab.archlinux.org/archlinux/packaging/packages/quickshell.git ~/.cache/dunei-construction/quickshell
cd ~/.cache/dunei-construction/quickshell
sed -i -e 's|^source=.*|source=("$pkgname::git+$url#commit=4f508be500dea6e5732cc3d50382a0048b17e7b1")|' -e "s|^sha256sums=.*|sha256sums=('SKIP')|" PKGBUILD
sudo pacman -S --needed --asdeps cli11 cmake ninja vulkan-headers gcc pkgconf debugedit
CMAKE_BUILD_PARALLEL_LEVEL=4 systemd-run --user --scope -p MemoryMax=6G -p MemorySwapMax=0 nice -n 19 makepkg -f
sudo pacman -U quickshell-<version>-x86_64.pkg.tar.zst
systemctl --user restart dunei-coque
```

Le paquet garde le numéro de version officiel : la prochaine publication d'Arch le remplace d'elle-même.

**Le `sed` et la somme de contrôle (D418).** Depuis le 25 décembre 2026, le site de Quickshell sert la même archive sous un
autre nom de dossier : sa somme ne correspond plus à celle du `PKGBUILD` d'Arch, et `makepkg` s'arrête. Le `sed` prend le
code par l'identifiant de commit de la version 0.3.2, qui en fige le contenu ; il a été comparé, fichier par fichier, à
l'archive dont la somme avait été vérifiée. Il ne vaut que pour cette version : pour une autre, reprendre le commit de son
étiquette (`git ls-remote <url> 'refs/tags/v<version>^{}'`), et essayer d'abord sans lui. **Une somme fausse ne se contourne
jamais sans cette comparaison.**

### Fichiers et chemins

| Fichier | Source | Rôle |
| --- | --- | --- |
| `generated/coque-tokens.json` | `tokens.toml`, par `make tokens` | couleurs, états, matière, tailles |
| `generated/motion.json` | `motion.toml`, par `make motion` | ressorts et transitions |
| `generated/energie.json` | `energie.toml`, par `make energie` | seuils d'alerte de la batterie (L2-13) |
| `~/.config/dunei/coque-tokens.json`, `motion.json`, `energie.json` | `make install` | copies lues par la coque |

`make install` dépose ces trois fichiers (copie atomique par renommage) ; la variable `DUNEI_TOKENS_DIR`
remplace le dossier de lecture (sinon `$XDG_CONFIG_HOME/dunei`, sinon `~/.config/dunei`). Les fichiers portent
la marque « GÉNÉRÉ » en deuxième ligne et ne s'éditent jamais.

### Schéma de `coque-tokens.json`

Clés de premier niveau, en camelCase : `hue`, `color` (rôles, accent, sémantiques et catégorielles, en
hexadécimal sRGB), `states` (rôle de surface, puis sélection `none`, `active`, `inactive`, `activeMuted`, puis
interaction ; chaque feuille donne `fill` et `text`), `focus` (`color`, `colorMuted`, `width`, `offset`,
`rowOffset`), `disabled`, `elevation`, `material`, `render` (dont `hairlinePhysical`), `space`, `density`,
`radius`, `window`, `layout`, `breakpoints`, `typo`, `icons`. `Theme.stateColors(rôle, sélection,
interaction)` renvoie `{fill, text}`.

### Utilisation depuis le QML

`Theme` est un singleton du module `coque/Theme`. Il surveille les deux fichiers : un renommage atomique les
remplace et la surveillance continue ; un fichier illisible ou incomplet est ignoré avec un avertissement au
journal, les valeurs précédentes sont gardées ; un fichier absent donne une erreur lisible et `Theme.ready`
reste faux. Les objets lus dans `Theme` reviennent avec leurs clés **triées par ordre alphabétique** : un
consommateur qui veut un ordre (sélections, interactions) le pose lui-même. `Theme.hairline(dpr)` donne
l'épaisseur d'un liseré, un pixel physique quand `render.hairlinePhysical` est vrai. Un consommateur qui crée
une fenêtre à `Theme.ready` utilise `LazyLoader` en `activeAsync`.

### Choix d'import

Quickshell 0.3.2 sert la coque par un système de fichiers virtuel limité à sa racine : `import "../"` depuis
`essai/` laisse `Theme` indéfini. Chaque coque qui consomme `Theme` porte donc un lien symbolique relatif sous
sa racine (`coque/Theme/essai/Theme -> ..`, `coque/outils/planche/Theme -> ../../Theme`) et écrit
`import "Theme"`. Le lien de `essai` forme une boucle : `tests/test_crochet.py` copie les liens comme liens.

### Planche de contrôle

```bash
coque/outils/planche/planche.sh            # teinte de la machine
coque/outils/planche/planche.sh 265        # teinte simulée
coque/outils/planche/planche.sh teinte 200 # planche ouverte : la planche bascule
coque/outils/mesure.sh coque/outils/planche 10   # processeur au repos, RSS et PSS
```

Elle génère un brouillon (`${XDG_RUNTIME_DIR:-/tmp}/dunei-planche`, `DUNEI_PLANCHE_DIR` pour le changer, jamais
`generated/`) et lance Quickshell dessus. Détail dans `coque/outils/planche/README.md`.

### Recette du 2026-10-22

Validée à l'écran par JuneI : couleurs identiques au fond du bureau, bascule de teinte d'un bloc, transitions
du bouton d'essai, anneau de focus à l'accent autonome, arêtes nettes à l'échelle 1,25. La comparaison à GTK n'a
pas pu se faire à l'écran, aucune application GTK n'étant installée ; elle a été faite contre le fond du bureau,
et les valeurs générées sont identiques (`#120601`, `#1b0e06`, `#a35300`).

Les transitions du bouton d'essai (survol, pression, bascules de sélection et d'activation) ont été validées à
l'écran par JuneI. Le cas du fichier corrompu (design, § 9.4) est couvert par un test automatique
(`test_contenu_corrompu`) et a été vérifié par Claude sur la planche ouverte ; il n'a pas été rejoué par
JuneI.

| Relevé (`caladan`, planche ouverte, sans interaction) | Valeur |
| --- | --- |
| Processeur au repos, sur 10 s | 0,0 à 0,1 % |
| PSS de la planche | 232 Mio (RSS 295 Mio) |
| PSS de la maquette `proto/ilot` | 157 Mio |
| PSS de la coque d'essai de `Theme`, sans fenêtre | 114 Mio |
| Part de l'ombre portée (`MultiEffect`) | environ 6 Mio |

L'écart de 75 Mio entre la planche et la maquette de l'îlot n'a pas de cause trouvée ; il est noté pour le suivi
de D80 (sobriété), la planche étant lancée à la demande.

### Mineures reportées

À reprendre en passant : `_camel_keys` ne descend pas dans les listes de tables ; `density` est lu sans `?.` ;
dans l'émetteur Quickshell, `_focus` refait à la main le décalage de chroma de `decale` pour `colorMuted`, et
les quatre branches de sélection des états sont toutes calculées avant que la bonne soit choisie ; dans
`deploy.py`, la cible `make` conseillée pour une source manquante se déduit du nom `motion.json` et non du
tuple `COQUE` ; `Theme` ne vérifie que trois groupes de premier niveau (`_generated`, `color`, `states`) : la
validation complète se réglera avec L2-26, par un numéro de version de schéma écrit par le générateur (**réglé : `_schema`, validé par `Theme.qml`, D264**) ; texte
désactivé et survol de `inactive` et `activeMuted` non testés ; `planche.sh` ne refuse que `generated/` exact,
pas un sous-dossier ; `mesure.sh` rapproche une instance par sous-chaîne d'identifiant ; l'ombre e3 de la
planche est approchée. Rien de cela ne bloque L2-01.

Corrigé à la relecture finale : `seen.tokens` de `ColorSpring` est maintenant rafraîchi un tour de boucle après
chaque nouvel objet de tokens, de sorte qu'une relecture à contenu identique (chaque `make install`) ne fait
plus sauter le changement d'état suivant, et qu'un ressort en vol dont la cible ne change pas se pose sur
elle ; `test_relecture_identique` et `test_relecture_en_vol` le vérifient. `mesure.sh` lit le temps processeur
après la dernière « ) » de `/proc/<pid>/stat`, un nom de processus pouvant contenir des espaces.

### Points ouverts pour L2-01

- `ColorSpring` prend toujours le ressort `transitions.state.in`. Or `motion.toml` donne à `state` un
  `exit_ratio` de 0,70, conformément à la bible (« La sortie vaut environ 70 % de l'entrée ») : L2-01 doit
  décider si le retour au repos (fin de survol, relâchement) est une sortie, servie par le ressort `out`, et
  donner à `ColorSpring` le moyen de choisir son ressort selon le sens du changement. *Tranché par JuneI à
  l'écran : le retour au repos prend le ressort `in` (D82).*

## La bibliothèque de composants — L2-01

Toute la coque s'assemble à partir du module QML `coque/Composants`, voisin de `coque/Theme` : les sept
primitives de la bible (chapitre 7), les six états composables (L2-02), le modificateur `inactive` (L2-03), les
contrôles de couche 1 qui en sont des assemblages et les compléments à la manière de macOS que JuneI a
demandés à l'écran. Aucune valeur de design n'y est écrite : tout se lit dans `Theme` (D81, D82). La conception
est `docs/superpowers/specs/2026-10-23-composants-design.md`.

### Inventaire du module

| Rôle | Fichiers |
| --- | --- |
| Règles d'états, sans état ni singleton | `etats.js` : héritage par remontée, cran des contrôles, lecture de l'interaction et de la sélection, niveau d'élévation d'un rôle |
| Moteur d'état d'un contrôle | `Etat` : clés de `Theme.stateColors`, fond et texte animés par deux `ColorSpring` au ressort `transitions.state.in`, figés quand le contrôle ne les peint pas (`peintFond`, `peintTexte`) ; `texteNeutre`, le texte sans sélection des libellés |
| `surface` | `Surface` : fond d'un conteneur, source de `dnRole` et de `dnInactive` pour ses descendants ; `Separateur` ; `Progression` (déterminée) |
| `text`, `icon` | `Texte` ; `Icone` (symboliques recolorées par `ColorImage`, seul fichier à importer `QtQuick.Controls.impl`) |
| `interactive` | `Bouton` (avec `principal`), `Case`, `Radio`, `Interrupteur`, `Onglet` et sa barre `Onglets`, `Curseur`, `Jauge`, `Bascule` (bascule à glyphe) |
| `field` | `Champ` ; `Recherche` (champ en pilule, loupe, effacement) ; `Compteur` (nombre et stepper) |
| `row` | `Rangee` ; `Liste` (un seul arrêt de tabulation, flèches à l'intérieur) |
| `overlay` | `Overlay`, en trois familles : attention, contextuel et infobulle (sans focus, fermée au départ du pointeur ou au clic) ; `Overlays`, singleton qui garde une seule attention ouverte ; `FenetreAttention`, interne, absente de `qmldir` ; `Deroulant`, bâti sur un overlay contextuel, et `Infobulle`, sur un overlay de la famille infobulle |
| Autres compléments | `Pastilles` (fermer, réduire, agrandir), `Activite` (indicateur en trois grains), `Depliable` (section dépliable) |
| Formes dessinées et focus | `Coche`, `Chevron` (tracés `QtQuick.Shapes`) ; `AnneauFocus` (anneau extérieur, réservé au clavier) |

`qmldir` exporte trente types, dont le singleton `Overlays`. Chaque fichier ouvre par un en-tête qui donne son
rôle, ses entrées, ses sorties, ses erreurs et ses dépendances.

### Importer la bibliothèque

Quickshell ne résout pas un module situé au-dessus de la racine de la coque lancée. Une coque qui consomme la
bibliothèque porte donc deux liens symboliques relatifs sous sa racine, côte à côte, puis les importe par leur
nom ; les fichiers de `Composants` importent `"../Theme"`, si bien qu'il n'existe qu'un seul singleton `Theme`.

```bash
# Depuis la racine de la coque, par exemple coque/outils/planche :
ln -s ../../Theme Theme
ln -s ../../Composants Composants
```

```qml
//@ pragma IconTheme Adwaita
import "Theme"
import "Composants"
```

La directive `IconTheme` choisit le thème d'icônes, Adwaita jusqu'à L4-12 ; sans elle, `Icone` ne trouve aucune
symbolique. La racine d'une surface est une `Surface` qui déclare son `role` (`surfaceWindow`, `surfacePanel`,
`surfaceRaised`) : les contrôles en déduisent le leur, un cran au-dessus (`controlRaised` sur un conteneur
E3), et l'on ne déclare jamais de rôle à la main sur un contrôle. Un conteneur passe ses descendants en
inactif par `dnInactive: true`. Une `PanelWindow` ne reçoit pas le clavier par défaut : chaque surface déclare
son régime (`OnDemand` au clic, `Exclusive` pour une attention).

### La planche

La planche de contrôle de L2-34 porte désormais deux onglets, « Tokens » et « Composants ». La page Composants
montre chaque primitive et chaque contrôle dans une grille d'états (repos, survol, pressé, désactivé, focus
clavier) à côté d'un exemplaire vivant, puis deux panneaux identiques, le second sous `dnInactive`. Seule la
page visible existe ; l'indicateur d'activité vivant est arrêté par défaut ; les overlays, le menu du
déroulant et l'infobulle ne s'ouvrent qu'à la main. Le détail est dans `coque/outils/planche/README.md`.

```bash
coque/outils/planche/planche.sh                                    # ouvre la planche
qs ipc -p coque/outils/planche call planche onglet composants      # ou tokens
qs ipc -p coque/outils/planche call planche defile 1200            # rend l'ordonnée atteinte
qs ipc -p coque/outils/planche call planche capture /chemin/absolu.png
coque/outils/mesure.sh coque/outils/planche 10                     # processeur au repos, RSS et PSS
```

`capture` enregistre la page entière, rendue par la fenêtre elle-même, en pixels physiques : elle ne dépend ni
du défilement ni de ce qui recouvre la fenêtre. C'est la voie à prendre plutôt que `grim` quand une capture
d'écran saisirait le bureau de JuneI.

### Les tests et leurs coques d'essai

| Fichier | Ce qu'il éprouve |
| --- | --- |
| `tests/test_coque_composants.py` | 58 tests dans un vrai Quickshell : règles d'états, héritage et reparentage, cran, import d'un seul `Theme`, ressorts figés des couleurs non peintes, chaque contrôle, listes, exclusivité de l'attention, overlays fermés sans erreur, puis, au clavier, tabulation, barre d'onglets à un arrêt, curseur de texte, jauge, compteur, déroulant, recherche, dépliable, bascule, infobulle et pastilles |
| `tests/test_coque_qml.py` | aucune valeur de design dans le QML, ni couleur construite ou dérivée (`Qt.tint`, `Qt.darker`, `Qt.lighter`…), `ColorSpring` seul exempté |
| `tests/test_quickshell_emitter.py` | cotes des contrôles dans les deux densités, rôle `controlRaised` et son texte `text-emphasis` à Lc ≥ 90 au repos, au survol et à la pression, variantes des pastilles et contraste de leur glyphe |
| `tests/test_motion_checks.py`, `tests/test_motion_generate.py` | sections `[delays]`, `[periods]` et `[spinner]` de `motion.toml` |

Deux coques d'essai servent ces tests et restent dans le dépôt. `coque/Composants/essai` instancie la
bibliothèque sans aucune fenêtre et répond aux appels IPC par le journal. `coque/Composants/essai/clavier`
ouvre une vraie fenêtre sous la plateforme `offscreen`, invisible, et y synthétise touches et mouvements du
pointeur par le `TestEvent` de QtTest. Elle journalise sa plateforme dès son chargement et ne construit sa
fenêtre que sous `offscreen` : lancée ailleurs, elle n'ouvre rien, et le test échoue en nommant la plateforme
(`test_garde_hors_offscreen`). Aucune touche synthétique n'atteint ainsi le bureau. Comme ceux de `Theme`, les
tests de la bibliothèque (`CoqueComposantsTest`) sont ignorés sans session Wayland ou sans Quickshell ; ceux du
clavier (`CoqueClavierTest`), dont la fenêtre est offscreen, n'exigent que Quickshell. Le contrôle GitHub, qui
n'a pas Quickshell, les ignore tous.

```bash
make test                                              # toute la suite
python -m unittest tests.test_coque_composants         # la bibliothèque seule
```

### Relevés

Relevés par `coque/outils/mesure.sh` sur `caladan` (eDP-1 à 60 Hz, échelle 1,25), sans interaction, processeur
sur 10 s.

| Relevé | Processeur | RSS | PSS |
| --- | --- | --- | --- |
| Planche relancée, page Tokens (2026-10-23) | 0,0 % | 321,7 Mio | 205,3 Mio |
| Planche, page Composants (2026-10-23) | 0,0 % | 356,8 Mio | 240,3 Mio |
| Planche, page Composants complète, indicateurs arrêtés (2026-10-24) | 0,0 % | 404,6 Mio | 290,7 Mio |
| Indicateur d'activité dans une fenêtre de popover (320 × 200), arrêté | 0,0 à 0,1 % | 271 Mio | 134 Mio |
| Même fenêtre, trois grains en marche | 4,2 % | 268 Mio | 133 Mio |

L'indicateur coûte environ 4 % d'un cœur en marche, quelle que soit sa forme : c'est le prix d'une fenêtre qui
produit soixante images par seconde, non celui du dessin. La roue d'une première version en coûtait 5,8 à
6,6 % sur la planche. D'où la règle : un indicateur ne s'anime que visible et en marche (D80). La page
Composants a gagné environ 50 Mio de PSS entre les deux relevés de la planche, avec les compléments à la macOS ;
le chargement à la demande en plafonne le pic, mais l'allocateur ne rend pas au système la mémoire libérée
(D82).

### Relevé d'un overlay d'attention

Planche sur la page Composants, `mesure.sh` sur 10 s, le 2026-10-24. JuneI a ouvert l'attention puis l'a fermée
par Échap ; l'ouverture depuis `FenetreAttention.qml` et la fermeture du déroulant par un nouveau clic sur son
bouton sont validées à l'écran.

| Attention | Processeur | PSS |
| --- | --- | --- |
| Fermée | 0,0 % | 294,0 Mio |
| Ouverte | 0,8 % | 295,8 Mio |
| Refermée | 0,0 % | 291,6 Mio |

La fenêtre construite à l'ouverture est bien détruite à la fermeture : la mémoire revient sous son niveau de
départ. Le flou et l'opacité du voile restent à L2-35.

### Ce qui reste à voir à l'écran

- Le glyphe d'agrandissement à 12 px ; le curseur natif du compteur éditable.
- La bascule éteinte pressée, qui se fond dans son fond ; le chevron de la section dépliable en retrait de 8.
- Le contour d'une liste, qui pourrait réapparaître quand sa fenêtre redevient active (Qt 6.12 ne donne pas la
  raison du focus).

## Les thèmes statiques — L2-40

La coque offre trois thèmes, chacun une **famille** (*thématisée*, dont les gris portent la teinte du fond d'écran,
ou *dominante*, dont les gris sont neutres) et un **moment** (*nuit* ou *jour*) : thématisée nuit, dominante nuit
et dominante jour. Le jour thématisé est retiré jusqu'au lot 4 (D102, L2-50) ; un couple retiré se déclare dans
`theme.exclus` de `tokens.toml`. Ils sont tous précalculés dans
`coque-tokens.json` ; en choisir un ne demande ni Python ni le dépôt. Le contrat est au journal (D83, D84) et la
conception est `docs/superpowers/specs/2026-10-24-themes-statiques-design.md`.

### Où vit le choix

Le thème actif est dans `~/.config/dunei/theme.json` (ou `$DUNEI_TOKENS_DIR/theme.json`) :
`{ "famille": "dominante", "moment": "jour" }`. Ce fichier appartient à la machine : `make install` ne l'écrit ni ne
l'écrase, et il n'entre pas dans le dépôt. Absent, vide ou portant un nom inconnu, il vaut le défaut,
`thematisee` et `nuit` ; la coque le signale une fois dans le journal de Quickshell et ne plante pas. S'il nomme un
couple retiré (`thematisee` et `jour`), la coque garde le moment et applique la première famille qui l'offre, la
dominante jour, et le note une fois au journal (« retiré »). La coque
surveille ce fichier et bascule d'un bloc, sans animation.

### La commande `dunei-theme`

Liée dans `~/.local/bin` par `make install`, comme `dunei-maj`. Elle valide les noms contre les familles et
moments de `coque-tokens.json` (lus avec `jq`) et écrit `theme.json` par un fichier temporaire puis un renommage.

| Appel | Effet |
| --- | --- |
| `dunei-theme` | affiche « famille moment » actifs |
| `dunei-theme jour` / `nuit` | change de moment, garde la famille |
| `dunei-theme bascule` | passe au moment opposé |
| `dunei-theme famille <nom>` | change de famille (`thematisee`, `dominante`), garde le moment |

Un couple retiré n'est jamais écrit : la commande garde le moment et prend la première famille qui l'offre. Depuis
la thématisée nuit, `bascule` et `jour` mènent donc à la dominante jour, et `famille thematisee` au jour laisse la
dominante jour.

Codes de sortie : 0 en cas de succès ; 2 pour un argument ou un nom inconnu (`theme.json` reste intact) ; 1 si
`coque-tokens.json` est introuvable, auquel cas il faut lancer `make install` (rien n'est écrit). La teinte reste
une affaire de régénération (`make tokens`, `make install`) ; le thème n'en est pas une.

### La planche

`coque/outils/planche/planche.sh theme <famille> <moment>` appelle `dunei-theme` sur le brouillon de la planche
(`$XDG_RUNTIME_DIR/dunei-planche`) sans toucher `~/.config/dunei/theme.json` : la planche ouverte bascule d'un
bloc. Le brouillon doit exister (`planche.sh <teinte>` d'abord) ; `planche.sh teinte 200` change la teinte à
chaud, l'onglet se choisit par `qs ipc -p coque/outils/planche call planche onglet composants`. Elle ne montre
plus les couleurs des pastilles, qui ne dépendent d'aucun thème.

### Relevés

- Bascule d'un thème à l'autre sur la planche : environ 5 ticks de processeur (0,05 s) ; le processus `qs` revient
  à 0 tick au repos, avant comme après (D80). Mémoire résidente : 402 Mo, planche entière.
- Suite de tests : 645, `make check` vert. `make golden` : la nuit thématisée a changé une fois, volontairement,
  quand JuneI a fait descendre sa chroma neutre de 0,020 à 0,014 (les cibles des applications suivent).
- Validé à l'écran par JuneI en six passes, sur la teinte 55 de `caladan` : valeurs et raisons au journal.

### Ce qui reste à voir

- Les reliquats du backlog (L2-44) : `Compteur` et piste de la `Jauge` sans contour au jour, sélection inactive
  d'une liste presque invisible au jour, texte des contrôles du jour thématisé jusqu'à Lc 65 au survol et à la
  pression, disque et poignée désactivés qui ne s'animent plus.
- Aucun test ne couvre la suppression de `theme.json` pendant l'exécution de la coque.
- Le bouton jour/nuit et l'écran de paramètres, qui appelleront `dunei-theme`, sont hors de cette feature.

## L'élévation — L2-04, L2-05

La matière des surfaces de la coque : sheen tramé, liserés, ombres, champ creusé, et verre dépoli **le jour
seulement** — la nuit, les surfaces E2 et E3 sont opaques. Les raisons sont au journal (D85 à D88) ; la conception est
`docs/superpowers/specs/2026-10-25-elevation-design.md` (v1.2).

### Le shader du matériau

`coque/Composants/Materiau.qml` peint en une passe le fond d'une surface E2 ou E3, son sheen tramé (bruit IGN), ses
coins et ses liserés, ou le creux d'un champ, par le fragment shader `coque/Theme/materiau.frag`. Qt le charge sous
forme compilée (`.qsb`) :

```bash
make shaders     # /usr/lib/qt6/bin/qsb --qt6 -o generated/materiau.frag.qsb coque/Theme/materiau.frag, puis
                 # sha256sum coque/Theme/materiau.frag > generated/materiau.frag.sha256
```

- `qsb` vient de `qt6-shadertools` (déclaré dans `paquets.toml` et installé par le contrôle GitHub) ; il est hors du
  `PATH`, d'où son chemin complet dans le `Makefile`.
- Le `.qsb` est **versionné dans `generated/`**, avec l'empreinte SHA-256 de sa source
  (`generated/materiau.frag.sha256`). `make shaders` fait partie de `make generes` mais **ne recompile que si la
  source ne répond plus à l'empreinte** : les octets du `.qsb` (SPIR-V et traductions) changent avec la version de
  `qt6-shadertools`, et le contrôle sur `main` installe celle du jour, qui peut devancer celle de caladan. Le crochet
  et le contrôle jugent donc le `.qsb` par l'empreinte, jamais par ses octets ; `tests/test_shader.py` vérifie en
  plus que la source compile avec le `qsb` du poste et que la réflexion (`qsb --dump` : entrées, sorties, uniformes)
  est celle du `.qsb` versionné (D85). `make install` ne dépend pas de `make shaders` : une machine sans
  `qt6-shadertools` s'installe avec le `.qsb` versionné.
- **Après une retouche de `materiau.frag`** : `make shaders`, qui recompile et réécrit l'empreinte, puis
  `git add coque/Theme/materiau.frag generated/materiau.frag.qsb generated/materiau.frag.sha256`. Sans cela, le
  crochet refuse le commit (l'empreinte indexée ne répond plus à la source). Une mise à jour de `qt6-shadertools`
  seule n'exige rien : le `.qsb` versionné reste valable tant que sa réflexion ne change pas ; pour l'aligner quand
  même sur la nouvelle version, supprimer `generated/materiau.frag.sha256`, puis `make shaders`.
- `deploy.py` copie `generated/materiau.frag.qsb` vers `~/.config/dunei/`, à côté de `coque-tokens.json` ;
  `Materiau.qml` le charge par `Theme.fichier("materiau.frag.qsb")`. La planche et le banc du verre le copient dans
  leur brouillon. Un shader absent se signale au chargement, dans le journal de Quickshell.
- Les uniformes portent des noms ASCII (`liserClair`, `liserSombre`) : GLSL refuse les lettres accentuées.
- L'opacité du verre passe par `opacity` (`qt_Opacity` dans le shader) : un `Materiau` de verre ne porte pas
  d'enfants.

### Les règles de calque du verre

Hyprland floute ce qui se trouve derrière une surface de calque dont l'alpha dépasse `ignore_alpha`. Les règles sont
générées depuis `[glass]` de `tokens.toml` :

- `generated/hyprland-layers.lua` : une règle `dunei-verre-<namespace>` par namespace (`dunei-barre`,
  `dunei-attention`, `dunei-attention-selecteur`, `dunei-attention-deconnexion`, `dunei-attention-lanceur`), avec
  `blur`, `blur_popups`, `ignore_alpha = 0.58`, et `xray` sur `dunei-barre` seule ;
- `generated/hyprland-tokens.lua` : le flou global (`decoration.blur`, taille 8, deux passes, `popups = false`, pour
  ne pas flouter les popups des applications) ;
- `config/hypr/modules/regles.lua` applique la liste par une boucle :
  `for _, rule in ipairs(layers) do hl.layer_rule(rule) end`.

Chaque fenêtre de coque qui est un calque porte son namespace (`WlrLayershell.namespace`), fixé avant d'être
connectée ; les menus, popovers et infobulles sont des popups, floutés par `blur_popups` sous leur calque parent.
Les règles restent actives la nuit, où le verre est opaque. Un nouveau namespace s'ajoute à `[glass].namespaces`,
puis `make tokens` et `make install`. Vérification : `hyprctl layers` montre les namespaces `dunei-*` ;
`hyprctl layerrules` n'existe pas en 0.56.

Le générateur refuse un `ignore_alpha` qui ne serait pas strictement compris entre l'alpha de ce qui ne doit pas être
flouté (ombre et voile `material.shade`, 0,36 ; voile `render.scrim`, 0,55) et l'opacité minimale du verre sur tous
les moments (0,85, le jour).

### Le texte de la coque

Chaque `shell.qml` de `coque/` (hors coques d'essai) commence par la directive
`//@ pragma Env QSG_DISTANCEFIELD_ANTIALIASING=gray`, qui rend le texte de ce processus en niveaux de gris ; sans elle,
le texte du verre porte des franges colorées. `QT_SUBPIXEL_AA_TYPE=none` et le `rgba=none` de fontconfig n'y font
rien. `tests/test_coque_composants.py` (`CoqueRenduTexteTest`) l'exige : la coque de L2-08 devra la porter.

### Le banc d'essai du verre

`coque/outils/verre/` est un outil de développement, gardé après L2-08 : une fausse barre de 32 px en haut de
l'écran, au namespace `dunei-barre`, en verre, avec quatre boutons qui ouvrent un menu, un popover, une infobulle et
un menu contre le bord droit (serrage du cadre dans l'écran). Mode d'emploi détaillé dans son `README.md`.

```bash
coque/outils/verre/verre.sh                             # thème de la machine
coque/outils/verre/verre.sh theme <famille> <moment>    # banc ouvert : bascule jour ou nuit
qs -p coque/outils/verre ipc call verre basculer menu   # ouvre ou ferme sans geste (droite, popover, bulle)
```

- Le script génère les tokens dans `${XDG_RUNTIME_DIR:-/tmp}/dunei-verre` (`DUNEI_VERRE_DIR` le remplace), y copie le
  `.qsb`, puis lance `qs -n -p coque/outils/verre` ; `generated/` n'est jamais touché.
- Il porte le namespace de la barre : il ne tourne pas en même temps qu'elle. Ouvert, il réserve 32 px en haut de
  l'écran ; Ctrl+C dans son terminal les rend.
- Un menu ou un popover ouvert prend le clavier (`HyprlandFocusGrab`) : le refermer aussitôt.
- Pour prouver le flou, un fond uni ne suffit pas : il faut un bureau à motif (des rayures non floutées varieraient
  d'environ 38 niveaux sous une barre à 15 % de transparence).

### Relevés

- `hyprctl layers` : `namespace: dunei-barre`, calque du haut, 1536 × 32 sur eDP-1 à l'échelle 1,25.
- Texte du banc : écart maximal entre canaux R, G, B des bords de glyphes de 137 sans la directive, 0 avec.
- Validé à l'écran par JuneI en deux recettes, le 2026-10-25 : opaque la nuit, verre le jour, écart sous l'ancre,
  menus sans contour, rangées transparentes, texte net. Suite de tests : `make check` vert.
- La consommation de la coque avec le verre n'a pas été relevée en chiffres (reliquat, L2-45).


### Le banc imbriqué du flou des surfaces surgissantes (L2-58)

Pour juger, image par image, ce que Hyprland fait du verre d'une fenêtre surgissante sans rien changer à l'écran de
JuneI, le banc du verre tourne dans un Hyprland imbriqué, lancé muet sur le bureau 4, réduit aux jetons, ressorts et
règles de calque de DuneI, et filmé sur une sortie sans écran au-dessus d'un fond rayé (D352). Les fichiers vivent dans
un dossier de brouillon ; aucun n'entre dans le dépôt.

```lua
-- hyprland.lua du Hyprland imbriqué : seulement le verre et le mouvement de DuneI.
package.path = os.getenv("HOME") .. "/.config/hypr/?.lua;" .. package.path
hl.config(require("generated.hyprland-tokens"))
require("modules.motion").apply(false)
for _, r in ipairs(require("generated.hyprland-layers")) do hl.layer_rule(r) end
hl.config({ misc = { disable_hyprland_logo = true } })
```

```bash
# Lancement muet, puis sortie sans tête à l'échelle de caladan, la fenêtre imbriquée désactivée.
hyprctl dispatch 'hl.dsp.exec_cmd("Hyprland -c <brouillon>/hyprland.lua", { workspace = "4 silent" })'
export HYPRLAND_INSTANCE_SIGNATURE=<signature de la seconde ligne de « hyprctl instances »>
hyprctl output create headless ESSAI
hyprctl eval 'hl.monitor({ output = "WAYLAND-1", disabled = true })'
hyprctl eval 'hl.monitor({ output = "ESSAI", mode = "1920x1200", position = "0x0", scale = 1.25 })'
# Fond rayé (calque Background, raies verticales noires et blanches de 2 px), puis banc du verre, sans verre.sh, qui
# refuse de tourner à côté de la coque de session : tokens générés dans le brouillon par generate_tokens.py et
# generate_motion.py, shader copié de generated/.
export WAYLAND_DISPLAY=<socket de l'instance imbriquée, wayland-2 en général>
qs -n -p <brouillon>/fond &
DUNEI_TOKENS_DIR=<brouillon>/verre qs -n -p coque/outils/verre &
# Film : trois boucles grim en parallèle sur un bandeau autour de la bulle, pendant une bascule.
grim -t ppm -g "140,30 100x35" <film>/$(date +%s%N).ppm
qs -p coque/outils/verre ipc call verre basculer bulle
```

- **Mesure.** Pour chaque image, la netteté du fond sous la bulle (moyenne des écarts horizontaux de luminance) et sa
  luminance. Le flou garde la luminance moyenne : celle-ci donne la part de verre, et une netteté au-delà du mélange de
  la bulle floutée et des raies nues prouve un verre sans flou. L'ombre, qui assombrit les raies sans les flouter,
  fausse ce calcul quand elle déborde dans la zone mesurée : on juge alors les images agrandies.
- **Limite.** Le banc ne filme pas la cadence : un calque animé en continu n'y change d'image qu'environ toutes les
  72 ms, avec des trous jusqu'à 350 ms. La fluidité se relève côté Qt (`frameSwapped` de la fenêtre) et se juge à
  l'écran.
- **Fermeture.** Tuer les deux `qs` et le Hyprland imbriqué par leur PID ; un `pkill -f` sur un motif de chemin tue
  aussi l'interpréteur qui le lance.
- **Relevé du 6 décembre 2026.** Avant L2-58, Hyprland ne fondait pas l'apparition de l'infobulle, mais coupait son
  flou dès la première image de sa fermeture. Après L2-58, chaque image de la croissance et du repli montre un verre
  flouté, et plus aucune trace ne suit la fermeture.
### Ce qui reste à voir

Les reliquats du backlog (L2-45) : liserés qui ne suivent pas l'arc des coins et liseré clair sur un quart de pixel
(échelle 1,25), ombre E3 qui transparaît sous le verre du jour, champ du `Compteur` sans ombre interne, ancre qui
bouge pendant l'ouverture, serrage vertical laissé au compositeur, tests et robustesse du générateur.

## La barre système et la coque de session — L2-08, L2-09

La première pièce de la coque que JuneI voit en permanence : une barre transparente, sans fond ni capsule, sur le
modèle de la barre des menus de macOS. Les raisons sont au journal (D89 à D95) ; la conception est
`docs/superpowers/specs/2026-10-26-barre-systeme-design.md` (v1.2).

### Ce que fait `make install`

| Fichier du dépôt | Destination | Rôle |
| --- | --- | --- |
| `config/systemd/user/dunei-coque.service` | `~/.config/systemd/user/` | Unité de la coque de session : `qs -n -c dunei`, rattachée à `graphical-session.target`, relancée en cas d'échec (D94) |
| `session.toml` | lu par `deploy.py` | Ligne `dunei-coque.service` ajoutée à la liste blanche de la session (D50), après `nm-applet.service` |
| `coque/` | `~/.config/quickshell/dunei` (lien) | Dossier de la coque, que `qs -c dunei` retrouve par son nom de configuration |
| `tokens.toml`, table `[bureau]` | `generated/coque-tokens.json` | Jeux de texte clair et foncé, seuil de luminance, logo, hauteur `bande` et `dossier` des images ; `namespace` sert à la règle de calque de `hyprland-layers.lua` ; `make tokens` les régénère |
| (écrit par `deploy.py`) | `~/.config/dunei/bureau.json` | État du fond du bureau : `{ "origine", "fond" }`, plus `"image"` avec l'origine `fond` (D90, D122) |

- `deploy.py` écrit `bureau.json` avec l'origine `theme` et la valeur de `tokens.bureau.fond` (`#0f0703`), et le
  réécrit tant que l'origine reste `theme`. Avec l'origine `fond`, que pose `dunei-fond` (L2-27), il le
  laisse intact. Un fichier illisible ou écrit par un tiers fait refuser `make install` avec un message, sans rien
  écraser ; la coque retombe alors sur `tokens.bureau.fond`.
- La coque se recharge d'elle-même quand `bureau.json` ou `theme.json` change (surveillance de fichier). Rien n'est
  sondé : le texte de la barre ne coûte aucun calcul au repos.
- Chaque `shell.qml` hors `essai/` porte `//@ pragma IconTheme Adwaita` et
  `//@ pragma Env QSG_DISTANCEFIELD_ANTIALIASING=gray` ; `tests/test_coque_qml.py` l'exige.

### Mode d'emploi

```bash
make install                                    # pose l'unité, le lien et bureau.json, active la coque
systemctl --user status dunei-coque.service     # active (running)
systemctl --user restart dunei-coque.service    # recharge la coque après une modification de coque/
journalctl --user -u dunei-coque.service -e     # erreurs QML éventuelles
```

- La barre fait 28 px et réserve 28 px : les fenêtres tuilées commencent dessous. De droite à gauche dans la rangée :
  paramètres, Bluetooth, VPN (seulement connecté), Wi-Fi, jour/nuit, batterie, notifications ; à gauche, le logo Arch
  et la date « lun. 26 oct. 14:32 ». Le centre est occupé par la presqu'île (voir plus bas).
- Seul le bouton jour/nuit réagit au clic (`dunei-theme bascule`). Un état coupé (notifications en « ne pas déranger »,
  Wi-Fi ou Bluetooth éteints) prend une forme barrée.
- Les bancs d'essai de `coque/Barre/essai/` et de `coque/outils/verre/` se lancent à la main. Le banc du verre partage
  le namespace `dunei-barre` : `verre.sh` refuse de démarrer tant que la coque de session tourne
  (`systemctl --user stop dunei-coque.service` d'abord).

### Pièges rencontrés

- **UPower** donne `percentage` sur 0–1 ; la barre normalise les deux échelles.
- **`font.features` posé sur une instance de `Texte`** supplante la liaison `font: Theme.police(…)` du composant : le
  texte retombe à 12 px. On passe par l'entrée `tabulaire` (D95).
- **`org.freedesktop.Notifications`** : la coque en est le serveur depuis L2-19 (D162) ; dunst est retiré et aucun autre serveur ne doit tourner.
- **Un masque `Region { item: … }` ne suit pas ses ancêtres** (Quickshell 0.3.2) : il ne se recalcule que sur la
  géométrie propre de l'item. Quand le Wi-Fi apparaît après coup, la rangée droite glisse et le masque reste sur le
  Wi-Fi : la barre semble inerte. Le masque se calcule donc à coordonnées cumulées, rangée par rangée (D100).

### Relevés

- Avant : aucune coque ne tournait. Après, au repos sur 30 s (`coque/outils/mesure.sh`) : `qs` à 0,0 % de processeur,
  PSS 158,8 Mio (RSS 303,8 Mio) ; `nmcli monitor` 2,9 Mio, `dbus-monitor` 0,3 Mio. Repère de D80 : 111 Mio pour une
  barre vide.
- Recette à l'écran validée par JuneI le 2026-10-26 : survol et appui du bouton jour/nuit (foncé au survol, orange
  d'accent à l'appui), bascule du thème, Wi-Fi et Bluetooth coupés puis rétablis, secteur débranché, « ne pas
  déranger » de dunst. Rendu jugé « parfait ».
- Masque de saisie (D100), vérifié le 2026-10-31 par la position réelle du curseur (`hyprctl cursorpos`) relevée
  pendant des captures `grim` de la zone droite : le survol doit allumer la lune, et elle seule. Un balayage par
  `hyprctl dispatch movecursor` ne déclenche aucun survol et ne vaut pas pour ce test ; la vérification se fait à la
  main, curseur posé par JuneI. Validé après un redémarrage de la coque ; **à constater après un vrai réveil**.
- **Non couvert : le VPN.** Aucun VPN n'est configuré sur caladan ; à éprouver quand il en existera un.

### La presqu'île — L2-46, L2-10

Rien de plus à installer : la presqu'île est dans la même coque (`dunei-coque.service`), et `make install` n'ajoute
aucune étape.

- Elle occupe le centre du haut de l'écran : une encoche continue de 28 px, en couche haute, qui montre les quatre
  bureaux (points identiques, pilule d'accent discret sur le bureau courant). Le vrai plein écran la masque avec la barre ; elle glisse hors du bord haut à
  l'entrée et en redescend à la sortie, comme au démarrage (L2-48, D220). Une fenêtre agrandie ne masque rien (D221).
- Souris : clic sur un quart de sa largeur pour rejoindre le bureau, molette pour passer au suivant ou au précédent
  (bornée de 1 à 4, sans rebouclage). Pendant que le bureau spécial est ouvert, la pilule reste en place et grise ;
  un clic dessus ferme le spécial, un clic sur un autre point le ferme puis rejoint ce bureau.
- Les bancs d'essai de `coque/Presquile/` passent par un essai de coque en IPC qui ne touche jamais au vrai bureau.
- Relevés, au repos sur 30 s : `qs` à 0,0 % de processeur, PSS 178,3 Mio (RSS 349,8 Mio), soit environ 19,5 Mio de plus
  que la barre seule. Recette à l'écran validée par JuneI le 2026-10-31 (D97).

## Le thème d'icônes DuneI — L4-12, première tranche

Rien à lancer à la main : `make install` régénère le thème (`make icones`) puis le déploie, sans accès au réseau.

- **Ce qu'il installe.** Un lien `$XDG_DATA_HOME/icons/DuneI` (par défaut `~/.local/share/icons/DuneI`) vers
  `generated/icons/DuneI` ; la ligne `gtk-icon-theme-name=DuneI` dans `~/.config/gtk-3.0/settings.ini` et
  `~/.config/gtk-4.0/settings.ini`, marqués comme écrits par DuneI ; et `gsettings set org.gnome.desktop.interface
  icon-theme DuneI`. Un `settings.ini` déjà écrit par JuneI ou par une application est refusé avec un message, jamais
  écrasé. Les cinq coques portent `//@ pragma IconTheme DuneI`.
- **Les barres sans boutons (L2-42, D384).** Les mêmes `settings.ini` portent `gtk-decoration-layout=:`, et
  `gsettings set org.gnome.desktop.wm.preferences button-layout ':'` est posé s'il diffère : Firefox et les applications
  GTK, y compris sous portail, ne dessinent plus aucun bouton de fenêtre. Les pastilles de l'encart de la coque les
  remplacent. Pour retrouver les boutons, `gsettings reset org.gnome.desktop.wm.preferences button-layout` et retirer la
  ligne des `settings.ini` ; `make install` les reposerait.
- **D'où viennent les icônes.** `icones/correspondances.toml` (groupes `[barre]`, `[reseau]`, `[bluetooth]` et `[audio]`) fait correspondre 74 noms
  freedesktop à des icônes Phosphor ; `generate_icones.py` lit les SVG versionnés sous `icones/phosphor/{bold,fill}/`
  et écrit chaque nom en `-symbolic` et `-fill-symbolic`. Nom du thème et héritage (`Adwaita,breeze-dark,hicolor`)
  viennent de `tokens.toml`. La graisse est commandée par `[source].graisse` de la table ; `[icons].variants` de
  `tokens.toml` n'en est que le reflet pour la coque, et un test les tient d'accord.
- **Rafraîchir ou étendre les sources.** Ajouter une ligne à la table, puis `make phosphor` (seul accès au réseau :
  télécharge l'archive npm `@phosphor-icons/core` 2.1.1, vérifiée par son sha256, et recopie les SVG utiles), puis
  `make icones`. Un nom de la table absent des SVG, dans l'une des deux graisses, fait échouer le générateur en nommant
  le fichier. Les tests refusent tout nom demandé par `icones.js` ou par un QML de production et absent de la table.
- **Retour arrière.** `gsettings set org.gnome.desktop.interface icon-theme Adwaita` remet l'ancien thème ; `make
  install` remet DuneI. Éprouvé le 2026-10-31.
- **Piège rencontré.** Avant correctif, un test de bout en bout a posé le vrai lien `~/.local/share/icons/DuneI` : les
  tests de déploiement isolent désormais `XDG_DATA_HOME`.
- **Relevés**, au repos sur 30 s (`coque/outils/mesure.sh`) : `qs` à 0,1 % de processeur, PSS 186,4 Mio (RSS 224,1 Mio),
  contre 178,3 Mio au relevé de la presqu'île.
- **Recette à l'écran du 2026-10-31**, validée par JuneI : la barre (graisse bold retenue après comparaison
  regular, bold et fill) et le sélecteur de fichiers GTK de Firefox (« c'est nickel »). Le trait n'est pas calé au
  pixel aux tailles de la barre : écart accepté (D101).
- **Non couvert : Qt.** Dolphin garde ses icônes ; le thème de plateforme Qt est la ligne L2-49 du backlog.

## Les icônes d'action et de dialogue — L4-16, L4-18

Rien à lancer à la main : `make install` suffit, sans accès au réseau.

- **Les actions.** Le groupe `[actions]` de `icones/correspondances.toml` complète les vingt noms de la bible, servis en
  `-symbolic` aux applications GTK.
- **Les dialogues, en petit.** Le groupe `[dialogues]` donne les glyphes ; `generate_icones.py` pose la classe `error` ou
  `warning` sur les tracés, et GTK la remplace par `error_color` ou `warning_color`.
- **Les dialogues, en grand.** Le démon de thème écrit les cinq noms sans suffixe dans `DuneI-GTK-A` ou `-B`, à la couleur
  du moment. La table `DIALOGUES` de `dunei_theme/emitters/icones_gtk.py` associe chaque nom à sa couleur sémantique.
- **Piège rencontré.** Le démon tourne depuis une copie, `~/.local/share/dunei/theme`, sans `generated/` : il lit donc les
  glyphes dans le thème `DuneI` installé. La première version les cherchait dans le dépôt et omettait les images en silence.
- **Voir le résultat.** `zenity --error --text="Essai"`, ou le sélecteur de fichiers de Firefox (`Ctrl + O`).

## Les types de fichiers sur une sélection — L4-20

Rien à lancer à la main : `make install` suffit. Une application KDE déjà ouverte garde ses anciennes images jusqu'à sa relance.

- **Le défaut.** Ark remplit d'accent plein la case du nom sélectionné. Or Breeze dessine les types de fichiers de 16 à 24 px
  au trait, en couleurs fixes et sans fond : le PDF rouge ou la musique violette s'y perdaient.
- **La correction.** Le thème `DuneI-KDE` sert les feuilles de Breeze dès 8 px : celles de 32 px jusqu'à 47 px, celles de 64 px
  ensuite (table `FEUILLES` de `generate_icones.py`). Celles de 32 px sont plus nettes, une fois réduites, que celles de 64 px.
- **Le dossier.** Plein et à la teinte, il disparaîtrait dans l'accent. Le dossier `petits` passe donc devant les feuilles et garde
  son pictogramme (table `PETITS`).
- **Le reste n'a pas ce défaut.** Dolphin et les fenêtres de fichiers GTK voilent la rangée d'accent au lieu de la remplir ; la
  coque pose déjà une icône claire sur l'accent.
- **Voir le résultat.** Ouvrir une archive dans Ark, puis `Ctrl + A`.

## Le réseau : popover et fenêtre — L2-11

Rien de plus à installer : le popover et la fenêtre sont dans la même coque (`dunei-coque.service`), et `make install`
n'ajoute aucune étape. Le réseau repose sur NetworkManager (nmcli) et sur `Quickshell.Networking`. `nm-applet` est
retiré : sa ligne de `session.toml` passe en `retires` et `make install` désactive, arrête et supprime son unité (commit
« Contrôle de connectivité à 30 s, retrait de l'unité nm-applet, prérequis wheel ») ; le paquet reste pour
`nm-connection-editor`, recours.

- **Le popover (D103, direction D5).** Un clic sur l'icône réseau de la barre l'ouvre : 288 px de large, sur le verre de
  E3. L'en-tête porte la bascule du Wi-Fi, le nom du réseau joint et son état ; dessous, les réseaux à proximité (le
  réseau joint n'y figure pas) avec le bouton de nouvelle recherche, puis, sous un filet translucide, les actions en
  texte : « Se déconnecter » et « Réglages réseau… ». Un réseau sécurisé inconnu déplie son mot de passe sous sa ligne.
  Tant qu'il est ouvert, l'icône de la barre prend l'accent et sa variante pleine.
- **La fenêtre (D105, direction D4) — retirée le 2026-11-16, remplacée par l'application Paramètres (section
  suivante, D165 à D175) ; ce qui suit décrit l'état d'alors.** Une fenêtre flottante, créée à l'ouverture et détruite à la fermeture (D80). À
  gauche, un plateau détaché à trois onglets : **Wi-Fi** (réseau joint en carte avec ses réglages fréquents et
  « Détails… », réseaux disponibles, « Autre réseau… », profils enregistrés), **Filaire** (état du câble, méthode IPv4,
  adresses copiables, profils filaires, « Se connecter ») et **VPN** (connexions `vpn` et `wireguard` connues de
  NetworkManager, un interrupteur chacune ; import, identifiants et sous-page restent à faire, L2-51). Un clic sur un
  profil enregistré ouvre sa sous-page « ‹ Wi-Fi » (mot de passe, connexion automatique, priorité, facturation, IPv4
  fixe, Se connecter, Oublier) ; Échap revient.
- **L'ouvrir (état d'alors).** « Réglages réseau… » du popover, ou, depuis un terminal, `qs ipc call reseau ouvrir`
  (commande retirée : voir la section suivante). Une fenêtre déjà
  ouverte garde son onglet courant. « Détails… » du popover ouvre directement la sous-page du profil demandé.
- **Au clavier.** Les flèches haut et bas passent d'un onglet à l'autre ; le contour de focus n'apparaît qu'après une
  première touche. Tabulation et Entrée parcourent et activent les rangées ; Entrée ou un clic sur une adresse la copie
  (« Copié »). Chaque adresse d'un champ multiple (IPv6, DNS) occupe sa ligne.
- **Les tests.** `python3 -m unittest tests.test_reseau` (nmcli, état, popover, trois pages, groupes, fenêtre,
  notifications) et `python3 -m unittest tests.test_reglages` (jetons et composants de réglage) ; la suite complète est
  `make test`. Les coques d'essai tournent en `QT_QPA_PLATFORM=offscreen` et ne touchent jamais au vrai bureau.
- **Recette validée à l'écran par JuneI le 2026-11-01.** (1) Ouvrir la fenêtre depuis le popover : l'onglet Wi-Fi paraît,
  sans contour de focus à l'ouverture à la souris. (2) Passer de Wi-Fi à Filaire puis à VPN, à la souris et aux flèches :
  la bascule est immédiate (moins de 10 ms mesurées, contre 300 à 600 ms avant la correction). (3) Wi-Fi : le réseau joint
  porte sa coche pleine, « Détails… » ouvre sa sous-page, un réseau enregistré aussi ; Échap revient. (4) Filaire :
  adresses copiables, une par ligne, aucune ne déborde de la carte. (5) VPN : la liste et l'interrupteur de chaque
  connexion. (6) Une fenêtre réduite à 720 × 480 défile sans couper une carte. **Reporté, non validé ici :** les couleurs et
  le jour thématisé, renvoyés au lot 4 (D102, L2-50) ; le VPN n'a pas été éprouvé avec une vraie connexion, JuneI n'en
  ayant pas encore.
- **Pièges rencontrés.** Écrire `Networking.wifiDevices[i].scannerEnabled` gèle l'interface environ 0,5 s : la fenêtre
  demande donc le balayage une fois, après sa première image, et pour toute sa vie (D105). La mesure de L2-06 sur
  `caladan` donne ensuite de 2 à 15 ms par écriture, non une demi-seconde (D116) : la précaution est gardée. Un `Coche` dans un `Layout`
  est écrasé s'il n'a pas de taille préférée.

## L'application Paramètres — L5-01, L2-65

Rien de plus à installer : l'application vit dans la coque (`dunei-coque.service`) et `make install` n'ajoute aucune
étape. Elle remplace la fenêtre Réseau (D165 à D175) et accueillera toutes les pages de réglages.

- **L'ouvrir.** « Réglages réseau… » du popover réseau, ou, depuis un terminal,
  `qs ipc -c dunei call parametres ouvrir wifi` (ou `filaire`, `vpn`) ; `qs ipc -c dunei call parametres fermer` la
  referme. La fenêtre n'est construite qu'à l'ouverture (57 à 59 ms en médiane jusqu'à `openwindow`, 94 à 100 ms à
  froid) et détruite à la fermeture. La règle Hyprland `fenetre-parametres` la fait flotter, centrée.
- **S'y repérer.** À gauche, la recherche et les pages ; à droite, la page. La recherche trouve un réglage par son nom
  ou ses mots-clés, ouvre sa page et le met en évidence. Les flèches haut et bas changent de page. Elle ne propose
  que ce qui existe à l'instant : le réseau joint et ses tuiles tant qu'un réseau Wi-Fi est joint, la luminosité et le
  rétroéclairage du clavier seulement sur une machine qui les a. Ces conditions sont déclarées par les services de la
  coque (`EtatParametres.declarer`), jamais par les pages, qui n'existent que montrées (L2-88, D298).
- **Wi-Fi.** Le réseau joint (mini-courbe des débits sur sa tête ; déplié : tuiles, réglages, réglages avancés,
  « Se déconnecter », « Oublier ce réseau »), puis « Mes réseaux » (les profils enregistrés à portée, partage de
  connexion du téléphone compris) et « Autres réseaux », cinq rangées en tout puis « Afficher les N autres réseaux ».
  Un clic sur un réseau le rejoint : « Connexion… » sur place, puis le réseau glisse en tête. En bas, « Réseaux
  enregistrés » (tous les profils, hors de portée compris) et « Rejoindre un réseau masqué… », chacun en sous-page.
- **Partage de connexion.** Un réseau vu facturé à l'usage une fois joint est retenu dans l'état de la coque
  (`reseau.json` du dossier d'état de Quickshell) : il prend ensuite le glyphe du partage. Rien n'est écrit dans
  NetworkManager ; supprimer ce fichier fait oublier ces réseaux.
- **Filaire et VPN.** Le contenu de l'ancienne fenêtre, dans la nouvelle disposition ; le VPN complet reste L2-51.
- **Ajouter une page.** Une entrée dans `coque/Parametres/Registre.qml` (identifiant, groupe, libellé, glyphe, teinte,
  fichier, index de recherche) et le fichier de la page, un `Item` qui expose `conteneur`, `atteindre(chemin)` et
  `implicitHeight`. La coquille ne change pas.
- **Les tests.** `python3 -m unittest tests.test_parametres` (recherche, coquille, registre) et
  `python3 -m unittest tests.test_reseau` (répartition des réseaux, jonction, page Wi-Fi sur un état factice, pages
  Filaire et VPN, popover, puis les pages sur le vrai état et un nmcli factice : `ReseauParametresTest`). Les coques
  d'essai tournent en `QT_QPA_PLATFORM=offscreen` ; `coque/Reseau/essai/wifi` se lance aussi dans la session, sur ses
  seuls réseaux factices, pour les captures.
- **Non éprouvé à ce jour.** Aucune vraie connexion ni déconnexion Wi-Fi n'a été faite pendant le développement : la
  jonction sans saut, le partage de connexion et le VPN se valident à l'écran, avec JuneI.

## La page Son de Paramètres — L2-66

Rien de plus à installer : la page vit dans la coque, et `make install` ne change que les jetons (six teintes
catégorielles, cinq clés de `[son]`). Après une mise à jour qui touche `audio.js`, une bibliothèque `.pragma library`
que la coque ne relit pas à chaud, redémarrer `dunei-coque` avant de juger la page (D360 à D366).

- **L'ouvrir.** « Réglages du son… » du popover du son, ou `qs ipc -c dunei call parametres ouvrir son`. La page est la
  deuxième du groupe « Système », entre Notifications et Écran.
- **Ce qu'elle montre.** « Sortie » et « Micro » : une jauge de volume dont l'icône coupe ou rétablit le son, et les
  appareils, dont celui en service est marqué par son médaillon et son titre. « Applications » : une rangée par flux de
  lecture, avec son icône, son nom, le titre du média s'il apporte quelque chose, sa jauge et sa sourdine ; une carte à
  une rangée « Aucune application ne joue de son. » sinon. Au-delà de six applications, « Afficher les N autres… ».
- **Le niveau.** Chaque jauge dessine en direct, dans sa partie remplie, ce qui sort à ce volume. Un micro Bluetooth
  n'a pas de bande, son niveau n'étant pas mesurable (D363). Aucune écoute ne reste ouverte page fermée : après la
  fermeture de Paramètres, `pw-dump | grep -c "Quickshell Peak Detect"` doit rendre 0.
- **Un son de DuneI** (notification) ne fait paraître aucune rangée ; un flux d'enregistrement non plus.
- **Dépannage.** Une bande qui reste vide alors que le son joue : vérifier que `make install` a été rejoué (jetons
  `son.niveau_*`) puis redémarrer la coque. Une application qui n'apparaît pas : elle doit jouer depuis au moins 500 ms ;
  un flux d'événement (`media.role` « event ») ou une boucle virtuelle est masqué par choix.
- **Les tests.** `python3 -m unittest tests.test_audio` (fonctions pures de `audio.js`, niveau, liste des flux, garde
  des gestes, page sur des flux factices), `tests.test_parametres` (registre, recherche) et `tests.test_coque_composants`
  (bande de la jauge). Les coques d'essai de `coque/Audio/essai/` tournent en `QT_QPA_PLATFORM=offscreen`. Le banc
  d'`EtatAudio` et celui de `Niveau` lisent le vrai PipeWire : sans sortie ou sans entrée, les essais concernés
  sautent avec leur raison.
- **Épreuves sur `caladan`, le 7 décembre 2026.** Puits nul d'essai : une crête de 0,794 à volume 0,5 donne 0,397 ;
  un flux joué à `--volume 0.1` donne 0,368. Page ouverte, une écoute ; dix flux, six écoutes ; page fermée, aucune. Un
  son de notification n'a fait paraître aucune rangée. Bruit de fond du micro interne : −11,8 dBFS RMS et −5,1 dBFS de
  crête, soit une bande vers 0,85 au repos.
- **Non éprouvé à ce jour.** Le Bose resté en A2DP page ouverte, le mode jour de la bande, l'ouverture pendant une
  lecture à l'écran et le parcours au clavier : ils se valident à la recette, avec JuneI.

## La cloche et le panneau des notifications — L2-67

Rien de plus à installer : la cloche, le panneau et « ne pas déranger » vivent dans la coque, et `make install` ajoute
seulement l'espace de noms `dunei-panneau` au flou de Hyprland (D176 à D180).

- **La cloche.** Creuse sans rien à traiter, pleine dès une entrée, barrée sous « ne pas déranger ». Sa pastille donne
  le nombre d'entrées (« 99+ » au-delà), ou une boule rouge dès qu'une notification critique attend ; sous « ne pas
  déranger », ni nombre ni boule. Clic gauche : le panneau, sur l'écran de cette barre ; clic droit : « ne pas
  déranger ».
- **Le panneau.** Une presqu'île latérale collée au bord droit, sous la barre. En tête, « Tout effacer » et la
  bascule à lune, dont le libellé dit l'état présent : « Notifications actives » ou « Ne pas déranger ». Puis les
  groupes par application, critiques en tête. Un clic sur une entrée ouvre son application (action `default`, ou son
  entrée de bureau) et la retire ; au survol, un bouton l'écarte. Sur un groupe, « Effacer » et « Ne plus garder ».
  Clavier : flèches, Entrée, Suppr, Échap. Depuis un terminal : `qs -c dunei ipc call panneau basculer`.
- **Ce qui entre au panneau.** Toute notification encore vivante, jusqu'à ce qu'on la traite ou que son application
  la ferme ; jamais une éphémère (`transient`, ou `notify-send -e`) ni une application retirée.
- **« Ne pas déranger ».** Les cartes ne paraissent plus, sauf les critiques ; les notifications entrent quand même au
  panneau. `qs -c dunei ipc call notifications basculerNePasDeranger` le bascule,
  `qs -c dunei ipc call notifications nePasDeranger` le lit. Paramètres, page Notifications (groupe « Système ») : le
  même interrupteur, et les applications retirées, chacune avec « Remettre ».
- **L'état.** `notifications.json` du dossier d'état de la coque (`~/.local/state/dunei/`) garde « ne pas déranger »
  et la liste des applications retirées. La liste du panneau survit au rechargement de la coque (`make install`),
  non à son redémarrage.
- **Les tests.** `python3 -m unittest tests.test_notifications` (garde, état, attente, panneau, fenêtre, page) et
  `tests.test_barre` (cloche, pastille, centrage des chiffres). `PileTest.test_pas_d_expiration_en_file` dépend du
  minutage des appels IPC et échoue sur une machine chargée, avant comme après L2-67.
- **Non éprouvé à ce jour.** L'ouverture de l'application au clic sur une entrée, avec un vrai courriel.

## Le son de notification — L2-68

Deux paquets du dépôt `extra` sont déclarés dans `paquets.toml` : `pipewire-audio`, qui fournit `pw-play`, et
`ocean-sound-theme`, dont viennent les deux voix. Rien n'est copié dans le dépôt : les sons restent ceux du paquet
(CC-BY-SA-4.0), à `/usr/share/sounds/ocean/stereo/`.

```
sudo pacman -S --needed pipewire-audio ocean-sound-theme
```

- **Les voix.** Arrivée, `dialog-warning.oga`, brève, pour une notification normale ; Urgence,
  `message-new-instant.oga`, plus longue, pour une critique (D185). Les chemins sont dans la table `[son]` de
  `tokens.toml`, avec la rafale (2000 ms) et le délai de renouvellement (60000 ms).
- **Quand elles sonnent.** Une notification sonne si le panneau la garderait. Une mise à jour ne sonne que si la
  version qu'elle remplace a au moins une minute, ou si elle devient critique. Une rafale ne sonne qu'une fois. Sous
  « ne pas déranger » et en plein écran, seules les critiques sonnent. L'indice `suppress-sound` fait taire.
- **La lecture.** Un `pw-play` par son, au rôle Notification, au volume du système multiplié par celui de la carte
  « Son » : `pw-play --media-role Notification -P '{ application.name = "DuneI" state.restore-props = false }'
  --volume <0..1> <fichier>`. Sans `state.restore-props = false`, WirePlumber enregistrerait ce volume pour le rôle
  Notification et l'imposerait aux autres applications (D186). Si `pw-play` manque, rien ne bloque ; le journal de
  la coque le dit une fois.
- **Les réglages.** Paramètres, page Notifications, carte « Son » : « Activé » et « Volume » (0 à 100 %, l'aperçu
  joue au relâchement). Ils s'ajoutent à `notifications.json` (`son`, `volumeSon`). Depuis un terminal :
  `qs -c dunei ipc call notifications son`, `qs -c dunei ipc call notifications volumeSon`.
- **Les tests.** `python3 -m unittest tests.test_notifications` (`SonTest`, `PileTest`, `CentreTest`,
  `EtatNotificationsTest`, `PageNotificationsTest`). Aucun test ne fait de bruit : la variable `DUNEI_PW_PLAY` remplace
  `pw-play` par `tests/donnees/pw-play-temoin`, qui note ses arguments.

## L'« Ouvrir » propre à DuneI — L2-69

Rien à installer : `uwsm` est déjà la session, et le module `coque/Applications` vient avec la coque.

- **Ce qu'il fait.** Une notification dont l'application ne fournit pas d'action `default` reçoit tout de même
  « Ouvrir », si la coque identifie l'application avec certitude (D189). Au clic, la fenêtre de l'application la plus
  récemment utilisée reçoit le focus, bureau compris : `hl.dsp.focus({ window = "address:0x…" })`. Sans fenêtre, la
  coque lance l'application dans sa propre unité systemd : `uwsm app -- <id>.desktop`.
- **L'identification.** Dans l'ordre : id de l'entrée de bureau, `StartupWMClass`, puis nom affiché égal à `appName`,
  sans tenir compte de la casse. Les entrées masquées (`NoDisplay`) et celles de terminal ne sont jamais retenues. Sans
  identification sûre, rien n'est proposé : `notify-send Essai` ne montre pas « Ouvrir ».
- **Le clic sur la carte.** Il ouvre : l'action `default` de l'application, ou l'« Ouvrir » de DuneI. Sans rien à
  ouvrir, la carte finit comme à l'échéance et une notification gardée passe au panneau de la cloche, au lieu d'être
  perdue.
- **La fenêtre la plus récente.** La coque tient elle-même la liste des fenêtres activées (`Applications.recentes`),
  Quickshell ne relisant le relevé de Hyprland (`focusHistoryID`) qu'au rafraîchissement.
- **Le module.** `Applications.resoudre(desktopEntry, appName)` et `Applications.amenerOuLancer(entree)` ; la logique
  pure est dans `coque/Applications/applications.js`. Le lanceur (L2-16) s'en servira tel quel.
- **Les tests.** `python3 -m unittest tests.test_applications tests.test_notifications` (`ApplicationsTest`,
  `CarteTest`). La carte voit l'entrée factice « Essai DuneI » de `tests/donnees/applications`, jamais lancée.

## Le lanceur d'applications — L2-16

Un paquet à installer : `libqalculate`, qui fournit `qalc`, le moteur des calculs et des conversions du lanceur. Il est
dans le groupe « session » de `paquets.toml`, donc `make install` le garde.

- **Ce qu'il fait.** `SUPER + R` appelle `qs ipc -c dunei call lanceur basculer` (rôle `lanceur` de `roles.lua`). Le
  lanceur lit les entrées de bureau par Quickshell, lance par `uwsm app` et amène une fenêtre ouverte par
  `hl.dsp.focus` : il reprend le module `coque/Applications` de L2-69 tel quel (D190).
- **wofi est retiré.** Il tenait la touche au lot 1, comme paquet provisoire de L2-16. JuneI l'a désinstallé par
  `sudo pacman -Rns wofi`, et sa ligne a quitté la table `[provisoire]` de `paquets.toml`. Procédure d'un paquet
  provisoire qui a rempli son rôle : retirer sa ligne du modèle, désinstaller par `pacman -Rns` (dépendances comprises),
  puis `make check`, qui refuse qu'un même paquet figure à la fois dans un groupe et dans `[provisoire]`.
- **Le calque.** `dunei-attention` reçoit le style d'apparition `fade` dans les règles de calque générées (D192) : le
  compositeur porte seul le fondu d'entrée et de sortie, flou compris.
- **Le relevé d'usage.** `lanceur.json`, dans le dossier d'état de la coque, compte les lancements des applications, des
  actions et des commandes ; les fenêtres n'y entrent pas (L2-74, D217).
- **La sélection** suit le résultat visé quand la liste change, sauf un calcul arrivé en tête tant que rien n'a bougé
  (L2-74, D216). Les grandeurs partagées viennent des jetons `[vignette]`, `reglages.medallion_image` et
  `delays.garde` ; `make install` est nécessaire après leur ajout.
- **Vocabulaire du calcul.** Les unités, monnaies et fonctions comprises sont dans `coque/Lanceur/unites.js`, une ligne
  par unité ; un mot absent fait taire le calcul. `qalc` est lancé avec `-defaults` et ignore `qalc.cfg` (L2-82, D218) ; un montant
  garde sa monnaie (L2-83, D219).
- **Les fichiers** (L2-71, D448). À l'ouverture, `dunei-fichiers` parcourt le dossier personnel en 0,3 s environ et rend les noms à la coque, qui
  les oublie à la fermeture : ni index, ni service, ni trace sur le disque. Sont écartés les fichiers cachés, `node_modules`, `__pycache__`,
  `venv` et les dossiers qui contiennent un `PKGBUILD`. Un fichier manque : `dunei-fichiers | grep <nom>` dit si le parcours le voit. Pour
  mesurer le parcours depuis Claude Code, appeler le script et non `find`, que son terminal remplace par un autre outil.
- **Les archives** (L4-32, D462). `Ctrl + Entrée` sur une archive, ou « extraire » suivi de quelques lettres, lance `dunei-extraire`, que l'on peut
  aussi appeler dans un terminal avec le chemin d'une archive. Il emploie `bsdtar` pour les tar et `7z` pour le reste, et demande un mot de passe par
  `gcr-4`, servi par l'îlot de la coque. Une extraction interrompue de force peut laisser un dossier caché `.dunei-extraction-…` à côté de
  l'archive ; il se supprime sans risque. Essais : `python3 -m unittest tests.test_dunei_extraire`.
- **Vérifier.** `qs ipc -c dunei call lanceur etat` répond une fois la coque lancée ; `qalc 2+2` répond `2 + 2 = 4`.
- **Les tests.** `python3 -m unittest tests.test_lanceur tests.test_paquets`. Les essais graphiques passent par la
  coque d'essai, qui désactive le clavier exclusif (`clavierExclusif`, D194) et pilote la saisie par IPC ; ils exigent
  un écran libre (Wayland et `qs`).

## Le curseur dans toute la coque — L2-73

Aucun paquet à installer : la feature ne touche que la coque, un jeton et les tests. `make install` la déploie comme
le reste de la coque.

- **Ce qui change.** Dans toute la coque, le curseur se montre d'une seule façon : la plaque d'accent plate du
  lanceur, sous l'élément survolé à la souris ou atteint au clavier (D197). L'anneau de focus orange a disparu, et les
  boutons orange au repos sont devenus neutres. Les indicateurs (icône d'un popover ouvert, appareil actif, réseau
  connecté, contrôle allumé) gardent leur accent, sans plaque. Une action destructrice est rouge (D198). Dans les
  popovers Audio, Bluetooth et Réseau et dans le panneau des notifications, glyphes, bascules et jauges n'ont aucune
  plaque, et « Tout effacer » est un lien rouge en texte (D199).
- **Les composants.** `coque/Composants/VueCurseur.qml`, l'arbitre d'une vue, se déclare sur la racine d'une fenêtre
  ou d'un popover par `property VueCurseur dnVue: VueCurseur {}` ; un module neuf qui l'oublie retombe sur la règle
  locale (survol ou focus), sans garantie d'un seul curseur. `ZoneCurseur.qml` enveloppe un contrôle isolé pour lui
  donner la plaque ; `marque: false` la neutralise (popovers). `Plaque.qml` a quitté `coque/Lanceur/` pour
  `coque/Composants/`. `AnneauFocus.qml` est supprimé.
- **Le jeton.** `[reglages] evidence = 0.32` dans `tokens.toml` : l'opacité de pointe du voile `accentDiscret` qui
  marque, dans Paramètres, le réglage atteint par la recherche. `make tokens` le reporte dans `generated/` ; les
  fichiers témoins de `tests/golden/` sont à jour.
- **Vérifier.** La planche montre chaque composant au repos, au survol, au clavier et en sélection inactive :
  `qs -n -p coque/outils/planche`, avec `DUNEI_TOKENS_DIR` comme l'indique son `README.md`. À l'écran, dans chaque
  module, une seule plaque à la fois, aucun contour orange, et rien d'orange qu'on puisse prendre pour le curseur.
- **Les tests.** `python3 -m unittest tests.test_coque_composants tests.test_parametres tests.test_reseau
  tests.test_notifications tests.test_quickshell_emitter`. Les essais graphiques exigent un écran libre (Wayland et
  `qs`). Sous charge, `test_radio_eteinte` et les essais qui attendent 3 s échouent parfois : les relancer seuls avant
  de conclure à une régression (L2-78).

## Le sélecteur de fenêtres — L2-17

Aucun paquet à installer : la feature ne touche que la coque, la liaison de `SUPER + Tab`, deux jetons et les tests.
`make install` la déploie comme le reste de la coque.

- **Le geste.** `SUPER + Tab` ouvre le sélecteur, sans rien montrer d'abord : la sélection se pose sur la deuxième
  fenêtre, la première étant la fenêtre active. SUPER tenu, chaque `Tab` avance d'une vignette, en boucle, et
  `Maj + Tab` recule. Si SUPER est encore tenu après 150 ms (`delays.selecteur`), le voile et le cadre apparaissent.
  Relâcher SUPER amène la fenêtre choisie, bureau compris, après le retrait du calque ; un tap bref ramène ainsi à la
  fenêtre précédente sans aucun affichage. Échap ou un clic sur le voile annulent. À la souris, survoler une vignette
  y déplace la sélection, la cliquer la valide. Avec moins de deux fenêtres, `SUPER + Tab` ne fait rien. Le sélecteur
  montre toutes les fenêtres des bureaux 1 à 4, tous écrans confondus, le bureau spécial exclu, de la plus récemment
  active à la plus ancienne ; au-delà de la largeur de l'écran, la rangée défile pour garder la sélection visible.
- **La liaison.** Dans `config/hypr/donnees/raccourcis.lua`, `SUPER + Tab` prend l'action `global`, qui lie
  `hl.dsp.global("dunei:selecteur")` ; l'action `suivante` (`cycle_next`) a disparu. Le raccourci global est déclaré
  par la coque, dans `coque/shell.qml` (`GlobalShortcut`, appid `dunei`, nom `selecteur`), et non dans le module : un
  second client Quickshell qui inscrirait la même paire planterait (D200). `SUPER + SHIFT + Tab` n'est pas lié : il
  n'agit que pendant le geste, où il recule (D201).
- **Les jetons.** `delays.selecteur = 150` dans `motion.toml` ; table `[selecteur]` de `tokens.toml` : `hauteur = 140`,
  `largeur_min = 100`, `largeur_max = 320`, `ecart = 32` ; depuis L2-80, `agrandi = 1.15` (facteur de la vignette choisie) et `estompe = 0.5` (opacité des vignettes non choisies). `make tokens` et `make motion` les reportent dans
  `generated/` ; les fichiers témoins de `tests/golden/` sont à jour.
- **Le module.** `coque/Selecteur/` : le singleton `Selecteur.qml` (état, sélection, IPC, action différée jusqu'au
  `closelayer` de son propre calque), le cadre `CadreSelecteur.qml` et la logique pure `selecteur.js`. Depuis L2-80, le
  sélecteur est client du socle `coque/Composants/Scene.qml` (comme le menu de déconnexion) : la fenêtre de calque
  `FenetreSelecteur.qml` a disparu et le délai d'affichage de 150 ms est une option de `Scene`. La vignette est partagée avec le lanceur : `coque/Composants/VignetteFenetre.qml`.
- **Vérifier.** `hyprctl globalshortcuts` liste `dunei:selecteur` ; `qs -c dunei ipc call selecteur etat` rend l'état
  du sélecteur en JSON (ouvert, montré, index, adresses de la liste figée, action en attente). À l'écran, sur les
  bureaux 1 à 4 : un tap bref ne montre aucun éclair, un geste tenu montre les vignettes et la vignette choisie agrandie et
  en pleine image, les autres grisées, le relâchement amène la fenêtre.
- **Les tests.** `python3 -m unittest tests.test_selecteur tests.test_hyprland_clavier tests.test_quickshell_emitter`.
  Les essais graphiques passent par la coque d'essai `coque/Selecteur/essai/fenetre/`, qui coupe le clavier exclusif,
  ne déclare aucun raccourci global et se pilote par IPC ; ils exigent un écran libre (Wayland et `qs`).
- **Les calques (L2-80).** Chaque client de `Scene` porte son propre namespace de calque : `dunei-attention-selecteur`
  pour le sélecteur, `dunei-attention-deconnexion` pour le menu de déconnexion. `Scene` n'écoute que le `closelayer` du
  sien, si bien qu'une action différée ne part plus quand un autre calque d'attention se retire. Depuis L2-81, le
  lanceur est lui aussi client de `Scene`, avec `dunei-attention-lanceur` (D215) ; `dunei-attention` ne sert plus qu'à
  la galerie (`FenetreAttention`). Les règles de calque de Hyprland (flou et
  fondu seul) sont générées depuis `tokens.toml` par correspondance exacte de namespace : les deux nouveaux namespaces
  sont inscrits dans `namespaces` et `fondu` de la section `[glass]`. **`make tokens` puis `make install` sont
  nécessaires** pour que `generated/hyprland-layers.lua` et `~/.config` portent ces règles ; sans elles, le sélecteur
  s'afficherait sans flou ni fondu, et de même le lanceur depuis L2-81. Vérification : `hyprctl layers` montre
  `dunei-attention-selecteur` pendant un geste tenu, et `dunei-attention-lanceur` lanceur ouvert.

## Le menu de déconnexion — L2-23

Aucun paquet à installer : la feature ne touche que la coque, deux liaisons de touches, la table `[deconnexion]` de
`tokens.toml` et les tests. `make install` la déploie comme le reste de la coque.

- **L'ouverture.** Un clic sur le logo Arch de la barre, ou `SUPER + Échap`, ouvre le menu ; le même geste le ferme.
  `SUPER + Échap` est une ligne de `config/hypr/donnees/raccourcis.lua` qui appelle
  `qs ipc -c dunei call deconnexion basculer`. Échap, un clic sur le voile ou un autre overlay d'attention le ferment.
  **`SUPER + ALT + M` (« Quitter la session », `uwsm stop`) reste lié** : c'est l'issue de secours si la coque est
  tombée (D207).
- **Les boutons.** Verrouiller (L), Veille (S), Quitter Hyprland (Q), Redémarrer (R), Éteindre (E), déclarés dans
  `coque/Deconnexion/actions.json`. Flèches, Tab et `Maj + Tab` déplacent le curseur ; une lettre, Entrée, Espace ou un
  clic appuient. Le bouton sous le curseur est agrandi et teinté d'accent, les autres sont gris. Verrouiller et Veille
  partent au premier appui ; les trois autres s'arment (bouton en `error`, « Confirmer ») et partent au second. Les
  touches répétées sont ignorées (D205). Le menu apparaît depuis le centre de l'écran (D209).
  « Quitter Hyprland » exécute `uwsm stop` : elle quitte réellement Hyprland, JuneI n'ayant jamais plusieurs sessions
  utilisateur (D210). Le lanceur la trouve par « quitter » ou « hyprland ».
- **Le logo de Hyprland.** Il n'appartient pas à Phosphor : `icones/correspondances.toml` le déclare dans la section
  `[externes]` (`"hyprland" = "externes/hyprland.svg"`). `generate_icones.py` en retire le dégradé et les couleurs
  propres pour en faire une forme monochrome, recolorée comme un glyphe Phosphor. C'est une marque déposée, utilisée
  selon la politique de Hyprland.
- **Après l'ajout d'une icône, redémarrer la coque.** Qt garde en cache la résolution d'une icône faite avant que le
  glyphe n'entre dans le thème : à la recette, Redémarrer montrait le glyphe de Breeze au lieu d'`arrow-clockwise`.
  Après `make install` d'une icône neuve, lancer `systemctl --user restart dunei-coque.service`.
- **Le masque de saisie de la barre.** Tout élément cliquable de `Barre.qml` doit avoir sa région dans le `mask` : sans
  elle, le compositeur laisse passer le clic au bureau, sans aucun message. À la recette, le logo Arch et l'engrenage des
  Réglages en manquaient. Un test exige désormais une région pour chaque élément `cliquable: true`.
- **Le module.** `coque/Deconnexion/` : le singleton `Deconnexion.qml` (état, curseur, armement, IPC `deconnexion` avec
  `basculer()` et `ouvrir(action)`), le cadre `CadreDeconnexion.qml`, la logique pure `deconnexion.js` et
  `actions.json`. Le socle est partagé : `coque/Composants/Scene.qml` et `FenetreScene.qml` (D204), la vignette en verre
  `VignetteVerre.qml`, et `Lueur.qml`, déplacée de `Parametres/`.
- **Les jetons.** Table `[deconnexion]` de `tokens.toml` : `cote = 128`, `glyphe = 56`, `ecart = 32`, `agrandi = 1.15`,
  `lettre_grisee = 0.7`. `make tokens` les reporte dans `generated/` ; les fichiers témoins de `tests/golden/` sont à
  jour.
- **Le lanceur.** « Redémarrer » et « Éteindre » ouvrent le menu armé par `deconnexion ouvrir(action)` : le chemin
  `SUPER + R`, « etei », Entrée, Entrée reste le même (D208).
- **Vérifier.** `qs -c dunei ipc call deconnexion basculer` ouvre le menu. À l'écran, sur les bureaux 1 à 4 : le bouton
  choisi est agrandi et teinté, un second appui sur E arme puis éteint ; ne jamais lancer d'action réelle sans accord.
- **Les tests.** `python3 -m unittest tests.test_deconnexion tests.test_scene tests.test_lanceur`. Les essais
  graphiques passent par `coque/Deconnexion/essai/` et `coque/Composants/essai/scene/`, où les commandes sont remplacées
  par une fausse commande ; ils exigent un écran libre (Wayland et `qs`).

## L'agent d'authentification — L2-24

Aucun paquet à installer : polkit et PAM sont déjà là. `make install` pose deux fichiers avec `sudo`.

- **Les règles.** `/etc/pam.d/polkit-1` prime sur celui du paquet : une demande annulée ne compte plus dans `faillock`
  (D223). `/etc/security/faillock.conf` : `deny = 5` (D224). Garder un terminal `sudo -s` ouvert pendant la pose.
- **L'agent.** `autorisation.active` dans `tokens.toml` l'allume ; il se charge avec la coque, si la règle PAM est posée.
  `qs ipc -c dunei call autorisation etat` dit s'il est enregistré (`enregistre`) ; il ne rend jamais le texte saisi.
  Enregistrement manqué : reprise après 2, 10 puis 60 s, puis une notification. Un seul agent par session.
- **Le secours.** Coque tombée : `SUPER + Q`, puis `systemctl --user reset-failed dunei-coque && systemctl --user restart
  dunei-coque`. Retour arrière de l'agent : `active = false`, `make install`. Retour arrière des règles : annuler le commit
  qui les pose, puis `sudo rm /etc/pam.d/polkit-1` et commenter `deny`.
- **Vérifier.** `pkexec /usr/bin/id` fait sortir l'île ; `faillock --user $USER` se lit avant et après. Les essais
  automatiques (`tests.test_autorisation`) n'ouvrent jamais de conversation PAM ni polkit.
- **Le verrou.** Cinq échecs en quinze minutes ferment le compte dix minutes, `sudo` et hyprlock compris.

## Le doigt — L2-37

Un seul paquet, `fprintd`, déjà posé sur `caladan` (`machines.caladan` de `paquets.toml`). Le lecteur est un Goodix
`27c6:6594`. `make install` pose, avec `sudo`, quatre piles PAM depuis `systeme/etc/pam.d/` (D241 à D248) ; le doigt ne
remplace jamais le mot de passe, il s'y ajoute, et il ne déverrouille jamais le disque au démarrage.

- **Enregistrer un doigt.** `fprintd-enroll` enregistre l'index droit ; `fprintd-enroll -f left-index-finger` en choisit un
  autre (`-f` accepte les noms de doigts de `fprintd`). Le lecteur demande plusieurs poses ; le dire à JuneI avant de
  lancer la commande, qui attend son doigt.
- **Lister, vérifier, supprimer.** `fprintd-list $USER` donne les doigts enregistrés ; `fprintd-verify` lit un doigt et dit s'il
  est reconnu ; `fprintd-delete $USER` les supprime tous (à refaire ensuite, un doigt à la fois, par `fprintd-enroll`).
- **Les piles posées.**
  - `dunei-empreinte`, pile du verrou de la coque, du doigt seul : `pam_faillock preauth` (`requisite`), puis
    `pam_fprintd max-tries=1 timeout=-1` (`requisite`), puis `pam_faillock authsucc` (`required`), puis `pam_permit` pour
    le compte. Un compte bloqué s'arrête à `preauth` sans lire de doigt ; un doigt refusé n'atteint jamais `authsucc`, donc
    ne remet pas le compteur à zéro et ne compte pas comme un échec (D242).
  - `polkit-1` et `sudo` : `pam_fprintd max-tries=2 timeout=10` en `sufficient` après `preauth`, puis la pile `auth` de
    `system-auth` écrite en toutes lettres, avec `authtok_err=die conv_err=die` sur `pam_unix` (D243, D248).
  - `hyprlock`, le secours : la même pile `system-auth` écrite en toutes lettres, sans ligne de doigt, car `hyprlock` lit le
    doigt par `fprintd` en D-Bus, hors de PAM. `hyprlock.conf` active l'empreinte (`ready_message` « Doigt ou mot de
    passe », `present_message` « Lecture… »).
  - L'écart `authtok_err=die conv_err=die` fait qu'un abandon (le doigt qui ouvre `hyprlock` pendant qu'une demande de mot de
    passe est ouverte, ou un Ctrl+C à l'invite de `sudo`) ne compte pas pour `faillock`. Un mauvais mot de passe compte
    toujours : `deny = 5`, dix minutes de blocage. `hyprlock` trace encore « pam_authenticate failed » dans son débogage :
    c'est cet abandon, sans effet.
- **Reprise des fichiers de paquet.** `/etc/pam.d/sudo` et `/etc/pam.d/hyprlock` appartiennent à leur paquet. `make install`
  les reprend seulement s'ils sont intacts (`pacman -Qii` les marque `[unmodified]`) et refuse sinon, comme pour tout fichier
  système modifié à la main (D247). **Conséquence :** les mises à jour d'Arch de `sudo` et de `hyprlock` livreront leur
  fichier en `.pacnew`. À chaque `dunei-maj` qui en signale un, comparer (`pacdiff`, ou `diff /etc/pam.d/sudo
  /etc/pam.d/sudo.pacnew`), reporter ce qui change côté paquet sans toucher aux lignes `pam_fprintd` ni à `authtok_err=die`,
  puis supprimer le `.pacnew`. `pam-derive`, le contrôle de dérive des piles, compare les piles de `polkit-1`, de
  `sudo` et de `hyprlock` à `system-auth` (en ignorant les lignes `pam_fprintd`) et dit si l'une d'elles a décroché.
- **Le verrou de la coque.** Un second `PamContext` écoute le doigt pendant que le champ attend le mot de passe. Relance 1 s
  après un refus (`empreinteRelance`) ; trois erreurs à moins de 2 s l'une de l'autre arrêtent l'écoute, reprise à la
  prochaine touche ou au prochain mouvement du pointeur ; un compte bloqué est retenté après 60 s (`empreinteBlocage`).
- **Le secours.** Doigt illisible ou lecteur en panne : le mot de passe passe toujours. Pile à réparer : `pkexec` ne dépend
  pas de `sudo`, donc `pkexec cp` ou `pkexec $EDITOR /etc/pam.d/sudo` rétablit une pile qui bloquerait `sudo` (garder en
  outre un terminal `sudo -s` ouvert pendant toute modification de pile, comme pour L2-24). Compte bloqué par erreur :
  `faillock --user $USER` le lit et `pkexec faillock --user $USER --reset` le libère. Retour arrière complet : annuler le
  commit qui pose les piles, `make install`, puis restaurer les fichiers de paquet par `sudo pacman -S sudo hyprlock`
  (qui réécrit les fichiers jamais modifiés ; sinon, `pacman -Qkk` dit lesquels).
- **Limites connues.** La reprise après veille n'est pas câblée en propre : une touche ou le pointeur relancent l'écoute.
  `hyprlock` et la coque peuvent toutes deux réclamer le lecteur au démarrage de session. Un compte bloqué peut afficher
  un instant « Empreinte non reconnue. » dans l'îlot. Le texte d'échec de `hyprlock` reste en anglais et n'est pas affiché.
- **Essais.** Annoncer le risque `faillock` avant tout essai d'authentification réel : une demande annulée ou un mauvais mot
  de passe compte. Les essais automatiques (`tests.test_deploy`, `tests.test_verrou`, `tests.test_autorisation`) n'ouvrent
  jamais de conversation PAM réelle.

**Recette de l'empreinte (L2-37)**, à l'écran par JuneI le 29 novembre 2026, après `make install` et le redémarrage de la
coque ; `faillock --user $USER` lu vide après chaque essai, une fois les piles de `hyprlock` et de `sudo` corrigées (D248).

- [x] Verrou, doigt : le doigt enregistré déverrouille, sans toucher au clavier
- [x] Verrou, doigt refusé : le glyphe d'empreinte rouge paraît sous la date avec la secousse du champ, puis s'efface ; rien au repos
- [x] Verrou, mot de passe : il déverrouille toujours, doigt posé ou non ; mot de passe puis doigt, et doigt puis mot de passe
- [x] Veille et reprise : une touche ou le pointeur relancent l'écoute
- [x] Îlot d'autorisation : `pkexec /usr/bin/id` au doigt ; une phrase tapée pendant l'attente du doigt est gardée et soumise ; l'annulation ne compte pas
- [x] `sudo` : au doigt, puis, doigt absent ou refusé, repli sur le mot de passe ; Ctrl+C à l'invite sans effet sur `faillock`
- [x] Secours `hyprlock` : déverrouillage au doigt, sans effet sur `faillock`
- [ ] Un `.pacnew` de `sudo` ou de `hyprlock`, quand il arrivera : à examiner (rien à faire tant qu'il n'y en a pas)

## Le trousseau — L2-25

Trois paquets du groupe `session` de `paquets.toml` : `gnome-keyring` (le coffre, API `org.freedesktop.secrets`),
`python-cryptography` et `python-gobject` (le pont, `config/bin/dunei-trousseau-prompter`). Les invites du démon passent par
ce pont jusqu'à l'îlot d'autorisation de la coque (D251 à D253) ; `make install` pose aussi `gnome-keyring-daemon.socket` et
`gcr-ssh-agent.socket` (D256, D259).

- **Créer le trousseau « login ».** Une seule fois : verrouiller (`SUPER + L`), puis déverrouiller au mot de passe. La ligne
  `pam_gnome_keyring` de la pile `hyprlock` crée alors `~/.local/share/keyrings/login.keyring` (D255). Tant que ce fichier
  manque, `make check` le dit par la note `trousseau-absent`.
- **Ce que l'îlot demande.** « Ouvrir le trousseau » (bouton « Ouvrir »), « Créer le trousseau » (deux saisies, la seconde sous
  « Confirmer » ; un écart donne « Les deux saisies diffèrent » ; bouton « Créer »), « Ouvrir la clé » pour une clé SSH. Le
  message du démon s'affiche tel qu'il arrive, en anglais (D260). Une demande polkit passe devant celle du trousseau (D257).
- **Migrer `gh`.** `gh auth logout && gh auth login` : le jeton passe dans le trousseau (« (keyring) ») et
  `~/.config/gh/hosts.yml` n'a plus de `oauth_token` (`grep -c oauth_token ~/.config/gh/hosts.yml` rend 0). Une entrée en double
  entre `libsecret` et `gh` est possible et inoffensive.
- **Agent SSH.** `SSH_AUTH_SOCK` est posé par `config/uwsm/env.d/dunei-ssh-agent` : il vaut à la prochaine connexion.
- **Aide `git`.** `deploy.py` pose `credential.helper libsecret` seulement si la clé est absente ; une valeur de l'utilisateur est
  respectée. Si la configuration de `git` est illisible, la note `aide-git-illisible` le dit.
- **Electron.** `config/electron-flags.conf` porte `--password-store=gnome-libsecret`.
- **Limites connues.** Un mot de passe de session changé laisse « login » sur l'ancien (`gnome-keyring` ne suit que par
  `pam_sm_chauthtok`, absent ici) : le déverrouillage n'ouvre plus « login », et l'îlot demande l'ancien mot de passe à la
  première lecture d'un secret. DuneI n'a pas encore d'outil pour réaligner les deux mots de passe. Si la coque ne tourne pas, `gcr-prompter` ouvre sa
  fenêtre GTK ; la même chose peut arriver si un client demande un secret avant que la coque ait lancé le pont (D258). Une fin
  d'invite reçue juste après une réponse compte comme réussite.
- **Essais.** `tests/test_trousseau_pont.py` éprouve le pont de bout en bout contre le vrai démon ; l'endurance (1 200 échanges)
  se lance par `DUNEI_ESSAI_LONG=1`. Puis `tests/test_trousseau.py`, `tests/test_autorisation.py`, `tests/test_deploy.py`.
  Annoncer le risque `faillock` avant tout essai PAM réel.

**Recette du trousseau (L2-25)**, à l'écran par JuneI le 29 novembre 2026, après `make install` et le redémarrage de la coque.

- [x] Ouverture : l'îlot « Ouvrir le trousseau » apparaît, le bon mot de passe l'accorde (« Autorisé »)
- [x] Échec : « Mot de passe incorrect. » sur la ligne d'état
- [x] Création : deux saisies, écart « Les deux saisies diffèrent. », bouton « Créer »
- [x] Clé SSH : couverte par les tests, seul le titre diffère
- [x] `login.keyring` créé par le verrou, `faillock` inchangé
- [x] `gh auth login` refait par JuneI (`hosts.yml` sans `oauth_token`, jeton rangé dans le trousseau)

## Le démon de thème — L2-26

Deux paquets entrent dans `paquets.toml` : `xdg-desktop-portal-gtk`, qui sert le portail d'apparence (D265), et `adw-gtk-theme`, sur
lequel est posé le thème GTK3 de DuneI (D266). Rien d'autre à installer : `make install` fait le reste.

- **Ce que `make install` pose.** Le paquet `dunei_theme` et `tokens.toml` sous `$XDG_DATA_HOME/dunei/theme/` (D264) ; les unités
  `dunei-theme.path` et `dunei-theme-appliquer.service` ; `hyprland-portals.conf` (le portail `gtk` fournit `Settings`) ; les
  commandes `dunei-theme` et `dunei-theme-appliquer`. Il redémarre `xdg-desktop-portal` quand `hyprland-portals.conf` change,
  puis lance le service une fois, par `systemctl --user start` : un échec du démon ne bloque pas l'installation, il se lit au journal.
- **Ce qu'il ne pose plus.** `coque-tokens.json` et `hyprland-tokens.lua` ne sont plus copiés depuis `generated/` : le démon les
  écrit à la teinte choisie, et la première installation les sème (D264). `tokens.css` et `appearance-portal.conf` n'existent plus (D265).
- **Les unités.** `dunei-theme.path` surveille `theme.json` et `bureau.json` et lance le service `oneshot`, qui s'éteint après
  chaque tour. `systemctl --user status dunei-theme.path` doit dire « active (waiting) » ; `journalctl --user -u dunei-theme-appliquer`
  rend le détail d'un tour (ordre des rechargements, outils manquants sautés, teinte refusée).
- **Les fichiers de l'utilisateur ne sont jamais écrasés.** `gtk-4.0/gtk.css` reçoit une ligne `@import`, `kdeglobals` voit ses seules
  clés fusionnées, `kitty.conf` inclut `dunei-couleurs.conf`, et le `settings.json` de Code reçoit `window.autoDetectColorScheme`
  par insertion textuelle (format JSONC). `theme.json` n'est jamais créé par l'installation.
- **Les commandes.** `dunei-theme teinte <degrés>` (arrondis au multiple de 5), `intensite sourde|douce|vive`, `gris <degrés|accent>` et
  `configuration <teinte> <intensité> <gris|accent>`, qui pose les trois d'un coup (L4-11 ; une valeur inconnue est refusée, code 2) ; `dunei-theme reproposer` fait
  réapparaître la proposition du fond actuel après un refus (D270) ; `dunei-theme-appliquer` relance un tour à la main.
- **Les états.** Sous `$XDG_STATE_HOME/dunei/` (par défaut `~/.local/state/dunei/`) : `teintes.json` (l'accent, l'intensité, les gris et la teinte extraite de
  chaque fond, par empreinte), `proposition.json` (la proposition en cours), `applique.json` (l'état appliqué) et `theme.verrou`. Le cache
  `teintes-permises.json` (D269) n'existe plus : le service l'efface. Effacer ces fichiers ne casse rien, mais `teintes.json` porte les choix
  de JuneI : sans lui, chaque fond propose de nouveau sa teinte.
- **Limites connues.** Le portail ne sert pas `accent-color`, que `xdg-desktop-portal-gtk` ne fournit pas (D265) ; LibreOffice ne suit le thème GTK3 qu'à la réouverture ; les 16 couleurs ANSI de kitty restent au lot 4 ;
  GTK4 et libadwaita n'ont aucune application installée pour l'éprouver.
- **Pannes connues.** Si `theme.json`, écrit à la main, porte une teinte hors du pas de 5°, une intensité ou des gris inconnus, le
  démon n'applique plus rien (il le note au journal) jusqu'à ce que `dunei-theme configuration <teinte> <intensité> <gris|accent>` le répare.
  À la première installation après la fusion, si le démon échoue, l'ancien `coque-tokens.json` sans `_schema` reste en
  place et la coque n'a plus de jetons jusqu'à un nouveau `make install` (la note `theme-echec` le signale).
- **Délais.** Chaque commande de rechargement est limitée à 10 s (l'étape figée est notée au journal, puis passée) et
  l'unité `dunei-theme-appliquer.service` est tuée au bout de `TimeoutStartSec=30s`, pour qu'un tour figé ne garde pas
  le verrou.
- **Essais.** `python3 -m unittest tests.test_teintes tests.test_emetteurs_l226 tests.test_appliquer_sorties tests.test_appliquer_fond
  tests.test_appliquer_service` (le service s'éprouve avec de faux binaires, groupe de processus tué en fin de test), puis
  `tests.test_deploy` et `tests.test_coque_theme`.

**Recette du démon de thème (L2-26)**, à l'écran par JuneI, après `make install` et le redémarrage de la coque.

- [x] `make install` termine ; `dunei-theme.path` est « active (waiting) » ; `gtk-theme` vaut `DuneI-B` après le premier tour
- [x] Portail : `ReadOne` de `org.freedesktop.appearance color-scheme` répond 1 (il répondait « No such interface »)
- [x] Proposition de teinte écrite pour le fond de la machine (240, `#0073aa`) et présentée dans la presqu'île
- [x] Forme de la proposition validée à l'écran le 30 novembre : seule dans la presqu'île, boutons points à coche et croix
- [x] Bascule jour/nuit avec kitty, Code et une application GTK3 ouverts : aucune n'est « en retard d'un cran » (JuneI, 30 novembre)
- [x] Changement de teinte à la main (`dunei-theme teinte 200`) : la coque glisse sans saut, une teinte interdite est refusée (`teinte 150` : sortie 2, rien n'est écrit ; permise depuis L4-11, D456)
- [x] Changement de fond inconnu, puis retour à un fond connu : proposition la première fois, teinte rappelée sans question ensuite (JuneI, 30 novembre)
- [x] `dunei-theme reproposer` fait réapparaître la proposition après « Garder » (JuneI, 30 novembre)
- [x] Latence relevée au journal (`Starting` à `Finished`) : médiane 0,75 s sur les douze derniers tours, de 0,36 à 0,76 s, avec les vrais `hyprctl` et `gsettings` (le premier tour après installation, qui remplit la mémoire des teintes, a pris 1,24 s)
- [x] Coût au repos : aucun processus de DuneI de plus après un tour (service « inactive ») ; la coque reste à 0,07 à 0,13 % de processeur sur 15 s, curseur immobile, sans ressort de couleur qui tourne en continu

## L'aide-mémoire des raccourcis — L2-28

Aucun paquet à installer : la feature touche la table des raccourcis, la coque, la table `[raccourcis]` de `tokens.toml` et les tests.
`make install` la déploie ; une coque déjà lancée se redémarre par `systemctl --user restart dunei-coque.service`.

- **L'ouverture.** `SUPER + /` ouvre l'aide-mémoire, au bord bas de l'écran qui a le focus ; le même geste le ferme, comme Échap ou un
  clic dehors. Il prend le clavier et ferme le panneau des notifications, la galerie ou le menu de déconnexion s'ils étaient ouverts.
  Il passe au-dessus d'une fenêtre en plein écran (D272). Par la ligne de commande : `qs ipc -c dunei call raccourcis basculer`
  (ou `ouvrir`, `fermer`, `etat`).
- **Sur `arrakis-core`.** Sous la disposition `fr`, « / » se tape `Maj + :` et Hyprland lit le symbole sans modificateur : la liaison
  y est `SUPER + SHIFT + code:60`, posée par `config/hypr/machines/arrakis-core.lua` (D273). Le panneau l'affiche « Super + Shift + : ».
- **Les données.** Chaque entrée de `config/hypr/donnees/raccourcis.lua` porte un `groupe` (chaîne, ou `false` pour une touche
  matérielle) ; `clavier.lua` le préfixe à la description (« Groupe : description »). `make check` refuse une entrée sans groupe.
  L'ordre des groupes à l'écran est celui de la table (D271, D275).
- **Les jetons.** Table `[raccourcis]` de `tokens.toml` : `marge_verticale = 18`, `marge_horizontale = 22`, `ecart_colonnes = 32`,
  `ligne = 26`, `colonnes = 4`, `capuchon_hauteur = 20`, `capuchon_largeur_min = 22`, `capuchon_marge = 6`, `glyphe = 11`.
- **Le module.** `coque/Raccourcis/` : le singleton `EtatRaccourcis.qml` (lecture de `hyprctl binds -j` au démarrage et à chaque
  rechargement, IPC `raccourcis`), le calque `CalqueRaccourcis.qml`, la forme `FormeRaccourcis.qml`, le contenu
  `ContenuRaccourcis.qml`, `Capuchon.qml`, `GlypheSuper.qml` et la logique pure `raccourcis.js`. `Encoche` sait désormais le côté bas.
- **Vérifier.** `python3 -m unittest tests.test_raccourcis tests.test_presquile tests.test_hyprland_clavier tests.test_hyprland_machine`.
  Les essais graphiques exigent un écran libre (Wayland et `qs`) ; ils lancent leurs faux `hyprctl` dans un groupe de processus tué en fin
  d'essai.

**Recette de l'aide-mémoire (L2-28)**, à l'écran par JuneI, après `make install` et le redémarrage de la coque. Validée le 3 décembre 2026 ; la ligne d'`arrakis-core` attend une session sur cette machine.

- [x] `SUPER + /` au clavier ouvre l'aide-mémoire au bord bas ; le même appui le referme (il ne se rouvre pas)
- [x] Échap le ferme ; un clic dehors le ferme ; l'ouverture reste tenue (la prise du clavier ne se lève pas toute seule, D274)
- [x] Ouvert au-dessus d'une fenêtre en plein écran : il passe devant
- [x] Ouvert pendant que le panneau des notifications est ouvert : le panneau se ferme, l'aide-mémoire reste
- [ ] Sur `arrakis-core` : `SUPER + SHIFT + :` l'ouvre (D273) ; `SUPER + /` n'y fait rien ; l'aide-mémoire montre Super, Shift et « : »
- [x] `SUPER + R` puis `SUPER + Tab`, aide-mémoire ouvert : l'aide-mémoire ne reste pas orphelin (sans fermeture au clic dehors)
- [x] La forme sort du bord bas sans s'étirer latéralement (elle sort à la largeur du contenu) : à garder, ou à faire s'étirer
- [x] Au-dessus d'un titre de groupe qui en suit un autre, l'écart est de 12 px (échelle d'espacement) et non 10 comme la maquette B
- [x] Les groupes lus sont ceux de la table ; les touches sont des capuchons, Super est le glyphe à quatre carrés ; jour et nuit lisibles
- [x] Les clics sur la surface fermée traversent jusqu'à l'application dessous (masque de saisie vide)

## L'historique du presse-papiers — L2-31

Deux paquets, déclarés dans le groupe `session` de `paquets.toml` : `cliphist` (dépôt `extra`, 0.7.0) et `wl-clipboard` (2.3 au moins).
`make install` les installe, copie le script `config/bin/dunei-presse-papiers` dans `~/.local/bin` et l'unité
`dunei-presse-papiers.service` sous `~/.config/systemd/user/`, puis l'active : elle figure dans la liste `services` de `session.toml`.
La coque se redémarre par `systemctl --user restart dunei-coque.service`.

- **L'ouverture.** `SUPER + SHIFT + V` ouvre l'historique, au bord gauche de l'écran qui a le focus, à mi-hauteur ; le même geste le
  ferme, comme Échap ou un clic dehors. Par la ligne de commande : `qs ipc -c dunei call pressepapiers basculer` (D287).
- **Ce qu'il garde.** Les dix dernières copies, texte et images, la plus récente en tête ; recopier un contenu déjà présent le
  remonte. La base est `$XDG_RUNTIME_DIR/dunei/presse-papiers.db`, un tmpfs : rien n'est écrit sur le disque, et l'historique est vide
  à chaque démarrage de la session (D282). Les heures des copies sont dans `presse-papiers.horodatages.json`, au même endroit (D284).
- **La veille.** `dunei-presse-papiers.service` lance `dunei-presse-papiers veille`, qui démarre deux veilleurs `wl-paste`, l'un pour
  le texte et l'autre pour les images, jamais la sélection primaire. Le veilleur texte écarte une copie qui offre aussi une image :
  « Copier l'image » dans Firefox ne laisse que l'image (D283).
- **Les touches.** Flèches haut et bas déplacent le curseur, 1 à 9 choisissent directement et 0 la dixième, Entrée remet la copie comme copie
  courante (on colle ensuite avec `Ctrl+V`, ou `Ctrl+Maj+V` dans le terminal), Suppr l'oublie, Échap ferme. Oublier la copie de tête
  vide aussi le presse-papiers (D285).
- **Mots de passe.** Bitwarden ne marque pas ses copies comme sensibles : un mot de passe copié entre dans l'historique. Il y reste
  en mémoire, sort après dix nouvelles copies, et Suppr l'efface aussitôt (D286, D289).
- **Les jetons.** Table `[pressepapiers]` de `tokens.toml` : `largeur = 420`, `marge = 12`, `rangee = 44`, `rangee_courante = 52`,
  `vignette = [64, 36]`, `vignette_courante = [80, 45]`, `corps_courant = 15`.
- **Le module.** `coque/PressePapiers/` : `EtatPressePapiers.qml` (lecture, cible IPC `pressepapiers`), `CalquePressePapiers.qml`,
  `FormePressePapiers.qml`, `ContenuPressePapiers.qml`, `RangeePressePapiers.qml` et la logique pure `pressepapiers.js`. `Encoche`
  sait désormais le côté gauche (D285).
- **Vérifier.** `python3 -m unittest tests.test_presse_papiers`, et `tests.test_presquile` pour l'encoche. Les essais graphiques
  exigent un écran libre (Wayland et `qs`).

**Recette de l'historique du presse-papiers (L2-31)**, validée à l'écran par JuneI le 2026-12-02, après `make install` et le redémarrage de la coque.

- [x] Copier un texte, une capture (`Print`) et une image depuis Firefox (« Copier l'image ») : `SUPER + SHIFT + V` les montre, la plus récente en tête, l'image de Firefox une seule fois
- [x] Le même appui referme l'historique ; Échap le ferme ; un clic dehors le ferme
- [x] Flèches, chiffres 1 à 9 et 0 : le curseur grandit et prend sa couleur, les autres sont grisées, sans plaque
- [x] Entrée sur une copie : la surface se ferme, `Ctrl+V` colle cette copie dans kitty (`Ctrl+Maj+V`) et dans Firefox
- [x] Une capture d'écran entière s'intitule « Capture 1920 × 1200 » (ou la taille de l'écran) et porte sa vignette
- [x] Copier un mot de passe depuis Bitwarden, puis Suppr sur sa rangée : l'entrée disparaît et `Ctrl+V` ne colle plus rien
- [x] Sans aucune copie, la surface affiche « Aucune copie pour l'instant »
- [x] Après un redémarrage de la session, l'historique est vide
- [x] `SUPER + /` : l'aide-mémoire montre « Presse-papiers » dans le groupe Applications
- [x] Dix copies tiennent dans la surface, sans pied d'aide sous les rangées (D289)

## Le contrôle de la luminosité — L2-29

Aucun paquet à installer : `brightnessctl` (repli des touches) est déjà là depuis L1-09, et l'écriture passe par logind, appelé par
`busctl` (paquet `systemd`). `make install` lie le nouveau script `config/bin/dunei-volume` dans `~/.local/bin` et déploie la table
des raccourcis ; la coque se redémarre par `systemctl --user restart dunei-coque.service`.

- **Les touches de luminosité.** `XF86MonBrightnessUp` et `XF86MonBrightnessDown` appellent la coque :
  `qs -c dunei ipc call luminosite monter` (ou `baisser`) ; si la coque est absente, le repli
  `brightnessctl -e2.2 -n2 set 5%+` (ou `5%-`) garde la même courbe, sans fondu ni affichage. Actives sous le verrou, répétées quand on
  les tient (D290).
- **La courbe.** Luminosité perçue d'exposant 2,2, entre un plancher matériel de 2, affiché « 0 % », et le maximum du périphérique ;
  pas de 5 points, 10 sur une touche tenue ou une rafale (appuis à moins de 300 ms d'écart, D297) ; une valeur hors grille s'arrondit au
  cran suivant dans le sens de l'appui (D291).
- **Le fondu.** Chaque pas glisse au ressort `reflow`, environ 200 ms ; un changement fait par un autre outil (`dunei-attenuer`) est
  relu dans sysfs au prochain appui et adopté sans annonce ; en mouvement réduit, la valeur est posée d'un coup (D292).
- **L'écriture.** Par `busctl call org.freedesktop.login1 … SetBrightness`, environ 6 ms par écriture ; un seul processus à la fois,
  la dernière valeur demandée l'emporte ; un échec s'écrit une fois par série au journal de Quickshell, préfixé « luminosite : ».
- **La presqu'île.** La jauge du volume montre aussi la luminosité : soleil faible sous 50 %, soleil plein au-dessus, pourcentage à
  droite (D293). En butée, l'encoche s'élargit de 8 px puis revient ; touche tenue en butée, l'élargissement reste (D294).
- **Le volume.** `XF86AudioRaiseVolume` et `XF86AudioLowerVolume` appellent `dunei-volume haut` et `dunei-volume bas`. Le script
  applique toujours `wpctl set-volume -l 1` de 5 % ; si le volume lu avant le réglage était déjà à 1,00 en montant ou à 0,00 en
  descendant, il appelle `qs -c dunei ipc call audio buter haut|bas`, dont l'échec est ignoré. La sourdine n'est pas une butée
  (D295). Code de sortie 2 et message d'usage pour un argument invalide.
- **La page « Écran ».** Dans les Paramètres, groupe « Système » : la jauge de luminosité (au pas de 1, sans annonce) et le
  rétroéclairage du clavier en contrôle segmenté, un état par niveau du périphérique (éteint, bas, haut sur `caladan`, dont le
  maximum vaut 2). Chaque carte est masquée sans son périphérique ; la page relit les périphériques à son ouverture (D296).
- **Par la ligne de commande.** `qs -c dunei ipc call luminosite monter`, `baisser`, ou `niveau` (la cible en pourcentage perçu).
- **Le module.** `coque/Luminosite/` : le singleton `EtatLuminosite.qml` (repérage, ressort, écrivain, cible IPC `luminosite`), la
  page `PageEcran.qml` et la logique pure `luminosite.js`.
- **Matériel branché ou retiré à chaud.** Les cartes « Luminosité » et « Clavier » paraissent et disparaissent au ressort
  `reveal` (composant `Apparition` des Paramètres), et la recherche suit (L2-88, D298).
- **Limites connues.** Deux tests échouaient aussi sur `main` à la fusion de L2-29, sans lien avec la feature :
  `test_autorisation.CadreTest.test_titre_et_bouton_du_flux` et `test_selecteur.FenetreTest.test_vignette_mipmap`.
- **Vérifier.** `make test T="luminosite dunei_volume presquile parametres audio"`. Les essais graphiques exigent un écran libre
  (Wayland et `qs`).

**Recette du contrôle de la luminosité (L2-29)**, à l'écran par JuneI, après `make install` et le redémarrage de la coque. Validée le 3 décembre 2026 (« tout est très bien »), après l'accélération de la touche tenue (D297).

- [x] Luminosité + et − : l'écran glisse doucement d'un niveau à l'autre, sans palier brusque ; la presqu'île montre la jauge, le soleil et le pourcentage
- [x] Touche tenue : la luminosité défile sans à-coup, la jauge suit
- [x] Butée haute (100 %) et basse (« 0 % », écran encore lisible) : l'encoche s'élargit puis revient ; touche tenue en butée, l'élargissement reste
- [x] Volume en butée haute (100 %) et basse (0 %) : même rebond ; volume coupé à 40 %, `son −` baisse le volume sans rebond
- [x] Le rebond symétrique convient (la fiche proposait « vers le bord poussé ») ; les deux soleils se distinguent
- [x] Repli sans coque (`systemctl --user stop dunei-coque.service`) : les touches changent encore la luminosité, sans affichage ; relancer la coque ensuite
- [x] Après une atténuation (`dunei-attenuer`), le premier appui part de la luminosité réelle, sans saut
- [x] Page « Écran » des Paramètres : la jauge règle l'écran, l'icône ne réagit pas au clic ; pendant un appui sur une touche, page ouverte, la jauge suit
- [x] Rétroéclairage du clavier : les onglets éteint, bas, haut l'appliquent ; changé par `Fn + Espace`, la page montre le bon état à sa réouverture
- [x] Sous le verrou : les touches de luminosité et de volume répondent

## La capture d'écran — L2-30

Aucun paquet nouveau n'est nécessaire au rognage ; `paquets.toml` change ainsi (D305) : `hyprshot` quitte `[provisoire]`, `xdg-utils`
(`xdg-open`, pour les actions « Ouvrir » et « Dossier ») rejoint le groupe `session`, et les raisons de `python-pillow`, `wl-clipboard`,
`libnotify` et `grim` citent la capture. `make install` copie `config/bin/dunei-capture` dans `~/.local/bin`, et le rôle `capture` de
`roles.lua` appelle ses trois variantes. Retirer hyprshot de `paquets.toml` ne le désinstalle pas : sur une machine qui l'a,
`sudo pacman -Rns hyprshot`. La coque se redémarre par `systemctl --user restart dunei-coque.service`.

- **Les touches.** `Print` : zone ; `SHIFT + Print` : fenêtre ; `CTRL + Print` : écran actif, sans calque. Le rôle `capture` de
  `config/hypr/donnees/roles.lua` porte `dunei-capture zone`, `dunei-capture fenetre` et `dunei-capture ecran`.
- **Le script.** `dunei-capture` a six sous-commandes : `chemin` (crée `~/Documents/Images/Captures` et choisit
  `Capture_AAAA-MM-JJ_HH-MM-SS.png`, suffixé `_2` si le nom est pris, D301), `annoncer <fichier>` (copie par `wl-copy --type image/png`, puis
  notification « Capture enregistrée » avec les actions « Ouvrir » et « Dossier »), `rogner <source> <fichier> <px> <py> <pw> <ph>` (Pillow,
  puis retrait de la source et annonce ; si Pillow échoue, l'écran entier est gardé sous le nom final et une notification « Capture échouée »
  le dit, D300), `ecran` (`grim` sur l'écran actif, après avoir éteint le halo du pointeur de la coque, L2-36), `zone` et `fenetre` (IPC de la coque ; sans coque, ou si elle ne répond pas en deux
  secondes, repli sur l'écran entier, D302). `DUNEI_CAPTURES` remplace le dossier, pour les essais.
- **Le module.** `coque/Capture/` : `EtatCapture.qml` (état, IPC `capture` avec `zone`, `fenetre`, `annuler` et `etat`, relevé des fenêtres par
  `hyprctl`, bureau spécial montré compris, pointeur relevé à l'ouverture, D304 ; tout échec est notifié « Capture échouée »), `CalqueCapture.qml` (une `PanelWindow` de la couche Overlay par écran, transparente, au masque vide hors capture, clavier
  `Exclusive` dès l'ouverture, image figée par `ScreencopyView`), `FormeCapture.qml` (voile au jeton `render.scrim`, liseré, dimensions,
  pointeur), `FenetreCapture.qml` (`Variants` sur les écrans) et la logique pure `capture.js`. `coque/shell.qml` l'importe et l'annule au
  rechargement avec les autres surfaces.
- **Ce que l'image contient.** L'écran figé tel qu'on le voyait, calques de la coque visibles au gel compris, sans voile, liseré ni libellé.
  En mode fenêtre, c'est la région de la fenêtre, comme avec hyprshot.
- **Vérifier.** `python3 -m unittest tests.test_dunei_capture tests.test_capture tests.test_hyprland_clavier tests.test_paquets`. Les essais
  graphiques tournent sous la plateforme offscreen ; le calque lui-même n'est éprouvé qu'à l'écran.

**Recette de la capture d'écran (L2-30)** : validée par JuneI le 3 décembre 2026, après `make install` et le redémarrage de la coque. L'épreuve au pixel a comparé une zone de 1448 × 544 pixels réels à l'écran entier enregistré par `grim` : aucun pixel ne diffère.

- [x] `CTRL + Print` : un fichier `Capture_…png` dans `~/Documents/Images/Captures`, l'image dans le presse-papiers, la notification et ses deux actions
- [x] `Print` : l'écran se fige et s'assombrit sans flou ; tracer une zone en tous sens, y compris vers le haut et la gauche, la borne à l'écran ; la taille en pixels réels s'affiche
- [x] L'image d'une zone est identique au pixel à `grim -g` sur la même région, à l'échelle 1,25, pour une origine et une taille impaires
- [x] `SHIFT + Print` : la fenêtre sous le pointeur est découpée dès l'entrée, la découpe glisse d'une fenêtre à l'autre, un clic ou Entrée enregistre
- [x] `SHIFT + Print` avec l'accueil ouvert (`SUPER + S`) : la fenêtre de l'accueil est choisie, pas celle qu'il recouvre ; une fenêtre en plein écran est découpée sans arrondi
- [x] Échap, clic droit et un second appui sur la même touche annulent sans rien enregistrer ; une autre variante bascule de mode sans rouvrir de gel
- [x] Un second `Print` juste après une capture ne contient ni l'ancien voile ni l'ancien liseré
- [x] Aucune animation de calque d'Hyprland ne joue ; le libellé reste lisible près des bords
- [x] Coque arrêtée, `Print` capture l'écran entier au lieu d'échouer

## La localisation du pointeur — L2-36

Aucun paquet nouveau. Ctrl gauche tenu seul une demi-seconde fait partir trois ondes à l'accent autour de la pointe du
pointeur, sur l'écran où il se trouve, au-dessus de tout, plein écran compris (D375). Le halo ne suit pas le pointeur.

- **Le déclenchement.** `config/hypr/donnees/raccourcis.lua` lie `Control_L` avec les drapeaux `long_press` et
  `non_consuming`, en action `commande` : `qs ipc -c dunei call pointeur montrer`. La liaison reste hors de
  l'aide-mémoire (`groupe = false`) et n'a pas le drapeau `locked` : sous le verrou, elle ne fait rien. L'appui long part
  au délai de répétition du clavier, `repeat_delay = 500` dans `config/hypr/modules/entree.lua` : c'est son seul délai,
  et toute touche tenue se répète désormais après 500 ms au lieu de 600. Une autre touche, un bouton de souris ou la
  molette avant ce délai annulent l'appui long ; Ctrl passe toujours aux applications et aux autres raccourcis. Ctrl
  tenu plus d'une demi-seconde avant un clic ou une molette fait paraître le halo : JuneI l'accepte.
- **Les jetons.** Table `[pointeur]` de `tokens.toml` : `rayon_depart = 8`, `rayon_fin = 72`, `epaisseur = 3`,
  `ondes = 3`, `decalage = 160` (ms), `opacite = 0.9`, `rayon_reduit = 40` ; la coque les lit sous `Theme.pointeur.*`,
  en camelCase (`Theme.pointeur.rayonDepart`). Changer une valeur, c'est éditer `tokens.toml` puis lancer
  `make install`, car la coque en service lit les jetons installés ; `make golden` régénère ensuite les fichiers de
  référence des tests.
- **Le module.** `coque/Pointeur/` : `EtatPointeur.qml` (singleton, IPC `pointeur` avec `montrer`, `eteindre` et
  `etat`, position lue par `hyprctl -j cursorpos`, écran choisi par son rectangle logique), `FormePointeur.qml` (les ondes, et l'anneau
  unique du mouvement réduit), `CalquePointeur.qml` (une `PanelWindow` `dunei-pointeur` de la couche Overlay par écran,
  transparente, au masque vide, sans clavier, de taille constante et jamais retirée) et `FenetrePointeur.qml`
  (`Variants` sur les écrans). `coque/shell.qml` importe le module, pose `FenetrePointeur` et lit `EtatPointeur` au
  démarrage, pour que l'IPC réponde aussitôt. Sur une machine qui avait la coque sans ce module, la redémarrer :
  `systemctl --user restart dunei-coque.service`.
- **Essayer à la main.** `qs ipc -c dunei call pointeur montrer` fait partir une salve là où se trouve le pointeur ;
  `qs ipc -c dunei call pointeur etat` rend l'écran, la position et le compteur des salves ;
  `qs ipc -c dunei call pointeur eteindre` efface aussitôt les ondes en vol.
  `hyprctl getoption input:repeat_delay` doit rendre 500, et `hyprctl binds -j` montrer `Control_L` avec `longPress` et
  `non_consuming` vrais.
- **Dépannage.** Si rien ne paraît, `pointeur etat` dit où l'appel s'est arrêté : son compteur n'avance qu'à une salve
  publiée. S'il n'avance pas, la liaison manque (`hyprctl binds -j`), Ctrl n'a pas été tenu seul, ou la position n'a
  pas pu être retenue : `hyprctl` en échec, réponse illisible ou point hors de tout écran, trois cas qui laissent un
  avertissement « pointeur : … » au journal de la coque (`journalctl --user -u dunei-coque -e`). S'il avance sans
  ondes, le calque manque : le journal porte « pointeur : calque indisponible », et `hyprctl layers -j` ne montre pas
  `dunei-pointeur`.
- **La capture d'écran.** `dunei-capture ecran` (`CTRL + Print`) appelle `pointeur eteindre` avant `grim`, puis
  attend 50 ms : un Ctrl tenu plus d'une demi-seconde avant Print n'imprime pas le halo dans l'image (D375). Sans
  coque, ou si elle ne répond pas en une demi-seconde, la capture part sans attendre. Une zone ou une fenêtre capturée
  juste après un halo le montre figé pendant la sélection : Échap l'annule.
- **Vérifier.** `python3 -m unittest tests.test_pointeur tests.test_hyprland_clavier tests.test_hyprland_modules
  tests.test_quickshell_emitter tests.test_dunei_capture`. Les essais de l'état et de la forme tournent sous la plateforme offscreen et
  demandent Wayland et `qs` ; le calque lui-même n'est éprouvé qu'à l'écran.

**Recette de la localisation du pointeur (L2-36)** : validée par JuneI le 14 décembre 2026, après `make install`. Déjà
éprouvé pendant l'exécution : l'appui réel de Ctrl gauche, les ondes autour du pointeur, un clic à travers le calque.

- [x] Ctrl gauche tenu seul, sur un fond clair puis sombre, en jour et en nuit
- [x] Au-dessus d'une fenêtre en plein écran
- [x] Un nouvel appui pendant les ondes les fait repartir de la nouvelle position
- [x] En mouvement réduit, un seul anneau fixe paraît et s'efface
- [x] La frappe ordinaire, à la répétition de 500 ms, et les raccourcis à Ctrl restent intacts
- [x] La capture de l'écran réel ressemble à la maquette (`.superpowers/preview/halo/`)
- [x] Ctrl tenu plus d'une demi-seconde, puis Print : l'image enregistrée ne contient pas le halo

## La zone d'état des applications tierces — L2-15

La coque tient le veilleur StatusNotifierItem et montre dans la barre les icônes des applications qui en publient une, avec leur
menu (D306 à D314). Aucun paquet ne s'ajoute à `paquets.toml` ; l'épreuve et la recette se font sur Steam et Bitwarden, installés
sur `caladan`.

- **Dépôt `multilib` et paquets.** Depuis L2-98 (D380), la section `caladan` de `paquets.toml` déclare le dépôt `multilib`,
  `steam`, `bitwarden`, `lib32-mesa` et `lib32-vulkan-radeon` : `make paquets` active le dépôt puis installe le tout. Les
  deux paquets `lib32-` suivent le pilote graphique de `caladan` (AMD) ; une autre machine déclare ceux de son pilote.
- **Bitwarden.** L'icône de la zone d'état n'existe que si l'option « Enable tray icon » est cochée (App settings, all accounts) ;
  elle est désactivée par défaut. Sans elle, Bitwarden ne publie rien et la rangée reste vide.
- **Règle d'ordre de démarrage.** Toute application lancée automatiquement à l'ouverture de session doit l'être **après** la
  coque. Si libappindicator (Steam) ne trouve aucun veilleur au lancement, il bascule sur XEmbed, invisible sous Wayland, et
  l'icône n'apparaîtra pas, même une fois la coque levée. Aucune application n'est lancée automatiquement aujourd'hui ; la règle
  s'applique à la première qui le sera.
- **Après `make install`.** Redémarrer la coque : `systemctl --user restart dunei-coque.service`. Le jeton `tierce` (ombre de
  l'image) n'existe dans `~/.config/dunei/coque-tokens.json` qu'après `make install` ou un passage du démon de thème ; c'est pourquoi `make install` précède
  le redémarrage de la coque. Les applications déjà ouvertes se réinscrivent seules quand le veilleur revient.
- **Le comportement.** Un clic, gauche ou droit, sur une icône ouvre le menu de l'application dans un popover ; la molette est
  transmise à l'application. Le menu se pilote au clavier (flèches, Entrée, Échap), ses sous-menus s'empilent dans le même
  popover. Une demande d'attention allume la boule de la cloche sur l'icône.
- **Si une icône manque.** `busctl --user list | grep StatusNotifierWatcher` doit nommer `qs` ; sinon, un autre veilleur tient le
  nom et la coque ne le prend pas. `busctl --user tree org.kde.StatusNotifierWatcher` liste les
  éléments inscrits. Une icône de Steam lancé avant la coque ne reparaît qu'en relançant Steam.
- **Vérifier.** `python3 -m unittest tests.test_zone_etat tests.test_barre`. Les essais tournent sur un bus de session privé
  (un `dbus-daemon --session --fork` lancé par chaque classe de tests et tué à sa fin), face à un élément SNI factice : ils
  ne touchent ni au veilleur de la coque réelle ni aux vraies applications. Sans `dbus-daemon`, ces classes sont sautées.

**Recette de la zone d'état (L2-15)** : en attente de JuneI, à l'écran, après `make install` et le redémarrage de la coque.

- [ ] Steam lancé, fenêtre fermée : son icône est dans la barre, avant la cloche, séparée d'elle par un filet ; Bitwarden, option cochée, la rejoint
- [ ] L'icône est intacte (aucune recoloration), à 82 % au repos, pleine au survol ; son ombre la détache du fond, au jour comme à la nuit
- [ ] Un clic gauche, puis un clic droit, ouvrent le menu de Steam ; les quatre groupes, les cinq jeux récents et « Exit Steam » sont là
- [ ] Le menu de Bitwarden s'ouvre ; « Show / Hide » montre ou cache la fenêtre ; « Lock vault » et « Exit » répondent
- [ ] Le curseur (plaque d'accent) suit la souris et les flèches, ne s'arrête jamais sur une ligne grisée ; Entrée active, Échap ferme
- [ ] Après une ouverture à la souris, le clavier (flèches, Entrée, Échap) n'agit qu'une fois le popover cliqué, comme pour les autres popovers (prise du clavier OnDemand)
- [ ] Un sous-menu s'empile en glissant, « ‹ parent » ramène en arrière, Échap remonte d'un niveau
- [ ] Passer de l'icône de Steam à celle de Bitwarden déforme le cadre sans le fermer ; l'arrivée ou le départ d'une icône ouverte le fait suivre sa nouvelle place
- [ ] La molette sur une icône est transmise à l'application ; relever son sens
- [ ] Quitter une application retire son icône en fondu, et le filet avec la dernière
- [ ] Popover du son ouvert, lancer puis quitter Bitwarden : le cadre du son ne bouge pas, ni à l'arrivée ni au départ de l'icône
- [ ] Redémarrer la coque : les deux applications se réinscrivent seules
- [ ] Un clic droit réel sur l'icône (le `TapHandler` n'a pu être éprouvé sans fenêtre) ouvre bien le menu

## Le mouvement des popovers — L2-06, L2-07, L2-47, L2-56

Rien de plus à installer : la fenêtre des popovers est dans la coque (`dunei-coque.service`), et `make install` lie
`dunei-mouvement` dans `~/.local/bin`, comme `dunei-theme`. Les décisions sont D110 à D117 du journal.

### La commande `dunei-mouvement`

Elle écrit la préférence de mouvement réduit dans `mouvement.json`, au dossier de `theme.json` (`$DUNEI_TOKENS_DIR`,
sinon `~/.config/dunei`), par un fichier temporaire puis un renommage. La coque surveille ce fichier et applique le
changement à chaud ; si Hyprland tourne, la commande lui fait relire sa configuration (`hyprctl reload`), car
`modules.motion` lit le même fichier. Un fichier absent ou invalide vaut « normal ». `jq` est requis. Le fichier est
écrit en 0644, comme celui de `dunei-theme` (D357) ; un fichier écrit avant L2-59 garde 0600 jusqu'à sa prochaine
écriture. Hyprland y lit la clé `reduit` même si d'autres clés l'entourent ; un fichier tronqué vaut « normal ».

| Appel | Effet |
| --- | --- |
| `dunei-mouvement` | affiche « reduit » ou « normal » |
| `dunei-mouvement reduit` | active le mouvement réduit (déplacements posés, fondu court de 100 ms) |
| `dunei-mouvement normal` | rend le mouvement normal |
| `dunei-mouvement bascule` | passe à l'état opposé |

Codes de sortie : 0 en cas de succès ; 2 pour un argument inconnu ou superflu (`mouvement.json` reste intact) ; 1 si `jq`
manque. Il n'y a pas encore d'interface : elle viendra avec les paramètres.

### Le calque `dunei-popovers`

Les popovers de la barre ne sont plus des fenêtres de popup : chaque barre porte une seule fenêtre de calque
permanente, `HotePopovers`, au namespace `dunei-popovers`, déclaré dans `[glass].namespaces` de `tokens.toml` : sa
règle de flou (taille, passes, `ignore_alpha`, sans `xray`) est donc générée par `make tokens`, comme celle des autres
calques. Au repos elle mesure une ligne de haut et son masque de saisie est vide (D109). Le verre n'est jamais estompé
(D111) ; vérifier le calque : `hyprctl layers`, une ligne `dunei-popovers`.

### Ajouter un popover à l'hôte

1. Écrire le contenu comme une racine d'`Overlay` hébergé : `heberge: true`, `ancre` sur l'indicateur de la barre,
   et, sur la racine du contenu, `fonduContenu` et `fonduDisque` (propriétés réelles de 0 à 1, à 1 par défaut) et
   `reinitialiser()`, qui remet la vue à l'état d'un popover neuf sans couper une connexion en cours (D113).
2. Dans `coque/Barre/Barre.qml`, déclarer ce popover à côté de `PopoverReseau` et l'ajouter au tableau `popovers` de
   `HotePopovers` ; l'indicateur y relie son `ouvert` comme les deux existants.
3. Choisir pour chaque ressort du contenu sa `nature` : `deplacement` (par défaut) ou `fondu` si le ressort n'anime qu'une
   opacité, pour que le mouvement réduit le respecte (D115). Aucune durée ni aucun ressort ne s'écrit dans le QML.
4. Relever : `python3 -m unittest tests.test_barre` (hôte, cadre, forme, passage), puis un essai à l'écran.

### Relevés

Sur `caladan`, 906 images mesurées sur 37 mouvements : première image à 34 ms au plus, cinq images au-delà de 33 ms
(34, 34, 34, 39 et 87 ms), cause non identifiée (D116). JuneI a validé la recette à l'écran le 2026-11-04.

## Le fond d'écran — L2-27

`qt6-imageformats` s'ajoute par `make paquets` (WebP et TIFF, D123) ; Pillow est déjà déclaré, et le calque est dans la
coque (`dunei-coque.service`). `make install` lie `dunei-fond` dans `~/.local/bin`, crée `~/Documents/Images/Wallpapers` s'il
manque, y pose le fond de DuneI (L4-23, section suivante), et préserve `bureau.json` tant que son origine vaut `fond`. Les décisions sont D121 à D123
du journal. Aucune image tierce n'entre dans le dépôt : seul le fond original y est (D468).

### La commande `dunei-fond`

```bash
dunei-fond ~/Documents/Images/Wallpapers/image.jpg   # applique l'image : elle monte, puis reste en place
dunei-fond --aucun                                   # retire l'image d'un coup et rétablit l'aplat
dunei-fond                                           # affiche l'état
```

Un chemin absent, une image illisible ou un format autre que JPEG, PNG, GIF, BMP, WebP et TIFF donne le code 2 et laisse
`bureau.json` intact ; un `coque-tokens.json` illisible
donne le code 1. Le dossier respecte `DUNEI_TOKENS_DIR`, sinon `XDG_CONFIG_HOME`, comme `dunei-theme`.

### Si le fond ne se comporte pas comme prévu

- Si le bureau montre l'aplat : `jq . ~/.config/dunei/bureau.json`, puis `journalctl --user -u dunei-coque -e`. Une image
  absente ou illisible au démarrage produit une ligne au journal et laisse l'aplat ; à un changement, l'image en place
  reste.
- Si le calque manque : `hyprctl layers -j` doit montrer le namespace `dunei-fond` au niveau 0 de chaque écran. Si la
  coque tombe, l'aplat du compositeur reparaît jusqu'à sa relance (`systemctl --user restart dunei-coque`).
- Si l'image s'anime au démarrage de la coque : la règle `no_anim` de `dunei-fond` est générée par `make tokens`, posée par
  `make install` et rechargée par `hyprctl reload config-only`.

### Mesures et recette

Sur `caladan` (1920 × 1200, échelle 1,25), mémoire PSS de la coque : 267 Mo sur l'aplat après une relance, 309 Mo avec une
image. Processeur au repos : 1 à 2 tics sur 10 s avec l'image, 6 sur l'aplat. JuneI a validé la recette à l'écran le
2026-11-06. Le mouvement réduit a été essayé par Claude, sans capture intermédiaire du fondu, et l'écran externe n'a pas
été éprouvé (D121).

## Le fond d'écran original — L4-23

`fonds/dune.jpg`, en 3840 × 2400, est le fond de DuneI : une seule grande dune, calculée pour le projet (D468). `make install`
le copie dans `~/Documents/Images/Wallpapers` s'il y manque, sans jamais écraser un fichier du même nom ; supprimé, il revient
donc à l'installation suivante. Sur une machine neuve, où `bureau.json` n'existe pas encore, l'installation l'affiche aussi par
`dunei-fond` et retient pour lui la teinte par défaut du système, si bien qu'aucune teinte n'est proposée au premier démarrage.
Si `dunei-fond` échoue, le bureau garde l'aplat et le bilan de l'installation le signale.

### Recalculer l'image

L'image est livrée toute faite : Blender n'est pas une dépendance de DuneI. Pour la retoucher, `fonds/dune.py` porte en tête ses
réglages : le tracé de la crête à l'écran, la caméra, la lumière, la couleur du sable et l'assombrissement du haut.

```bash
blender -b -P fonds/dune.py -- 960 24 /tmp/dune.png    # essai
blender -b -P fonds/dune.py -- 3840 64 /tmp/dune.png   # image livrée
python3 -c "from PIL import Image; Image.open('/tmp/dune.png').convert('RGB').save('fonds/dune.jpg', quality=95, subsampling=0)"
```

Le calcul se fait sur `kaitain`, en priorité basse, avec Blender 5.3.1 posé dans `~/blender` sans paquet système. Les
bibliothèques d'affichage absentes de cette machine sans écran sont dans `~/blender/libs`, à donner par `LD_LIBRARY_PATH`.
Supprimer `~/blender` retire tout. Lancer le calcul avec `nohup setsid` : une connexion coupée ne l'interrompt pas.

## La galerie de fonds — L2-60

La galerie est un module de la coque (`coque/Galerie/`) : elle ne demande aucun paquet. SUPER + W lance
`qs ipc -c dunei call galerie basculer`, ligne de `config/hypr/donnees/raccourcis.lua` ; l'option `-c dunei` est
nécessaire, car sans elle `qs` cherche la configuration `default` et échoue (D126). Elle lit
`~/Documents/Images/Wallpapers`, le dossier de L2-27, et applique l'image choisie par `dunei-fond`. Les décisions sont
D124 à D135 du journal.

**`make install` est nécessaire** après une mise à jour du dépôt, suivi d'un redémarrage de la coque (`systemctl --user restart dunei-coque.service`) pour que l'unité modifiée (`MemoryTHP=madvise`, D134) prenne effet : la coque lit ses jetons (`galerie.*`,
`presquile.entree`, `presquile.sortie`) et le mouvement (`navigate`) dans `~/.config/dunei`, où seul `make install`
copie les fichiers générés. Sans lui, la coque, qui suit `coque/` par son lien, verrait le nouveau code avec les anciens
jetons. La table des raccourcis est liée au dépôt : Hyprland connaît SUPER + W après le rechargement de sa configuration
(`hyprctl reload config-only` au besoin).

Les vignettes viennent de miniatures précalculées (L2-63, D359). `dunei-vignettes`, lié dans `~/.local/bin` par
`make install`, les fabrique hors de la coque dans `${XDG_CACHE_HOME:-~/.cache}/dunei/vignettes` : une miniature WebP de
quelques kilo-octets par image, au double des dimensions des jetons. La coque le lance à son démarrage, au rechargement
des jetons et à chaque ouverture de la galerie ; il ne refait que les miniatures manquantes et efface celles des images
disparues, sauf si le dossier est vide, absent ou illisible, pour qu'un disque démonté ne vide pas le cache. Il s'appuie
sur Pillow, déjà installé par le groupe `socle` de `paquets.toml`. Le cache peut être vidé à la main sans risque (`rm -r ~/.cache/dunei/vignettes`) : la galerie montre alors
les images d'origine, et le cache se reconstruit à l'ouverture suivante. On peut aussi le remplir à la main :
`dunei-vignettes ~/Documents/Images/Wallpapers ~/.cache/dunei/vignettes 320 180`.

### Usage

| Geste | Effet |
| --- | --- |
| SUPER + W | Ouvre la galerie sur l'écran actif, ou la referme ; ne fait rien si l'écran actif montre une fenêtre en vrai plein écran, qui la referme s'il commence pendant qu'elle est ouverte, et ferme un popover de la barre ouvert |
| Flèches, molette, pavé tactile à deux doigts | Sélection précédente ou suivante, sans bouclage aux bouts |
| Entrée, clic sur la sélection ou sur une vignette entière | Applique l'image ; les autres vignettes s'effacent, puis la presqu'île se rétracte pendant que l'image monte |
| Clic sur une vignette coupée | La sélectionne sans l'appliquer |
| Échap, clic en dehors, 2 s sans action | Referme sans rien changer |

### Si la galerie ne se comporte pas comme prévu

- Si SUPER + W ne fait rien : `qs ipc -c dunei show` doit lister `target galerie` et `function basculer(): void`, puis
  `qs ipc -c dunei call galerie basculer` doit ouvrir la galerie. Si la commande marche à la main, la table des raccourcis
  n'est pas rechargée : `hyprctl reload config-only`.
- Si la galerie s'ouvre avec des tailles ou des durées anciennes : `make install` n'a pas été rejoué après la mise à jour.
- Si le dossier est vide, absent ou illisible, la presqu'île affiche « Aucune image dans ~/Documents/Images/Wallpapers ».
  Un échec de `dunei-fond` s'écrit au journal de la coque (`journalctl --user -u dunei-coque -e`, ligne
  « galerie : dunei-fond a échoué »).
- Si la galerie s'ouvre lentement sur un gros dossier, ou décode encore les images d'origine : `ls ~/.cache/dunei/vignettes`
  doit compter une miniature par image. Un échec du script s'écrit au journal de la coque (ligne
  « galerie : dunei-vignettes a échoué ») ; lancé à la main, il nomme chaque image illisible sur sa sortie d'erreur. Un
  script introuvable laisse plutôt au journal « Process failed to start », et `command -v dunei-vignettes` vide signifie
  alors que `make install` n'a pas été rejoué.

### Essais

`python3 -m unittest tests.test_galerie` éprouve la logique de sélection, le module monté dans une fenêtre d'essai et
l'ouvreuse, par la vraie cible IPC `galerie`, dans une coque d'essai sous la plateforme offscreen : rien ne paraît à
l'écran ; elle y éprouve aussi la lecture des miniatures, le repli sur l'image d'origine et le lancement du générateur.
`tests.test_dunei_vignettes` éprouve `dunei-vignettes` seul, sur un dossier et un cache temporaires.
`tests.test_presquile` éprouve le changement de module. Lancée à la main sans `QT_QPA_PLATFORM=offscreen`,
la coque d'essai `coque/Galerie/essai/` ouvre une fenêtre flottante : à faire sur les bureaux 1 à 4, jamais en plein
écran.

### Mesures et recette

Le 2026-11-07, sur `caladan`, avec une copie de la coque d'essai sous la plateforme offscreen (la coque de JuneI n'a pas
été ouverte) ; trois à cinq ouvertures par dossier, délais relevés dans la coque par une horloge de 2 ms :

| Dossier | Commande → trois vignettes centrales décodées | PSS avant / pendant / 10 s après | Processeur au repos |
| --- | --- | --- | --- |
| Réel, 4 images, 9 Mo | 274 à 289 ms, au début du fondu d'entrée | 59 / 103 à 108 / 103 à 108 Mo | 0,2 à 0,3 % |
| Essai, 30 images lourdes, 467 Mo (JPEG 6000 × 4000, PNG 3840 × 2160) | 830 à 913 ms, après la fin de l'étirement | 59 / 99 à 103 / 98 à 103 Mo | 0,2 à 0,3 % |
| Témoin, 3 petites images | 256 à 274 ms | 59 / 73 / 73 Mo | 0,2 à 0,3 % |

L'appel `qs ipc` coûte 30 à 35 ms ; le fondu d'entrée commence 225 à 242 ms après l'ouverture. Sur le dossier lourd,
l'ouverture dépasse donc l'étirement d'environ 600 ms. La mémoire ne redescend pas après la fermeture, mais reste stable
d'une ouverture à l'autre et aucune galerie ne survit : c'est un coût payé une fois par la coque, dont la part dépend
du poids des images décodées. Ces mesures ont été prises avant le correctif de mémoire : la rétention est la cause décrite ci-dessus (D134), et JuneI a accepté le retard sur un gros dossier ; le cache de miniatures est reporté à L2-63 (D135).

### Mémoire de la coque — `MemoryTHP=madvise`

L'unité `config/systemd/user/dunei-coque.service` demande `MemoryTHP=madvise` (systemd 260 ou plus ; `caladan` a la 262)
: le noyau n'accorde des pages géantes transparentes à la coque que sur demande explicite (D134). Sans cela, avec le
noyau réglé sur `always`, la coque retenait des centaines de Mo de pages de 2 Mo que `khugepaged` regonflait, et la
mémoire ne redescendait pas après la galerie. L'unité est posée par `make install` depuis `config/` : il faut donc
`make install`, puis `systemctl --user restart dunei-coque.service`, au moment choisi (la coque disparaît et revient en
quelques secondes). À relever ensuite :

```
grep -E 'Pss:|AnonHugePages' /proc/$(pgrep -f 'qs -n -c dunei')/smaps_rollup
```

Sur la coque de JuneI, le 2026-11-07 : 971 Mo de PSS dont 811 Mo en pages géantes avant, 160 Mo et aucune page géante
après redémarrage. Si `AnonHugePages` reste élevé, la ligne n'est pas prise en compte : `systemctl --user cat
dunei-coque.service` doit la montrer, et `systemctl --version` doit annoncer 260 ou plus. Le réglage du noyau lui-même
n'est pas touché ; le passer en `madvise` pour toute la machine est L2-64.

JuneI a validé la recette à l'écran le 2026-11-07 : ouverture et fermeture, flèches sans clic préalable, validation
mise en valeur, montée du fond, clics sur la barre intacts, glissement `navigate` et bascule des bureaux. Le plein écran
n'a pas été éprouvé avec une vraie fenêtre (D129).

### Notifications — L2-19

La coque (`coque/Notifications/`) est le serveur `org.freedesktop.Notifications` ; dunst est retiré de `paquets.toml`
(D162). Passage sur une machine qui l'avait encore :

```
sudo pacman -Rns dunst        # emporte aussi son fichier d'activation D-Bus
make install
systemctl --user restart dunei-coque.service
busctl --user status org.freedesktop.Notifications     # doit annoncer Comm=qs
notify-send "Essai" "La coque répond"                    # une carte apparaît en haut à droite
```

Le désinstaller est indispensable : tant que `dunst.service` ou son fichier d'activation D-Bus subsiste, il peut
reprendre le nom du bus avant la coque, et `Comm=` n'annonce pas `qs`.

Mise en garde de développement : modifier un QML de la coque par `sed -i` remplace le fichier par un nouveau, et
Quickshell, qui surveille l'ancien, perd sa surveillance : aucun rechargement n'a lieu. Il faut écrire le fichier en
place (l'outil d'édition, ou une redirection `>`), ou redémarrer `dunei-coque.service`.

Recette à l'écran validée par JuneI le 2026-11-13 : forme de la carte, clic qui ferme, popover au-dessus, thèmes,
rafale de vingt entièrement vue, survol qui suspend, plein écran qui retient les cartes.

## Lecteur d'empreinte — nouveau

Cet élément n'existe dans aucun document du projet. Il est consigné ici parce qu'il s'installe au lot 1, mais **son travail de conception appartient au lot 5**.

### Ce qu'il ne fera pas

**Il ne déverrouillera pas le disque au démarrage.** `fprintd` vit en espace utilisateur, bien après l'initramfs. La phrase de passe du disque est demandée à chaque démarrage, et ça ne changera pas.

### Au lot 1 — vérification seulement

Le support dépend de la puce exacte du lecteur, qui varie à l'intérieur d'un même modèle. Rien ne se décide avant de l'avoir identifiée.

```bash
lsusb                    # identifier le lecteur
fprintd-enroll           # tenter un enrôlement
fprintd-verify           # vérifier la lecture
```

Trois issues, trois suites différentes.

| Résultat | Suite |
| --- | --- |
| Enrôlement et vérification passent | Le chemin biométrique entre au backlog du lot 5 |
| Lecteur reconnu, pilote absent | À suivre en amont ; **ne rien promettre dans la bible** |
| Lecteur non reconnu | La fonctionnalité sort du projet. Consigner au journal |

### Ce qui reste à concevoir, et qui manque à la bible

Trois éléments du backlog sont touchés — l'agent d'authentification (L2-24), le verrouillage (L2-22), l'écran de connexion (L5-12) — et la bible ne dit rien d'aucun.

La spécification du verrouillage est « registre de spectacle, horloge en grand corps, poids léger ». Elle ne dit pas :

- comment on indique que le capteur attend un doigt, sans encombrer un écran dont tout le parti est le vide ;
- ce qu'affiche l'échec de lecture, et comment on retombe vers le mot de passe sans que ça ressemble à une erreur ;
- si l'authentification administrateur accepte l'empreinte, ce qui est une décision de sécurité et pas de design.

**Aucune de ces trois questions ne se tranche maintenant.** Elles entrent au chapitre des écrans système, rédigé au lot 5 à partir de ce qui aura été construit. Les inscrire ici évite qu'elles soient découvertes au moment de coder.

## Recette de sortie du lot 1

Le lot est terminé quand les dix-sept lignes passent. Pas seize.

**Recette du 2026-10-19**, sur `caladan` réinstallé selon ce carnet. Quinze lignes passent ; deux ne
passent qu'en partie, faute de matériel, et leur reste est réservé par dérogation (D78) : l'écran externe
et le changement de sortie audio. L'étiquette `lot1` est posée avec ces deux réserves.

### Les services

- [x] Le Wi-Fi se connecte et se reconnecte après redémarrage — `wlp1s0` réactivé seul 10 s après le démarrage, 2026-10-19
- [ ] Le son sort, et changer de sortie fonctionne — le son sort ; *réserve* : une seule sortie existe (haut-parleurs), la bascule sera éprouvée par un casque Bluetooth (L3-05, D78)
- [x] La veille s'endort et se réveille, trois fois, dont une avec écran externe — trois fois, relevé de L1-09 ; avec écran externe le 18 décembre 2026, qui revient de lui-même quelques secondes après le réveil ; la coque y plantait, corrigé (D388)
- [x] Décharge en veille mesurée sur quatre heures, jugée acceptable — 0,42 % par heure, relevé de L1-09 (D43)
- [x] La fermeture du capot et la réouverture fonctionnent — relevé de L1-09
- [x] `power-profiles-daemon` expose ses profils et le changement prend effet — trois profils sur `amd_pstate` ; `power-saver`, `performance` et `balanced` changent `platform_profile` et la préférence d'énergie du processeur, 2026-10-19
- [x] Luminosité, volume et sourdine micro répondent aux touches — JuneI, 2026-10-19
- [x] La diode de sourdine micro correspond à l'état réel — JuneI, 2026-10-19

Les relevés de veille, de décharge et de capot datent du 15 et du 16 octobre, avant la réinstallation
chiffrée : JuneI les a gardés sans les refaire (D78).

### La session

- [x] Le tuilage fonctionne, gouttière de 8 px en unités logiques — `gaps_in` 4 et `gaps_out` 8 : 8 px entre deux fenêtres comme au bord de l'écran
- [x] Le rayon est de 12, la fenêtre active se distingue des autres — rayon de 12, aucune bordure ; le repère de la fenêtre active n'existe pas au lot 1, par décision (D29), il revient à L2-03
- [x] Aucune application Qt n'affiche sa propre barre de titre — Dolphin, en Wayland natif, 2026-10-19
- [x] À l'échelle 1,25, le texte d'une application Qt est net — pas flou, pas doublement mis à l'échelle — Dolphin, jugé à l'écran par JuneI, 2026-10-19
- [x] Les quatre bureaux sont atteignables au clavier — `SUPER + 1` à `SUPER + 4` (dix bureaux, `SUPER + 1` à `SUPER + 0`, jusqu'à D96), JuneI, 2026-10-19 puis 2026-10-31 ; `SUPER + 5` est inerte
- [x] Trackpoint et pavé tactile fonctionnent tous les deux — JuneI, 2026-10-19
- [x] `fc-match` renvoie les deux polices attendues — Source Sans 3 et SauceCodePro Nerd Font Mono
- [x] `git diff --exit-code generated/` est vert après régénération — après `make generes`, 2026-10-19

### Le matériel à statuer

- [x] Le lecteur d'empreinte est identifié, et son issue consignée au journal — Goodix `27c6:6594`, reconnu par `fprintd` ; traité par L2-37, fait (D46, D241 à D249 ; voir « Le doigt — L2-37 »)

### Le critère qui conclut le lot

> **Le dépôt `dunei` est cloné sur la machine, et le lot 2 se développe depuis elle.**

Atteint : `~/DuneI` est cloné sur `caladan` depuis sa réinstallation, et la recette elle-même y a été
menée.

Une session qui marche au prix de trois commandes non écrites est un échec du lot 1 : la procédure doit être juste, pas seulement le résultat.

## Ce que ce carnet ne couvre pas

| Sujet | Où |
| --- | --- |
| Barre, lanceur, notifications, verrouillage | Lot 2 |
| Agent d'authentification et trousseau | Lot 2 — **rien ne s'installe depuis l'interface avant** |
| Conception du chemin biométrique | Lot 5, chapitre des écrans système |
| Configuration des portails et partage d'écran | Lot 3 — **fait** (L3-01 à L3-04, D421 à D425) |
| Navigateur | Lot 3 — **fait** (L3-20, D426 à D428) |
| Suite applicative, impression | Lot 3 |
| Thématisation Qt et GTK | Lot 4 |
| Écran de connexion thématisé, amorçage graphique | Lot 5 |
| Sauvegarde et restauration | L5-22 |
| Provisionnement multi-machines | 1.1 |

## Le thème de plateforme Qt — L2-49

Deux paquets entrent dans `paquets.toml`, groupe `session` : `plasma-integration`, thème de plateforme KDE des
applications Qt, et `breeze`, leur style (D379). Un troisième, `dunei-sans-portail-kde`, est un paquet local sans code,
déclaré dans la table `[locaux]` : il fournit `xdg-desktop-portal-kde`, dont dépend `plasma-integration`, et évite d'en
tirer une soixantaine de paquets de Plasma.

- **La pose.** `make paquets` construit le paquet local par `makepkg` (sans sudo) depuis
  `paquets/dunei-sans-portail-kde/PKGBUILD`, le pose par `sudo pacman -U`, puis installe le reste par `pacman -S`. Il ne
  le reconstruit que si la version installée diffère de celle du `PKGBUILD` : monter `pkgrel` suffit à le reposer.
  `makepkg` vient du paquet `pacman`, et le `PKGBUILD` ne compile rien. Pendant L2-49, `make paquets` refusait `caladan` à cause de `multilib`, et la pose
  s'est faite à la main ; L2-98 l'a rendu de nouveau utilisable. Sans le paquet local, `pacman -S plasma-integration` proposerait
  d'installer le vrai portail KDE : refuser.
- **La session.** `env.lua` pose `QT_QPA_PLATFORMTHEME=kde` pour les clients que Hyprland lance ; elle ne vaut qu'après
  une nouvelle ouverture de session. `dunei-coque.service` la retire (`UnsetEnvironment`) : `qs` ne doit pas la porter,
  ce que `tr '\0' '\n' < /proc/$(systemctl --user show dunei-coque -p MainPID --value)/environ | grep QT_QPA` vérifie (aucune
  sortie attendue). Les applications que la coque lance passent donc par `uwsm app` en service
  (`UWSM_APP_UNIT_TYPE=service`, posé dans la même unité) : elles reçoivent l'environnement de la session, variable comprise.
- **Ce que les applications lisent.** `~/.config/kdeglobals`, écrit par le démon de thème (L2-26) : couleurs, police en
  points (9,75 pour 13 px) au format de Qt 6, style `Breeze`, thème d'icônes `DuneI`. Le thème d'icônes porte
  `FollowsColorScheme=true` : ses icônes, et celles qu'il hérite de `breeze-dark`, sont recolorées selon la palette.
  Chaque changement de thème émet `notifyChange` sur D-Bus, et les applications Qt ouvertes suivent sans relance.
- **Après une mise à jour.** Rien à refaire : `plasma-integration` et `breeze` suivent `extra`. Si une mise à jour de
  `plasma-integration` change ses dépendances, `pacman` le dira ; le paquet local se repose alors en montant `pkgrel`.
- **Essais.** `python3 -m unittest tests.test_kde_emitter tests.test_paquets tests.test_icones tests.test_hyprland_modules`,
  puis `make test T="barre hyprland_entry"`.

**Recette du thème de plateforme Qt (L2-49)**, à l'écran par JuneI, le 18 décembre 2026, après `make install` et une
nouvelle ouverture de session.

- [x] Paquet local posé à la main (`pacman -Qi xdg-desktop-portal-kde` désigne `dunei-sans-portail-kde`) ; `qs` sans la variable
- [x] Dolphin aux couleurs de DuneI en nuit, texte en graisse normale et de la taille de Paramètres
- [x] Bascule vers le jour puis vers la nuit, Dolphin ouvert : couleurs et icônes suivent sans relance
- [x] Changement de teinte (`dunei-theme teinte 200`) : l'accent de Dolphin suit sans relance
- [x] Dialogue « Ouvrir » d'une application Qt à widgets : celui de KDE, aux couleurs de DuneI
- [x] Dolphin ouvert depuis le lanceur : unité de service, variable présente, thème DuneI ; menu contextuel en Source Sans 3

## La transition jour/nuit en vague — L2-86

Le glyphe jour/nuit de la barre et les commandes « Thème jour » et « Thème nuit » du lanceur ne lancent plus
`dunei-theme` eux-mêmes : ils appellent la vague de la coque (`coque/Vague/`), qui fige chaque écran, lance
`dunei-theme <moment>`, attend que le service réécrive `~/.local/state/dunei/applique.json` avec ce moment, puis la
marge de redessin, et révèle l'écran par l'onde (D386, D387). `dunei-theme` lancé d'un terminal bascule comme avant,
sans vague.

### Ce que l'installation pose

- `generated/vague.frag.qsb`, compilé par `make shaders` depuis `coque/Vague/vague.frag` avec son empreinte, comme le
  matériau, et copié par `make install` sous `~/.config/dunei/`. La cible, le crochet de pré-validation et le
  déploiement traitent chaque shader listé dans `SHADERS` du `Makefile`.
- La table `[vague]` de `motion.toml` : durée, courbe, marge, plafond du signal et du gel, anneau du chargement et
  géométrie de l'onde, dans `motion.json`.
- La règle de calque `dunei-vague` (`config/hypr/modules/regles.lua`, `M.vague`) : pas d'animation du compositeur.

### Commandes

```bash
qs -c dunei ipc call vague bascule      # jour ou nuit, l'autre moment ; aussi : vague jour, vague nuit
qs -c dunei ipc call vague terminer     # fin immédiate (dunei-capture l'appelle avant toute capture)
qs -c dunei ipc call vague etat         # {phase, cible, progres, reduit, gels, attendus, prets, rayonAnneau, …}
```

### Si la vague ne se comporte pas comme prévu

- **L'écran reste figé jusqu'à 2 s** : le signal de fin n'est pas venu (service arrêté, teinte refusée). Le journal
  de la coque porte « signal de fin absent » ; regarder `journalctl --user -u dunei-theme-appliquer.service`.
- **Aucune onde, bascule sèche** : l'écran porte une fenêtre en plein écran vrai (voulu), ou `etat` montre
  `attendus` vide. Un shader absent (`vague.frag.qsb` non copié) se règle par `make install`.
- **Une application change encore après l'onde** : allonger `marge_ms` dans `[vague]`, `make motion`, `make install`.

### Mesures et recette

Sur `caladan`, le 18 décembre 2026 : `applique.json` est réécrit environ 800 ms après l'appui ; le terminal a fini de
changer de couleur bien avant. La coque reste à 0 % de processeur au repos, calque posé, et monte à environ 14 % d'un
cœur, moyenné sur 3 s, pendant une vague. Firefox, qui suit `color-scheme` par le portail, ne se redessine qu'environ
0,9 s après `applique.json` : la marge de redessin (`marge_ms` de `motion.toml`) vaut donc 1 100 ms, et l'onde part
environ 2 s après l'appui, la crête respirant autour du glyphe pendant l'attente. Recette validée à l'écran par JuneI
le 18 décembre 2026.

## L'agencement des écrans — L2-102

Dans Paramètres, page Écran. Avec plusieurs écrans, un plan les montre à l'échelle : glisser une vignette la pose contre le
côté le plus proche d'un autre écran, et l'agencement vaut aussitôt. « Identifier » affiche 2,5 s le numéro de chaque
écran. Les réglages de l'écran choisi (allumé, résolution, fréquence, échelle, rotation) ouvrent un essai de 15 s :
« Garder » l'enregistre, « Rétablir », Échap ou l'échéance ramènent l'ancien (D391).

- **Fichier d'état** : `~/.local/state/dunei/ecrans.lua`, propre à la machine, hors du dépôt. Une entrée par ensemble
  d'écrans branchés ; chaque écran y est désigné par sa description, suivie de son port pour deux écrans identiques. Pour
  revenir aux règles du dépôt : supprimer ce fichier puis `hyprctl reload`. La coque le relit avant chaque écriture et
  garde donc une retouche faite à la main ; un texte qu'elle ne sait pas lire (un commentaire, par exemple) est d'abord
  copié en `ecrans.lua.copie`, qui ne garde que la dernière copie (D393).
- **Module Hyprland** : `config/hypr/modules/agencement.lua`, chargé après le fichier machine, dont il l'emporte, et avant
  `couvercle.lua`, qui l'emporte sur lui. Il se réévalue 50 ms après chaque branchement. Il vise un écran
  par sa description, ou par son port si cette description commence celle d'un autre écran branché. Ses refus se lisent par
  `journalctl -t dunei-agencement`.
- **Coque** : `coque/Ecrans/` (`EtatEcrans.qml`, état et essai ; `ecrans.js`, géométrie et lecture du fichier ;
  `PlanEcrans.qml`, le plan ; `CalqueIdentifier.qml`, les numéros) et `coque/Luminosite/ReglagesEcran.qml`.
- **Minuteur de retour** : unité transitoire `dunei-ecrans-retour` de systemd, armée avant l'application, qui lance
  `hyprctl reload` ; `systemctl --user list-timers` la montre pendant un essai.
- **Vérifier** : `qs -c dunei ipc call ecrans etat`.

## Le nettoyage de fin du lot 2 — D394 à D396

Aucun paquet ni réglage neuf. `calcul.js`, `audio.js`, `selecteur.js` et `nmcli.js` sont des bibliothèques que Quickshell ne relit pas
à chaud : redémarrer `dunei-coque.service` après la mise à jour.

Recette à l'écran, validée par JuneI le 19 décembre 2026 :

- [x] Lanceur : « sqrt 9 », « 100 ch en kW », « 1 5/8 in en cm », « log(100) » répondent 3, 73,549875 kW, 4,1275 cm et 2
- [x] `SUPER + Tab` deux fois très vite : retour à la fenêtre de départ
- [x] Page Son et popover du son : « Haut-parleurs », « Micro numérique », « Écran HDMI 1 » au lieu des noms de puces
- [x] Page Son : la bande du micro interne au repos, à juger (bruit de fond élevé)

## La page Apparence — L2-52, L4-11

Module `coque/Apparence/` : `PageApparence`, `VignetteTheme`, `ImageFond`, `Nuancier` (`PastilleTeinte` et `GrilleTeintes`), le singleton
`EtatApparence` et `ReglageCommande`, un réglage tenu par un fichier qu'une commande écrit. La page n'écrit rien elle-même.

| Réglage | Commande | Fichier suivi |
| --- | --- | --- |
| Jour, Nuit | la vague, puis `dunei-theme jour` ou `nuit` | `theme.json` |
| Nuit thématisée | `dunei-theme famille thematisee` ou `dominante` | `theme.json` |
| Choisir… | `qs ipc -c dunei call galerie basculer`, puis `dunei-fond` | `bureau.json` |
| Accent | `dunei-theme teinte <degrés>` | `theme.json` ; teinte de l'image : `applique.json`, clé `extraite` |
| Intensité | `dunei-theme intensite <nom>` | `theme.json` |
| Gris de la nuit | `dunei-theme gris <degrés>` ou `gris accent` | `theme.json` |
| Texte de la barre | `dunei-fond texte auto`, `blanc` ou `noir` | `bureau.json`, clé `texte` ; mémoire par fond : `~/.local/state/dunei/textes.json` |
| Réduire les animations | `dunei-mouvement reduit` ou `normal` | `mouvement.json` |

`theme.json` garde la famille voulue pour la nuit, même pendant le jour (D398) ; `dunei-theme` sans argument affiche le couple
appliqué. `bureau.json` porte la taille de l'image (`taille`) : si la page ne la montre pas, choisir de nouveau le fond l'écrit.
Les couleurs des pastilles viennent de `coque-tokens.json` (clé `nuancier`) ; sans elle, les trois rangées restent cachées jusqu'à
`make install`. Deux appels simultanés de `dunei-theme` se suivent, par un verrou sur `~/.config/dunei` que le démon prend aussi pour écrire `theme.json`.
Limite : un réglage changé moins d'une demi-seconde avant un changement de fond peut ne pas être retenu pour l'ancien fond. Une fenêtre de KWrite ouverte pendant
qu'on crée un réglage particulier garde un fond gris jusqu'à sa réouverture ; changer de fond entre des réglages connus ne pose pas ce problème.
L'icône est neuve : après `make install`, redémarrer la coque, dont le cache garde l'ancienne résolution. Essais :
`make test T="parametres dunei_theme dunei_fond"`.

Recette : choisir Jour puis Nuit par les vignettes ; le jour, changer « Nuit thématisée », puis revenir à la nuit par la barre ;
ouvrir la galerie et changer de fond, page ouverte ; réduire puis rétablir les animations ; parcourir la page au clavier.

Recette de L4-11 : choisir un accent parmi les dix, puis dans la grille ; changer l'intensité et les gris ; passer à un autre fond et revenir.
Recette de L4-29 : sur un fond, choisir Noir puis Blanc ; passer à un autre fond et revenir ; remettre Auto. L'écran de verrouillage suit le même choix.

## Le thème de curseurs — L2-43

Un seul curseur pour tout le système, qui suit le moment : Bibata Classic le jour, Bibata Ice la nuit, l'attente de macOS
tenue dans l'anneau de Bibata, à la taille 24 (D400). DuneI le fabrique lui-même depuis les sources ; aucun paquet de thème
tiers n'est installé (D401).

### Paquets

`hyprcursor` (`hyprcursor-util`, format vectoriel), `librsvg` (`rsvg-convert`) et `xorg-xcursorgen` (`xcursorgen`, format
XCursor), déclarés dans `paquets.toml`.

### Sources, génération, installation

- **Sources.** `curseurs/curseurs.toml` décrit les deux thèmes et épingle les archives de Bibata 2.0.7 et d'`apple_cursor`
  2.0.1 (GPL-3.0) par leur somme sha256. `make sources-curseurs` (`curseurs.py`), lancé à la main, les télécharge et n'en garde
  que les SVG, les tables de construction et les licences, sous `curseurs/sources/`, versionné.
- **Génération.** `make curseurs` (`generate_curseurs.py`), compris dans `make generes`, `make install` et le crochet de
  pré-validation, écrit `generated/curseurs/` : l'état de travail hyprcursor de chaque thème, les SVG recolorés et l'attente
  composée, animée en 40 images à 20 ms.
- **Installation.** `make install` compile `~/.local/share/icons/DuneI-Curseurs-Jour` et `DuneI-Curseurs-Nuit` :
  `hyprcursor-util` pour le format vectoriel, `rsvg-convert` puis `xcursorgen` pour XCursor aux tailles 24, 30, 36, 48 et 60.
  Un thème n'est recompilé que si son empreinte a changé.
- **Nom stable.** Le lien `~/.local/share/icons/DuneI-Curseurs` désigne le thème du moment. Le fragment uwsm
  `config/uwsm/env.d/dunei-curseurs` exporte `XCURSOR_THEME` et `HYPRCURSOR_THEME` à ce nom, `XCURSOR_SIZE` et
  `HYPRCURSOR_SIZE` à 24 ; les `settings.ini` de GTK le nomment aussi, à la taille 24. Le fragment n'est lu qu'à
  l'ouverture de session : se déconnecter une fois après la première installation.

### Bascule

Le démon de thème repointe le lien d'un bloc à chaque changement de moment. Hors vague, il lance
`hyprctl setcursor <nom réel> 24` et pose `cursor-theme` au nom réel dans GSettings, que Hyprland 0.57 ne recopie pas malgré
`cursor:sync_gsettings_theme`. Avec la vague (L2-86), `EtatVague` écrit d'abord le témoin `~/.local/state/dunei/curseur-vague`
(le moment visé) : tant qu'il a moins de 10 s, le démon ne change que le lien, et la coque lance
`dunei-theme-appliquer --curseur <moment>` à l'instant où le front de l'onde passe sous le pointeur. Échap ou une capture le
montrent aussitôt ; une interruption l'annule ; sous mouvement réduit, il change à mi-fondu.

### Vérifications

```bash
gsettings get org.gnome.desktop.interface cursor-theme   # 'DuneI-Curseurs-Jour' ou 'DuneI-Curseurs-Nuit', selon le moment
ls -l ~/.local/share/icons/DuneI-Curseurs                # lien vers le thème du moment
journalctl --user -u dunei-theme-appliquer.service       # lignes « curseur : … » si hyprctl ou gsettings ont échoué
```

### Limites et écarts relevés

- Les clients XWayland déjà ouverts gardent l'ancien curseur jusqu'à leur relance : limite acceptée par JuneI.
- `hyprcursor-util` s'interrompt (SIGABRT) si son dossier de sortie n'existe pas : l'installation le crée d'avance.
- `grim -c` ne capture pas le pointeur sur `caladan` (curseur matériel) : la recette visuelle repose sur l'œil de JuneI.

Recette validée à l'écran par JuneI le 20 décembre 2026 : formes de Bibata au jour et à la nuit, attente composée, taille 24,
changement au passage de la vague.

## Le sélecteur d'émojis — L2-72

`SUPER + F12` ouvre dans la presqu'île, de l'écran actif, une bande d'émojis : les récents d'abord, une recherche pour les autres
(D402). Choisir un émoji le copie dans le presse-papiers ; JuneI colle lui-même.

### Raccourci

`SUPER + XF86Favorites` et `SUPER + F12` lancent `qs ipc -c dunei call emojis basculer` (`config/hypr/donnees/raccourcis.lua`,
description « Session : Émojis »). La touche F12 de `caladan` porte une étoile et émet seule `XF86Favorites` (code 164) ; F12
n'est émise qu'avec Fn. L'aide-mémoire réunit les deux en une seule ligne. Un second appui referme ; Échap, un clic hors de
l'encoche et 10 s sans geste referment aussi, sans rien copier. En vrai plein écran, rien ne s'ouvre.

### Dépendance

`wl-copy`, du paquet `wl-clipboard` : déjà déclaré dans `paquets.toml` (L2-31 et L2-30), aucun paquet nouveau. Si la commande
échoue, la coque écrit « émojis : wl-copy a échoué (<code>) » au journal de `dunei-coque`.

### Données, génération, installation

- **Sources.** `emojis/emojis.toml` épingle l'URL et la somme sha256 des fichiers français du paquet `emojibase-data` 18.0.0
  (`data.json` et `messages.json`) et la version d'émojis la plus haute admise (18.0). `make sources-emojis` (`emojis.py`),
  **lancée à la main, avec le réseau**, les télécharge, les vérifie et les range dans `emojis/sources/`, versionné (D403).
- **Génération.** `make emojis` (`generate_emojis.py`), comprise dans `make generes`, `make install` et le crochet de
  pré-validation, écrit sans réseau `generated/emojis.json` : 1 923 émojis sans teintes, avec pour chacun le caractère, le nom,
  les mots-clés, la catégorie et une forme de recherche normalisée. Ce fichier ne s'édite jamais.
- **Installation.** `make install` copie `generated/emojis.json` dans le dossier de configuration de DuneI
  (`~/.config/dunei/`, ou le dossier que `DUNEI_TOKENS_DIR` désigne), d'où la coque le lit. Sans lui, le sélecteur s'ouvre sur
  « Catalogue d'émojis absent ».
- **Jetons.** La table `[emojis]` de `tokens.toml` (largeur 720, taille 28, pas 40, 16 récents, agrandi 1,15, délai 10 000 ms,
  tenue de « Copié » 800 ms) et la police `type.emoji`.
- **Icônes.** Neuf glyphes de catégories et celui des récents, de la graisse bold de Phosphor (`icones/correspondances.toml`,
  groupe `[emojis]`).

### Mémoire d'usage

L'usage est retenu dans `emojis.json`, à côté de `lanceur.json`, sous `DUNEI_ETAT_DIR` ou, à défaut, `Quickshell.stateDir` : une
valeur par émoji, le poids décroissant avec une demi-vie de 14 jours. Effacer ce fichier remet les récents à zéro.

### Commande de contrôle

```bash
qs ipc -c dunei call emojis basculer   # ouvre ou referme le sélecteur
qs ipc -c dunei call emojis etat       # JSON : ouvert, montee, focus, clavier, saisie, index, copie
make test T="emojis galerie presquile"
```

### Recette

À l'écran, de jour et de nuit : ouvrir et refermer par `SUPER + F12`, Échap, un clic dehors et le délai de 10 s ; taper « coeur »
sans cliquer, puis « oeil » ; flèches, Tab, Entrée et la souris autour d'un seul curseur ; coller l'émoji copié dans Firefox,
kitty et Dolphin, et le retrouver dans l'historique du presse-papiers ; après quelques copies, voir les émojis choisis passer en
tête des récents, y compris après un redémarrage de la coque ; remplacer la galerie par le sélecteur et l'inverse, sans passer
par les bureaux ; réduire les animations. Recette de JuneI en attente : la frappe réelle et la copie réelle n'ont pu être
faites en session, la frappe étant couverte par de vraies touches dans l'essai.

## Les portails et le partage d'écran — L3-01 à L3-04

Une application qui veut partager l'écran le demande au portail ; JuneI choisit dans la coque, et la barre montre tout partage
en cours (D421 à D425).

### Qui sert quoi

| Portail | Servi par | Réglage |
| --- | --- | --- |
| Partage d'écran, captures | `xdg-desktop-portal-hyprland` | `~/.config/hypr/xdph.conf` |
| Choix de fichiers | `xdg-desktop-portal-gtk` | par défaut, après `hyprland` |
| Apparence (clair ou sombre) | `xdg-desktop-portal-gtk` | `~/.config/xdg-desktop-portal/hyprland-portals.conf` (L2-26) |

Aucun paquet nouveau : les deux portails et `pw-cli` (PipeWire) étaient déjà là.

### Le chemin d'une demande

1. Le portail lance `dunei-partage` (`custom_picker_binary`), avec la liste des fenêtres et des écrans. Le script est cherché
   dans le `PATH` des services de la session, où figure `~/.local/bin`.
2. Le script transmet la demande à la coque par `$XDG_RUNTIME_DIR/dunei-partage.sock`. Sans accusé en deux secondes, il
   ouvre la fenêtre d'origine, `hyprland-share-picker`.
3. La coque montre le choix, puis rend `window:`, `screen:`, `region:` ou un refus. La réponse part une fois le calque retiré.
4. Le portail publie le partage dans PipeWire : la barre le voit là, et « Arrêter » supprime ce nœud.

`cursor_mode = 2` montre le pointeur aux applications qui ne précisent rien, comme Firefox (D424).

### Installation

`make install` lie `~/.local/bin/dunei-partage`, copie `xdph.conf` et ne redémarre `xdg-desktop-portal-hyprland` que si ce
fichier change, car le redémarrage coupe un partage en cours.

### Vérifications

- `coque/outils/partage-banc.sh` rejoue cinq cas (écran, fenêtre, zone, refus, coque absente) avec le vrai portail et le
  vrai script, sur un bus D-Bus privé. À relancer à chaque nouvelle version du portail.
- `qs -c dunei ipc call partage etat` donne l'état du choix ; `journalctl --user -u xdg-desktop-portal-hyprland` montre la
  réponse reçue (« Selection output »), parfois en retard, car le portail écrit son journal par blocs.

### Recette

- [x] Depuis Firefox : partage d'une fenêtre, d'un écran et d'une zone (27 décembre 2026)
- [x] Arrêt par la barre
- [x] Pointeur visible dans l'image
- [x] Écran débranché pendant le choix : demande refusée (Hyprland imbriqué)
- [x] Repli sans coque : éprouvé par le banc, avec un faux sélecteur d'origine
- [x] Choix de fichiers et apparence : les deux portails répondent

### Limites

- Un partage accordé continue quand la session se verrouille.
- Pendant la seconde qui suit un rechargement de la coque, une demande ouvre la fenêtre d'origine.
- Le portail ne dit pas quelle application demande, et ne sert pas l'accent (D265).

## Le navigateur — L3-20

Firefox prend les couleurs de DuneI et les suit en direct, au changement de moment comme de teinte (D426 à D428).

### Ce qui est posé

| Fichier | Place | Rôle |
| --- | --- | --- |
| `systeme/etc/firefox/policies/policies.json` | copié sous `/etc/firefox/policies/` | thème du système, feuilles de style, fenêtre privée, extensions |
| `config/firefox/userChrome.css` | lié dans `chrome/` du profil | onglets, barre, champ d'adresse, menus |
| `config/firefox/userContent.css` | lié dans `chrome/` du profil | pages internes `about:`, jamais les sites |

La destination `navigateur` de `make install` trouve le profil par défaut dans `profiles.ini`, sous `~/.config/mozilla/firefox` ou
l'ancien `~/.mozilla/firefox`. Un fichier déjà présent qui n'est pas à DuneI arrête la pose, sans être touché.

La marque « Posé par DuneI » de la politique tient dans une clé `DuneI`, le JSON n'ayant pas de commentaires ; Firefox ne lit
que la clé `policies`.

### La taille du texte

Le cadre (onglets, adresse, menus) est à 15 px, par la dernière règle de `userChrome.css` (D453) ; elle se relit au démarrage de Firefox. Les
sites gardent la leur : `Ctrl` et `+`, ou le zoom par défaut de `about:preferences`.

### Sur une machine neuve

1. `make install` pose la politique et signale que Firefox n'a pas encore de profil.
2. Ouvrir Firefox une fois : il crée son profil et installe les quatre extensions depuis le catalogue de Mozilla.
3. Relancer `make install`, puis Firefox : les feuilles de style sont prises en compte à son démarrage.

Si un thème a été choisi dans Firefox, il passe devant, et `userChrome.css` s'efface : reprendre « Default » dans
`about:addons`, rubrique des thèmes (son nom depuis la refonte de Firefox). Pywalfox et
Firefox Color sont à retirer pour la même raison.

### Vérifications

- `about:policies` montre les réglages et les quatre extensions, sans onglet « Erreurs ».
- Dans une page interne, Firefox remplace `Canvas`, `Field` et `Menu` par ses propres gris : `userContent.css` n'emploie que des noms
  en `-moz-` et l'accent. Le cadre, lui, reçoit bien toutes les couleurs système.
- Mesure du 27 décembre 2026 : Firefox recalcule ses couleurs 0,45 à 0,54 s après `applique.json`. La marge de 1 100 ms de la vague
  (L2-86) reste suffisante et n'a pas changé.
- Pour essayer un thème sans toucher à la session : profil jetable, `GTK_THEME` et `XDG_DATA_HOME` vers un thème d'essai,
  `ui.systemUsesDarkTheme` pour le moment.
- Une fenêtre entièrement cachée ne se redessine pas : ses couleurs se mettent à jour quand elle reparaît.

### Recette

Validée par JuneI dans son Firefox le 27 décembre 2026.

- [x] Cadre, menus et pages internes, la nuit puis le jour, par la vague
- [x] Changement de teinte
- [x] Fenêtre privée au jour
- [x] Extensions présentes

## La visioconférence — L3-21

Les appels passent par Google Meet dans Firefox, ouverts depuis Google Agenda (D429). Il n'y a rien à installer ni à régler :
le navigateur (L3-20) et le partage d'écran (L3-01 à L3-04) suffisent. JuneI tient ainsi ses appels professionnels sans
problème, ce qui vaut recette.

Si un interlocuteur impose un autre service, on essaie d'abord sa version web dans Firefox. La bascule d'un casque Bluetooth en
mode appel est décrite plus bas (L3-05).

## Le casque Bluetooth — L3-05

Un casque a deux canaux : la musique (A2DP, en stéréo) et l'appel (mains libres, en mono, avec le micro). WirePlumber passe
seul du premier au second quand une application prend le micro du casque, en une demi-seconde environ, et revient à la musique
quatre secondes après la fin (relevé sur le Bose NC 700).

À sa connexion, le casque refuse parfois le canal musique, et BlueZ n'insiste pas : tout passe alors en qualité d'appel. À chaque
connexion d'un appareil audio, et au démarrage si l'un d'eux est déjà connecté, la coque lance donc `dunei-bluetooth-musique
<adresse>` (`config/bin/`), qui redemande ce seul canal après trois secondes, trois fois au plus (D452).

- **Un son de téléphone sans appel en cours** : lancer `dunei-bluetooth-musique <adresse>` à la main ; l'adresse se lit par
  `bluetoothctl devices`. « Canal musique refusé » veut dire que le casque persiste : l'éteindre et le rallumer.
- **Un micro muet en appel** : `wpctl status` marque « MUTED » un micro coupé. WirePlumber retient cette sourdine d'une connexion à
  l'autre ; elle se lève dans le popover du son.

## La messagerie — L3-22

Les messages se lisent dans Firefox (D430). Il n'y a rien à installer ni à régler : les liens `mailto:` s'ouvrent déjà dans le
navigateur (L3-20). L'usage quotidien de JuneI vaut recette.

Un service web ne prévient d'un message que si Firefox tourne et que ce service a le droit d'envoyer des notifications.

## Le gestionnaire de fichiers — L3-12

Dolphin, épuré, aux couleurs et aux icônes de DuneI (D433 à D435).

### Ce qui est posé

| Fichier | Place | Rôle |
| --- | --- | --- |
| `systeme/etc/xdg/dolphinrc` | `/etc/xdg/` | menu masqué, aperçus activés, texte et dossiers compris |
| `systeme/etc/xdg/baloofileinformationrc` | `/etc/xdg/` | volet d'aperçu sans note, étiquettes ni commentaire |
| `systeme/etc/xdg/hyprland-mimeapps.list` | `/etc/xdg/` | les dossiers s'ouvrent dans Dolphin |
| `systeme/etc/xdg/menus/hyprland-applications.menu` | `/etc/xdg/menus/` | sans lui, KDE ne voit aucune application et « Ouvrir avec » reste vide |
| `systeme/usr/local/share/kxmlgui5/dolphin/dolphinui.rc` | `/usr/local/share/kxmlgui5/dolphin/` | barre et raccourcis |
| `generated/icons/DuneI-KDE` | lié sous `~/.local/share/icons/` | icônes des applications KDE |

Ce sont des défauts : un réglage changé dans Dolphin s'écrit dans `~/.config` et passe devant. Le fichier d'interface porte la version
1000 pour l'emporter sur celui de Dolphin, KDE retenant la plus haute. Les aperçus viennent de `kdegraphics-thumbnailers` (PDF) et de
`ffmpegthumbs` (vidéos).

### Raccourcis

| Touche | Effet |
| --- | --- |
| `Espace` ou `F11` | volet d'aperçu |
| `Ctrl+Alt+T` ou `Maj+F4` | kitty dans le dossier courant |
| `F5` | recharger, utile pour un onglet resté à l'ancienne teinte |

### Icônes

`make icones` écrit les deux thèmes. KDE arrondit l'échelle 1,25 à 2 : les 22 px de la colonne demandent une image de 44, d'où la limite de
47 qui sépare les pictogrammes de lieux des grands dossiers. Après une régénération, relancer Dolphin.

### Teinte des dossiers à miniatures

Le démon de thème arrête les processus de vignettes de KDE et recharge Dolphin (`dunei_theme/appliquer/dolphin.py`). Un échec est noté au
journal de `dunei-theme-appliquer`, sous « miniatures de Dolphin non rafraîchies ». Pour l'éprouver, la fenêtre doit être affichée, ou
placée dans un Hyprland imbriqué : sur un bureau caché, elle ne se redessine pas et la capture trompe.

### Recette

Validée par JuneI sur `caladan` le 27 décembre 2026.

- [x] Allure, barre, colonne de gauche et corbeille
- [x] `Espace`, `F11` et `Ctrl+Alt+T`, éprouvés au banc imbriqué
- [x] Miniatures sur les dossiers et changement de teinte, éprouvés au banc imbriqué ; à revoir sur `caladan` après `make install`

Un `.docx` ou un `.xlsx` n'a pas d'aperçu : limite connue. L'aperçu d'un PDF et d'une vidéo, et le menu « Ouvrir avec », n'ont pas été relevés
séparément.

## Les fenêtres de fichiers GTK — L3-29

« Enregistrer sous » et « Sélectionner un fichier », servies par le portail GTK (D425), au style de Dolphin (D436).

### Ce qui est posé

| Élément | Écrit par | Rôle |
| --- | --- | --- |
| `generated/icons/DuneI-GTK`, lié sous `~/.local/share/icons/` | `make icones`, `make install` | lieux pleins et types de fichiers de Breeze |
| `~/.local/share/icons/DuneI-GTK-A` et `-B` | démon de thème | dossiers de Breeze à la teinte |
| `icon-theme` (GSettings) | démon de thème | désigne `-A` ou `-B`, en même temps que `gtk-theme` |
| `font-name` (GSettings) | `make install` | Source Sans 3, 9,75 points, comme les applications KDE |
| règles `fenetre-fichiers` et `fenetre-fichiers-taille` de Hyprland | `make install` | fenêtre flottante, centrée, plafonnée à 60 % de l'écran (jeton `fichiers.part_max`) |
| règle `filechooser placessidebar` des thèmes `DuneI-A` et `-B` | démon de thème | colonne des lieux à l'accent |

Les deux emplacements alternent parce qu'une fenêtre ouverte ne relit ses icônes que si le nom du thème change. `make install` garde un
`icon-theme` posé par le démon. Sans Breeze, le démon le note au journal et ne touche pas aux icônes.

### Dépannage

GTK rouvre ces fenêtres à leur dernière taille (`gsettings get org.gtk.Settings.FileChooser window-size`). Une hauteur de 869 px y était restée,
d'où le plafond : la fenêtre s'ouvre à 760 × 576 sur `caladan`, et GTK mémorise alors la taille plafonnée.

Si les dossiers redeviennent bleus, comparer `gsettings get org.gnome.desktop.interface icon-theme` à `emplacement_gtk3` dans
`~/.local/state/dunei/applique.json`. Un écart s'est produit une fois : un essai du démon écrivait dans les vrais réglages. Il est corrigé.

### Recette

- [x] De nuit avec les réglages réels, de jour avec un thème rendu à part, sur une fenêtre de fichiers GTK 3
- [x] Bascule d'une fenêtre ouverte d'un thème d'icônes à l'autre
- [x] Dans Firefox, par JuneI, le 28 décembre 2026 : style des fenêtres et police
- [x] Hauteur réduite, validée par JuneI le 28 décembre 2026

## L'éditeur de texte — L3-13

KWrite ouvre les fichiers texte à la place de LibreOffice Writer (D437). Il vient avec le paquet `kate`.

### Ce qui est posé

| Élément | Écrit par | Rôle |
| --- | --- | --- |
| paquet `kate` | `make paquets` | KWrite, et Kate, masquée du lanceur |
| `/etc/xdg/kwriterc` | `make install` | chemin du fichier affiché, ni miniature du texte ni barre de défilement inutile |
| `/etc/xdg/hyprland-mimeapps.list` | `make install` | texte, Markdown, journaux, JSON, TOML et YAML ouverts par KWrite |
| `/usr/local/share/kxmlgui5/kwrite/kateui.rc` | `make install` | une seule barre, en icônes, menu compris |
| `/usr/local/share/applications/org.kde.kate.desktop` | `make install` | masque Kate |
| `~/.local/share/org.kde.syntax-highlighting/themes/dunei-*.theme` | `make install` | un thème de coloration par thème et par teinte, 216 en tout |
| `~/.local/share/org.kde.syntax-highlighting/themes/dunei-fond-*.theme` | le démon de thème | trois thèmes par réglage particulier (intensité ou gris choisis) qu'un fond d'écran retient ; ceux qui ne servent plus sont retirés (L4-11) |
| `~/.local/share/kwrite/anonymous.katesession` | `make install`, s'il manque | menu masqué au premier lancement ; KWrite le tient ensuite à jour |

### Le suivi des couleurs

Une fenêtre ouverte relit la palette au signal du démon de thème, mais jamais les fichiers de thème. Elle choisit, parmi les thèmes chargés à son
démarrage, celui dont le fond et la sélection valent exactement ceux de `kdeglobals`. C'est pourquoi toutes les teintes sont posées d'avance, et
pourquoi le démon n'a rien à écrire. Un changement de `tokens.toml` demande `make install`, puis de rouvrir KWrite.

### Dépannage

- **Fond gris `#232629`** : aucun thème ne correspond à la palette. Relancer `make install`, et vérifier que « Sélection automatique du thème »
  est active dans les réglages de KWrite.
- **Barre de menu revenue** : `Ctrl+M` la masque, et KWrite s'en souvient.

### Recette

- [x] KWrite 26.12 lancé depuis les paquets extraits, configuration jetable : bascule d'une fenêtre ouverte entre les trois thèmes et quatre teintes, couleurs comparées au pixel
- [x] Menu toujours masqué après fermeture
- [x] Installé, validé à l'écran par JuneI le 28 décembre 2026

## Le thème de Code - OSS — L3-25

Code - OSS prend les couleurs de DuneI, de jour comme de nuit, et les suit à chaud (D451).

### Ce qui est posé

| Élément | Écrit par | Rôle |
| --- | --- | --- |
| `~/.vscode-oss/extensions/dunei.dunei-theme-1.0.0/` | `make install`, par `code --install-extension` | extension locale, avec les thèmes « DuneI jour » et « DuneI nuit » |
| `themes/jour.json` et `themes/nuit.json` de l'extension | démon de thème | les couleurs, à la teinte courante |
| `~/.config/Code - OSS/User/settings.json` | `make install`, clés manquantes seulement | suivi du jour et de la nuit, thème préféré de chaque moment, boutons de fenêtre masqués (`window.controlsStyle`) |

### Le suivi des couleurs

Code relit le fichier du thème affiché dès qu'il change : l'extension le déclare avec `_watch`, clé interne et non documentée de VS Code. Il ne
relit pas l'autre thème s'il l'a déjà chargé ; après chaque passage du jour à la nuit, ou l'inverse, le démon redate donc les deux fichiers.

### Dépannage

- **Code garde ses couleurs d'origine** : relancer `make install`, puis choisir « DuneI jour » et « DuneI nuit » par « Preferences: Color Theme ».
- **La teinte ne suit plus qu'au redémarrage** : une mise à jour de Code a sans doute retiré `_watch`.
- **Une clé de `emitters/code.py` changée** : `make install` suffit ; un changement du manifeste demande d'augmenter `VERSION`.

### Recette

- [x] Code 1.138 sur un profil jetable : teinte changée à chaud, bascule dans les deux sens, thème inactif réécrit puis relu, second démarrage
- [x] Installé, validé à l'écran par JuneI le 29 décembre 2026

## La visionneuse d'images — L3-14

Gwenview ouvre les images à la place de Firefox (D438).

### Ce qui est posé

| Élément | Écrit par | Rôle |
| --- | --- | --- |
| paquet `gwenview` | `make paquets` | la visionneuse ; elle entraîne `qt6-webengine` (284 Mio) par ses fonctions de partage, dépendance obligatoire dans Arch |
| paquet `kimageformats` | `make paquets` | HEIC, JPEG XL, RAW et PSD, aussi pour les autres applications Qt |
| `/etc/xdg/gwenviewrc` | `make install` | zoom à la molette, fond du thème, plein écran noir, métadonnées montrées, panneau fermé au départ |
| `/etc/xdg/hyprland-mimeapps.list` | `make install` | formats d'images courants, HEIC, TIFF, JPEG XL, PSD, XCF et RAW ouverts par Gwenview |
| `/usr/local/share/kxmlgui5/gwenview/gwenviewui.rc` | `make install` | barre réduite et raccourcis ajoutés |

### Les gestes

| Geste | Effet |
| --- | --- |
| molette | zoom sous le pointeur |
| flèches | image voisine ; déplacement dans l'image une fois zoomé |
| `Page préc.`, `Page suiv.` | image voisine, même zoomé |
| `I` ou `F4` | panneau d'informations |
| `Ctrl+Maj+F` | plein écran |

### Dépannage

- **Plein écran à la texture grise** : Gwenview 26.12 intervertit les deux valeurs de `FullScreenBackground`, et le réglage posé est donc
  l'inverse de son nom. Si une mise à jour de Gwenview corrige ce défaut, écrire `FullScreenBackground::Black`.
- **`I` ouvre une autre page que les métadonnées** : le panneau garde sa dernière page tant que la fenêtre vit. Il revient aux métadonnées
  au lancement suivant.

### Recette

- [x] Gwenview 26.12 lancé depuis les paquets extraits, dans un compositeur imbriqué, configuration jetable : molette, flèches, pages, `I`,
  `F4`, plein écran noir, métadonnées d'une photo, JPEG, AVIF, HEIC, JPEG XL et TIFF
- [ ] RAW, faute de fichier d'essai
- [x] Installé, validé à l'écran par JuneI le 28 décembre 2026

## Le lecteur de documents — L3-15

Les PDF s'ouvrent dans Firefox (D439), sans paquet de plus. L'association est posée par `make install` dans
`/etc/xdg/hyprland-mimeapps.list` ; sans elle, LibreOffice Draw pourrait les prendre. Pour la vérifier :

    xdg-mime query default application/pdf    # firefox.desktop

EPUB, DjVu et PostScript n'ont pas d'application par défaut.

## Le gestionnaire d'archives — L3-16

Ark montre et extrait les archives (D440).

### Ce qui est posé

| Élément | Écrit par | Rôle |
| --- | --- | --- |
| paquet `ark` | `make paquets` | le gestionnaire, et les menus « Extract » et « Compress » de Dolphin |
| paquets `7zip` et `unrar` | `make paquets` | les formats 7z et RAR ; `unrar` est gratuit mais non libre, et ne fait que lire |
| `/etc/xdg/arkrc` | `make install` | panneau d'informations fermé, aperçu au double-clic, extraction dans un dossier propre à l'archive |
| `/etc/xdg/hyprland-mimeapps.list` | `make install` | ZIP, 7z, RAR, tar et leurs compressions ouverts par Ark |
| `/usr/local/share/kxmlgui5/ark/ark_part.rc` | `make install` | barre réduite |

### Les gestes

| Geste | Effet |
| --- | --- |
| double-clic sur l'archive, dans Dolphin | son contenu |
| double-clic sur un fichier de la liste, ou `Ctrl+P` | son aperçu ; un PDF s'ouvre dans Firefox |
| clic droit dans Dolphin, « Extract », « Extract here » | extraction à côté de l'archive |
| `Ctrl+E`, ou premier bouton de la barre | extraction de la sélection, ou de tout, vers un dossier choisi |

### Dépannage

- **Le panneau d'informations revient** : Ark retient son dernier état dans `~/.config/arkrc`. La clé `showInfoPanel` de sa documentation
  est sans effet en 26.12 ; seule `ShowSidebar`, dans `[General]`, compte.
- **La jauge couvre la demande de mot de passe** : la règle Hyprland `jauge-archives` la reconnaît à son titre, « Loading archive » ou
  « Extracting Files » par exemple (D463). `hyprctl clients` donne le titre réel.

### Recette

- [x] Ark 26.12 lancé depuis les paquets extraits, dans un compositeur imbriqué, configuration jetable : contenu d'un ZIP, d'un 7z, d'un
  tar.xz et d'un RAR, aperçu d'un texte et d'une image, fenêtre d'extraction, extraction d'un 7z et d'un RAR en ligne de commande, menu
  « Extract » présent dans Dolphin
- [x] Installé, validé à l'écran par JuneI le 29 décembre 2026

## Les volumes amovibles — L3-07 et L3-08

Une clé USB, une carte SD ou un disque USB s'annonce par une notification, qui l'ouvre, la retire et la formate (D445, D446).

### Ce qui est posé

| Élément | Écrit par | Rôle |
| --- | --- | --- |
| paquets `udisks2` et `exfatprogs` | `make paquets` | montage, extinction et formatage ; `mkfs.exfat` |
| `~/.local/bin/dunei-volumes` | `make install` | le service, lien vers `config/bin/dunei-volumes` |
| `dunei-volumes.service` | `make install` | le lance avec la session, par la liste de `session.toml` |

### Les gestes

| Geste | Effet |
| --- | --- |
| « Ouvrir », ou clic sur la notification | monte la clé sans droit d'exécution et l'ouvre dans Dolphin |
| « Retirer » | démonte, puis coupe l'alimentation ; « Tu peux retirer » ne paraît qu'une fois tout écrit |
| « Formater », puis « Tout effacer » | refait la clé entière : table MBR, une partition exFAT, même nom réduit à 11 caractères |

Rien n'est monté au branchement. Le disque interne n'est jamais proposé, et un disque dur externe n'a pas « Formater ». La notification
écartée à la main ne revient qu'au prochain branchement ; Dolphin reste le recours.

### Dépannage

- **Pas de notification** : `systemctl --user status dunei-volumes`, puis `udisksctl status`, qui doit nommer la clé.
- **« Formater » absent** : la clé est protégée en écriture, ou se déclare fixe (`MediaRemovable` faux dans `udisksctl info -d <lecteur>`).
- **« est encore utilisée »** : un programme garde un fichier ouvert ; `fuser -vm /run/media/$USER/<nom>` le nomme.
- **Éprouver le formatage sans clé** : un fichier attaché par `udisksctl loop-setup -f <fichier>`, qui demande le mot de passe.

### Recette

- [x] Formatage, ouverture, refus avec un fichier ouvert et démontage réels sur une image en boucle de 256 Mo
- [x] Vraie clé : annonce, formatage, copie, retrait et arrachage, validés par JuneI le 29 décembre 2026
- [x] Parcours sur place dans le panneau, repris après la première recette (D446)

## Recette de sortie du lot 2

Le lot 2 promet une coque vitale : la machine est habitable au quotidien et belle par construction. La
recette se passe en deux temps (D408) : l'installation est d'abord rejouée depuis ce carnet dans une machine
virtuelle Arch neuve, puis la recette visuelle est passée sur `caladan`. Le lot est terminé quand toutes les
lignes passent ; une ligne qui ne passe qu'en partie n'est réservée que par une décision consignée au journal,
comme au lot 1 (D78).

### Dans une machine virtuelle neuve

La machine virtuelle est celle de « Machine virtuelle de recette » : elle n'a pas de fichier machine, son
clavier est américain, l'écran se lit par grim sur la fenêtre QEMU et se pilote par QMP (D65). Ce qui tient au
matériel ne s'y juge pas : empreinte, luminosité et rétroéclairage du clavier, Bluetooth, capot, batterie et
profils d'énergie, veille, écran externe, sons réels, diode de sourdine et touche étoile ; la puce TPM n'y est
que simulée. Tout cela se juge sur `caladan`.

- [x] La phase 1 passe selon ce carnet, depuis l'ISO, et le système démarre ensuite sur son disque
- [x] La phase 2 passe sans aucune commande non écrite : chaque écart au bloc « Phase 2, depuis le dépôt » est consigné, et un seul fait échouer la ligne
- [x] `make paquets` termine, et une seconde passe en `--dry-run` n'a plus rien à faire
- [x] `make install` termine sans autre avertissement que ceux que ce carnet annonce, et un second `make install` ne change rien
- [x] Après le redémarrage, la session s'ouvre ; `make chiffrement` va jusqu'au bout et la puce simulée ouvre ensuite le disque
- [x] Les services de session sont actifs : coque, presse-papiers, `hypridle`, trousseau et agent SSH ; `dunei-theme.path` attend ; `nm-applet` est absent
- [x] Les services système sont actifs : `ufw`, `power-profiles-daemon`, `fstrim.timer`, `dunei-precharge.timer` et `reflector.timer` ; seul Bluetooth peut échouer, faute de contrôleur
- [x] La coque est démarrée : `qs -c dunei ipc show` répond, la barre et la presqu'île sont à l'écran, et le journal de `dunei-coque` ne montre aucune erreur QML
- [x] Les fichiers déployés sont en place : lien de la coque vers le dépôt, fichiers de `~/.config/dunei/`, thèmes de curseurs, et `gsettings` nomme le thème de curseurs réel
- [x] Le portail répond sur `color-scheme`, et un aller-retour par `dunei-theme` bascule la coque et kitty
- [x] `git diff --exit-code generated/` est vert après `make generes`, et aucun fichier de `generated/` n'est hors de git
- [x] `make check` est vert dans la session graphique, après un `df /run/user/$UID`
- [x] `fc-match` renvoie Source Sans 3 et SauceCodePro Nerd Font Mono, et Fraunces est trouvée pour l'horloge du verrou

**Passée du 22 au 25 décembre 2026**, sur l'ISO du 1er décembre, en deux installations depuis zéro. La première, mise
à jour en cours de route vers systemd 263 et le noyau 7.3.10, a validé onze lignes sur treize : `claude` manquait au
`PATH` et deux avertissements n'étaient pas annoncés (D414). JuneI a demandé de rejouer l'installation avec le carnet
corrigé plutôt que de réserver les deux lignes.

La seconde passe valide la phase 2 et `make install` : aucune commande non écrite, aucun avertissement non annoncé. Un
second `make install`, en session, ne fait que ses quatorze actions habituelles, qui reposent des fichiers identiques.
`make check` y est vert d'un seul passage (2847 essais ; `ReseauParametresTest` sauté, faute de carte Wi-Fi, D415).
Elle a aussi trouvé :

- une note de `make install` que ce carnet n'annonçait pas, la copie `settings.json.avant-dunei` : elle l'est
  désormais, en phase 2 ;
- la coque relancée à tort au premier démarrage, corrigée (D417) ;
- la recompilation de Quickshell arrêtée par une archive amont réemballée, corrigée (D418) ;
- le verrou sourd au clavier après un passage en console, corrigé (L2-106, D419).

Le secours par la clé, puce bloquée, a été rejoué en plus lors de la première passe (D416).

### Sur `caladan` : ce qui vaut recette

**Validée en entier par JuneI le 25 décembre 2026 (D420).** Les lignes qui suivent n'ont pas été rejouées une à une : chaque
fonction a été éprouvée à sa livraison, et JuneI utilise la coque au quotidien. Seuls le démarrage et l'état des services
ont été relevés ce jour-là, sous systemd 263 et le noyau 7.3.10 : la coque démarre sans relance ni erreur QML.

### Sur `caladan` : la barre et ses indicateurs

- [x] La barre est transparente, haute de 28 px, et son texte reste lisible sur le fond du moment ; l'horloge affiche le jour, la date et l'heure en chiffres tabulaires (L2-08, L2-09, L2-62)
- [x] Popover Wi-Fi : le réseau joint est en tête, « Actualiser » relance la recherche, et un réseau protégé se rejoint (L2-11, L2-53 à L2-55)
- [x] Popover du son : volume, micro, sorties et entrées ; la sourdine coupe puis rétablit le son, et la presqu'île suit sans saut (L2-12)
- [x] Popover d'énergie : pourcentage et temps restant ; le changement de profil prend effet (L2-13)
- [x] Bluetooth : la radio se bascule, le casque se connecte et se déconnecte, et la sortie audio passe sur le casque, ce qui lève la réserve du lot 1 (L2-14, L2-57, D78)
- [x] D'un popover de la barre à l'autre, une seule surface se transforme, sans fermeture brutale (L2-06, L2-56)
- [x] Zone d'état : l'icône d'une application tierce paraît, son menu s'ouvre, et la molette lui est transmise (L2-15, L2-89)
- [x] Avis de mises à jour : un paquet préchargé fait paraître la pastille, et le clic ouvre `dunei-maj` (L2-38)

### Sur `caladan` : la presqu'île, le lanceur et les sélecteurs

- [x] Quatre points de bureaux : le clic, la molette et `SUPER + n` changent de bureau, l'accent marque le bureau courant, et l'encoche s'efface en plein écran (L2-10, L2-46, L2-48)
- [x] Lanceur (`SUPER + R`) : accueil, recherche et aperçu ; un calcul en français répond, une opération sans sens reste muette, un montant garde sa monnaie (L2-16, L2-74, L2-81 à L2-84)
- [x] Sélecteur de fenêtres (`SUPER + Tab`) : vignettes nettes, Tab et `Maj + Tab`, le relâchement amène la fenêtre, et deux appuis rapides reviennent à la fenêtre de départ (L2-17, L2-79, L2-80)
- [x] Galerie de fonds : les vignettes s'ouvrent sans attente et le choix d'une image pose le fond (L2-27, L2-60, L2-63)
- [x] Émojis (`SUPER + F12`) : les habituels d'abord, une recherche sans accents trouve l'émoji, Entrée le copie, et la galerie et le sélecteur se remplacent sans repasser par les bureaux (L2-72)
- [x] L'aide-mémoire des raccourcis montre ses colonnes, lues en direct dans la configuration (L2-28)

### Sur `caladan` : les notifications

- [x] `notify-send` fait naître une carte de verre, au plafond de cinq ; la croix au survol l'efface ; le clic ouvre l'application, éprouvé sur la notification d'un vrai courriel (L2-19, L2-69, L2-70)
- [x] La cloche montre le compteur, ou une boule rouge pour une notification critique ; le panneau groupe par application, « Tout effacer » vide en cascade, et « ne pas déranger » coupe sons et cartes (L2-67)
- [x] Un son d'arrivée joue pour une notification normale, un son d'urgence pour une critique, une seule fois par rafale (L2-68)

### Sur `caladan` : le verrou, l'authentification et la déconnexion

- [x] `SUPER + L` fait tomber le verrou ; un mauvais mot de passe est signalé, le bon déverrouille (L2-22, L2-104)
- [x] Session verrouillée, un aller-retour en console (`Ctrl + Alt + F3`, puis `Ctrl + Alt + F1`) laisse le verrou répondre au clavier (L2-106)
- [x] Le doigt déverrouille le verrou, et `sudo` accepte le doigt ou le mot de passe (L2-37)
- [x] `pkexec true` ouvre l'îlot d'autorisation, et une annulation ne coûte aucun essai à faillock ; Claude annonce le risque avant cet essai, qui touche PAM (L2-24)
- [x] Après un verrou, le trousseau est ouvert et `secret-tool lookup` ne demande rien (L2-25)
- [x] Le menu de déconnexion s'ouvre, exige un double appui pour quitter, redémarrer et éteindre, et Échap l'annule ; on ne va pas au bout (L2-23)

### Sur `caladan` : le thème, les fenêtres et le fond

- [x] Le glyphe jour/nuit lance la vague : l'onde révèle l'écran déjà basculé, kitty, Firefox et Dolphin compris, et le curseur change au passage du front (L2-26, L2-43, L2-86)
- [x] Le jour, le verre est dépoli et les creux visibles ; la nuit, les surfaces sont opaques ; aucune teinte inventée n'apparaît (L2-04, L2-35, L2-40, L2-44, L2-50, L2-61, L2-97)
- [x] Dolphin porte la police, les couleurs et les icônes de DuneI, se rebascule à chaud et n'a pas de barre de titre propre (L2-49)
- [x] Un fond inconnu donne une proposition de teinte dans la presqu'île ; un fond déjà connu est rappelé sans question (L2-26)
- [x] La fenêtre active se distingue par son ombre, les fenêtres inactives par leur gris (L2-03, L2-35)
- [x] Les pastilles de fenêtre paraissent quand le pointeur entre dans la gouttière : fermer, flotter ou tuiler, agrandir (L2-42, L2-100)

### Sur `caladan` : les captures et le presse-papiers

- [x] Les trois captures, zone, fenêtre et écran, vont au presse-papiers et une notification les annonce (L2-30)
- [x] L'historique du presse-papiers montre les dernières copies, texte et images, et une entrée choisie se recolle (L2-31)

### Sur `caladan` : les Paramètres et les écrans

- [x] Page Wi-Fi : les réseaux puis un dépliant, et la connexion sur place ; les pages Filaire et VPN se lisent (L2-65)
- [x] Page Son : sortie, micro et applications, avec le niveau en direct, ouverte aussi depuis le popover (L2-66, L2-96)
- [x] Page Apparence : les vignettes Jour et Nuit jouent la vague, la nuit thématisée s'applique, et l'aperçu du fond mène à la galerie (L2-52)
- [x] Page Écran : la luminosité suit les touches, et le rétroéclairage du clavier se règle (L2-29, L2-88)
- [x] Avec l'écran externe : les vignettes se glissent, « Identifier » numérote, une résolution essayée revient seule après 15 s, et capot fermé le bureau passe sur l'écran externe (L2-101 à L2-103)
- [x] Les barres de défilement superposées paraissent au défilement puis s'effacent (L2-33)

### Sur `caladan` : le clavier et le mouvement

- [x] Le tour des Paramètres et d'un popover se fait au clavier seul ; la marque suit le seul curseur, et aucune plaque orange ne paraît (L2-32, L2-55, L2-73, L2-77, L2-90, L2-91)
- [x] En mouvement réduit, les surfaces se posent ou fondent sans déplacement, menus et listes compris, et le retour au mode normal se fait à chaud (L2-07, L2-47, L2-58, L2-59)
- [x] Le geste de localisation du pointeur fait partir ses ondes sur l'écran où il se trouve (L2-36)

### Sur `caladan` : l'entretien et la veille

- [x] `dunei-maj` lit les actualités, installe depuis le cache, et n'annonce un redémarrage que si le noyau a changé (L2-38)
- [x] La liste des miroirs a moins de sept jours (L2-39), et `make paquets` passe sans excédent retirable (L2-98)
- [x] Au démarrage, un fond nu puis le seul écran d'accueil de la coque ; après un redémarrage comme après une veille, le doigt ouvre du premier coup, l'heure est juste, et un doigt refusé montre un glyphe bien visible (L2-105)
- [x] Un appui, puis deux appuis rapides sur le bouton marche ne font rien (L2-105, D409)
- [x] La veille et le réveil passent, dont une fois avec l'écran externe : la coque survit et le verrou est repris (D388)

### Les réserves déjà connues

Elles sont reconduites, sauf l'ouverture d'une application au clic sur une notification, que JuneI a validée (D420) :

- le VPN n'est pas éprouvé, faute de VPN (L2-08 ; VPN complet reporté, L2-51) ;
- le fond d'écran n'est éprouvé ni sur écran pivoté ni pendant une extinction (L2-27) ;
- l'aide-mémoire n'a pas été vérifié sur `arrakis-core` (L2-28, D158) ;
- l'empreinte n'est pas reprise seule après la veille et n'ouvre jamais le disque (L2-37) ;
- un changement du mot de passe de session n'est pas suivi par le trousseau (L2-25) ;
- les clients XWayland déjà ouverts gardent l'ancien curseur (L2-43) ;
- deux points de navigation au clavier restent ouverts, au-delà d'une centaine de membres et pendant un glissement de sous-page (L2-90) ;
- l'élévation n'est pas jugée à cette recette (L2-45, D408).

### Le critère qui conclut le lot

> **La coque est habitable au quotidien : `caladan` s'utilise sans autre interface que celle de DuneI, et une Arch neuve la retrouve par ce carnet seul.**

Une coque qui marche au prix d'une commande non écrite est un échec du lot 2, comme au lot 1.

## Sortie du lot 3

Le lot 3 est clos le 29 décembre 2026 sans recette de sortie (D454) : chaque fonction visible a été validée à l'écran à sa
livraison, ou tenue pour validée par l'usage quotidien de JuneI. Les réserves :

- l'installation depuis zéro n'a pas été rejouée en machine virtuelle avec les ajouts du lot 3 (paquets, politique de Firefox,
  associations de fichiers, `dunei-volumes`, thème de Code - OSS) ; elle le sera à la sortie du lot 4 ;
- l'impression attend une imprimante (L3-06, L3-24, D444) ;
- l'appairage Bluetooth par code et les écouteurs LE Audio attendent un appareil (L3-09, L3-27, D449).

## Historique des versions

| Version | Date | Changement |
| --- | --- | --- |
| 1.75 | 2026-12-02 | Le contrôle de la luminosité (L2-29, D290 à D296) : section et recette, touches de luminosité par la coque avec repli `brightnessctl -e2.2`, volume par `dunei-volume`, page « Écran » des Paramètres ; table des touches matérielles mise à jour |
| 1.76 | 2026-12-03 | Luminosité : une touche tenue ou une rafale avance de 10 points au lieu de 5 (D297) |
| 1.77 | 2026-12-03 | Recette du contrôle de la luminosité (L2-29) validée par JuneI |
| 1.78 | 2026-12-03 | Recette de l'aide-mémoire (L2-28) validée par JuneI, ligne d'`arrakis-core` en attente ; `glab` rejoint les outils |
| 1.79 | 2026-12-03 | Recompilation de Quickshell après une montée de Qt, sur le disque et sous plafond de mémoire |
| 1.80 | 2026-12-03 | La recherche des Paramètres suit le matériel et le réseau joint ; cartes de la page « Écran » au ressort (L2-88, D298) |
| 1.81 | 2026-12-03 | La capture d'écran DuneI (L2-30, D300 à D305) : script, module de la coque et paquets ; recette à l'écran en attente |
| 1.82 | 2026-12-03 | Capture : `sudo pacman -Rns hyprshot` ; échecs notifiés, repli d'une coque figée, bureau spécial et pointeur relevé (relecture finale) |
| 1.83 | 2026-12-03 | Capture (L2-30) : recette validée à l'écran, épreuve au pixel tenue |
| 1.84 | 2026-12-03 | La zone d'état des applications tierces (L2-15, D306 à D314) : `multilib`, Steam, Bitwarden et son option, règle d'ordre de démarrage ; recette à l'écran en attente |
| 1.85 | 2026-12-03 | Zone d'état (L2-15) : le bus privé des essais est un `dbus-daemon` par classe ; recette complétée (cadre du son immobile pendant l'arrivée et le départ de Bitwarden, clavier après une ouverture à la souris) |
| 1.86 | 2026-12-06 | Banc imbriqué du flou des surfaces surgissantes (L2-58, D352) : Hyprland imbriqué réduit au verre et au mouvement de DuneI, sortie sans tête, fond rayé, film grim, mesure de netteté et sa limite (aucune cadence) |
| 1.87 | 2026-12-06 | Suites du mouvement (L2-59) : `dunei-mouvement` et `dunei-theme` écrivent en 0644 ; Hyprland lit `mouvement.json` malgré d'autres clés (D357) |
| 1.89 | 2026-12-08 | Page Son de Paramètres (L2-66, D360 à D366) : ouverture, contenu, niveau, absence d'écoute page fermée, dépannage, tests et épreuves du 7 décembre |
| 1.95 | 2026-12-18 | Dépôts propres à une machine (L2-98, D380) : `make paquets` active `multilib` sur `caladan` et y installe Steam, Bitwarden et les `lib32-*` ; étapes manuelles de L2-15 et L2-49 retirées ; recette validée, `makepkg` rattaché au paquet `pacman` |
| 1.96 | 2026-12-18 | Thème d'icônes : les barres GTK et Firefox sans boutons de fenêtre (L2-42, D384) |
| 1.97 | 2026-12-18 | Section de la transition jour/nuit en vague (L2-86, D386, D387) ; `make shaders` traite chaque shader de la coque |
| 1.98 | 2026-12-18 | Transition jour/nuit en vague : marge portée à 1 100 ms pour Firefox, recette validée (L2-86) |
| 1.99 | 2026-12-18 | Recette de la veille avec écran externe faite (L1-09) ; plantage de la coque à l'ajout d'un écran corrigé (D388) |
| 2.00 | 2026-12-18 | Écrans : navigation à deux écrans, le bureau vient sur l'écran sous le pointeur (L2-101, D389) |
| 2.01 | 2026-12-19 | Agencement des écrans : page Écran, fichier d'état, module Hyprland et minuteur de retour (L2-102, D390, D391) |
| 2.02 | 2026-12-19 | Agencement des écrans : copie d'un fichier d'état illisible pour la coque, écran visé par son port si sa description commence celle d'un autre (L2-103, D393) |
| 2.03 | 2026-12-19 | Nettoyage de fin du lot 2 : recette à l'écran (D394 à D396) |
| 2.04 | 2026-12-19 | La page Apparence (L2-52) : module, commandes et fichiers suivis, recette |
| 2.05 | 2026-12-20 | Le thème de curseurs (L2-43) : paquets, sources, génération, installation, bascule, vérifications, limites et écarts relevés |
| 2.06 | 2026-12-21 | Le sélecteur d'émojis (L2-72, D402 à D406) : raccourci, dépendance, sources, génération, installation, mémoire d'usage, contrôle, recette |
| 2.07 | 2026-12-22 | Liste de la recette de sortie du lot 2 : machine virtuelle neuve puis `caladan` (D408), réserves connues, critère du lot ; validée par JuneI le même jour |
| 2.08 | 2026-12-22 | Retouches d'avant recette (L2-105, D409 à D412) : bouton marche sans effet, lecteur d'empreinte remis à neuf au réveil, écran nu de l'ouverture de session ; deux lignes ajoutées à la recette de sortie |
| 2.09 | 2026-12-22 | Le prénom de JuneI est remplacé par « JuneI » dans tout le dépôt (D413) |
| 2.10 | 2026-12-22 | Recette de sortie du lot 2 : les deux lignes de L2-105 validées sur `caladan` ; le clic sur une notification s'éprouve avec un vrai courriel |
| 2.11 | 2026-12-24 | Recette de sortie du lot 2 en machine virtuelle : onze lignes sur treize ; phase 2 corrigée (D414), essais liés au matériel (D415), invite de la puce sous systemd 263 (D416) |
| 2.12 | 2026-12-25 | Recette de sortie du lot 2 : seconde installation depuis zéro, les treize lignes en machine virtuelle passent ; lignes rouges de la puce TPM précisées ; aller-retour en console ajouté à la recette de `caladan` (D417 à D419) |
| 2.13 | 2026-12-25 | Recette de sortie du lot 2 validée en entier par JuneI (D420) : lot 2 clos, étiquette `lot2` |
| 2.14 | 2026-12-27 | Les portails et le partage d'écran (L3-01 à L3-04, D421 à D425) : section, vérifications et recette |
| 2.16 | 2026-12-27 | La visioconférence (L3-21, D429) : Google Meet dans Firefox, rien à installer |
| 2.17 | 2026-12-27 | La messagerie (L3-22, D430) : dans Firefox, rien à installer |
| 2.18 | 2026-12-27 | Contrôle GitHub : une PR de documents seuls saute `make check` (D431) |
| 2.19 | 2026-12-27 | Recette de l'éditeur de développement (L3-23) validée par JuneI |
| 2.20 | 2026-12-27 | kitty, terminal définitif (L3-11, D432) |
| 2.21 | 2026-12-27 | Gestionnaire de fichiers : Dolphin (L3-12, D433 à D435) |
| 2.22 | 2026-12-27 | Fenêtres de fichiers GTK au style de Dolphin (L3-29, D436) |
| 2.23 | 2026-12-28 | Fenêtres de fichiers GTK : hauteur plafonnée, recette validée (L3-29) |
| 2.29 | 2026-12-29 | Lanceur : recherche de fichiers, `dunei-fichiers` (L2-71, D448) |
| 2.32 | 2026-12-29 | Texte du cadre de Firefox à 15 px (L3-20, D453) |
| 2.33 | 2026-12-29 | Lot 3 clos sans recette de sortie, réserves listées (D454) |
| 2.34 | 2026-12-29 | Couleurs du fond d'écran (L4-11) : commandes, mémoire par fond, thèmes de KWrite des réglages particuliers, page Apparence |
| 2.35 | 2026-12-29 | Texte de la barre par fond d'écran (L4-29) : `dunei-fond texte`, `textes.json` |
| 2.36 | 2026-12-29 | Lecteur d'empreinte : `dunei-reveil` et écoute d'avance au démarrage (L4-30, D460) |
| 2.37 | 2026-12-31 | Lanceur : extraction d'une archive, `dunei-extraire` (L4-32, D462) ; Ark : jauge sous la demande de mot de passe (D463) |
| 2.38 | 2026-12-31 | Section « Les icônes d'action et de dialogue » (L4-16, L4-18, D466) |
| 2.39 | 2027-01-01 | Section « Les types de fichiers sur une sélection » (L4-20, D467) |
| 2.40 | 2027-01-01 | Section « Le fond d'écran original » (L4-23, D468) ; `make install` pose ce fond et l'affiche sur une machine neuve |
| 2.31 | 2026-12-29 | Canal musique d'un casque Bluetooth (L3-05, D452) |
| 2.30 | 2026-12-29 | Thème de Code - OSS (L3-25, D451) |
| 2.28 | 2026-12-29 | Volumes amovibles : `dunei-volumes`, gestes et dépannage (L3-07, L3-08, D445, D446) |
| 2.27 | 2026-12-28 | Gestionnaire d'archives : Ark (L3-16, D440) |
| 2.26 | 2026-12-28 | Lecteur de documents : Firefox, association des PDF (L3-15, D439) |
| 2.25 | 2026-12-28 | Visionneuse d'images : Gwenview (L3-14, D438) |
| 2.24 | 2026-12-28 | Éditeur de texte : KWrite (L3-13, D437) |
| 2.15 | 2026-12-27 | Le navigateur (L3-20, D426 à D428) : section, pose, vérifications et recette |
| 1.94 | 2026-12-18 | Section du thème de plateforme Qt : `plasma-integration`, `breeze` et le paquet local `dunei-sans-portail-kde`, variable de session, coque à l'écart, recette (L2-49, D379) |
| 1.93 | 2026-12-17 | Section des mises à jour : tri hebdomadaire des miroirs par `reflector`, premier tri par `make install`, `mirrorlist.pacnew` supprimé (L2-39, D378) ; la note sur le miroir retiré d'`archinstall` renvoie au tri |
| 1.92 | 2026-12-17 | Section des mises à jour : préchargement au réveil, base durable, avis de la barre et son fichier d'état (L2-38, D376, D377) |
| 1.91 | 2026-12-14 | La localisation du pointeur (L2-36, D375) : section, liaison de Ctrl gauche en appui long, `repeat_delay` à 500, jetons `[pointeur]`, module `coque/Pointeur/`, extinction avant `CTRL + Print`, dépannage, recette validée par JuneI ; Ctrl gauche entre dans la table des raccourcis et quitte les touches réservées |
| 1.90 | 2026-12-13 | Ombre des fenêtres (L2-35, D374) : section `[window.shadow]`, ombre légère des fenêtres inactives (`color_inactive`), plus de règle `couche-1-sans-ombre`, vérification sur la session ; flou des tuiles translucides clos sans code |
| 1.88 | 2026-12-06 | Cache de miniatures de la galerie (L2-63, D359) : `dunei-vignettes`, emplacement du cache, vidage et remplissage à la main, cache gardé quand le dossier est vide, Pillow en dépendance d'usage, dépannage |
| 1.74 | 2026-12-02 | Historique du presse-papiers (L2-31) : dix copies, touche 0 pour la dixième, pied d'aide retiré (D289) ; recette validée à l'écran |
| 1.73 | 2026-12-02 | L'historique du presse-papiers (L2-31, D282 à D288) : section et recette, paquets `cliphist` et `wl-clipboard`, unité et `session.toml`, `SUPER + SHIFT + V` dans la table des raccourcis |
| 1.72 | 2026-12-01 | L'aide-mémoire des raccourcis (L2-28, D271 à D277) : section et recette, touche de l'AZERTY, jetons `[raccourcis]` ; `SUPER + /` n'est plus une touche réservée |
| 1.71 | 2026-11-30 | Le démon de thème (L2-26), correctifs de la relecture finale : pannes connues, délais des rechargements, `bureau.json` d'origine « theme » conservé par `make install` |
| 1.70 | 2026-11-30 | Le démon de thème (L2-26, D261 à D270) : paquets, unités, fichiers jamais écrasés, commandes, états, limites, recette ; reliquat de L2-01 (schéma des jetons) clos |
| 1.69 | 2026-11-29 | Le trousseau (L2-25, D251 à D260) : paquets, création de « login » par le verrou, migration de `gh`, agent SSH, aide `git`, limites, recette |
| 1.68 | 2026-11-29 | Les trois raccourcis de capture enregistrent dans `~/Documents/Images/Captures` (complément de D79) |
| 1.67 | 2026-11-29 | Procédure d’ouverture et de reprise d’un projet web dans Code - OSS (L3-23, D250). |
| 1.66 | 2026-11-29 | L'empreinte (L2-37, D241 à D249) : enregistrement des doigts, piles PAM `dunei-empreinte`, `polkit-1`, `sudo` et `hyprlock`, `.pacnew` de `sudo` et de `hyprlock` à examiner, réparation, recette ; `hyprlock.conf` active l'empreinte |
| 1.65 | 2026-11-28 | Verrouillage (L2-22, D239) : l'horloge passe à Fraunces variable, livrée dans `polices/` et posée par `make install` ; recette d'échec mise à jour (points rouges, plus de message) |
| 1.64 | 2026-11-28 | Le verrouillage en voie B (L2-22, D236 à D238) : la coque verrouille, `hyprlock` en secours ; reprise derrière le bloc et le rideau, `Restart=always`, `SIGTERM` jamais `SIGUSR1` ; pile PAM de `hyprlock` ; fichiers produits supprimés ; limite connue du plantage en chute ; `make install` pendant un verrou ; recette réécrite |
| 1.63 | 2026-11-26 | Verrouillage, relecture finale (D235) : `dunei-verrou` nommé par son chemin complet dans `energie.toml`, hors du PATH ; suivi borné d'une unité qui finit ; lanceur ajouté à la table des fichiers déployés |
| 1.62 | 2026-11-26 | Le verrouillage (L2-22, D226 à D234) : lanceur `dunei-verrou`, fichiers produits dans `~/.local/state/dunei/verrou/`, repli `hyprlock.conf`, dépendance `pgrep`, `make install` avant la recette, liste de recette ; `SUPER + L` |
| 1.61 | 2026-11-24 | L'agent d'authentification (L2-24, D222 à D225) : règle PAM de polkit, `faillock.conf`, module `Autorisation`, secours |
| 1.60 | 2026-11-24 | Apparition et disparition de la presqu'île (L2-48, D220), vrai plein écran lu en un seul endroit (D221) |
| 1.59 | 2026-11-24 | Vocabulaire du calcul du lanceur et `qalc -defaults` (L2-82, D218), montants dans leur monnaie (L2-83, D219) |
| 1.58 | 2026-11-24 | Dettes du lanceur (L2-74, D216 et D217) : relevé d'usage sans fenêtres, sélection par résultat, nouveaux jetons, `make install` nécessaire |
| 1.57 | 2026-11-24 | Le lanceur sur `Scene` (L2-81, D215) : namespace `dunei-attention-lanceur` ajouté aux règles de calque, `FenetreLanceur.qml` supprimée, `make install` nécessaire |
| 1.56 | 2026-11-23 | Le sélecteur de fenêtres sur `Scene` (L2-80, D211 à D214) : namespace de calque par client de `Scene` et règles de calque générées depuis `[glass]`, jetons `agrandi` et `estompe`, écart porté à 32, `make install` nécessaire |
| 1.55 | 2026-11-23 | Recette du menu de déconnexion (L2-23) : « Quitter Hyprland » (D210), logo de Hyprland hors Phosphor, masque de saisie de la barre complété, redémarrage de la coque après une icône neuve |
| 1.54 | 2026-11-23 | Le menu de déconnexion (L2-23, D204 à D209) : `SUPER + Échap` et le logo l'ouvrent, `SUPER + ALT + M` gardé en secours, module `coque/Deconnexion/`, socle `Scene`, table `[deconnexion]` |
| 1.53 | 2026-11-23 | Les bureaux restent sans teinte : le sélecteur de bureaux (L2-18) est retiré (D203) |
| 1.52 | 2026-11-21 | Le sélecteur de fenêtres (L2-17, D200 à D202) : `SUPER + Tab` devient le geste tenu du sélecteur de la coque, liaison globale `dunei:selecteur`, jetons `delays.selecteur` et `[selecteur]`, vérification et tests |
| 1.51 | 2026-11-21 | Le curseur dans toute la coque (L2-73, D197 à D199) : `VueCurseur`, `ZoneCurseur`, `Plaque` partagée, `AnneauFocus` retiré, jeton `[reglages] evidence`, tests et instabilités connues |
| 1.50 | 2026-11-20 | Lanceur (L2-16, D190 à D196) : `libqalculate` installé, wofi désinstallé et retiré du modèle de paquets, style `fade` du calque d'attention |
| 1.49 | 2026-11-17 | « Ouvrir » propre à DuneI (L2-69) : module `coque/Applications`, focus par adresse, lancement par uwsm, clic sur la carte qui ouvre |
| 1.48 | 2026-11-17 | Son de notification (L2-68) : `pipewire-audio` et `ocean-sound-theme`, voix, règles, lecture, réglages et tests |
| 1.47 | 2026-11-17 | L3-26 : serveur de langage Python pour Claude Code, plugin `pyright-lsp` et paquet `pyright` (D164) ; LibreOffice (`libreoffice-fresh`) rejoint les outils, pour lire et écrire les PDF, Word et PowerPoint |
| 1.46 | 2026-11-17 | Cloche et panneau des notifications (L2-67) : pastille, panneau, « ne pas déranger », applications retirées, état, tests (D176 à D180) |
| 1.45 | 2026-11-16 | Application Paramètres (L5-01, L2-65) : ouverture, pages Wi-Fi, Filaire et VPN, partage de connexion, ajout d'une page, tests ; la fenêtre Réseau et `reseau ouvrir` sont retirés (D165 à D175) |
| 1.44 | 2026-11-13 | Notifications (L2-19) : la coque remplace dunst ; procédure de passage (`pacman -Rns dunst`, `busctl`) et mise en garde sur `sed -i` et la surveillance de Quickshell (D162). |
| 1.43 | 2026-11-12 | Entrée : la touche Compose quitte `entree.lua` pour le fichier machine ; caladan la place sur Ctrl droit (`compose:rctrl`), AltGr rend `€` ; arrakis-core n'en déclare aucune (D160). |
| 1.42 | 2026-11-10 | XWayland en pixels réels (`force_zero_scaling = true`) et échelle de Steam par fichier machine (D161). |
| 1.41 | 2026-11-10 | Deuxième machine, `arrakis-core` : fichier machine, installation sur une configuration primitive sans bascule (D158) |
| 1.40 | 2026-11-08 | Énergie (L2-13) : section `[alerte]` d'`energie.toml` (version 0.2.0), `generated/energie.json` copié sous `~/.config/dunei/` par `make install`, essai de l'alerte par seuils relevés |
| 1.39 | 2026-11-08 | Audio (L2-12) : la table des icônes compte le groupe `[audio]` (huit noms, 74 au total) ; `make install` n'a pas d'autre changement de comportement |
| 1.38 | 2026-11-07 | La galerie de fonds : mémoire de la coque (`MemoryTHP=madvise`, `make install` puis redémarrage du service, relevé de `smaps_rollup`, D134), préchauffage et surface constante (D132, D133), gros dossier accepté (D135) |
| 1.37 | 2026-11-07 | La galerie de fonds (L2-60, D124 à D131) : SUPER + W, `make install` pour les nouveaux jetons, dépannage, essais, mesures et recette |
| 1.36 | 2026-11-06 | Le fond d'écran (L2-27, D121 à D123) : `dunei-fond`, dossier des images, dépannage du calque, mesures ; `bureau.json` gagne `image` |
| 1.35 | 2026-11-05 | Codex : paquet `openai-codex`, instructions globales et crochet rtk reliés depuis l'atelier (L1-26, D119) |
| 1.34 | 2026-11-05 | Énergie (L1-09) : fenêtre du double appui du bouton marche ramenée à 0,4 s après une veille déclenchée par deux fantômes (D120) |
| 1.33 | 2026-11-04 | Le mouvement des popovers : commande `dunei-mouvement`, calque `dunei-popovers`, ajout d'un popover à l'hôte, relevés (L2-06, L2-07, L2-47, L2-56 ; D110 à D117), recette en attente |
| 1.32 | 2026-11-02 | Thèmes statiques : trois thèmes, jour thématisé retiré (L2-50, D102), repli d'un couple retiré dans la coque et dans `dunei-theme` |
| 1.31 | 2026-11-02 | Énergie (L1-09) : double appui du bouton marche pendant la session, `dunei-bouton-marche.service` et `scripts/dunei-bouton-marche` (D106) |
| 1.30 | 2026-11-02 | Relecture finale de L2-11 : `nm-applet` retiré (décidé, plus à trancher), renvois des anciennes sections corrigés (arborescence, table des unités, recette de L1-10) |
| 1.29 | 2026-11-01 | Le réseau (L2-11) : popover, fenêtre en onglets, ouverture, tests et recette validée à l'écran (D103 à D105) |
| 1.28 | 2026-10-31 | Le thème d'icônes DuneI (L4-12, première tranche) : déploiement, table de correspondance, `make phosphor`, retour arrière, relevés et recette (D101) |
| 1.27 | 2026-10-31 | La barre système (L2-08) : piège du masque `Region { item: … }` qui ne suit pas ses ancêtres, et vérification du masque de saisie par la position réelle du curseur (D100) |
| 1.26 | 2026-10-31 | Énergie (L1-09) : garde du bouton marche au réveil, `dunei-garde-reveil.service` et `sleep.target.d/10-dunei.conf`, vérification et recette en attente (D99) |
| 1.25 | 2026-10-31 | La presqu'île (L2-46, L2-10) : quatre bureaux, raccourcis `SUPER + 1…4`, geste sans création de bureau, section de la presqu'île, relevés (D96 à D98) |
| 1.24 | 2026-10-26 | La barre système et la coque de session (L2-08, L2-09) : unité `dunei-coque.service`, lien `~/.config/quickshell/dunei`, `bureau.json`, mode d'emploi, pièges, relevés et réserve sur le VPN (D89 à D95) |
| 1.23 | 2026-10-25 | L'élévation (L2-04, L2-05) : shader du matériau et sa compilation (`make shaders`, `.qsb` versionné), règles de calque du verre (`generated/hyprland-layers.lua`, `regles.lua`), texte de la coque en niveaux de gris, banc d'essai du verre, relevés ; chaîne de génération et message du crochet complétés par `shaders` ; `.qsb` jugé par l'empreinte de sa source et non par ses octets, recompilation après une retouche du shader (D85 à D88) |
| 1.22 | 2026-10-25 | Les thèmes statiques (L2-40) : où vit `theme.json`, mode d'emploi de `dunei-theme`, bascule sur la planche (`planche.sh theme`), relevés, ce qui reste à voir (D83, D84) |
| 1.21 | 2026-10-24 | Bibliothèque de composants (L2-01) : relevé d'un overlay d'attention fermé, ouvert, refermé ; ouverture de l'attention et fermeture du déroulant validées à l'écran |
| 1.20 | 2026-10-24 | Bibliothèque de composants (L2-01), relecture finale : infobulle en troisième famille d'overlay, `Etat` qui fige les couleurs non peintes, tests du clavier qui n'exigent que Quickshell, section `[spinner]` de `motion.toml` ; points tranchés retirés de « Ce qui reste à voir » (texte de `controlRaised` éclairci en `text-emphasis`, infobulle à 500 ms) |
| 1.19 | 2026-10-24 | Bibliothèque de composants (L2-01) : inventaire du module, import côte à côte, planche à deux onglets et commandes IPC, tests et coques d'essai offscreen, relevés, ce qui reste à voir à l'écran ; point ouvert du retour au repos tranché (`in`, D82) |
| 1.18 | 2026-10-22 | Tokens de la coque (L2-34), relecture finale : recette précisée (transitions validées par JuneI, fichier corrompu couvert par test et vérifié par Claude), mineures reportées complétées, corrections de `ColorSpring` et `mesure.sh`, points ouverts pour L2-01 (ressort de sortie) |
| 1.17 | 2026-10-22 | Tokens de la coque (L2-34) : fichiers et chemins, `DUNEI_TOKENS_DIR`, schéma, choix d'import, planche de contrôle, recette et relevés (D81) |
| 1.16 | 2026-10-22 | Capture d'écran provisoire : `Print` et ses deux variantes, rôle `capture` tenu par hyprshot (D79) |
| 1.15 | 2026-10-19 | Recette de sortie du lot 1 : dix-sept lignes et non seize, quinze passées, deux réservées (écran externe, changement de sortie audio) ; relevés de veille d'avant la réinstallation gardés ; ligne de la fenêtre active rapportée à D29 (D78) |
| 1.14 | 2026-10-19 | Chaîne de génération (L1-21) : `make generes`, crochet `pre-commit` posé par `make install` (`core.hooksPath`), contrôle GitHub `controle` et règle de `main`, commandes `gh api` de la règle, contournement réservé à JuneI et refus de Claude Code ; arborescence ; `gh auth login -s workflow` et `gh auth refresh` ; crochet jugé sur l'index (D77) |
| 1.13 | 2026-10-19 | Chiffrement (L1-25) : recette sur `caladan`, valeurs de sa puce (31 échecs, 600 s, `lockoutAuthSet`) ; noyau et `make phrase` non éprouvés sur la machine, couverts en machine virtuelle (D76) |
| 1.12 | 2026-10-19 | Pièges de la réinstallation de `caladan` : `gh auth setup-git` si `git push` échoue, miroir retiré en tête de liste (D75) |
| 0.1 | 2026-10-12 | Version initiale |
| 1.11 | 2026-10-18 | Chiffrement (L1-25), relecture finale : Wi-Fi par `iwctl` sur l'ISO et `nmcli` avant `git clone` ; redémarrage avant `make chiffrement`, lancé depuis `Ctrl + Alt + F3` ; premier démarrage sans invite, phase 1 à refaire ; mot de passe de `sudo` dès la lecture de l'état ; clé retapée après l'effacement de l'écran, puis encore avant le retrait de la phrase d'origine ; refus de la clé distingué d'une interruption ; « Verrouillage de la puce » ; réinscription de la puce par `make phrase` et la clé de secours ; « Remplacer la clé de secours », la nouvelle éprouvée avant le retrait de l'ancienne ; ouverture en une vingtaine de secondes ; recette (`make phrase` corrigé fait, relevé de la puce de `caladan`) (D69, D72) |
| 1.10 | 2026-10-18 | Chiffrement (L1-25) : phase 1 avec `loadkeys uk` avant `archinstall`, chemin du menu, racine à cocher dans « Partitions », phrase définitive dès `archinstall`, premier démarrage ; phase 2 avec `make chiffrement` en dernier et les questions de `pacman` ; `PATH` par `/etc/profile.d/dunei-bin.sh` ; « Services système » (`services.toml`) ; section « Chiffrement » : trois passages, deux redémarrages, invites exactes relevées en machine virtuelle, clé de secours dans Bitwarden, `make phrase`, secours par la clé, refus et état incohérent, recette ; pare-feu allumé par `make install` ; `chiffrement.py`, `chiffrement/` et `services.toml` dans l'arborescence (D66 à D74) |
| 1.9 | 2026-10-17 | Atelier de développement (L1-26) : `atelier.toml`, `atelier.py`, `.claude/settings.json` dans l'arborescence ; destinations `rtk` et `atelier` ; phase 2 avec `gh auth login` et la première session de Claude ; section « Atelier de développement — L1-26 » et ses constats de recette ; pilotage de la machine virtuelle par QMP ; chiffrement de `caladan` par réinstallation (D61 à D65) |
| 1.8 | 2026-10-17 | Installation rejouable (L1-02 à L1-06) : « Le dépôt » réécrit selon l'arborescence réelle (`setup/`, `paquets.toml`, `paquets.py`, `config/bin/`, `systeme/`), scripts `setup/0x-*.sh` et listes `packages/*.txt` abandonnés ; section « Installation » : deux phases, choix au menu d'`archinstall` (mot de passe de chiffrement obligatoire), `make paquets`, Claude Code et la vérification de sa signature, première lecture des actualités, `PATH`, machine virtuelle de recette, mises à jour (`dunei-maj`, préchargement, cache, abstention sur connexion mesurée), pare-feu, annexe manuelle ; « Graphique — L1-06 » réécrit autour de la détection ; destinations `bin` et `maj` ; chiffrement de `caladan` renvoyé à L1-25 (D53 à D60) |
| 1.7 | 2026-10-16 | Terminal (L1-18) : kitty conservé, foot écarté ; `config/kitty/kitty.conf` et destination `applis` de `make install` ; instance unique ; `less` et `man-db` installés (D52) |
| 1.6 | 2026-10-16 | Session et démarrage (L1-10) : greetd et tuigreet installés, SDDM retiré ; fichiers système, `session.toml`, `nm-applet.service`, `demarrage.lua` et `dunei-verrou-initial` ; ce que fait `make install` ; recette du 2026-10-16 ; recours, modules liés et fichiers générés neufs ; paquets proposés mis à jour (D49 à D51) |
| 1.5 | 2026-10-16 | `shellcheck` ajouté aux outils de développement, lancé par `make test` (D48) |
| 1.4 | 2026-10-16 | Énergie et veille (L1-09) : `hypridle` et `hyprlock` installés, `energie.toml` et `make energie`, échelle à quatre paliers, scripts, `hyprlock.conf` provisoire, fichier logind déployé par `make install`, couvercle partagé entre logind et `couvercle.lua`, `SUPER + L` ; relevé de décharge (0,42 % par heure) et sa procédure ; sommeil profond inexistant (`s2idle` seul) ; piège de `dpms` ; recette avec écran externe en attente (D41 à D46) ; `hypridle --quiet`, dépendance à uwsm, paquets d'exécution, clavier en veille |
| 1.3 | 2026-10-15 | Réseau (L1-07) : NetworkManager et `wpa_supplicant` conservés, `wireless-regdb` et `iw` installés, carte *self-managed*, vérification de la connexion et de la reconnexion ; touches mode avion et rétroéclairage du clavier, actives sans raccourci (D40) |
| 1.2 | 2026-10-15 | Audio (L1-08) : `alsa-utils` installé, dont `alsactl` exécute l'initialisation UCM qui rattache la diode du micro au micro numérique ; F4 garde `wpctl` seul ; vérification du son et du micro (D38) ; `donnees/` ajouté à l'arborescence |
| 1.1 | 2026-10-15 | Raccourcis : table de données contrôlée, rôles, grammaire, bureau `accueil`, touches réservées ; entrée réelle, Compose sur AltGr, disposition dans le fichier machine ; touches matérielles, diode du micro renvoyée à L1-08 avec son relevé ; `donnees/` lié par `make install` ; kitty tient le rôle terminal (D33 à D37) ; `plein-ecran-nu` restreinte au vrai plein écran (D31, suite) |
| 1.0 | 2026-10-14 | Procédure après fusion : Claude fusionne lui-même, sans `--delete-branch` (D32). Fenêtrage : dwindle, plus de bordure, ombre des flottantes et règles de fenêtre générées, plein écran nu, module `env.lua` réduit à la variable Qt, générique réduit (D28 à D31) |
| 0.9 | 2026-10-14 | Écran et échelle : fragment machine lu depuis `/etc/hostname`, règle des écrans inconnus, échelle 1,25 retenue après essai de 4/3, écartée pour la règle des pixels entiers, variables Qt d'échelle retirées, vérification par sortie virtuelle |
| 0.8 | 2026-10-14 | Polices : `fonts.conf` généré et déployé dans `fontconfig/conf.d`, familles installées réelles, chaîne de repli, rendu, vérification par `fc-match`, graisse d'accentuation 550 ; `deploy.py` à destinations multiples |
| 0.7 | 2026-10-14 | Procédure après fusion : mise à jour de `main` sans passer par l'ancien état, origine de la bannière « cannot open » |
| 0.6 | 2026-10-14 | Branchement Hyprland : point d'entrée `config/hypr/hyprland.lua`, `deploy.py` et `make install`, bascule depuis la configuration générique, retour arrière |
| 0.5 | 2026-10-14 | Mouvement : `motion.toml`, `generate_motion.py`, paquet `dunei_motion/`, module `config/hypr/modules/motion.lua`, `make motion` |
| 0.4 | 2026-10-12 | Module Hyprland généré (table retournée, bordures, ombre) ; dépendances de développement |
| 0.3 | 2026-10-12 | Chaîne de thème modulaire (`dunei_theme/`), cibles `make test`, `make check`, `make golden` |
| 0.2 | 2026-10-12 | Configuration Hyprland en Lua (0.56) ; point de départ réel de `caladan` ; choix logiciels requalifiés en propositions ; structure du dépôt à la racine de `DuneI` ; déploiement par liens symboliques et copies ; fragments par machine ; polices depuis les dépôts Arch ; `libva-mesa-driver` retiré (fourni par `mesa`) |
