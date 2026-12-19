#!/usr/bin/env python3
"""Élément SNI factice pour les tests de la zone d'état (L2-15).

Usage : python3 tests/sni_factice.py [options], sur le bus de session désigné par DBUS_SESSION_BUS_ADDRESS.
Options cumulables :
  nom=<Texte>   nom de l'élément (défaut « Factice ») ; sert à distinguer deux factices.
  titre-vide    titre vide : le nom n'est lu que dans l'infobulle.
  attention     statut initial NeedsAttention.
  pixmap        icônes données en pixmap, sans nom d'icône.
  sans-menu     aucun menu déclaré (propriété Menu absente de l'interface).
  menu-vide     menu sans aucune ligne.
  refuse        Activate renvoie une erreur D-Bus.
  lent          GetLayout ne répond qu'après 300 ms, comme une application lente à donner son menu.
Menu par défaut : Ouvrir ; séparateur ; Bibliothèque ▸ (Jeux, Musique désactivée) ; Rester connecté (case cochée) ;
Quitter. SIGUSR1 bascule le statut entre Active et NeedsAttention.
Sortie standard : une ligne « SNI <Méthode> <args> » ou « MENU <Méthode> <args> » par appel reçu, puis
« inscrit <nom> » une fois déclaré au veilleur (réessayé toutes les 500 ms tant qu'il manque).
Dépendances : PyGObject (Gio, GLib, GLibUnix, GLib ≥ 2.80 pour GLibUnix.signal_add).
"""
import os
import signal
import sys

import gi

gi.require_version("Gio", "2.0")
gi.require_version("GLibUnix", "2.0")
from gi.repository import Gio, GLib, GLibUnix

OPTIONS = sys.argv[1:]
NOM = next((o[4:] for o in OPTIONS if o.startswith("nom=")), "Factice")

SNI_XML = """<node><interface name="org.kde.StatusNotifierItem">
<property name="Category" type="s" access="read"/><property name="Id" type="s" access="read"/>
<property name="Title" type="s" access="read"/><property name="Status" type="s" access="read"/>
<property name="IconName" type="s" access="read"/><property name="AttentionIconName" type="s" access="read"/>
<property name="ItemIsMenu" type="b" access="read"/><property name="Menu" type="o" access="read"/>
<property name="AttentionIconPixmap" type="a(iiay)" access="read"/><property name="IconPixmap" type="a(iiay)" access="read"/>
<property name="ToolTip" type="(sa(iiay)ss)" access="read"/>
<method name="Activate"><arg type="i" direction="in"/><arg type="i" direction="in"/></method>
<method name="SecondaryActivate"><arg type="i" direction="in"/><arg type="i" direction="in"/></method>
<method name="Scroll"><arg type="i" direction="in"/><arg type="s" direction="in"/></method>
<method name="ContextMenu"><arg type="i" direction="in"/><arg type="i" direction="in"/></method>
<signal name="NewIcon"/><signal name="NewAttentionIcon"/><signal name="NewStatus"><arg type="s"/></signal>
</interface></node>"""

MENU_XML = """<node><interface name="com.canonical.dbusmenu">
<property name="Version" type="u" access="read"/><property name="Status" type="s" access="read"/>
<method name="GetLayout"><arg type="i" direction="in"/><arg type="i" direction="in"/><arg type="as" direction="in"/>
<arg type="u" direction="out"/><arg type="(ia{sv}av)" direction="out"/></method>
<method name="GetGroupProperties"><arg type="ai" direction="in"/><arg type="as" direction="in"/><arg type="a(ia{sv})" direction="out"/></method>
<method name="Event"><arg type="i" direction="in"/><arg type="s" direction="in"/><arg type="v" direction="in"/><arg type="u" direction="in"/></method>
<method name="AboutToShow"><arg type="i" direction="in"/><arg type="b" direction="out"/></method>
<signal name="LayoutUpdated"><arg type="u"/><arg type="i"/></signal>
<signal name="ItemsPropertiesUpdated"><arg type="a(ia{sv})"/><arg type="a(ias)"/></signal>
</interface></node>"""

# État mutable de l'élément : statut courant, case « Rester connecté » et révision de la disposition du menu.
etat = {"statut": "NeedsAttention" if "attention" in OPTIONS else "Active", "coche": True, "rev": 1}
bus = Gio.bus_get_sync(Gio.BusType.SESSION)
nom_bus = f"org.kde.StatusNotifierItem-{os.getpid()}-1"


