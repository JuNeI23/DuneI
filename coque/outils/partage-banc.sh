#!/usr/bin/env bash
# partage-banc.sh — éprouve le partage d'écran avec le vrai portail et le vrai dunei-partage, sans toucher à la session.
# Rôle : lance un second xdg-desktop-portal-hyprland sur un bus D-Bus privé, réglé par config/hypr/xdph.conf, et lui
#        demande cinq partages comme le ferait une application : écran, fenêtre, zone, refus, puis coque absente. Une
#        fausse prise tient lieu de coque et un faux hyprland-share-picker de fenêtre d'origine : rien ne s'ouvre à
#        l'écran, ni le portail en service ni la prise de la coque ne sont touchés. PipeWire, lui, est celui de la
#        session : le témoin de la barre s'allume un instant à chaque partage accordé.
# Entrées : aucune.
# Sortie : une ligne par cas, « ok » ou « ÉCHEC » et son constat ; code 0 si tous passent.
# Erreurs : cas en échec, portail qui ne démarre pas ou ~/.local/bin absent du PATH des services de la session →
#           message et code 1. Le journal du portail est montré en cas d'échec.
# Dépendances : session Hyprland, xdg-desktop-portal-hyprland, dbus-run-session, python-dbus, pw-dump (pipewire),
#               systemctl.
set -euo pipefail
repo="$(realpath "$(dirname "$(realpath "$0")")/../..")"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
systemctl --user show-environment | grep -E '^PATH=' | tr ':=' '\n\n' | grep -qxF "${XDG_BIN_HOME:-$HOME/.local/bin}" ||
    { echo "banc : ${XDG_BIN_HOME:-$HOME/.local/bin} manque au PATH des services, le portail ne trouverait pas dunei-partage" >&2; exit 1; }

mkdir -p "$tmp"/{bin,conf/hypr,run}
chmod 700 "$tmp/run"
cp "$repo/config/hypr/xdph.conf" "$tmp/conf/hypr/"
ln -s "$repo/config/bin/dunei-partage" "$tmp/bin/"
# Le faux sélecteur d'origine laisse une trace et choisit le premier écran proposé.
cat > "$tmp/bin/hyprland-share-picker" <<'FAUX'
#!/usr/bin/env bash
touch "$XDG_RUNTIME_DIR/repli"
IFS=: read -r _ nom _ <<< "$XDPH_OUTPUT_SHARING_LIST"
echo "[SELECTION]/screen:$nom"
FAUX
chmod +x "$tmp/bin/hyprland-share-picker"

cat > "$tmp/client.py" <<'CLIENT'
"""Client du banc : demande les partages au portail du bus privé et tient lieu de coque sur la prise."""
import json
import os
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path

import dbus

NOM, CHEMIN = "org.freedesktop.impl.portal.desktop.hyprland", "/org/freedesktop/portal/desktop"
DOSSIER = Path(os.environ["XDG_RUNTIME_DIR"])
VIDE = dbus.Dictionary({}, signature="sv")


def coque(choisir, recu):
    """Sert une demande sur la prise, comme la coque. Entrées : choisir, fonction de la demande vers la réponse ; recu,
    liste où la demande est rangée. Sortie : le fil lancé. Erreurs : celles de la prise. Dépendances : socket, threading."""
    prise = DOSSIER / "dunei-partage.sock"
    prise.unlink(missing_ok=True)
    serveur = socket.socket(socket.AF_UNIX)
    serveur.bind(str(prise))
    serveur.listen(1)

    def servir():
        """Accuse réception, puis répond. Entrées, sortie et erreurs : aucune. Dépendances : serveur, choisir, recu."""
        client, _ = serveur.accept()
        with client, serveur:
            recu.append(json.loads(client.makefile("rb").readline()))
            client.sendall(b"accuse\n")
            client.sendall(f"{choisir(recu[0])}\n".encode())
        prise.unlink()

    fil = threading.Thread(target=servir, daemon=True)
    fil.start()
    return fil


def noeuds():
    """Relève les nœuds vidéo des portails Hyprland. Entrées : aucune. Sortie : l'ensemble de leurs identifiants.
    Erreurs : celles de pw-dump. Dépendances : pw-dump."""
    objets = json.loads(subprocess.run(["pw-dump"], capture_output=True, text=True, check=True).stdout)
    proprietes = {o["id"]: (o.get("info") or {}).get("props") or {} for o in objets}
    return {i for i, p in proprietes.items()
            if p.get("node.name") == "xdg-desktop-portal-hyprland" and p.get("media.class") == "Video/Source"}


