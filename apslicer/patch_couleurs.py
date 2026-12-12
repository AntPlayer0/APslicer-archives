"""APslicer 2 : choix des couleurs dans les Paramètres.
Des pastilles à cliquer (plus « Autre… » et « Par défaut ») au lieu d'un champ qui n'acceptait que des chiffres,
et toutes les couleurs rangées dans Paramètres > Graphisme > Couleurs."""
import re

FR = {
    'Main colour': 'Couleur principale',
    'Plate colour': 'Couleur du plateau',
    'Text colour': 'Couleur du texte',
    'Background colour': 'Couleur du fond',
    'Colours': 'Couleurs',
    'Other…': 'Autre…',
    'Cream': 'Crème',
    'Light grey': 'Gris clair',
    'Dark grey': 'Gris foncé',
    'Brown': 'Marron',
    'Teal': 'Turquoise',
    'Pink': 'Rose',
}

ANCIEN = '''    if (p.key == "apslicer_text_color" || p.key == "apslicer_bg_color") // APslicer texte et fond
        return create_item_input(label, "", tooltip, p.key, [](wxString) {});
    if (p.key == "apslicer_plate_color") // APslicer plateau
        return create_item_input(label, "", tooltip, p.key, [](wxString) {});
    if (p.key == "apslicer_accent") // APslicer couleur
        return create_item_input(label, "", tooltip, p.key, [](wxString) {});
'''
NOUVEAU = '''    if (p.key == "apslicer_text_color" || p.key == "apslicer_bg_color" || p.key == "apslicer_plate_color" || p.key == "apslicer_accent") {
        wxBoxSizer* row = create_item_label(label, tooltip); // APslicer couleurs : pastilles à cliquer
        apslicer_colour_picker(m_parent, row, p.key);
        return row;
    }
'''


def couleurs_dans_graphisme(t):
    if 'L("Colours")' in t:
        return t
    a = t.index('    // APslicer couleur : couleur principale de l interface')
    fin = '{L("The plate in the 3D view takes the colour of the first filament. Useful with multicolour printers.")});\n'
    b = t.index(fin, a) + len(fin)
    bloc = t[a:b]
    t = t[:a] + t[b:]
    g = t.index('    t.section(kGraphics, L("General"));')
    return t[:g] + '    t.section(kGraphics, L("Colours")); // APslicer : toutes les couleurs au même endroit\n' + bloc + '\n' + t[g:]


def appliquer(patch):
    patch('src/slic3r/GUI/Preferences.cpp', [
        (re.compile(r'\A(?![\s\S]*#include "APslicerColours\.hpp")([\s\S]*?#include "Preferences\.hpp"\n)'), r'\1#include "APslicerColours.hpp"\n'),
        (ANCIEN, NOUVEAU),
    ])
    patch('src/slic3r/GUI/Operations/PreferenceOps.cpp', [
        ('L("Main colour (#RRGGBB)")', 'L("Main colour")'),
        ('L("Plate colour (#RRGGBB)")', 'L("Plate colour")'),
        ('L("Text colour (#RRGGBB)")', 'L("Text colour")'),
        ('L("Background colour (#RRGGBB)")', 'L("Background colour")'),
        (re.compile(r'\A[\s\S]*\Z'), lambda m: couleurs_dans_graphisme(m.group(0))),
    ])