def s(v):
    """Enveloppe une chaîne dans un Variant de type « s ».

    Entrée : v, chaîne. Sortie : le GLib.Variant correspondant. Erreurs : TypeError si v n'est pas une chaîne.
    Dépendances : GLib.Variant.
    """
    return GLib.Variant("s", v)


def arbre():
    """Arbre du menu : liste récursive (identifiant, propriétés, enfants).

    Entrées : aucune (lit etat et OPTIONS). Sortie : le nœud racine ; sans enfants avec « menu-vide ».
    Erreurs : aucune. Dépendances : GLib.Variant.
    """
    if "menu-vide" in OPTIONS:
        return (0, {"children-display": s("submenu")}, [])
    return (0, {"children-display": s("submenu")}, [
        (1, {"label": s("Ouvrir")}, []),
        (2, {"type": s("separator")}, []),
        (3, {"label": s("Bibliothèque"), "children-display": s("submenu")}, [
            (31, {"label": s("Jeux")}, []),
            (32, {"label": s("Musique"), "enabled": GLib.Variant("b", False)}, []),
        ]),
        (4, {"label": s("Rester connecté"), "toggle-type": s("checkmark"),
             "toggle-state": GLib.Variant("i", 1 if etat["coche"] else 0)}, []),
        (5, {"label": s("Quitter"), "icon-name": s("application-exit")}, []),
    ])


def variant(noeud):
    """Encode un nœud de l'arbre du menu, et ses enfants, en Variant dbusmenu.

    Entrée : noeud, triplet (identifiant, propriétés, enfants) tel que rendu par arbre.
    Sortie : un GLib.Variant de type (ia{sv}av), récursif sur les enfants.
    Erreurs : TypeError si une propriété n'est pas un Variant. Dépendances : GLib.Variant.
    """
    i, props, enfants = noeud
    return GLib.Variant("(ia{sv}av)", (i, props, [variant(e) for e in enfants]))


def trouver(noeud, ident):
    """Cherche un nœud de l'arbre du menu par son identifiant, en profondeur.

    Entrées : noeud, racine de la recherche ; ident, identifiant cherché.
    Sortie : le nœud trouvé, ou None s'il est absent. Erreurs : aucune. Dépendances : aucune.
    """
    if noeud[0] == ident:
        return noeud
    for e in noeud[2]:
        r = trouver(e, ident)
        if r:
            return r


def sni_appel(c, emetteur, chemin, iface, methode, params, inv):
    """Reçoit un appel de l'interface StatusNotifierItem : le journalise et y répond.

    Entrées : arguments de rappel Gio (methode, params, inv). Sortie : aucune ; répond à inv.
    Erreurs : erreur D-Bus UnknownMethod pour Activate avec l'option « refuse ». Dépendances : Gio.
    """
    print("SNI", methode, params.unpack(), flush=True)
    if methode == "Activate" and "refuse" in OPTIONS:
        inv.return_dbus_error("org.freedesktop.DBus.Error.UnknownMethod", "pas de gestionnaire")
        return
    inv.return_value(None)


def pixmap(actif, pixel):
    """Construit un pixmap d'icône SNI de 16 x 16 pixels d'une seule couleur.

    Entrées : actif, vrai pour fournir un pixmap (faux : liste vide) ; pixel, quatre octets ARGB.
    Sortie : un GLib.Variant de type a(iiay). Erreurs : ValueError si un octet sort de 0 à 255.
    Dépendances : GLib.Variant.
    """
    return GLib.Variant("a(iiay)", [(16, 16, bytes(pixel * 256))] if actif else [])


def sni_prop(c, emetteur, chemin, iface, prop):
    """Donne une propriété de StatusNotifierItem selon les options. Entrée : prop, son nom.
    Sortie : le Variant. Erreurs : KeyError si la propriété est inconnue. Dépendances : GLib.Variant."""
    px = "pixmap" in OPTIONS
    return {"Category": s("ApplicationStatus"), "Id": s("dunei-factice"),
            "Title": s("" if "titre-vide" in OPTIONS else NOM), "Status": s(etat["statut"]),
            "IconName": s("" if px else "applications-games"),
            "AttentionIconName": s("" if px else "dialog-warning"),
            "ItemIsMenu": GLib.Variant("b", False),
            "Menu": GLib.Variant("o", "/MenuBar"),
            "AttentionIconPixmap": pixmap(px, [255, 255, 0, 0]), "IconPixmap": pixmap(px, [255, 0, 128, 255]),
            "ToolTip": GLib.Variant("(sa(iiay)ss)", ("", [], NOM, "élément d'essai"))}[prop]


