# Journal de la nuit (APslicer 2)

- 23 h 15 : dessins sur fond clair (visibles en thème sombre) ; 6 mauvaises photos retirées (pièce STL, écureuils, gros plans) et bloquées ; 22 photos de modèles proches reprises des slicers (OrcaSlicer, PrusaSlicer, SuperSlicer).
- 23 h 15 : cases à cocher « coché + survolé » à la couleur principale (plus de turquoise).
- 23 h 15 : Préparer façon PrusaSlicer : panneau à droite ; « Réglages d'impression » et « Filament et imprimante » deviennent des onglets en page entière (plus de fenêtre par-dessus).
- 23 h 15 : import : 24 noms de réglages PrusaSlicer de plus reconnus.
- 23 h 15 : 2e version de test (import, Modèles, Wi-Fi + câble) compilée avec succès ; 3e version (mise en page PrusaSlicer) en fabrication avec Linux pour les captures de contrôle.
- Bloqué : la recherche automatique de photos non libres sur le web a été refusée par une vérification de sécurité ; on reste sur les images des slicers libres, Wikimedia/Openverse et les accords des fabricants.

## 11/12 ~23h40 (Paris)
- Réglages rapides Prusa (Supports / Remplissage / Bordure) ajoutés en haut du panneau de droite (APslicerQuick.hpp).
- Connexion Creality : la liste « Type d'hôte » contient bien « Octo/Klipper » et « Moonraker (Klipper) » (bouton Wi-Fi à côté de l'imprimante). Rien de caché.
- Build rapide 48890037014 en cours (pages Prusa).

## 12/12 ~00h05 (Paris)
- Windows du run 48890037014 : réussi. Linux : dépendances refaites, l'appli se compile ; captures dès qu'elle est prête (vérification prévue à 00h31).
- Raccourcis : déjà réglables par l'utilisateur (Découper = Ctrl+R, modifiable dans la fenêtre des raccourcis). Rien à changer.

## 12/12 ~01h05 (Paris)
- Captures du run 48890037014 : panneau à droite OK, onglets « Print settings / Filaments / Printers » en haut OK. Problème vu : sous « Process » le panneau était vide → la liste des objets reste maintenant toujours affichée (comme Prusa).
- Captures : ajout des pages Réglages d'impression / Filaments / Imprimantes / Modèles.
- Nouvelle version de test lancée (réglages rapides, liste des objets, 3 images corrigées).

