"""Fond d'écran original de DuneI : une seule grande dune, calculée par Blender (L4-23).

Rôle : fabriquer fonds/dune.jpg. Blender n'est pas une dépendance de DuneI : l'image livrée est dans le dépôt, et ce
  script ne sert qu'à la recalculer ou à la retoucher.
Usage : blender -b -P fonds/dune.py -- <largeur> <échantillons> <sortie.png>   (image livrée : 3840 64)
Sortie : un PNG de 16 bits par canal, au format 16:10, et le détail non étalonné à côté, en EXR.
Erreurs : IndexError ou ValueError si un argument manque ou n'est pas un entier ; erreurs de Blender sur la sortie.
Dépendances : Blender 5.3 (bpy, mathutils, numpy), moteur Cycles sur le processeur.
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

# Arête de la dune telle qu'on la veut à l'écran : x et y de 0 à 1, y vers le bas. La retoucher, c'est redessiner le S.
CRETE = [(.46, 1.06), (.66, .78), (.70, .58), (.58, .42), (.43, .28), (.42, .14), (.56, -.06)]
CAMERA, CIBLE, FOCALE = (0, -80, 62), (0, 30, 5), 42  # mètres, et millimètres pour un capteur de 36 mm
HAUTEUR, AU_VENT, ABRI, ARRONDI = 21, 30, 36, 2.8      # mètres : hauteur, étendue de chaque versant, arrondi de l'arête
SOLEIL = ((-math.cos(math.radians(8)) * math.cos(math.radians(16)), math.cos(math.radians(8)) * math.sin(math.radians(16)),
           math.sin(math.radians(8))), 10, .9, (1, .93, .85))  # rasant, à 8° : direction, force, diamètre en degrés, couleur
APPOINT = ((.85, -.30, .42), .60, 12, (1, .96, .92))  # lumière faible et large, qui laisse deviner le versant à l'ombre
CIEL = .17                    # lumière ambiante
SABLE = (.41, .362, .315)     # couleur linéaire ; assez chaude pour que DuneI en extraie une teinte
RIDE, RIDE_HAUTEUR = .62, .014  # mètres
CLARTE = .100                 # luminance moyenne visée avant la courbe de rendu
BARRE = (.34, .42)            # part haute de l'image assombrie pour la barre, et lumière qui reste tout en haut


def crete(points, hauteur):
    """Arête au sol dont l'image passe par les points d'écran donnés.

    Entrées : points — liste (x, y) ; hauteur — altitude de l'arête, en mètres. Sortie : fonction profondeur -> écart
    latéral, spline cubique naturelle prolongée en ligne droite. Erreurs : LinAlgError si deux points ont la même
    profondeur. Dépendances : numpy, CAMERA, CIBLE, FOCALE.
    """
    c = np.array(CAMERA, float)
    avant = np.array(CIBLE, float) - c
    avant /= np.linalg.norm(avant)
    droite = np.cross(avant, (0, 0, 1))
    droite /= np.linalg.norm(droite)
    haut, sol = np.cross(droite, avant), []
    for x, y in points:
        d = avant + droite * (x - .5) * 36 / FOCALE + haut * (.5 - y) * 22.5 / FOCALE
        sol.append((c + d * (hauteur - c[2]) / d[2])[:2])
    v, w = np.array(sol).T
    n, pas = len(w), np.diff(w)
    a, b = np.eye(n), np.zeros(n)
    for i in range(1, n - 1):
        a[i, i - 1:i + 2] = pas[i - 1], 2 * (pas[i - 1] + pas[i]), pas[i]
        b[i] = 6 * ((v[i + 1] - v[i]) / pas[i] - (v[i] - v[i - 1]) / pas[i - 1])
    m = np.linalg.solve(a, b)

    def ecart(q):
        """Écart latéral à la profondeur q. Entrée : tableau. Sortie : tableau. Erreurs : aucune. Dépendances : v, w, m."""
        i = np.clip(np.searchsorted(w, q) - 1, 0, n - 2)
        e, k = np.clip(q, w[0], w[-1]), pas[i]
        u, p = e - w[i], (v[i + 1] - v[i]) / k - k * (2 * m[i] + m[i + 1]) / 6
        return v[i] + u * (p + u * (m[i] / 2 + u * (m[i + 1] - m[i]) / (6 * k))) + (q - e) * (p + u * (m[i] + u * (m[i + 1] - m[i]) / (2 * k)))

    return ecart


def sable():
    """Matière du sable : mate, teinte irrégulière, grain fin et rides du vent.

    Entrées : aucune ; lit les attributs « onde » et « force » du maillage. Sortie : la matière. Erreurs : aucune.
    Dépendances : bpy, SABLE, RIDE, RIDE_HAUTEUR.
    """
    matiere = bpy.data.materials.new("sable")
    noeuds, liens = matiere.node_tree.nodes, matiere.node_tree.links
    noeuds.clear()
    sortie, surface = noeuds.new("ShaderNodeOutputMaterial"), noeuds.new("ShaderNodeBsdfPrincipled")
    liens.new(surface.outputs[0], sortie.inputs["Surface"])
    surface.inputs["Roughness"].default_value = .95
    surface.inputs["Specular IOR Level"].default_value = .12
    position = noeuds.new("ShaderNodeNewGeometry").outputs["Position"]

    def bruit(echelle, detail):
        """Bruit dans l'espace. Entrées : échelle, détail. Sortie : prise de 0 à 1. Erreurs : aucune. Dépendances : noeuds."""
        n = noeuds.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = echelle, detail
        liens.new(position, n.inputs["Vector"])
        return n.outputs[0]

    def calcul(operation, *valeurs):
        """Nœud de calcul. Entrées : opération, nombres ou prises. Sortie : prise. Erreurs : TypeError si l'opération est inconnue. Dépendances : noeuds."""
        n = noeuds.new("ShaderNodeMath")
        n.operation = operation
        for k, valeur in enumerate(valeurs):
            if isinstance(valeur, (int, float)):
                n.inputs[k].default_value = valeur
            else:
                liens.new(valeur, n.inputs[k])
        return n.outputs[0]

    def attribut(nom):
        """Attribut du maillage. Entrée : nom. Sortie : prise. Erreurs : aucune. Dépendances : noeuds."""
        n = noeuds.new("ShaderNodeAttribute")
        n.attribute_name = nom
        return n.outputs["Fac"]

    irregularite = calcul("ADD", calcul("MULTIPLY", bruit(.11, 2), 26), calcul("MULTIPLY", bruit(.7, 2), 3.2))
    phase = calcul("ADD", calcul("MULTIPLY", attribut("onde"), 2 * math.pi / RIDE), irregularite)
    force = calcul("MULTIPLY", attribut("force"), calcul("ADD", calcul("MULTIPLY", bruit(.09, 2), 1.3), -.15))
    normale = None
    for relief, hauteur in ((calcul("MULTIPLY", calcul("SINE", phase), force), RIDE_HAUTEUR), (bruit(22, 4), .006)):
        bosse = noeuds.new("ShaderNodeBump")
        bosse.inputs["Distance"].default_value = hauteur
        liens.new(relief, bosse.inputs["Height"])
        if normale:
            liens.new(normale, bosse.inputs["Normal"])
        normale = bosse.outputs[0]
    liens.new(normale, surface.inputs["Normal"])
    rampe = noeuds.new("ShaderNodeValToRGB")
    liens.new(bruit(.06, 6), rampe.inputs[0])
    for element, place, facteur in zip(rampe.color_ramp.elements, (.3, .7), (.86, 1.1)):
        element.position, element.color = place, (*[c * facteur for c in SABLE], 1)
    liens.new(rampe.outputs[0], surface.inputs["Base Color"])
    return matiere


