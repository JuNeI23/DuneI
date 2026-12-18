"""Suite de tests de DuneI.

Les coques d'essai lancées par les tests doivent tourner comme la vraie coque, sans le thème de plateforme KDE que la
session pose pour les applications Qt (L2-49) : sa palette déteindrait sur les couleurs qu'elles mesurent. Le paquet
retire donc la variable, comme dunei-coque.service, avant qu'aucun test ne lance qs.
"""

import os

os.environ.pop("QT_QPA_PLATFORMTHEME", None)
