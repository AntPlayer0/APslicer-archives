"""APslicer 2 : barre d'outils au-dessus du plateau réunissant les outils des autres slicers, sans doublon.
OrcaSlicer a déjà ceux de Bambu Studio et de Creality Print (ajouter, plateau, orienter, ranger, instances, séparer,
hauteur de couche variable, couper, booléen, peinture des supports / de la couture / des couleurs / du fuzzy skin,
texte, SVG, mesure, assemblage, simplifier, oreilles de bordure). PrusaSlicer a en plus, dans sa barre : Supprimer,
Tout supprimer, Copier et Coller. On les ajoute (ils existent déjà dans le logiciel, en raccourcis et menus)."""
import re

FR = {'Delete all': 'Tout supprimer'}

ITEMS = '''
    // APslicer : outils de la barre de PrusaSlicer (déjà dans les menus et raccourcis d'APslicer)
    for (const auto& [nom, icone, bulle, evenement] : std::vector<std::tuple<const char*, const char*, const char*, wxEventType>>{
             {"delete", "aps_delete", L("Delete"), EVT_GLTOOLBAR_DELETE},
             {"deleteall", "aps_delete_all", L("Delete all"), EVT_GLTOOLBAR_DELETE_ALL},
             {"copy", "aps_copy", L("Copy"), EVT_GLTOOLBAR_COPY},
             {"paste", "aps_paste", L("Paste"), EVT_GLTOOLBAR_PASTE}}) {
        item.name          = nom;
        item.icon_filename = std::string(icone) + (m_is_dark ? "_dark.svg" : ".svg");
        item.tooltip       = _u8L(bulle);
        item.sprite_id++;
        item.left.toggable        = false;
        item.left.render_callback = nullptr;
        const wxEventType ev      = evenement;
        item.left.action_callback = [this, ev]() { if (m_canvas != nullptr) wxPostEvent(m_canvas, SimpleEvent(ev)); };
        item.visibility_callback  = GLToolbarItem::Default_Visibility_Callback;
        const std::string n       = nom;
        item.enabling_callback    = [n]() -> bool {
            Plater* p = wxGetApp().plater();
            if (p == nullptr) return false;
            if (n == "delete") return p->can_delete();
            if (n == "deleteall") return p->can_delete_all();
            if (n == "copy") return p->can_copy_to_clipboard();
            return p->can_paste_from_clipboard();
        };
        if (!m_main_toolbar.add_item(item))
            return false;
    }

'''


def appliquer(patch):
    patch('src/slic3r/GUI/GLCanvas3D.cpp', [
        (re.compile(r'(    item\.enabling_callback = \[\]\(\)->bool \{ return wxGetApp\(\)\.plater\(\)->can_layers_editing\(\); \};\n'
                    r'    if \(!m_main_toolbar\.add_item\(item\)\)\n        return false;\n)(?!\n    // APslicer : outils de la barre de PrusaSlicer)'),
         lambda m: m.group(1) + ITEMS),
    ])
    patch('src/slic3r/GUI/ToolbarLayout.cpp', [
        ('"more", "fewer", "splitobjects", "splitvolumes", "layersediting"};',
         '"more", "fewer", "splitobjects", "splitvolumes", "layersediting",\n'
         '                                              "delete", "deleteall", "copy", "paste"}; // APslicer : outils de PrusaSlicer'),
    ])
    patch('src/slic3r/GUI/ToolbarCustomizeDialog.cpp', [
        (re.compile(r'(        \{"layersediting", \{L\("Variable layer height"\)\}\},\n)(?!        \{"delete")'),
         r'\1        {"delete", {L("Delete")}},\n        {"deleteall", {L("Delete all")}},\n        {"copy", {L("Copy")}},\n        {"paste", {L("Paste")}},\n'),
    ])
    patch('tests/slic3rutils/test_toolbar_layout.cpp', [
        ('CHECK(l.main.order == Order{"add", "addplate", "orient", "more", "fewer", "arrange", "|", "splitobjects", "splitvolumes", "layersediting"});',
         'CHECK(l.main.order == Order{"add", "addplate", "orient", "more", "fewer", "arrange", "|", "splitobjects", "splitvolumes", "layersediting", "delete", "deleteall", "copy", "paste"});'),
        ('CHECK(l.main.order == Order{"add", "orient", "more", "fewer", "addplate", "arrange", "|", "splitobjects", "splitvolumes", "layersediting"});',
         'CHECK(l.main.order == Order{"add", "orient", "more", "fewer", "addplate", "arrange", "|", "splitobjects", "splitvolumes", "layersediting", "delete", "deleteall", "copy", "paste"});'),
    ])