## 12/12 ~02h20 (Paris) — vérification complète demandée par Antho
- Code : aucun ajout APslicer en double (marqueurs comptés, comparaison avec OrcaSlicer d'origine) ; patchs rejouables (2e passage = 31 fichiers).
- Réglages : aucun réglage ni préférence APslicer en double ; traductions FR sans doublon, catalogue fr.po valide.
- Imprimantes : 1576 modèles, 0 doublon entre marques ; contrôle officiel des profils : 73 marques, 0 erreur, 0 avertissement.
- Compilation Windows + Linux du run 48902030377 : OK.
- Captures : panneau à droite avec réglages rapides et liste des objets OK ; page Réglages d'impression OK.
- Bug trouvé : pages Filaments et Imprimantes vides (aucune catégorie choisie) → corrigé (première catégorie affichée).
- Ajout : chaque version de test lance maintenant aussi les tests unitaires et la découpe de toutes les imprimantes.
- Run 48904864745 : Windows OK, Linux OK, tests unitaires OK, découpe 2315/2315 imprimantes OK.
- Captures : pages Filaments / Imprimantes toujours vides (catégorie choisie mais réglages pas construits : Orca ne les construit que si l'ancienne fenêtre est ouverte) → corrigé (la page affichée dans son onglet compte comme ouverte).
- Run 48907449033 : captures OK — pages Réglages d'impression, Filaments, Imprimantes remplies ; panneau Préparer OK.
- « Orca » encore visible (Agent d'impression) → affiché « APslicer » ; dernière phrase française qui citait OrcaSlicer traduite (forme plurielle).
- Run 48908931061 : Windows OK, Linux OK, tests unitaires OK, découpe 2315/2315 OK (une partie relancée : dépôt apt Microsoft en panne, rendu sans effet), captures OK (Agent d'impression = APslicer, couleur violette appliquée).
- Version de test vérifiée envoyée à Antho.

## 12/12 ~03h10 (Paris)
- Catégories des pages de réglages alignées à gauche (comme PrusaSlicer).
- Assistant de premier démarrage : déjà présent, avec recherche d'imprimante → coché.
- Captures run 48916862183 : catégories bien à gauche. Le trait orange restait sous la dernière catégorie → remplacé par une petite barre à gauche de la catégorie choisie.
- Run 48918108594 : tout vert (Windows, Linux, tests unitaires, découpe 2315/2315), captures OK : catégories à gauche avec barre de couleur, comme PrusaSlicer.

## 12/12 ~04h40 (Paris)
- Ligne de purge ajoutée aux 101 profils qui n'en avaient pas (surtout delta) : courte ligne à l'intérieur du plateau (corde à 80 % du rayon pour les delta), après la chauffe. Contrôle des profils : 0 erreur.
- Run 48925186983 : tout vert (Windows, Linux, tests unitaires, découpe 2315/2315). Les 101 lignes de purge contrôlées une par une : toutes à l'intérieur du plateau.

## 12/12 ~06h00 (Paris)
- Tailles de plateau vérifiées : MakerBot Replicator 2 = 285x153 (manuel MakerBot) ; Leapfrog Creatr HS 270x280 confirmé ; Printrbot Simple (bois) = 88x88 (taille sûre, le Simple Metal 150 a son profil) ; 3D Cloner DH Plus = 320x210 (taille sûre, pas de fiche trouvée).
- Bug trouvé : 14 G-codes de départ traçaient leur ligne de purge HORS du plateau (modèle copié d'une plus grande machine, ex. Creality CR-100, Geeetech E180, Printrbot Simple, Leapfrog Xeed Klipper) → ligne décalée ou raccourcie pour rester dedans. Contrôle : 0 extrusion hors plateau sur tous les profils.
- Run 48931752220 : tout vert (Windows, Linux, tests unitaires, découpe 2315/2315).

## 12/12 ~07h10 (Paris)
- Comparaison PrusaSlicer ↔ APslicer : sur 354 réglages Prusa, 131 n'existent pas sous le même nom. 23 de plus sont maintenant reconnus à l'import de profils Prusa (bordure, supports arborescents, tour de purge, détour, etc.). Les autres sont des infos internes à Prusa ou existent déjà sous une autre forme.
- Run 48937518256 : tout vert (Windows, Linux, tests unitaires, découpe 2315).

## 12/12 ~09h20 (Paris)
- Couleurs du texte et du fond au choix : Paramètres > Apparence, « Couleur du texte » et « Couleur du fond » (#RRGGBB, vide = couleurs d'origine), en mode clair et sombre.
- Run 48951640977 : tout vert (Windows, Linux, tests unitaires, découpe). Captures : texte bleu foncé et fond crème bien appliqués aux champs ; les panneaux gardaient leur blanc → la couleur du fond est maintenant posée aussi sur les panneaux, bandeaux et la liste des objets (run 48954791368 en cours).
- Run 48954791368 : tout vert (Windows, Linux, tests unitaires, découpe 2315/2315), captures OK (fond appliqué aux panneaux et à la liste des objets). Point final envoyé à Antho.

## 12/12 ~11h30 (Paris) — décision : APslicer 2 = version principale, Windows seulement
- Liste complète des demandes et état : apslicer/FONCTIONNALITES.md.
- Fenêtre de connexion : vrai champ « Deuxième adresse (câble ou Wi-Fi) » au lieu d'écrire « a;b ».

## 12/12 ~11h05 (Paris)
- Avec une couleur de texte choisie, le texte du bouton « Découper » devenait bleu sur violet → il reste blanc (seuls les textes simples et ceux posés exprès changent).
- Run 48957989329 : tout vert (Windows, Linux, tests unitaires, découpe). Captures 48960660466 OK : fond crème sur le panneau et la liste des objets, texte bleu foncé, bouton Découper lisible. Couleurs du texte et du fond cochées dans A_FAIRE.
- Run 48960646802 : tout vert (Windows, Linux, tests unitaires, découpe 2315/2315). Capture de la fenêtre de connexion : champ « Deuxième adresse (câble ou Wi-Fi) » visible.
- Brouillon « APslicer 2.0.0 (version de test) » mis à jour avec le run 48960646802 (un seul brouillon). Publication APslicer 2 : Windows seulement à partir de maintenant.

## 12/12 ~12h00 (Paris) — tous les points d'un coup
- Filaments : +269 depuis SpoolmanDB (base libre MIT), ajoutée aux sources ; contrôle des profils 0 erreur.
- Point 12 : message « réglages à vérifier » quand on choisit une imprimante qui n'a que le firmware ou une recherche web comme source.
- Choix de l'imprimante : catégories par marque (les imprimantes APslicer rangées dans la marque de leur fabricant, fusionnées avec le dossier de la même marque), « Toutes les marques », clic sur une marque = seulement ses imprimantes.
- Paramètres : « Le plateau prend la couleur du 1er filament ».
- Bug trouvé sur capture : la marque « Maker's Tool Works » (apostrophe) cassait la page de choix des imprimantes → apostrophe remplacée dans le nom de catégorie.
- Run 48969091686 : tout vert (Windows, Linux, tests unitaires, découpe 2315/2315), captures : choix de l'imprimante par marque OK. Brouillon mis à jour.

## 12/12 ~13h40 (Paris)
- Vrais plateaux d'origine : 348 imprimantes APslicer reçoivent le modèle 3D de leur plateau repris de Cura (LGPL), simplifié (131 fichiers, 26 Mo). Les modèles mal placés ou qui montrent toute la machine sont écartés (125). Ajouté à la chaîne de fabrication des profils.
- Plateaux à la forme de la machine : les 1 394 autres imprimantes ont une plaque aux bonnes dimensions (languette avant comme une plaque magnétique, disque pour les delta) et le nom de la marque écrit à l'avant (police libre, aucun logo).
- Run 48973225906 : tout vert (Windows, Linux, tests unitaires, découpe 2315/2315). Captures : plateau 3DTech (Cura) et plateau Anet (forme + nom) OK. Brouillon mis à jour.
- Pages web (accueil, assistant, etc.) : la couleur choisie remplace le turquoise d'origine (variables de couleur injectées par APslicer).
- Run 48975176165 : tout vert (Windows, Linux, tests unitaires, découpe 2315/2315). Brouillon mis à jour.
- « Mon imprimante est modifiée » : bouton crayon dans le panneau Imprimante ; extrudeur, firmware, palpeur, buse → réglages adaptés (rétraction, type d'extrudeur, G29 après G28, hauteurs de couche selon la buse) et enregistrés sous « … (modifiée) ».
- Run 48979237549 : tout vert (Windows, Linux, tests unitaires, découpe 2315/2315), capture de « Mon imprimante est modifiée » OK. Brouillon mis à jour.
- Après l'assistant : question « Ton imprimante est-elle modifiée ? » → ouvre la fenêtre des modifications.
- Accueil : icônes « Nouveau projet / Ouvrir » à la couleur choisie.
- Nouveau test automatique : import d'un vrai paquet PrusaSlicer (MK3 : impression + filament + imprimante) → chaque réglage produit doit exister dans APslicer et se relire ; les réglages clés (couche, remplissage, parois, températures, rétraction, buse, plateau) doivent être repris.
- Run 48981869469 : tout vert ; le nouveau test d'import PrusaSlicer passe (4 969 tests sur 4 969). Durées du cube de 20 mm (profil par défaut) : médiane 16 min, 90 % sous 20 min, les plus lents ≈ 25-26 min (CR-10 S4/S5, CR-5 Pro, Mini Delta). Prochaine étape : vitesses adaptées à chaque machine (CoreXY rapides plus vite) en restant dans les valeurs de leurs slicers d'origine.
- Profils « Rapide » (0.16 / 0.20 / 0.24) pour les CoreXY en buse 0,4 : parois 120-180 mm/s, accélérations 2 500-5 000 (sous les profils officiels des CoreXY rapides) ; profil par défaut de 200 imprimantes CoreXY. Contrôle des profils 0 erreur.
- Run 48985417608 vert : Windows/Linux OK, tests unitaires OK, découpe 2315/2315. Cube : CoreXY (200) 16,1 → 9,3 min (mini 8,8), K1 Max 16,6 → 10,4 ; autres inchangées (16,1). Brouillon mis à jour.
- Vérification complète 12/12 16h : « Orca » encore visible dans 3 textes (OrcaCloud, Orca Palette, orca Cloud en turc) → filtre du nom élargi. Import Cura : test automatique ajouté (vrai .curaprofile Ender-3), motif « tetrahedral » de Cura traduit en « cubic ».
- Run 48989437950 vert : tests 4970/4970 (dont import Prusa et Cura), découpe 2315/2315. Brouillon mis à jour. Doc « ce que je veux » : tableau « Où on en est » + demandes du 12/12 ajoutées, Linux passé en « plus tard ».
- Captures : « About Orca Slicer » encore dans le menu Aide → nom complet SLIC3R_APP_FULL_NAME = APslicer (titres, À propos, messages), visionneuse G-code, titre d'un message réseau, et nom affiché par Windows dans « Ouvrir avec ».
- Run 48995612729 vert : découpe 2315/2315 ; captures : menu « About APslicer », plus aucun « Orca » visible dans les textes captés. Brouillon mis à jour.
- Mise à jour toute seule : le robot du lundi (nouvelles imprimantes, filaments, OrcaSlicer) tourne aussi sur APslicer 2 ; chaque version de test réussie met à jour le brouillon automatiquement (publier.yml déclenché par la version rapide).
- Robot du lundi testé sur APslicer 2 : 1er essai, la fusion avec OrcaSlicer bloque (laissée de côté, avec avertissement) ; 2e : numpy manquant ; 3e : le robot a enregistré un fichier de test de 72 Mo et perdu 116 vrais plateaux Cura (versions d'outils différentes) → commit annulé (revert). Corrigé : mêmes versions d'outils, fichier de test hors du dépôt, garde-fou qui bloque si des imprimantes/filaments/plateaux disparaissent, lancement de la version de test sur le bon dépôt.
- Le robot a produit eSun/eSUN : sur Windows, les dossiers se confondent et un profil ne se charge plus (compilation Windows bloquée) → commit du robot annulé. Corrigé à la source : marques_filaments.py fusionne les marques écrites différemment (garde l'écriture d'OrcaSlicer : eSUN, SUNLU, Elegoo) ; le robot vérifie maintenant les noms en double pour Windows et le contrôle officiel de tous les profils avant d'enregistrer. Version déjà livrée : 8 marques en double (pas de fichier écrasé) → fusionnées aussi.
- Retours d'Antho (19h55) : logo APslicer dans l'assistant (logo.png/logo2.png des pages web), cloud d'Orca coupé d'office (mode hors ligne, panneau de connexion caché, page Mode furtif retirée de l'assistant), connexion : champs « Adresse IP Wi-Fi » et « Adresse IP câble (RJ45) » (choix gardé 30 s pour ne pas figer l'interface), « Mon imprimante est modifiée » en assistant à étapes (Retour/Suivant/Résumé) et dans le menu Aide.
- Couleurs : le champ « #RRGGBB » n'acceptait que des chiffres (validateur des Paramètres) → impossible de choisir une couleur. Remplacé par des pastilles à cliquer + « Autre… » (sélecteur de couleur) + « Par défaut », rangées dans Paramètres > Graphisme > Couleurs.
- Import Creality Print : ses réglages héritent d'un nom Creality Print (« 0.24mm Standard @Creality K1 Max 0.4 nozzle ») absent d'APslicer → « 0 configuration ». Maintenant rattachés au préréglage le plus proche compatible avec l'imprimante choisie (même couche, même buse), toutes les valeurs gardées. Test automatique avec le vrai fichier d'Antho (Creality Print 7.3).
- Bug d'affichage Windows (panneau de droite vide, textes qui disparaissent et reviennent au survol) : la page « Réglages d'impression » est le panneau de réglages d'Orca placé dans le carnet d'onglets ; Orca appelait Show() dessus en basculant Global/Objets → sous Windows la page cachée se dessinait par-dessus Préparer. Show() n'est plus appelé quand le panneau est une page du carnet. Onglet Modèles : clic sur un modèle = demande de nouvelle fenêtre ; sans Veto(), wx attendait une fenêtre et rien ne s'affichait → ouvert dans l'onglet.
- Bouton « Paramètres » écrit en toutes lettres dans la barre du haut ; couture « la plus proche » par défaut pour toutes les imprimantes APslicer ; variantes de filament qui ne tassent plus la page ; défilement recalculé à l'affichage des pages de réglages.
- Essai variantes de filament annulé (la colonne de gauche s'élargissait encore plus, vu sur capture). Captures : assistant à étapes OK, champs IP Wi-Fi / IP câble OK, bouton Paramètres OK.
- Robot : garde-fou déclenché (deux filaments Bambu ne différant que par une majuscule) → rien enregistré, comme prévu. marques_filaments.py retire aussi ces doublons (garde le nom d'OrcaSlicer).
- Robot du lundi testé de bout en bout sur APslicer 2 : sources → profils → garde-fous → compilation Windows/Linux → tests → découpe 2314/2314 (la D12 500 PRO Klipper a disparu des sources). Vert.
- Run 49032886948 vert (tests 4971, découpe 2314/2314), brouillon mis à jour. Reste : plantages (journaux d'Antho à récupérer), page Réglages d'impression (à préciser), barre d'outils combinée, lancement du lundi depuis main (modifier main refusé par une vérification de sécurité).
- Plantages d'Antho (22h12, 22h14) lus avec les symboles (nouvel outil apslicer_symboles.yml, poussé par apslicer/plantage.txt) : MainFrame (page Réglages d'impression) → Tab::OnActivate → Page::refresh → OG_CustomCtrl déjà détruit. Cause : les onglets d'un panneau dessinent dans la même zone ; quand l'un la vide, les autres gardaient des adresses de fenêtres détruites. Corrigé : ParamsPanel::clear_page fait oublier leurs fenêtres à tous les onglets de la zone ; et la page Réglages d'impression active toujours l'onglet global, après le changement de page.
- Réglages d'impression rangés comme PrusaSlicer : Couches et périmètres, Remplissage, Jupe et bordure, Supports, Vitesse, Multi-matériaux, Avancé, Options de sortie. Tous les groupes d'Orca (qui contiennent Bambu et Creality) déplacés, aucun ajouté ni retiré (vérifié : mêmes 411 lignes de réglages).
- Barre d'outils : Orca a déjà les outils de Bambu et Creality ; ajout de ceux de la barre de PrusaSlicer qui manquaient (Supprimer, Tout supprimer, Copier, Coller), icônes dessinées dans le même style, réglables dans la personnalisation de la barre.
- Retours du test du 12/12 au soir : fenêtres redimensionnables partout, recherche toujours affichée, bouton Appliquer dans les Paramètres, « 01 » à la couleur du filament, corbeille pour supprimer l'imprimante, liste des marques intégrée aussi dans « Ajouter/supprimer des imprimantes », 3MF d'une autre imprimante = pièces seulement (ton imprimante gardée), onglet Modèles (ZIP, boutons « Ouvrir dans … », MakerWorld dans le navigateur + import auto), tutoriel de connexion refait avec captures APslicer, mention « basé sur OrcaSlicer » dans À propos, barre d'outils + Cloner / Annuler / Rétablir.
- 13/12 : suppression d'imprimante en un clic (corbeille + ligne « Supprimer cette imprimante » dans la liste, imprimante du catalogue enlevée sans passer par l'assistant) ; onglet Modèles : téléchargements de la page pris en main par APslicer (WebView2), ZIP déballé (pièces seulement), liens « ouvrir dans un autre slicer » toujours ouverts dans APslicer, Creality Cloud ajouté.
- 13/12 midi : plantage des pages de réglages corrigé (zone vidée trop tôt lors d'un appel imbriqué), Parcourir/Tester pour l'adresse câble, astuce délai de connexion, assistant qui suit la taille de la fenêtre, corbeille plus grande, MakerWorld retiré, modèle re-téléchargeable plusieurs fois, fond autour du plateau réglable, barre Découper/Imprimer en bas.
- 13/12 après-midi : caméra Creality et barre du bas retirées (demande d'Antho), plus de liens vers le wiki d'Orca, couleurs appliquées partout tout de suite (cases à cocher, icônes, page d'accueil), texte lisible automatiquement selon le fond.