def dune(n=1500):
    """Maillage de la dune : crête arrondie, versant au vent doux, versant à l'abri, et rien autour.

    Entrée : n — points par côté. Sortie : aucune, l'objet rejoint la scène. Erreurs : aucune.
    Dépendances : bpy, numpy, crete, sable, HAUTEUR, AU_VENT, ABRI, ARRONDI, CRETE.
    """
    w, v = np.meshgrid(np.linspace(-90, 360, n), np.linspace(-190, 230, n), indexing="ij")
    arete = crete(CRETE, HAUTEUR)(w[:, 0])[:, None]
    d = (v - arete) / np.sqrt(1 + np.gradient(arete[:, 0], w[:, 0])[:, None] ** 2)
    cote = .5 + .5 * np.tanh(d / ARRONDI)
    etendue = AU_VENT * (1 - cote) + ABRI * cote
    z = (HAUTEUR * (1 + .10 * np.sin(w / 47 + 1)) * np.exp(-(np.sqrt(d * d + ARRONDI ** 2) - ARRONDI) / etendue)
         + .45 * np.sin(w / 41 + v / 53) + .15 * np.sin(v / 29 - w / 57))
    a, b = np.meshgrid(np.arange(n - 1), np.arange(n - 1), indexing="ij")
    faces = np.stack([a * n + b, (a + 1) * n + b, (a + 1) * n + b + 1, a * n + b + 1], -1).reshape(-1, 4)
    maillage = bpy.data.meshes.new("dune")
    maillage.from_pydata(np.stack([v, w, z], -1).reshape(-1, 3).tolist(), [], faces.tolist())
    maillage.polygons.foreach_set("use_smooth", [True] * len(faces))
    maillage.materials.append(sable())
    # Les rides suivent l'arête, un peu de biais, et s'atténuent sur le versant à l'abri.
    for nom, valeurs in (("onde", d + .22 * w + .9 * np.sin(w / 17)), ("force", np.clip(.5 - d / (1.6 * ARRONDI), .60, 1))):
        maillage.attributes.new(nom, "FLOAT", "POINT").data.foreach_set("value", valeurs.ravel().astype(np.float32))
    maillage.update()
    bpy.context.collection.objects.link(bpy.data.objects.new("dune", maillage))


