#!/usr/bin/env python3
"""APslicer : le nom « Orca » ne doit apparaître nulle part dans l'interface.

Le texte affiché passe par les catalogues de traduction (localization/i18n/<langue>/*.po).
Pour chaque phrase qui parle d'Orca (OrcaSlicer, Orca Slicer, Orca Cloud…), on écrit une
traduction où le nom est remplacé ; en anglais, la « traduction » est la phrase anglaise
corrigée. Les msgid (phrases d'origine dans le code) ne changent pas : les traductions
existantes restent valides et la mise à jour depuis OrcaSlicer continue de marcher.

usage : traductions.py <racine du dépôt>      (appelé par rebrand.py)
"""
import glob, os, re, sys

import polib

# Du plus précis au plus général. « Orca Cloud » est le service en ligne d'OrcaSlicer :
# on l'appelle simplement « Cloud » plutôt que de le présenter comme un service APslicer.
REMPLACEMENTS = [
    (re.compile(r'(?<![A-Za-z])Orca[ -]?Slicer', re.I), 'APslicer'),   # aussi « OrcaSlicerrel », « OrcaSlicer가 »…
    (re.compile(r'(?<![A-Za-z])Orca ?Cloud'), 'Cloud'),
    (re.compile(r'(?<![A-Za-z])OrcaSliced'), 'APslicer'),
    (re.compile(r'(?<![A-Za-z])Orca YOLO'), 'YOLO'),
    # « Orca » seul, y compris collé à un suffixe ou à du chinois/japonais/coréen,
    # mais pas OrcaFilamentLibrary, OrcaArena, orca_xxx ou un nom de fichier.
    (re.compile(r'(?<![A-Za-z])Orca(?![-_ ]?(Filament|Arena)|_|\.\w)'), 'APslicer'),
]
# Ce qui doit rester tel quel : adresses, fichiers, identifiants techniques.
GARDER = re.compile(r'(https?://\S+|[\w.-]+\.(json|ini|exe|dll|3mf|zip|conf)\b|orca[-_][a-z_]+|\{[^}]*\}|%\S)')


def nettoie(texte):
    """Remplace le nom dans le texte, sans toucher aux adresses, fichiers et variables."""
    morceaux, pos, out = list(GARDER.finditer(texte)), 0, []
    for m in morceaux + [None]:
        fin = m.start() if m else len(texte)
        bout = texte[pos:fin]
        for motif, nouveau in REMPLACEMENTS:
            bout = motif.sub(nouveau, bout)
        out.append(bout)
        if m:
            out.append(m.group(0)); pos = m.end()
    return ''.join(out)


def traite(po_path, anglais):
    po = polib.pofile(po_path, wrapwidth=0)
    change = 0
    for e in po:
        if e.obsolete or 'Orca' not in (e.msgid + e.msgid_plural + e.msgstr + ''.join(e.msgstr_plural.values())):
            continue
        if e.msgid_plural:
            for i in list(e.msgstr_plural) or [0, 1]:
                src = e.msgstr_plural.get(i) or (e.msgid if i == 0 else e.msgid_plural)
                nouveau = nettoie(src)
                if nouveau != e.msgstr_plural.get(i):
                    e.msgstr_plural[i] = nouveau; change += 1
        else:
            # Phrase non traduite (ou anglais) : on part de l'anglais, sinon de la traduction.
            src = e.msgstr if (e.msgstr and not anglais) else e.msgid
            nouveau = nettoie(src)
            if nouveau != e.msgstr and (nouveau != e.msgid or e.msgstr):
                e.msgstr = nouveau; change += 1
        if 'fuzzy' in e.flags and change:
            pass  # une entrée floue reste floue : on ne la rend pas visible
    if change:
        po.save(po_path)
    return change


