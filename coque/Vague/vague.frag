// vague.frag — onde à crête lumineuse de la transition jour/nuit (L2-86).
// Rôle : peint l'image figée de l'écran, prise avant la bascule du thème, et l'efface derrière un front circulaire
//        parti du glyphe jour/nuit. Le calque est posé au-dessus de l'écran réel : derrière le front, l'alpha tombe à
//        zéro et l'écran, déjà basculé, paraît net, sans déformation (rendu « réel » de la maquette vague-v2). Sous la
//        crête, l'image figée se soulève vers l'origine, et une frange à l'accent du thème d'arrivée s'ajoute des deux
//        côtés du front.
//        Pendant le chargement, la même crête forme un anneau autour du glyphe sans rien révéler (revele = 0).
// Entrées : qt_TexCoord0, coordonnées de texture du sommet intégré de ShaderEffect ; bloc buf : qt_Matrix et
//           qt_Opacity (imposés par ShaderEffect, en tête), rayon (rayon courant du front, pixels réels ; très
//           négatif pour l'image entière), amplitude (éclat de la crête, 0 à 1), revele (1 : l'écran paraît derrière
//           le front ; 0 : rien n'est révélé), origine et taille (pixels réels de la capture), crete (demi-largeur de
//           la crête), deplacement (soulèvement au sommet), adoucissement (demi-largeur du fondu de part et d'autre du
//           front), frange (intensité de la frange), accent (couleur prémultipliée) ; fige, l'image figée de l'écran.
// Sortie : fragColor, couleur prémultipliée par l'alpha (convention Qt Quick) et par qt_Opacity.
// Erreurs : aucune à l'exécution ; une erreur de syntaxe fait échouer make shaders.
// Dépendances : qsb (qt6-shadertools), qui compile ce fichier en generated/vague.frag.qsb ; CalqueVague.qml, qui
//               remplit les uniformes depuis EtatVague et Theme.motion.vague.
#version 440

layout(location = 0) in vec2 qt_TexCoord0;
layout(location = 0) out vec4 fragColor;

layout(std140, binding = 0) uniform buf {
    mat4 qt_Matrix;
    float qt_Opacity;
    float rayon;
    float amplitude;
    float revele;
    vec2 origine;
    vec2 taille;
    float crete;
    float deplacement;
    float adoucissement;
    float frange;
    vec4 accent;
};

layout(binding = 1) uniform sampler2D fige;

void main() {
    vec2 p = qt_TexCoord0 * taille;
    vec2 v = p - origine;
    float w = length(v) - rayon;                                    // distance au front, positive devant lui
    float c = exp(-(w / crete) * (w / crete)) * amplitude;          // profil gaussien de la crête
    vec2 q = p - normalize(v + vec2(1e-4)) * c * deplacement;       // l'image figée se soulève vers l'origine
    float a = mix(1.0, smoothstep(-adoucissement, adoucissement, w), revele);  // part de l'image figée visible
    float f = c * frange;
    vec4 image = texture(fige, q / taille);
    fragColor = vec4(image.rgb * a + accent.rgb * f, max(a, f)) * qt_Opacity;
}