def menu_appel(c, emetteur, chemin, iface, methode, params, inv):
    """Reçoit un appel de l'interface dbusmenu : le journalise et y répond.

    Entrées : arguments de rappel Gio. Sortie : aucune ; répond à inv, après 300 ms pour GetLayout avec l'option
    « lent ». Un clic sur la case (identifiant 4) la bascule et émet LayoutUpdated. Erreurs : aucune.
    Dépendances : arbre, variant, trouver, repondre_tard.
    """
    p = params.unpack()
    print("MENU", methode, p, flush=True)
    if methode == "GetLayout":
        reponse = GLib.Variant.new_tuple(GLib.Variant("u", etat["rev"]), variant(trouver(arbre(), p[0]) or arbre()))
        if "lent" in OPTIONS:
            GLib.timeout_add(300, repondre_tard, inv, reponse)
        else:
            inv.return_value(reponse)
    elif methode == "GetGroupProperties":
        inv.return_value(GLib.Variant("(a(ia{sv}))", ([],)))
    elif methode == "AboutToShow":
        inv.return_value(GLib.Variant("(b)", (False,)))
    else:
        if p[0] == 4 and p[1] == "clicked":
            etat["coche"] = not etat["coche"]
            etat["rev"] += 1
            bus.emit_signal(None, "/MenuBar", "com.canonical.dbusmenu", "LayoutUpdated",
                            GLib.Variant("(ui)", (etat["rev"], 0)))
        inv.return_value(None)


def repondre_tard(inv, reponse):
    """Répond à un appel dbusmenu différé (option « lent »).

    Entrées : inv, l'invocation Gio en attente ; reponse, le Variant à rendre. Sortie : False, pour que le minuteur
    GLib ne se répète pas. Erreurs : aucune ; une invocation dont l'appelant est parti est ignorée par Gio.
    Dépendances : Gio.DBusMethodInvocation.
    """
    inv.return_value(reponse)
    return False


def menu_prop(c, emetteur, chemin, iface, prop):
    """Donne une propriété de l'interface dbusmenu (Version, Status). Entrée : prop, son nom.
    Sortie : le Variant. Erreurs : KeyError si la propriété est inconnue. Dépendances : GLib.Variant."""
    return {"Version": GLib.Variant("u", 3), "Status": s("normal")}[prop]


def inscrire():
    """Déclare l'élément au veilleur SNI. Entrées : aucune. Sortie : False une fois inscrit (arrête le minuteur),
    True pour réessayer. Erreurs : GLib.Error absorbée si le veilleur manque encore. Dépendances : bus."""
    try:
        bus.call_sync("org.kde.StatusNotifierWatcher", "/StatusNotifierWatcher", "org.kde.StatusNotifierWatcher",
                      "RegisterStatusNotifierItem", GLib.Variant("(s)", (nom_bus,)), None, 0, 2000, None)   # borné : machine chargée, on réessaie
        print("inscrit", nom_bus, flush=True)
        return False
    except GLib.Error as e:
        print("pas de veilleur", e.message, flush=True)
        return True


def basculer():
    """Bascule le statut entre Active et NeedsAttention et le signale. Entrées : aucune (SIGUSR1).
    Sortie : True, pour garder le gestionnaire du signal. Erreurs : aucune. Dépendances : bus."""
    etat["statut"] = "Active" if etat["statut"] == "NeedsAttention" else "NeedsAttention"
    for signal_sni, params in (("NewStatus", GLib.Variant("(s)", (etat["statut"],))), ("NewAttentionIcon", None)):
        bus.emit_signal(None, "/StatusNotifierItem", "org.kde.StatusNotifierItem", signal_sni, params)
    print("statut", etat["statut"], flush=True)
    return True


if "sans-menu" in OPTIONS:
    SNI_XML = SNI_XML.replace('<property name="Menu" type="o" access="read"/>', "")
bus.register_object("/StatusNotifierItem", Gio.DBusNodeInfo.new_for_xml(SNI_XML).interfaces[0], sni_appel, sni_prop, None)
bus.register_object("/MenuBar", Gio.DBusNodeInfo.new_for_xml(MENU_XML).interfaces[0], menu_appel, menu_prop, None)
Gio.bus_own_name_on_connection(bus, nom_bus, Gio.BusNameOwnerFlags.NONE, None, None)
GLib.timeout_add(500, inscrire)
GLibUnix.signal_add(GLib.PRIORITY_DEFAULT, signal.SIGUSR1, basculer)
GLib.MainLoop().run()