# Phrases ajoutées par APslicer (msgid anglais -> traduction française)
AJOUTS_FR = {
    'Plate colour (#RRGGBB)': 'Couleur du plateau (#RRGGBB)',
    'Colour of the print plate in the 3D view, for example #3A3A3A. Leave empty for the default colour.': "Couleur du plateau d'impression dans la vue 3D, par exemple #3A3A3A. Laisse vide pour la couleur d'origine.",
    'Show the plate name': 'Afficher le nom du plateau',
    'Show the name of each plate above it, with the button to rename it.': 'Affiche le nom de chaque plateau au-dessus de lui, avec le bouton pour le renommer.',
    'Preferences': 'Paramètres',
    'Open Preferences': 'Ouvrir les Paramètres',
    'Choose where to save the backup of your settings': 'Choisis où enregistrer la sauvegarde de tes réglages',
    'The backup could not be written in this folder.': "La sauvegarde n'a pas pu être écrite dans ce dossier.",
    'Back up my settings': 'Sauvegarder mes réglages',
    'Your settings are saved in:\n%1%': 'Tes réglages sont enregistrés ici :\n%1%',
    'Do you want to save a backup of your printers, filaments, profiles and settings before updating? If something goes wrong, you can restore them with File > Import > Restore my settings.':
        "Veux-tu sauvegarder tes imprimantes, filaments, profils et réglages avant la mise à jour ? En cas de problème, tu pourras tout remettre avec Fichier > Importer > Restaurer mes réglages.",
    'Back up': 'Sauvegarder',
    'Update without backup': 'Mettre à jour sans sauvegarde',
    'Choose a backup of your settings': 'Choisis une sauvegarde de tes réglages',
    'Your current printers, filaments, profiles and settings will be replaced by the backup. Continue?': 'Tes imprimantes, filaments, profils et réglages actuels vont être remplacés par la sauvegarde. Continuer ?',
    'Restore my settings': 'Restaurer mes réglages',
    'The backup could not be restored.': "La sauvegarde n'a pas pu être restaurée.",
    'Your settings are restored. APslicer will now close: start it again to use them.': 'Tes réglages sont restaurés. APslicer va se fermer : relance-le pour les utiliser.',
    'Restore printers, filaments, profiles and settings from a backup': 'Remettre les imprimantes, filaments, profils et réglages depuis une sauvegarde',
    'Save printers, filaments, profiles and settings in one file': 'Enregistrer les imprimantes, filaments, profils et réglages dans un seul fichier',
    'Split an object with floating parts': 'Séparer un objet aux parties flottantes',
    'Ask each time': 'Demander à chaque fois',
    'Keep the parts at their height': 'Garder les parties à leur hauteur',
    'Drop the parts on the plate': 'Poser les parties sur le plateau',
    'What to do when an object split to objects has parts above the plate.': 'Que faire quand un objet séparé en objets a des parties au-dessus du plateau.',
    'Main colour (#RRGGBB)': 'Couleur principale (#RRGGBB)',
    'Text colour (#RRGGBB)': 'Couleur du texte (#RRGGBB)',
    'Colour of the text in the windows and panels, for example #1E1E1E. Leave empty for the default colour.':
        "Couleur du texte dans les fenêtres et les panneaux, par exemple #1E1E1E. Laisse vide pour la couleur d'origine.",
    'Background colour (#RRGGBB)': 'Couleur du fond (#RRGGBB)',
    'Colour of the background of the windows and panels, for example #FAF7F2. Leave empty for the default colour.':
        "Couleur du fond des fenêtres et des panneaux, par exemple #FAF7F2. Laisse vide pour la couleur d'origine.",
    'Colour of the buttons, highlights and icons, for example #E8590C (orange), #7C3AED (purple) or #16A34A (green). Leave empty for the default colour.':
        'Couleur des boutons, des surlignages et des icônes, par exemple #E8590C (orange), #7C3AED (violet) ou #16A34A (vert). Laisse vide pour la couleur d\'origine.',
}


try:
    import os as _os, sys as _sys
    _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
    from patch_apslicer2 import FR as _FR2
    AJOUTS_FR.update(_FR2)
    from patch_couleurs import FR as _FR3
    AJOUTS_FR.update(_FR3)
    from patch_categories import FR as _FR4
    AJOUTS_FR.update(_FR4)
    from patch_outils import FR as _FR5
    AJOUTS_FR.update(_FR5)
    from patch_projets import FR as _FR6
    AJOUTS_FR.update(_FR6)
    from patch_ergonomie import FR as _FR7
    AJOUTS_FR.update(_FR7)
    from patch_connexion import FR as _FR8
    AJOUTS_FR.update(_FR8)
except ImportError:
    pass


# nouvelles phrases avec pluriel d'APslicer : msgid -> (msgid au pluriel, singulier, pluriel)
PLURIELS_NOUVEAUX = {
    '%1% setting came from another slicer: it was attached to the closest APslicer preset for your printer, all its values are kept.': (
        '%1% settings came from another slicer: they were attached to the closest APslicer preset for your printer, all their values are kept.',
        "%1% réglage venait d'un autre slicer : il a été rattaché au réglage APslicer le plus proche pour ton imprimante, toutes ses valeurs sont gardées.",
        "%1% réglages venaient d'un autre slicer : ils ont été rattachés au réglage APslicer le plus proche pour ton imprimante, toutes leurs valeurs sont gardées."),
}

# phrases avec pluriel (singulier, pluriel)
PLURIELS_FR = {
    'Object (%1%) has duplicated connectors. Some connectors may be missing in slicing result.\nPlease report to the OrcaSlicer team in which scenario this issue happened.\nThank you.': (
        "L'objet (%1%) a des connecteurs en double. Certains connecteurs peuvent manquer dans le résultat de la découpe.\nMerci de signaler à l'équipe APslicer dans quelle situation c'est arrivé.\nMerci.",
        "Les objets (%1%) ont des connecteurs en double. Certains connecteurs peuvent manquer dans le résultat de la découpe.\nMerci de signaler à l'équipe APslicer dans quelle situation c'est arrivé.\nMerci."),
}


def ajoute_fr(racine):
    po_path = os.path.join(racine, 'localization/i18n/fr/OrcaSlicer_fr.po')
    if not os.path.exists(po_path): return 0
    po = polib.pofile(po_path, wrapwidth=0)
    n = 0
    for msgid, msgstr in AJOUTS_FR.items():
        e = po.find(msgid)
        if e is None:
            po.append(polib.POEntry(msgid=msgid, msgstr=msgstr, tcomment='AI Translated')); n += 1
        elif e.msgstr != msgstr:
            e.msgstr = msgstr; n += 1
    for msgid, (sing, plur) in PLURIELS_FR.items():
        e = po.find(msgid)
        if e is not None and e.msgid_plural and e.msgstr_plural != {0: sing, 1: plur}:
            e.msgstr_plural = {0: sing, 1: plur}; n += 1
    for msgid, (pluriel, sing, plur) in PLURIELS_NOUVEAUX.items():
        e = po.find(msgid)
        if e is None:
            po.append(polib.POEntry(msgid=msgid, msgid_plural=pluriel, msgstr_plural={0: sing, 1: plur}, tcomment='AI Translated'))
            n += 1
    if n: po.save(po_path)
    return n


def main(racine):
    total = ajoute_fr(racine)
    for po_path in sorted(glob.glob(os.path.join(racine, 'localization/i18n/*/*.po'))):
        langue = os.path.basename(os.path.dirname(po_path))
        total += traite(po_path, anglais=(langue == 'en'))
    print(f'traductions : {total} phrase(s) sans le nom Orca')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '.')