def lumiere(direction, force, diametre, couleur):
    """Lumière lointaine. Entrées : direction d'où elle vient, force, diamètre apparent en degrés, couleur linéaire.
    Sortie : aucune. Erreurs : aucune. Dépendances : bpy, mathutils."""
    lampe = bpy.data.lights.new("lumiere", "SUN")
    lampe.energy, lampe.angle, lampe.color = force, math.radians(diametre), couleur
    objet = bpy.data.objects.new("lumiere", lampe)
    objet.rotation_euler = Vector(direction).to_track_quat("Z", "Y").to_euler()
    bpy.context.collection.objects.link(objet)


def scene():
    """Scène complète, à partir d'un fichier vide. Entrées : aucune. Sortie : la scène, caméra et ciel compris.
    Erreurs : aucune. Dépendances : bpy, dune, lumiere, CAMERA, CIBLE, FOCALE, CIEL."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    dune()
    lumiere(*SOLEIL)
    lumiere(*APPOINT)
    sc.world = bpy.data.worlds.new("ciel")
    fond = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
    fond.inputs[0].default_value, fond.inputs[1].default_value = (1, .95, .90, 1), CIEL
    camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    camera.data.lens, camera.data.clip_end, camera.location = FOCALE, 5000, CAMERA
    camera.rotation_euler = (Vector(CIBLE) - Vector(CAMERA)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.collection.objects.link(camera)
    sc.camera = camera
    return sc


def main(largeur, echantillons, sortie):
    """Calcule puis étalonne l'image.

    Entrées : largeur en pixels ; échantillons par pixel ; sortie — chemin du PNG. Sortie : aucune, fichiers écrits.
    Erreurs : RuntimeError de Blender si l'écriture échoue. Dépendances : bpy, numpy, scene, CLARTE, BARRE.
    """
    sc, rendu = scene(), sortie.with_suffix(".exr")
    sc.render.engine = "CYCLES"
    c = sc.cycles
    c.device, c.samples, c.use_adaptive_sampling, c.adaptive_threshold = "CPU", echantillons, True, .03
    c.use_denoising, c.denoiser = True, "OPENIMAGEDENOISE"
    c.max_bounces, c.diffuse_bounces, c.sample_clamp_indirect = 6, 4, 6
    hauteur = largeur * 10 // 16
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = largeur, hauteur, 100
    sc.render.image_settings.file_format, sc.render.image_settings.color_depth = "OPEN_EXR", "16"
    sc.render.filepath = str(rendu)
    bpy.ops.render.render(write_still=True)

    image = bpy.data.images.load(str(rendu))
    pixels = np.array(image.pixels[:], np.float32).reshape(hauteur, largeur, 4)
    luminance = pixels[..., :3] @ np.array([.2126, .7152, .0722], np.float32)
    exposition = math.log2(CLARTE / float(np.exp(np.log(np.maximum(luminance, 1e-4)).mean())))
    # Haut assombri en douceur : le texte blanc de la barre se lit sur le sable comme sur l'ombre.
    y = np.clip(np.linspace(1, 0, hauteur) / BARRE[0], 0, 1)
    pixels[..., :3] *= (BARRE[1] + (1 - BARRE[1]) * y * y * (3 - 2 * y))[:, None, None]
    image.pixels.foreach_set(pixels.ravel())
    image.update()
    sc.view_settings.view_transform, sc.view_settings.look = "AgX", "AgX - Very High Contrast"
    sc.view_settings.exposure = exposition
    reglages = sc.render.image_settings
    reglages.file_format, reglages.color_mode, reglages.color_depth = "PNG", "RGB", "16"
    image.save_render(str(sortie), scene=sc)


if __name__ == "__main__":
    arguments = sys.argv[sys.argv.index("--") + 1:]
    main(int(arguments[0]), int(arguments[1]), Path(arguments[2]).resolve())
