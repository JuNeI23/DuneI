import QtQuick
import "../Composants"
import "lanceur.js" as Logique

// MemoireLanceur — relevé d'usage du lanceur (L2-16), dans lanceur.json.
// Rôle : une MemoireUsage qui ne retient que les résultats qui durent (Logique.duree écarte les fenêtres), pour
// classer l'accueil (applications fréquentes) et les résultats.
// Entrées : noter(cle). Sorties : usage, objet {clé: {n, dernier}}. Erreurs : aucune.
// Dépendances : Composants (MemoireUsage), lanceur.js (duree).
MemoireUsage {
    nom: "lanceur.json"
    garder: Logique.duree
}
