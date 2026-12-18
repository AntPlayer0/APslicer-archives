## APslicer 3.1.0 (version de test)

**Nouveau : « Mes imprimantes »** — si tu as plusieurs imprimantes reliées au réseau, l'onglet **Appareil** les montre toutes en cartes (avec l'aperçu caméra des imprimantes Klipper / OctoPrint). Un clic ouvre les contrôles et la caméra de l'imprimante choisie ; **« ← Toutes mes imprimantes »** ramène au panneau. L'imprimante du plateau ne change pas.

**Nouveau : téléchargements de l'onglet Modèles** — après un téléchargement (Printables, Thingiverse, Cults3D, Creality Cloud), une petite fenêtre propose **« Ouvrir dans APslicer »**, **« Enregistrer sur mon PC »** ou **« Les deux »**. Coche « Retenir mon choix » pour ne plus la voir ; le choix se change en haut de l'onglet Modèles (« Après un téléchargement »).

**Nouveau : « Mon imprimante est modifiée » plus complet** — de nouvelles questions : tête (hotend), macros de démarrage Klipper, châssis et mouvements (rails linéaires, châssis renforcé comme Anet A8 → AM8). Chaque question a un choix **« Autre »** avec une case pour écrire la référence exacte, et un dernier écran pour tes notes. Les vitesses ne sont jamais augmentées toutes seules : tout est noté dans les notes de l'imprimante.

**Klipper sans macro PRINT_START** — si ton printer.cfg n'a pas les macros PRINT_START / PRINT_END (l'impression ne démarrait pas), choisis « Je ne sais pas / pas de macros » : APslicer met un démarrage et une fin universels qui marchent sur toutes les Klipper. Ou donne le nom de ta macro (ex. START_PRINT).

**Supports faciles à enlever pour toutes les imprimantes** — les supports en arbres validés sur la K1 Max (posés seulement sur le plateau, 0,8 mm d'écart sur les côtés, 2 couches d'interface) sont maintenant les supports de toutes les marques. Seule leur forme change, les vitesses restent celles de chaque imprimante.

**À propos d'APslicer** — liens vers Discord, YouTube, Twitch, TikTok, Instagram et GitHub.

---

## APslicer 3.0.0

APslicer est un logiciel gratuit et libre qui transforme tes modèles 3D (STL, 3MF, OBJ, STEP…) en fichier d'impression (G-code), pour toutes les imprimantes 3D FDM. Il est basé sur OrcaSlicer.

### Nouveau dans la 3.0.0

**Démarrage et imprimantes**
- **Assistant de démarrage refait** : les marques dans une liste à gauche, ton imprimante en image, tes filaments, puis « Ton imprimante est-elle modifiée ? » (extrudeur, micrologiciel, capteur de nivellement, diamètre de buse), avec Retour et Suivant. La fenêtre s'agrandit et la page suit.
- **Plus de 2 500 imprimantes et 5 000 filaments**, testés : chaque version découpe un modèle sur chaque imprimante (2 314 sur 2 314 réussies).
- **Couture « la plus proche »** pour toutes les marques, pour une couture plus discrète.
- **Supprimer une imprimante en un clic** : corbeille à côté de l'imprimante, ou « Supprimer cette imprimante » dans sa liste.
- **Ton imprimante reste la tienne** : un 3MF fait pour une autre imprimante (Bambu Lab, Prusa…) n'apporte que les pièces ; tes réglages ne changent pas.
- **Import de réglages** : PrusaSlicer, Cura, Creality Print et Bambu Studio (fichiers et ZIP), rattachés au réglage le plus proche.

**Préparer et découper**
- **Barre d'outils complète** : les outils d'OrcaSlicer, Bambu Studio, Creality Print et PrusaSlicer réunis (supprimer, tout supprimer, copier, coller, cloner, annuler, rétablir…).
- **Réglages rangés comme dans PrusaSlicer** : Couches et périmètres, Remplissage, Jupe et bordure, Supports, Vitesse, Multi-matériaux, Avancé, Options de sortie.
- **Recherche des réglages toujours visible**.
- Le numéro du plateau prend **la couleur du filament**.

**Modèles**
- **Onglet Modèles** : Printables, Thingiverse, Cults3D, Creality Cloud. « Télécharger » pose le modèle directement sur ton plateau, autant de fois que tu veux ; les ZIP sont déballés ; les boutons « Ouvrir dans PrusaSlicer / Bambu Studio / Creality Print » ouvrent le modèle dans APslicer.

**Imprimante connectée**
- **Caméra en direct des Creality K1 / K2** dans l'onglet Appareil, avec les contrôles de l'imprimante à côté.
- **Wi-Fi et câble (RJ45)** : deux adresses, chacune avec « Parcourir » et « Tester » ; APslicer utilise celle qui répond.
- Tutoriel de connexion en images.

**Apparence et confort**
- **Tes couleurs** : couleur principale, texte, fond, plateau et fond autour du plateau ; appliquées tout de suite, partout (cases à cocher, icônes, page d'accueil). Le texte reste lisible tout seul sur un fond sombre.
- **Toutes les fenêtres se redimensionnent**. Bouton **Appliquer** dans les Paramètres.
- **Aucun cloud, aucun compte** : APslicer fonctionne hors ligne. Plus de liens vers des sites extérieurs dans les réglages.
- Plusieurs plantages corrigés.

### Quel fichier télécharger ?
- **Windows** : `APslicer_3.0.0_Windows_x64_portable.zip` (sans installation : décompresse puis lance `APslicer.exe`) ou `APslicer_3.0.0_Windows_x64.zip` (à installer).
- **Linux** : le fichier `Linux` (AppImage).

Signale un bug ou une imprimante manquante dans Aide > Faire évoluer APslicer.
