"""APslicer 2 : catégories des réglages d'impression rangées comme dans PrusaSlicer
(Couches et périmètres, Remplissage, Jupe et bordure, Supports, Vitesse, Multimatériau, Avancé, Options de sortie),
avec TOUS les réglages d'OrcaSlicer (qui contiennent ceux de Bambu Studio et de Creality Print), sans doublon.
Les groupes de réglages sont simplement déplacés d'une page à l'autre : aucun réglage n'est ajouté ni retiré."""
import re

MARQUE = '// APslicer : catégories façon PrusaSlicer'

# nouvelle page -> (icône, groupes dans l'ordre). Chaque groupe d'Orca apparaît une seule fois.
PAGES = [
    ('Layers and perimeters', 'custom-gcode_quality',
     ['Layer height', 'Walls', 'Top/bottom shells', 'Seam', 'Wall generator', 'Walls and surfaces', 'Overhangs']),
    ('Infill', 'custom-gcode_strength', ['Infill', 'Bridging', 'Ironing', 'Advanced@Strength']),
    ('Skirt and brim', 'custom-gcode_other', ['Skirt', 'Brim']),
    ('Support', 'custom-gcode_support',
     ['Support', 'Raft', 'Filament for Supports', 'Support ironing', 'Advanced@Support', 'Tree supports']),
    ('Speed', 'custom-gcode_speed',
     ['Speed definition', 'First layer speed', 'Other layers speed', 'Overhang speed', 'Travel speed', 'Acceleration',
      'Junction Deviation', 'Jerk(XY)', 'Advanced@Speed']),
    ('Multimaterial', 'custom-gcode_multi_material',
     ['Prime tower', 'Filament for Features', 'Ooze prevention', 'Flush options', 'Advanced@Multimaterial']),
    ('Advanced', 'custom-gcode_other', ['Line width', 'Precision', 'Z contouring', 'Special mode', 'Fuzzy skin']),
    ('Output options', 'custom-gcode_other',
     ['G-code output', 'Change extrusion role G-code', 'Post-processing Scripts', 'Slicing Pipeline Plugin',
      'Plugin Configuration', 'Notes']),
]

FR = {
    'Layers and perimeters': 'Couches et périmètres',
    'Skirt and brim': 'Jupe et bordure',
    'Output options': 'Options de sortie',
}

RX_PAGE = re.compile(r'^    (?:auto )?page = add_options_page\(L\("([^"]+)"\)')
RX_GROUPE = re.compile(r'^        (?:auto )?optgroup = page->new_optgroup\(L\("([^"]+)"\)')


def reorganiser(texte):
    if MARQUE in texte:
        return texte
    debut = texte.index('void TabPrint::build()\n{\n')
    corps_debut = texte.index('    auto page = add_options_page(L("Quality")', debut)
    fin_corps = texte.index('    // Orca: hide the dependencies tab for process for now.', corps_debut)
    lignes = texte[corps_debut:fin_corps].splitlines(keepends=True)

    blocs = {}       # « Titre » ou « Titre@Page » -> lignes du groupe
    page = None
    cle = None
    for l in lignes:
        mp = RX_PAGE.match(l)
        if mp:
            page = mp.group(1); cle = None
            continue
        mg = RX_GROUPE.match(l)
        if mg:
            cle = mg.group(1)
            if cle == 'Advanced' or cle in blocs:
                cle = f'{cle}@{page}'
            blocs[cle] = [l.replace('auto optgroup = ', 'optgroup = ')]
            continue
        if cle is None:
            if l.strip() and not l.strip().startswith('//'):
                raise ValueError('ligne hors groupe : ' + l)
            continue
        blocs[cle].append(l)

    voulus = [g for _, _, gs in PAGES for g in gs]
    manquants = set(blocs) - set(voulus)
    absents = set(voulus) - set(blocs)
    if manquants or absents:
        raise ValueError(f'groupes non rangés : {sorted(manquants)} ; groupes introuvables : {sorted(absents)}')

    sortie = ['    ' + MARQUE + ' : mêmes réglages, rangés autrement\n',
              '    PageShp page;\n', '    ConfigOptionsGroupShp optgroup;\n']
    for titre, icone, groupes in PAGES:
        sortie.append(f'    page = add_options_page(L("{titre}"), "{icone}");\n')
        for g in groupes:
            sortie.extend(blocs[g])
    nouveau = ''.join(sortie)
    # « option » est déclarée dans un groupe et réutilisée dans d'autres : on la déclare une fois, au début
    nouveau = nouveau.replace('        Option option = optgroup->get_option(', '        option = optgroup->get_option(', 1)
    nouveau = nouveau.replace('    ConfigOptionsGroupShp optgroup;\n',
                              '    ConfigOptionsGroupShp optgroup;\n    Option option = Option(ConfigOptionDef(), "");\n', 1)
    return texte[:corps_debut] + nouveau + texte[fin_corps:]


def appliquer(patch):
    patch('src/slic3r/GUI/Tab.cpp', [
        (re.compile(r'\A[\s\S]*\Z'), lambda m: reorganiser(m.group(0))),
        # les réglages par couche cherchent « Mode spécial » dans la page qui le contient maintenant
        ('        return p->title() == L("Others");\n    });\n    if (others_page_it == m_pages.end())',
         '        return p->title() == L("Advanced"); // APslicer : « Mode spécial » est dans la page Avancé\n    });\n    if (others_page_it == m_pages.end())'),
    ])
