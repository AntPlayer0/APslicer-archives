"""APslicer 2 : barre d'outils au-dessus du plateau réunissant les outils des autres slicers, sans doublon.
OrcaSlicer a déjà ceux de Bambu Studio et de Creality Print (ajouter, plateau, orienter, ranger, instances, séparer,
hauteur de couche variable, couper, booléen, peinture des supports / de la couture / des couleurs / du fuzzy skin,
texte, SVG, mesure, assemblage, simplifier, oreilles de bordure). PrusaSlicer a en plus, dans sa barre : Supprimer,
Tout supprimer, Copier et Coller. On les ajoute (ils existent déjà dans le logiciel, en raccourcis et menus)."""
import re

FR = {'Delete all': 'Tout supprimer'}

ITEMS = '''
    // APslicer : outils de la barre de PrusaSlicer, Bambu Studio et Creality Print (déjà dans les menus et raccourcis d'APslicer)
    for (const auto& [nom, icone, bulle] : std::vector<std::tuple<const char*, const char*, const char*>>{
             {"delete", "aps_delete", L("Delete")},
             {"deleteall", "aps_delete_all", L("Delete all")},
             {"copy", "aps_copy", L("Copy")},
             {"paste", "aps_paste", L("Paste")},
             {"clone", "aps_clone", L("Clone")},
             {"undo", "aps_undo", L("Undo")},
             {"redo", "aps_redo", L("Redo")}}) {
        item.name          = nom;
        item.icon_filename = std::string(icone) + (m_is_dark ? "_dark.svg" : ".svg");
        item.tooltip       = _u8L(bulle);
        item.sprite_id++;
        item.left.toggable        = false;
        item.left.render_callback = nullptr;
        const std::string n       = nom;
        item.left.action_callback = [this, n]() {
            if (m_canvas == nullptr) return;
            if (n == "delete") wxPostEvent(m_canvas, SimpleEvent(EVT_GLTOOLBAR_DELETE));
            else if (n == "deleteall") wxPostEvent(m_canvas, SimpleEvent(EVT_GLTOOLBAR_DELETE_ALL));
            else if (n == "copy") wxPostEvent(m_canvas, SimpleEvent(EVT_GLTOOLBAR_COPY));
            else if (n == "paste") wxPostEvent(m_canvas, SimpleEvent(EVT_GLTOOLBAR_PASTE));
            else if (n == "clone") wxPostEvent(m_canvas, SimpleEvent(EVT_GLTOOLBAR_CLONE));
            else if (Plater* p = wxGetApp().plater()) {
                if (n == "undo") p->undo();
                else p->redo();
            }
        };
        item.visibility_callback  = GLToolbarItem::Default_Visibility_Callback;
        item.enabling_callback    = [n]() -> bool {
            Plater* p = wxGetApp().plater();
            if (p == nullptr) return false;
            if (n == "delete" || n == "clone") return p->can_delete();
            if (n == "deleteall") return p->can_delete_all();
            if (n == "copy") return p->can_copy_to_clipboard();
            if (n == "paste") return p->can_paste_from_clipboard();
            if (n == "undo") return p->can_undo();
            return p->can_redo();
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
         '                                              "delete", "deleteall", "copy", "paste", "clone", "undo", "redo"}; // APslicer : outils de PrusaSlicer'),
    ])
    patch('src/slic3r/GUI/ToolbarCustomizeDialog.cpp', [
        (re.compile(r'(        \{"layersediting", \{L\("Variable layer height"\)\}\},\n)(?!        \{"delete")'),
         r'\1        {"delete", {L("Delete")}},\n        {"deleteall", {L("Delete all")}},\n        {"copy", {L("Copy")}},\n        {"paste", {L("Paste")}},\n        {"clone", {L("Clone")}},\n        {"undo", {L("Undo")}},\n        {"redo", {L("Redo")}},\n'),
    ])
    patch('tests/slic3rutils/test_toolbar_layout.cpp', [
        ('CHECK(l.main.order == Order{"add", "addplate", "orient", "more", "fewer", "arrange", "|", "splitobjects", "splitvolumes", "layersediting"});',
         'CHECK(l.main.order == Order{"add", "addplate", "orient", "more", "fewer", "arrange", "|", "splitobjects", "splitvolumes", "layersediting", "delete", "deleteall", "copy", "paste", "clone", "undo", "redo"});'),
        ('CHECK(l.main.order == Order{"add", "orient", "more", "fewer", "addplate", "arrange", "|", "splitobjects", "splitvolumes", "layersediting"});',
         'CHECK(l.main.order == Order{"add", "orient", "more", "fewer", "addplate", "arrange", "|", "splitobjects", "splitvolumes", "layersediting", "delete", "deleteall", "copy", "paste", "clone", "undo", "redo"});'),
    ])
