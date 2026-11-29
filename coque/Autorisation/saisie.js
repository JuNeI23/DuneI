// saisie.js — première saisie d'un nouveau mot de passe du trousseau, en attente de sa confirmation (L2-25).
// Rôle : importé sans « .pragma library » par FluxTrousseau, ce fichier a une copie par flux ; sa variable n'est
// atteinte par aucune propriété QML : ni l'IPC, ni le journal, ni un JSON.stringify du flux ne la lisent.
// Entrées et sorties : voir chaque fonction. Erreurs : aucune. Dépendances : aucune.
var premiere = null

// garder — retient la première saisie. Entrée : texte. Sortie : aucune. Erreurs : aucune.
function garder(texte) { premiere = texte }

// gardee — une première saisie attend-elle sa confirmation ? Entrées : aucune. Sortie : booléen. Erreurs : aucune.
function gardee() { return premiere !== null }

// egale — la seconde saisie confirme-t-elle la première ? Entrée : texte. Sortie : booléen. Erreurs : aucune.
function egale(texte) { return premiere === texte }

// oublier — efface la première saisie. Entrées : aucune. Sortie : aucune. Erreurs : aucune.
function oublier() { premiere = null }
