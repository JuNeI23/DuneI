import QtQuick
import QtQuick.Layouts
import "../Theme"
import "../Composants"

// Groupe — carte de réglages des pages de l'application Paramètres : la Carte D4 (surfaceRaised, radius.panel, sans
// contour, gardes de space.scale[0]) dont les Ligne s'empilent, au relief « Doux » que porte Carte dans Paramètres.
// Rôle : regroupe les réglages d'une page ou d'une fiche en une carte (PageEcran, PageNotifications, PageFilaire,
// PageVpn, GroupeProfils, FicheNouveau) ; n'ajoute à Carte que l'étirement dans une mise en page, si bien qu'aucune
// logique n'est dupliquée. À ne pas confondre avec GroupeClavier, l'arrêt de tabulation unique de contrôles voisins
// (D318) : Groupe n'a aucun rôle au clavier.
// Entrées : les Ligne (ou tout autre élément) déclarées comme enfants. Sortie : aucune.
// Erreurs : aucune. Dépendances : Carte (relief « Doux » hérité de dnRelief), QtQuick.Layouts.
Carte { Layout.fillWidth: true }