def partager(bus, numero):
    """Demande un partage et le referme. Entrées : bus, le bus privé ; numero, celui du cas. Sortie : (code du portail, genre de
    la source ou None, nombre de nœuds apparus, nombre de nœuds restés après la fermeture). Erreurs : celles de D-Bus.
    Dépendances : dbus, noeuds."""
    portail = dbus.Interface(bus.get_object(NOM, CHEMIN), "org.freedesktop.impl.portal.ScreenCast")
    session, requete = f"{CHEMIN}/session/banc/s{numero}", f"{CHEMIN}/request/banc/r{numero}"
    avant = noeuds()
    portail.CreateSession(requete + "a", session, "banc", VIDE)
    sources = dbus.Dictionary({"types": dbus.UInt32(7)}, signature="sv")
    code = int(portail.SelectSources(requete + "b", session, "banc", sources)[0])
    genre, neufs = None, set()
    if code == 0:
        code, details = portail.Start(requete + "c", session, "banc", "", VIDE)
        flux = details.get("streams", [])
        genre = int(flux[0][1]["source_type"]) if flux else None
        time.sleep(0.4)
        neufs = noeuds() - avant
    dbus.Interface(bus.get_object(NOM, session), "org.freedesktop.impl.portal.Session").Close()
    time.sleep(0.4)
    return int(code), genre, len(neufs), len(noeuds() & neufs)


def main():
    """Joue les cinq cas. Entrées : aucune. Sortie : 0 si tous passent, 1 sinon ; un compte rendu par cas sur la sortie
    standard. Erreurs : portail absent du bus au bout de cinq secondes. Dépendances : coque, partager."""
    bus = dbus.SessionBus()
    limite = time.monotonic() + 5
    while not bus.name_has_owner(NOM):
        if time.monotonic() > limite:
            sys.exit("banc : le portail n'a pas démarré")
        time.sleep(0.1)
    # Genres du portail : 1 pour un écran, 2 pour une fenêtre, 4 pour une zone ; None quand rien n'est accordé.
    cas = (("écran", lambda d: f"screen:{d['ecrans'][0]['nom']}", 1),
           ("fenêtre", lambda d: f"window:{d['fenetres'][0]['id']}", 2),
           ("zone", lambda d: f"region:{d['ecrans'][0]['nom']}@100,100,400,300", 4),
           ("refus", lambda d: "refus", None),
           ("coque absente", None, 1))
    echecs = 0
    for numero, (nom, choisir, attendu) in enumerate(cas):
        recu, repli = [], DOSSIER / "repli"
        repli.unlink(missing_ok=True)
        fil = coque(choisir, recu) if choisir else None
        code, genre, neufs, restes = partager(bus, numero)
        if fil:
            fil.join(2)
        accorde = attendu is not None
        juste = ((code == 0) == accorde and genre == attendu and neufs == int(accorde) and restes == 0
                 and bool(recu) == bool(choisir) and repli.exists() == (choisir is None))
        echecs += not juste
        print(f"{'ok' if juste else 'ÉCHEC'} — {nom} : code {code}, genre {genre}, nœuds {neufs} puis {restes}, "
              f"coque {'consultée' if recu else 'non consultée'}, repli {'pris' if repli.exists() else 'non pris'}")
    return 1 if echecs else 0


sys.exit(main())
CLIENT

# Le portail reçoit un XDG_RUNTIME_DIR privé, où dunei-partage cherche la prise ; Wayland et PipeWire restent ceux de
# la session, désignés par leur chemin.
[[ ${WAYLAND_DISPLAY:-} ]] || { echo "banc : aucune session Wayland" >&2; exit 1; }
wayland="$(cd "$XDG_RUNTIME_DIR" && realpath "$WAYLAND_DISPLAY")"
code=0
env PATH="$tmp/bin:$PATH" XDG_CONFIG_HOME="$tmp/conf" PIPEWIRE_RUNTIME_DIR="$XDG_RUNTIME_DIR" WAYLAND_DISPLAY="$wayland" \
    XDG_RUNTIME_DIR="$tmp/run" dbus-run-session -- bash -c '
        /usr/lib/xdg-desktop-portal-hyprland > "$1/portail.log" 2>&1 & portail=$!
        code=0; timeout 40 python3 "$1/client.py" || code=$?
        kill "$portail"; exit "$code"' banc "$tmp" || code=$?
((code == 0)) || { echo "— journal du portail —" >&2; tail -30 "$tmp/portail.log" >&2; }
exit "$((code != 0))"
