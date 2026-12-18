"""APslicer 2 : fonctions ajoutées par-dessus la base (appelé par rebrand.py). Chaque patch est idempotent."""
import re

DEPOT = 'https://github.com/AntPlayer0/APslicer'

AIDE = r'''\1    // APslicer : faire évoluer le logiciel avec la communauté (page GitHub des propositions)
    append_menu_item(helpMenu, wxID_ANY, _L("Suggest an improvement to APslicer"),
        _L("Open the APslicer page where everyone can propose an idea, a change or a fix"),
        [](wxCommandEvent&) { wxLaunchDefaultBrowser("''' + DEPOT + r'''/issues/new?labels=idee", wxBROWSER_NEW_WINDOW); });
    append_menu_item(helpMenu, wxID_ANY, _L("Ask for a missing printer"),
        _L("Open the APslicer page to ask for a printer that is not in the list"),
        [](wxCommandEvent&) { wxLaunchDefaultBrowser("''' + DEPOT + r'''/issues/new?labels=imprimante&title=Imprimante%20manquante%20:%20", wxBROWSER_NEW_WINDOW); });
    append_menu_item(helpMenu, wxID_ANY, _L("Report a problem"),
        _L("Open the APslicer page to report a problem"),
        [](wxCommandEvent&) { wxLaunchDefaultBrowser("''' + DEPOT + r'''/issues/new?labels=probleme", wxBROWSER_NEW_WINDOW); });
    helpMenu->AppendSeparator();
'''

FR = {
    'Other': 'Autre',
    'Hotend (print head)': 'Tête (hotend)',
    'The part that melts the filament. A high-flow hotend can print faster; its limit is set in the filament settings.': "La pièce qui fait fondre le filament. Une tête haut débit peut imprimer plus vite ; sa limite se règle dans les réglages du filament.",
    'Standard (V6, MK8…)': 'Standard (V6, MK8…)',
    'High flow (Volcano, CHT, Rapido…)': 'Haut débit (Volcano, CHT, Rapido…)',
    'Klipper start and end macros': 'Macros de début et de fin Klipper',
    'Only for Klipper. Many profiles start with PRINT_START and end with PRINT_END. If your printer.cfg does not have these macros, the print cannot start: choose the universal start.': "Seulement pour Klipper. Beaucoup de profils commencent par PRINT_START et finissent par PRINT_END. Si ton printer.cfg n'a pas ces macros, l'impression ne peut pas démarrer : choisis le démarrage universel.",
    'Do not change': 'Ne rien changer',
    'My printer.cfg has PRINT_START and PRINT_END': 'Mon printer.cfg a PRINT_START et PRINT_END',
    "I don't know / no macros: universal start": 'Je ne sais pas / pas de macros : démarrage universel',
    'My macro has another name': 'Ma macro a un autre nom',
    'Frame and motion': 'Châssis et mouvements',
    "For example linear rails, or a reinforced frame (Anet A8 to AM8, aluminium extrusions). Noted in the printer's notes; speeds are not raised automatically.": "Par exemple des rails linéaires, ou un châssis renforcé (Anet A8 vers AM8, profilés alu). Noté dans les notes de l'imprimante ; les vitesses ne sont pas augmentées automatiquement.",
    'Linear rails': 'Rails linéaires',
    'Reinforced frame': 'Châssis renforcé',
    'Linear rails and reinforced frame': 'Rails linéaires et châssis renforcé',
    'Added (BLTouch, CR Touch…)': 'Ajouté (BLTouch, CR Touch…)',
    'Layer heights follow the nozzle: from 20 % to 75 % of its diameter.': 'Les hauteurs de couche suivent la buse : de 20 % à 75 % de son diamètre.',
    'Anything else?': 'Autre chose ?',
    "Optional: other modifications or exact part references. They are saved in the printer's notes.": "Facultatif : autres modifications ou références exactes des pièces. Elles sont gardées dans les notes de l'imprimante.",
    'Details or exact reference (optional, for "Other"):': 'Précision ou référence exacte (facultatif, pour « Autre ») :',
    "Hotend noted in the printer's notes.": "Tête notée dans les notes de l'imprimante.",
    "Firmware not recognised: kept as it is, noted in the printer's notes.": "Firmware non reconnu : laissé tel quel, noté dans les notes de l'imprimante.",
    'Universal Klipper start and end G-code (no macro needed).': 'G-code de début et de fin universel pour Klipper (aucune macro nécessaire).',
    'Start macro renamed to %1%, end macro to %2%.': 'Macro de début renommée en %1%, macro de fin en %2%.',
    "Frame and motion noted in the printer's notes (speeds unchanged).": "Châssis et mouvements notés dans les notes de l'imprimante (vitesses inchangées).",
    'Your notes are saved with the printer.': "Tes notes sont gardées avec l'imprimante.",
    'Is your printer modified?': 'Ton imprimante est-elle modifiée ?',
    'For example another extruder, Klipper firmware, a levelling probe or another nozzle. APslicer then adapts the settings.': "Par exemple un autre extrudeur, le firmware Klipper, un palpeur de nivellement ou une autre buse. APslicer adapte alors les réglages.",
    'No, it is original': "Non, elle est d'origine",
    'Yes, it is modified': 'Oui, elle est modifiée',
    'Step %s of %s': 'Étape %s sur %s',
    'Tell APslicer what you changed on your printer': 'Dis à APslicer ce que tu as changé sur ton imprimante',
    'Direct drive: the motor sits on the print head. Bowden: the motor is on the frame and pushes the filament through a tube.': "Direct drive : le moteur est sur la tête d'impression. Bowden : le moteur est sur le châssis et pousse le filament dans un tube.",
    "The program inside the printer's board. Klipper also needs a small computer (Raspberry Pi, Sonic Pad…).": "Le programme dans la carte de l'imprimante. Klipper a aussi besoin d'un petit ordinateur (Raspberry Pi, Sonic Pad…).",
    'Levelling probe': 'Palpeur de nivellement',
    'A probe (BLTouch, CR Touch…) measures the bed before each print.': 'Un palpeur (BLTouch, CR Touch…) mesure le plateau avant chaque impression.',
    'Layer heights follow the nozzle: from 25 % to 75 % of its diameter.': 'La hauteur de couche suit la buse : de 25 % à 75 % de son diamètre.',
    'Summary': 'Résumé',
    'Step %1% of %2%': 'Étape %1% sur %2%',
    'Nozzle diameter: %1% mm': 'Diamètre de buse : %1% mm',
    'Nothing changed: choose at least one modification, or press Cancel.': 'Rien de changé : choisis au moins une modification, ou appuie sur Annuler.',
    'Wi-Fi IP address': 'Adresse IP Wi-Fi',
    'Cable (RJ45) IP address': 'Adresse IP câble (RJ45)',
    'Optional. The address of the printer on its network cable (RJ45). APslicer uses the Wi-Fi address or the cable address, whichever answers, and switches by itself if one stops answering.': "Facultatif. L'adresse de l'imprimante sur son câble réseau (RJ45). APslicer utilise l'adresse Wi-Fi ou l'adresse câble, celle qui répond, et passe tout seul sur l'autre si l'une ne répond plus.",
    'Is your printer modified (other extruder, Klipper firmware, levelling probe, other nozzle…)?': "Ton imprimante est-elle modifiée (autre extrudeur, firmware Klipper, palpeur de nivellement, autre buse…) ?",
    'My printer is modified': 'Mon imprimante est modifiée',
    'Tell APslicer what you changed on your printer. The settings adapt and are saved as a new printer, the original one is kept.': "Dis à APslicer ce que tu as changé sur ton imprimante. Les réglages s'adaptent et sont enregistrés comme une nouvelle imprimante ; l'originale est gardée.",
    'Extruder:': 'Extrudeur :',
    'Original (unchanged)': "D'origine (inchangé)",
    'Firmware:': 'Firmware :',
    'Automatic bed levelling probe (BLTouch, CR Touch…):': 'Palpeur de nivellement automatique (BLTouch, CR Touch…) :',
    'Added': 'Ajouté',
    'Nozzle diameter:': 'Diamètre de la buse :',
    'Direct drive: retraction 0.8 mm at 40 mm/s.': 'Direct drive : rétraction de 0,8 mm à 40 mm/s.',
    'Bowden: retraction 5 mm at 45 mm/s.': 'Bowden : rétraction de 5 mm à 45 mm/s.',
    'Firmware changed.': 'Firmware changé.',
    'Automatic levelling added after homing.': 'Nivellement automatique ajouté après la mise à zéro.',
    'Nozzle %1% mm: layer heights from %2% to %3% mm.': 'Buse de %1% mm : hauteurs de couche de %2% à %3% mm.',
    'Saved as "%1%".': 'Enregistrée sous « %1% ».',
    'Plate takes the colour of the first filament': 'Le plateau prend la couleur du 1er filament',
    'The plate in the 3D view takes the colour of the first filament. Useful with multicolour printers.': 'Le plateau de la vue 3D prend la couleur du premier filament. Pratique avec les imprimantes multicolores.',
    'All brands': 'Toutes les marques',
    'The settings of this printer come from a single source (firmware or web search). Check the bed size, the first layer and the retraction before a long print.': "Les réglages de cette imprimante viennent d'une seule source (firmware ou recherche web). Vérifie la taille du plateau, la 1re couche et la rétraction avant une longue impression.",
    'Supports:': 'Supports :',
    'Support on build plate only': 'Sur le plateau uniquement',
    'Everywhere': 'Partout',
    'Infill:': 'Remplissage :',
    'Brim': 'Bordure',
    'Print settings': "Réglages d'impression",
    'Filaments': 'Filaments',
    'Printers': 'Imprimantes',
    'Second address (cable or Wi-Fi)': 'Deuxième adresse (câble ou Wi-Fi)',
    'Optional. Another address of the same printer, for example its cable (RJ45) address when the first one is Wi-Fi. If the first address does not answer, APslicer uses this one.': "Facultatif. Une autre adresse de la même imprimante, par exemple son adresse câble (RJ45) si la première est en Wi-Fi. Si la première adresse ne répond pas, APslicer utilise celle-ci.",
    'Models': 'Modèles',
    'Settings converted from the other slicer: %d. Settings without an equivalent in APslicer, left out: %d. The original file is not changed.':
        "Réglages convertis depuis l'autre slicer : %d. Réglages sans équivalent dans APslicer, laissés de côté : %d. Le fichier d'origine n'est pas modifié.",
    'Import from another slicer': "Import depuis un autre slicer",
    'Suggest an improvement to APslicer': 'Faire évoluer APslicer',
    'Open the APslicer page where everyone can propose an idea, a change or a fix':
        "Ouvre la page d'APslicer où chacun peut proposer une idée, un changement ou une correction",
    'Ask for a missing printer': 'Demander une imprimante manquante',
    'Open the APslicer page to ask for a printer that is not in the list':
        "Ouvre la page d'APslicer pour demander une imprimante qui n'est pas dans la liste",
    'Report a problem': 'Signaler un problème',
    'Open the APslicer page to report a problem': "Ouvre la page d'APslicer pour signaler un problème",
}


IMPORT_CONV = r'''\1    // APslicer : réglages d'autres slicers (PrusaSlicer, SuperSlicer, Cura) convertis avant l'import
    {
        auto& pb = *wxGetApp().preset_bundle;
        auto parent = [](const Preset& p) { return p.is_system || p.inherits().empty() ? p.name : p.inherits(); };
        ForeignImportReport foreign;
        const std::string conv_dir = (boost::filesystem::path(data_dir()) / "apslicer_import").string();
        cfiles = convert_foreign_configs(cfiles, conv_dir, parent(pb.prints.get_selected_preset()),
                                         parent(pb.filaments.get_selected_preset()), parent(pb.printers.get_selected_preset()), foreign);
        if (foreign.converted + foreign.skipped > 0)
            MessageDialog(this, wxString::Format(_L("Settings converted from the other slicer: %d. Settings without an equivalent in APslicer, left out: %d. The original file is not changed."),
                                                 foreign.converted, foreign.skipped), _L("Import from another slicer"), wxOK).ShowModal();
    }
'''

def appliquer(patch):
    # menu Aide : insertion juste avant « Show Tip of the Day », une seule fois
    patch('src/slic3r/GUI/MainFrame.cpp', [
        (re.compile(r'\A(?![\s\S]*Suggest an improvement to APslicer)([\s\S]*?\n)(    append_menu_item\(helpMenu, wxID_ANY, _L\("Show Tip of the Day"\))'),
         lambda m: m.group(1) + AIDE.replace('\\1', '') + m.group(2)),
    ])
    # import des réglages d'autres slicers (src/slic3r/GUI/APslicerImport.hpp)
    patch('src/slic3r/GUI/MainFrame.cpp', [
        (re.compile(r'(#include "APslicerBackup\.hpp"\n)(?!#include "APslicerImport\.hpp")'), r'\1#include "APslicerImport.hpp"\n'),
        ('Config files (*.json;*.zip;*.orca_printer;*.orca_bundle;*.orca_filament)|*.json;*.zip;*.orca_printer;*.orca_bundle;*.orca_filament',
         'Config files (*.json;*.zip;*.orca_printer;*.orca_bundle;*.orca_filament;*.ini;*.curaprofile)|*.json;*.zip;*.orca_printer;*.orca_bundle;*.orca_filament;*.ini;*.curaprofile'),
        (re.compile(r'(        m_last_config = file;\n    \}\n)(?!    // APslicer : réglages d)'), IMPORT_CONV),
    ])
    # onglet Modèles (src/slic3r/GUI/APslicerModels.hpp), construit seulement à la première ouverture
    patch('src/slic3r/GUI/MainFrame.cpp', [
        (re.compile(r'(#include "APslicerImport\.hpp"\n)(?!#include "APslicerModels\.hpp")'), r'\1#include "APslicerModels.hpp"\n#include "LazyPage.hpp"\n'),
        (re.compile(r'(    m_tabpanel->AddPage\(TAB_ID_PROJECT, m_project_page, _L\("Project"\), "tab_auxiliary_active"\);\n)(?!    // APslicer : onglet Modèles)'),
         r'\1    // APslicer : onglet Modèles (sites de modèles 3D, téléchargement direct sur le plateau)\n'
         r'    {\n'
         r'        auto* models_page = new LazyPage<ModelsPanel>(m_tabpanel, "apslicer_models", 61);\n'
         r'        m_lazy_pages.push_back(models_page);\n'
         r'        m_tabpanel->AddPage("apslicer_models", models_page, _L("Models"), "tab_auxiliary_active");\n'
         r'    }\n'),
    ])
    # Pas de cloud d'Orca (géré par l'équipe d'OrcaSlicer, pas par APslicer) : mode hors ligne d'office, une fois pour toutes,
    # panneau de connexion caché, et l'assistant ne montre plus la page « Mode furtif »
    patch('src/libslic3r/AppConfig.cpp', [
        (re.compile(r'\A(?![\s\S]*apslicer_cloud_off)([\s\S]*?)(    // Orca\n    if \(get\("stealth_mode"\)\.empty\(\)\) \{\n)'),
         r'\1    if (get("apslicer_cloud_off").empty()) { // APslicer : pas de cloud d Orca\n'
         r'        set("apslicer_cloud_off", "1");\n        set_bool("stealth_mode", true);\n        set_bool("hide_login_side_panel", true);\n    }\n\2')])
    patch('resources/web/guide/22/22.js', [('window.location.href="../4orca/index.html";', 'window.location.href="../5/index.html"; // APslicer : pas de page « Mode furtif »')])
    # Assistant : après les filaments, l'étape « Ton imprimante est-elle modifiée ? » (page web guide/aps), puis la fin
    patch('resources/web/guide/22/22.js', [
        ('window.location.href="../5/index.html"; // APslicer : pas de page « Mode furtif »',
         '{ try { sessionStorage.setItem("aps_suite", "plugin"); } catch (e) {} window.location.href="../aps/index.html"; } // APslicer : imprimante modifiée ?, puis greffons'),
        (re.compile(r'(function FinishGuide\(\)\n\{\n\tlet bRet=ResponseFilamentResult\(\);\n\t\n\tif\(bRet\)\t\n\t\{\n)(?!\t\t// APslicer)'),
         r'\1\t\t// APslicer : d abord « Ton imprimante est-elle modifiée ? » (guide/aps), qui termine l assistant\n'
         r'\t\ttry { sessionStorage.setItem("aps_suite", "finish"); } catch (e) {}\n\t\twindow.location.href="../aps/index.html";\n\t\treturn;\n'),
    ])
    # Nom complet affiché (titres de fenêtres, « À propos de… », messages) : APslicer
    patch('src/libslic3r/libslic3r.h', [('#define SLIC3R_APP_FULL_NAME "Orca Slicer"', '#define SLIC3R_APP_FULL_NAME "APslicer"'),
                                        ('#define GCODEVIEWER_APP_NAME "OrcaSlicer G-code Viewer"', '#define GCODEVIEWER_APP_NAME "APslicer G-code Viewer"')])
    # Titre d'un message et nom montré par Windows dans « Ouvrir avec » (.3mf / .stl)
    patch('src/slic3r/GUI/GUI_App.cpp', [('wxString::Format(_L("%s\\nDo you want to continue?"), msg),\n                    "OrcaSlicer",',
                                         'wxString::Format(_L("%s\\nDo you want to continue?"), msg),\n                    "APslicer",'),
                                        ('std::wstring prog_desc = L"OrcaSlicer";', 'std::wstring prog_desc = L"APslicer";')])
    # Wi-Fi + câble : plusieurs adresses pour une imprimante, la première qui répond est utilisée
    patch('src/slic3r/Utils/PrintHost.cpp', [
        (re.compile(r'\A(?![\s\S]*#include "APslicerNetwork\.hpp")([\s\S]*?#include "PrintHost\.hpp"\n)'), r'\1#include "APslicerNetwork.hpp"\n'),
        (re.compile(r'(PrintHost\* PrintHost::get_print_host\(DynamicPrintConfig \*config\)\n\{\n)(?!    // APslicer : Wi-Fi \+ câble)'),
         r'\1    // APslicer : Wi-Fi + câble (adresses séparées par « ; ») : on garde celle qui répond\n'
         r'    DynamicPrintConfig apslicer_resolved;\n'
         r'    if (const auto* h = config ? config->option<ConfigOptionString>("print_host") : nullptr; h && h->value.find(";") != std::string::npos) {\n'
         r'        apslicer_resolved = *config;\n'
         r'        apslicer_resolved.opt_string("print_host") = apslicer_pick_address(h->value);\n'
         r'        config = &apslicer_resolved;\n'
         r'    }\n'),
    ])
    patch('src/libslic3r/PrintConfig.cpp', [

    ])
    # cases à cocher : l'état « coché + survolé » suit aussi la couleur principale (au lieu du turquoise d'origine)
    for svg in ('resources/images/check_on_focused.svg', 'resources/images/check_half_focused.svg'):
        patch(svg, [('fill:#4db6ac', 'fill:#E8590C'), ('#4db6ac', '#E8590C'), ('#4DB6AC', '#E8590C')])

    # ---- Réglages en pages entières, façon PrusaSlicer ; le panneau du plateau passe à droite ----
    # Préparer : plateau en grand, un seul panneau à droite (imprimante, filament, profil, objets)
    patch('src/slic3r/GUI/AuiMgr.cpp', [
        ('        .Name("sidebar")\n        .Left()\n', '        .Name("sidebar")\n        .Right() // APslicer : panneau à droite, comme PrusaSlicer\n'),
        ('BestSize(wxSize(50 * wxGetApp().em_unit(), 90 * wxGetApp().em_unit())); // APslicer : plus large',
         'BestSize(wxSize(42 * wxGetApp().em_unit(), 90 * wxGetApp().em_unit())); // APslicer : réglages détaillés en pages entières'),
    ])
    # les réglages d'impression ne sont plus dans le panneau : ils ont leur page
    patch('src/slic3r/GUI/Plater.cpp', [
        (re.compile(r'(#else\n)(    if \(params_panel\) \{\n        params_panel->Reparent\(p->scrolled\);\n        scrolled_sizer->Add\(params_panel, 3, wxEXPAND\);\n    \}\n)'),
         r'\1    // APslicer : réglages d impression dans leur propre page (onglet « Réglages d impression »)\n'),
    ])
    PAGES = (r'\1'
             r'        // APslicer : réglages d impression, filaments et imprimantes en pages entières, façon PrusaSlicer\n'
             r'        if (m_param_panel != nullptr && m_tabpanel->FindPageByName("apslicer_print_settings") == wxNOT_FOUND)\n'
             r'            m_tabpanel->InsertPage(prepare_pos + 2, "apslicer_print_settings", m_param_panel, _L("Print settings"), "tab_auxiliary_active");\n'
             r'        if (m_param_dialog != nullptr && m_tabpanel->FindPageByName("apslicer_filament") == wxNOT_FOUND) {\n'
             r'            m_param_dialog->panel()->Reparent(m_tabpanel);\n'
             r'            m_tabpanel->InsertPage(prepare_pos + 3, "apslicer_filament", m_param_dialog->panel(), _L("Filaments"), "tab_auxiliary_active");\n'
             r'            m_tabpanel->InsertPage(prepare_pos + 4, "apslicer_printer", m_param_dialog->panel(), _L("Printers"), "tab_auxiliary_active");\n'
             r'        }\n')
    patch('src/slic3r/GUI/MainFrame.cpp', [
        (re.compile(r'(        m_tabpanel->InsertPage\(prepare_pos \+ 1, TAB_ID_PREVIEW, m_plater, _L\("Preview"\), "tab_preview_active"\);\n)(?!        // APslicer : réglages d impression)'), PAGES),
        # ouvrir les réglages = aller sur leur page (plus de fenêtre par-dessus)
        ('    if (panel == m_param_panel) {\n        panel = m_plater;\n    } else if (dynamic_cast<ParamsPanel*>(panel)) {\n        wxGetApp().params_dialog()->Popup();\n        return;\n    }',
         '    if (dynamic_cast<ParamsPanel*>(panel) && panel != m_param_panel) { // APslicer : pages « Filaments » et « Imprimantes »\n        wxGetApp().params_dialog()->Popup();\n        return;\n    }'),
        # en quittant la page filament / imprimante : même suite que la fermeture de l ancienne fenêtre
        (re.compile(r'\A(?![\s\S]*APslicer : fin d édition)([\s\S]*?)(        m_last_selected_tab = m_tabpanel->GetSelectedPageName\(\);\n)'),
         r'\1        // APslicer : fin d édition du filament ou de l imprimante quand on quitte leur page\n'
         r'        if (const int old_sel = e.GetOldSelection(); old_sel != wxNOT_FOUND && m_param_dialog != nullptr &&\n'
         r'            (m_tabpanel->GetPageName(size_t(old_sel)) == "apslicer_filament" || m_tabpanel->GetPageName(size_t(old_sel)) == "apslicer_printer"))\n'
         r'            m_param_dialog->Close();\n'
         r'        if (m_param_dialog != nullptr && (m_tabpanel->GetSelectedPageName() == "apslicer_filament" || m_tabpanel->GetSelectedPageName() == "apslicer_printer"))\n'
         r'            if (Tab* t = wxGetApp().get_tab(m_tabpanel->GetSelectedPageName() == "apslicer_filament" ? Preset::TYPE_FILAMENT : Preset::TYPE_PRINTER))\n'
         r'                m_param_dialog->panel()->set_active_tab(t);\n'
         r'\2'),
    ])
    patch('src/slic3r/GUI/ParamsDialog.cpp', [
        (re.compile(r'\A(?![\s\S]*APslicer : la page)([\s\S]*?)    Show\(\);\n\}\n\nvoid ParamsDialog::on_dpi_changed'),
         lambda m: m.group(1) +
         '    // APslicer : la page « Filament et imprimante » remplace la fenêtre\n'
         '    if (wxGetApp().mainframe != nullptr && m_panel != nullptr && m_panel->GetParent() != this) {\n'
         '        const Tab* cur = dynamic_cast<Tab*>(m_panel->get_current_tab());\n'
         '        wxGetApp().mainframe->select_tab(wxString(cur != nullptr && cur->type() == Preset::TYPE_PRINTER ? "apslicer_printer" : "apslicer_filament"));\n'
         '        return;\n'
         '    }\n'
         '    Show();\n}\n\nvoid ParamsDialog::on_dpi_changed'),
    ])

    # ---- Pages de réglages façon PrusaSlicer : catégories en liste à gauche, réglages à droite ----
    patch('src/slic3r/GUI/Widgets/TabCtrl.hpp', [
        (re.compile(r'(    bool m_dropdown = false;  // APslicer : catégories en menu déroulant\n)(?!    bool m_vertical)'),
         r'\1    bool m_vertical = false;  // APslicer : catégories en liste verticale (pages de réglages)\n'),
        (re.compile(r'(    void SetDropdownMode\(bool on\);\n)(?!    void SetVerticalMode)'), r'\1    void SetVerticalMode(bool on);\n'),
    ])
    patch('src/slic3r/GUI/Widgets/TabCtrl.cpp', [
        (re.compile(r'\A(?![\s\S]*void TabCtrl::SetVerticalMode)([\s\S]*?)(void TabCtrl::Rescale\(\)\n)'),
         lambda m: m.group(1) +
         'void TabCtrl::SetVerticalMode(bool on)\n'
         '{\n'
         '    m_vertical = on;\n'
         '    sizer->SetOrientation(on ? wxVERTICAL : wxHORIZONTAL);\n'
         '    relayout();\n'
         '}\n\n' + m.group(2)),
        (re.compile(r'\A(?![\s\S]*toutes les catégories l une sous l autre)([\s\S]*?void TabCtrl::relayout\(\)\n\{\n)'),
         r'\1    if (m_vertical) { // APslicer : toutes les catégories l une sous l autre\n'
         r'        for (size_t i = 0; i < sizer->GetItemCount(); ++i) {\n'
         r'            wxSizerItem* it = sizer->GetItem(i);\n'
         r'            it->Show(true);\n'
         r'            if (it->IsSpacer()) { it->SetProportion(0); it->SetMinSize({0, FromDIP(2)}); }\n'
         r'            else { it->SetFlag(wxALIGN_LEFT | wxLEFT); it->SetBorder(FromDIP(12)); } // alignées à gauche, comme PrusaSlicer\n'
         r'        }\n'
         r'        Layout();\n'
         r'        return;\n'
         r'    }\n'),
    ])
    patch('src/slic3r/GUI/Tab.cpp', [
        ('    m_tabctrl->SetDropdownMode(true); // APslicer : catégories en menu déroulant\n',
         '    m_tabctrl->SetVerticalMode(true); // APslicer : catégories en liste à gauche, comme PrusaSlicer\n'),
    ])
    # ParamsPanel : colonne de gauche (profil + catégories) et page des réglages à droite
    patch('src/slic3r/GUI/ParamsPanel.cpp', [
        ('    m_left_sizer->SetMinSize( wxSize(40 * em_unit(this), -1 ) );\n\n    if (m_top_panel) {',
         '    m_left_sizer->SetMinSize( wxSize(26 * em_unit(this), -1 ) ); // APslicer : colonne des catégories\n\n    if (m_top_panel) {'),
        (re.compile(r'(    m_top_sizer->Add\(m_left_sizer, 1, wxEXPAND\);\n)(?!    // APslicer : rangée)'),
         r'    // APslicer : rangée « catégories à gauche | réglages à droite », façon PrusaSlicer\n'
         r'    auto* apsl_row = new wxBoxSizer(wxHORIZONTAL);\n'
         r'    apsl_row->Add(m_left_sizer, 0, wxEXPAND);\n'
         r'    m_top_sizer->Add(apsl_row, 1, wxEXPAND);\n'),
        ('    m_left_sizer->Add(m_tmp_panel, 1, wxEXPAND | wxALL, 0);\n    m_tmp_panel->GetSizer()->Add( m_page_view, 1, wxEXPAND );\n#else\n    m_left_sizer->Add( m_page_view, 1, wxEXPAND );\n#endif',
         '    apsl_row->Add(m_tmp_panel, 1, wxEXPAND | wxALL, 0);\n    m_tmp_panel->GetSizer()->Add( m_page_view, 1, wxEXPAND );\n#else\n    apsl_row->Add( m_page_view, 1, wxEXPAND );\n#endif'),
        ('    m_left_sizer->SetMinSize(wxSize(40 * em_unit(this), -1));', '    m_left_sizer->SetMinSize(wxSize(26 * em_unit(this), -1));'),
    ])

    # réglages rapides dans le panneau Préparer (supports, remplissage, bordure), comme PrusaSlicer
    patch('src/slic3r/GUI/Plater.cpp', [
        (re.compile(r'\A(?![\s\S]*#include "APslicerQuick\.hpp")([\s\S]*?#include "ParamsDialog\.hpp"\n)'), r'\1#include "APslicerQuick.hpp"\n'),
        (re.compile(r'(        scrolled_sizer->Add\(spliter_2, 0, wxEXPAND\);\n)(?!        // APslicer : réglages rapides)'),
         r'\1        // APslicer : réglages rapides (supports, remplissage, bordure)\n'
         r'        scrolled_sizer->Add(new ApslicerQuickSettings(p->scrolled), 0, wxEXPAND);\n'),
    ])

    # liste des objets toujours visible dans le panneau de droite, comme PrusaSlicer
    patch('src/slic3r/GUI/Plater.cpp', [
        (re.compile(r'(bool Sidebar::show_object_list\(bool show\) const\n\{\n)(?!    show = true;)'),
         r'\1    show = true; // APslicer : la liste des objets reste toujours affichée (comme PrusaSlicer)\n'),
        (re.compile(r'    p->m_object_list->Hide\(\);\n    p->m_search_bar->Hide\(\);\n'), ''),
    ])

    # pages Filaments / Imprimantes : afficher tout de suite la première catégorie (sinon la page reste vide)
    patch('src/slic3r/GUI/MainFrame.cpp', [
        (re.compile(r'                m_param_dialog->panel\(\)->set_active_tab\(t\);\n(?!                t->restore)'),
         '            { m_param_dialog->panel()->set_active_tab(t);\n                t->restore_last_select_item(); } // APslicer : première catégorie affichée\n'),
    ])

    # une page de réglages affichée dans son propre onglet compte comme affichée (sinon ses réglages ne sont jamais construits)
    patch('src/slic3r/GUI/MainFrame.cpp', [
        (re.compile(r'(bool MainFrame::is_active_and_shown_tab\(wxPanel\* panel\)\n\{\n)(?!    // APslicer)'),
         r'\1    // APslicer : pages « Réglages d impression », « Filaments » et « Imprimantes »\n'
         r'    if (m_tabpanel != nullptr && panel != nullptr && m_tabpanel->GetCurrentPage() == panel)\n'
         r'        return true;\n'),
        (re.compile(r'                t->restore_last_select_item\(\); \}(?= // APslicer : premi)'),
         '                t->restore_last_select_item(); m_param_dialog->panel()->OnActivate(); }'),
        (re.compile(r'(        m_last_selected_tab = m_tabpanel->GetSelectedPageName\(\);\n)(?!        if \(m_last_selected_tab == "apslicer_print_settings")'),
         r'\1        if (m_last_selected_tab == "apslicer_print_settings" && m_param_panel != nullptr)\n'
         r'            m_param_panel->OnActivate(); // APslicer\n'),
    ])

    # nom affiché de l agent d impression : APslicer (l identifiant interne ne change pas)
    patch('src/slic3r/Utils/OrcaPrinterAgent.cpp', [
        ('AgentInfo{ORCA_PRINTER_AGENT_ID, "Orca", OrcaPrinterAgent_VERSION, "Orca Printer Communication Protocol Agent"}',
         'AgentInfo{ORCA_PRINTER_AGENT_ID, "APslicer", OrcaPrinterAgent_VERSION, "APslicer Printer Communication Protocol Agent"}'),
    ])

    # catégories verticales : petite barre de couleur à gauche de la catégorie choisie (au lieu du soulignement)
    patch('src/slic3r/GUI/Widgets/TabCtrl.cpp', [
        (re.compile(r'\A(?![\s\S]*barre à gauche de la catégorie)([\s\S]*?        return;\n    \}\n)(    if \(sel < 0\) \{\n        return;\n    \}\n\n    auto x1       = btns\[sel\])'),
         lambda m: m.group(1) +
         '    if (m_vertical) { // APslicer : barre à gauche de la catégorie choisie\n'
         '        if (sel >= 0 && sel < int(btns.size())) {\n'
         '            wxColour c(::aptheme::accent_cstr());\n'
         '            dc.SetPen(wxPen(c, 1));\n'
         '            dc.SetBrush(c);\n'
         '            const wxRect r = btns[sel]->GetRect();\n'
         '            dc.DrawRoundedRectangle(FromDIP(2), r.y + FromDIP(2), FromDIP(4), r.height - FromDIP(4), FromDIP(2));\n'
         '        }\n'
         '        return;\n'
         '    }\n' + m.group(2)),
    ])

    # Wi-Fi + câble : un vrai champ « Deuxième adresse » dans la fenêtre de connexion (rangé dans print_host sous la forme « a;b »)
    patch('src/slic3r/GUI/PhysicalPrinterDialog.cpp', [
        (re.compile(r'\A(?![\s\S]*APslicer : deuxième adresse)([\s\S]*?    m_optgroup->append_line\(host_line\);\n)'),
         r'\1    { // APslicer : deuxième adresse (câble RJ45 ou Wi-Fi) ; si la première ne répond pas, l autre prend le relais\n'
         r'        ConfigOptionDef def;\n'
         r'        def.type    = coString;\n'
         r'        def.width   = Field::def_width_wider();\n'
         r'        def.label   = L("Second address (cable or Wi-Fi)");\n'
         r'        def.tooltip = L("Optional. Another address of the same printer, for example its cable (RJ45) address when the first one is Wi-Fi. If the first address does not answer, APslicer uses this one.");\n'
         r'        def.set_default_value(new ConfigOptionString(""));\n'
         r'        m_optgroup->append_single_option_line(Option(def, "apslicer_host2"));\n'
         r'    }\n'),
        (re.compile(r'\A(?![\s\S]*les deux adresses dans print_host)([\s\S]*?)(        if \(opt_key == "print_host"\)\n            this->update_printhost_buttons\(\);\n)'),
         r'\1        if (opt_key == "print_host" || opt_key == "apslicer_host2") { // APslicer : les deux adresses dans print_host\n'
         r'            Field* f1 = this->m_optgroup->get_field("print_host");\n'
         r'            Field* f2 = this->m_optgroup->get_field("apslicer_host2");\n'
         r'            if (f1 != nullptr && f2 != nullptr) {\n'
         r'                auto text = [](Field* f) {\n'
         r'                    const boost::any v = f->get_value();\n'
         r'                    if (const std::string* s = boost::any_cast<std::string>(&v)) return *s;\n'
         r'                    if (const wxString* w = boost::any_cast<wxString>(&v)) return into_u8(*w);\n'
         r'                    return std::string();\n'
         r'                };\n'
         r'                std::string a = text(f1), b = text(f2);\n'
         r'                if (const size_t pos = a.find(";"); pos != std::string::npos) {\n'
         r'                    b = a.substr(pos + 1);\n'
         r'                    a = a.substr(0, pos);\n'
         r'                    boost::trim(a);\n'
         r'                    boost::trim(b);\n'
         r'                    f1->set_value(from_u8(a), false);\n'
         r'                    f2->set_value(from_u8(b), false);\n'
         r'                }\n'
         r'                boost::trim(b);\n'
         r'                m_config->opt_string("print_host") = b.empty() ? a : a + ";" + b;\n'
         r'            }\n'
         r'        }\n'
         r'\2'),
        (re.compile(r'\A(?![\s\S]*APslicer : montrer les deux adresses)([\s\S]*?void PhysicalPrinterDialog::update\(bool printer_change\)\n\{\n    m_optgroup->reload_config\(\);\n)'),
         r'\1    // APslicer : montrer les deux adresses dans leurs deux champs\n'
         r'    if (Field* f1 = m_optgroup->get_field("print_host"), *f2 = m_optgroup->get_field("apslicer_host2"); f1 != nullptr && f2 != nullptr) {\n'
         r'        const std::string h = m_config->opt_string("print_host");\n'
         r'        const size_t pos = h.find(";");\n'
         r'        f1->set_value(from_u8(pos == std::string::npos ? h : h.substr(0, pos)), false);\n'
         r'        f2->set_value(from_u8(pos == std::string::npos ? std::string() : h.substr(pos + 1)), false);\n'
         r'    }\n'),
    ])

    # Connexion : un champ « Adresse IP Wi-Fi » et un champ « Adresse IP câble (RJ45) » ; celle qui répond est utilisée
    patch('src/slic3r/GUI/PhysicalPrinterDialog.cpp', [
        ('L("Second address (cable or Wi-Fi)")', 'L("Cable (RJ45) IP address")'),
        ('L("Optional. Another address of the same printer, for example its cable (RJ45) address when the first one is Wi-Fi. If the first address does not answer, APslicer uses this one.")',
         'L("Optional. The address of the printer on its network cable (RJ45). APslicer uses the Wi-Fi address or the cable address, whichever answers, and switches by itself if one stops answering.")'),
        (re.compile(r'(    Option option = m_optgroup->get_option\("print_host"\);\n)(?!    option\.opt\.label = L\("Wi-Fi)'),
         r'\1    option.opt.label = L("Wi-Fi IP address"); // APslicer : adresse Wi-Fi, puis adresse câble en dessous\n'),
    ])

    # « Mon imprimante est modifiée » aussi dans le menu, à côté de l'assistant de configuration
    patch('src/slic3r/GUI/MainFrame.cpp', [
        (re.compile(r'\A(?![\s\S]*#include "APslicerMods\.hpp")([\s\S]*?#include "MainFrame\.hpp"\n)'), r'\1#include "APslicerMods.hpp"\n'),
        (re.compile(r'(    append_menu_item\(helpMenu, wxID_ANY, _L\("Setup Wizard"\), _L\("Setup Wizard"\), \[\]\(wxCommandEvent &\) \{wxGetApp\(\)\.ShowUserGuide\(\);\}\);\n)(?!    append_menu_item\(helpMenu, wxID_ANY, _L\("My printer is modified)'),
         r'\1    append_menu_item(helpMenu, wxID_ANY, _L("My printer is modified") + dots, _L("Tell APslicer what you changed on your printer"),\n'
         r'                     [this](wxCommandEvent &) { ApslicerModsDialog(this).ShowModal(); });\n'),
    ])

    # Import de réglages Creality Print / Bambu Studio / Orca : rattachés au préréglage le plus proche si leur parent n'existe pas
    patch('src/slic3r/GUI/MainFrame.cpp', [
        (re.compile(r'\A(?![\s\S]*#include "APslicerReparent\.hpp")([\s\S]*?#include "MainFrame\.hpp"\n)'), r'\1#include "APslicerReparent.hpp"\n#include "format.hpp"\n'),
        (re.compile(r'\A(?![\s\S]*apimport::rattacher_parents)([\s\S]*?)(    cfiles = import_configs\(cfiles, \[this\]\(std::string const & name\) \{\n)'),
         r'\1    int apslicer_rattaches = 0; // APslicer : réglages d un autre slicer dont le parent n existe pas ici\n'
         r'    cfiles = apimport::deplier_zips(cfiles, (boost::filesystem::path(data_dir()) / "apslicer_import").string()); // APslicer : ZIP d un autre slicer\n'
         r'    cfiles = apimport::rattacher_parents(cfiles, (boost::filesystem::path(data_dir()) / "apslicer_import").string(), *wxGetApp().preset_bundle, apslicer_rattaches);\n'
         r'\2'),
        (re.compile(r'(?<!ZIP d un autre slicer)\n(    cfiles = apimport::rattacher_parents\(cfiles)'),
         r'\n    cfiles = apimport::deplier_zips(cfiles, (boost::filesystem::path(data_dir()) / "apslicer_import").string()); // APslicer : ZIP d un autre slicer\n\1'),
        (re.compile(r'(    if\(cfiles\.empty\(\)\)\n        msg \+= _L\("\\nHint: Make sure you have added the corresponding printer before importing the configs\."\);\n)(?!    if \(apslicer_rattaches)'),
         r'\1    if (apslicer_rattaches > 0) // APslicer\n'
         r'        msg += "\\n" + format_wxstr(_L_PLURAL("%1% setting came from another slicer: it was attached to the closest APslicer preset for your printer, all its values are kept.",\n'
         r'                                "%1% settings came from another slicer: they were attached to the closest APslicer preset for your printer, all their values are kept.", apslicer_rattaches), apslicer_rattaches);\n'),
    ])

    # Bug Windows (panneau de droite vide, textes qui disparaissent) : la page « Réglages d'impression » est le même panneau
    # que celui d'Orca. Quand on bascule Global / Objets, Orca appelait Show() dessus : sous Windows, une page cachée
    # d'un carnet d'onglets s'affichait alors PAR-DESSUS la page Préparer. Le carnet gère seul ce qui est visible.
    patch('src/slic3r/GUI/ParamsPanel.cpp', [
        (re.compile(r'\A(?![\s\S]*#include <wx/bookctrl\.h>)([\s\S]*?#include "ParamsPanel\.hpp"\n)'), r'\1#include <wx/bookctrl.h>\n'),
        (re.compile(r'(\n        )Show\(cur_tab != nullptr\);\n(?!        // APslicer : page d un carnet)'),
         r'\1if (dynamic_cast<wxBookCtrlBase*>(GetParent()) == nullptr) // APslicer : page d un carnet : il gère la visibilité\n'
         r'            Show(cur_tab != nullptr);\n        // APslicer : page d un carnet : rien à montrer ici\n'),
    ])

    # Pages de réglages : recalculer la mise en page (et donc la barre de défilement) quand la page s'affiche
    patch('src/slic3r/GUI/MainFrame.cpp', [
        (re.compile(r'(            m_param_panel->OnActivate\(\); // APslicer\n)(?!        // APslicer : défilement)'),
         r'\1        // APslicer : défilement des pages de réglages, calculé une fois la page à l écran\n'
         r'        if (m_last_selected_tab == "apslicer_print_settings" || m_last_selected_tab == "apslicer_filament" || m_last_selected_tab == "apslicer_printer")\n'
         r'            if (wxWindow* pg = m_tabpanel->GetCurrentPage())\n'
         r'                CallAfter([this, pg] { if (m_tabpanel->GetCurrentPage() == pg) { pg->Layout(); pg->SendSizeEvent(); } });\n'),
    ])

    # Barre du haut : un vrai bouton « Paramètres » écrit en toutes lettres, à côté de « Calibrage »
    patch('src/slic3r/GUI/BBLTopbar.cpp', [
        (re.compile(r'(    ID_CALIB,\n)(?!    ID_APSL_PREFS)'), r'\1    ID_APSL_PREFS, // APslicer : bouton Paramètres\n'),
        (re.compile(r'(    m_calib_item->SetDisabledBitmap\(calib_bitmap_inactive\);\n)(?!\n    // APslicer : Paramètres)'),
         r'\1\n    // APslicer : Paramètres\n'
         r'    this->AddSpacer(FromDIP(10));\n'
         r'    this->AddTool(ID_APSL_PREFS, _L("Preferences"), create_scaled_bitmap("settings", nullptr, TOPBAR_ICON_SIZE));\n'),
        (re.compile(r'(    this->Bind\(wxEVT_AUITOOLBAR_TOOL_DROPDOWN, &BBLTopbar::OnCalibToolItem, this, ID_CALIB\);\n)(?!    this->Bind\(wxEVT_AUITOOLBAR_TOOL_DROPDOWN, \[\]\(wxAuiToolBarEvent&\) \{ wxGetApp\(\)\.open_preferences)'),
         r'\1    this->Bind(wxEVT_AUITOOLBAR_TOOL_DROPDOWN, [](wxAuiToolBarEvent&) { wxGetApp().open_preferences(); }, ID_APSL_PREFS); // APslicer\n'),
        (re.compile(r'(    item->SetDisabledBitmap\(create_scaled_bitmap\("calib_sf_inactive", this, TOPBAR_ICON_SIZE\)\);\n)(?!    if \(wxAuiToolBarItem\* apsl)'),
         r'\1    if (wxAuiToolBarItem* apsl = this->FindTool(ID_APSL_PREFS)) // APslicer\n'
         r'        apsl->SetBitmap(create_scaled_bitmap("settings", this, TOPBAR_ICON_SIZE));\n'),
    ])

    # Test d'Orca : chez APslicer, le mode hors ligne est un vrai réglage dès le départ, il reste après une connexion
    patch('tests/libslic3r/test_appconfig.cpp', [
        ('TEST_CASE("Signing in releases the pre-wizard stealth default", "[AppConfig]") {\n    AppConfig config;\n    CHECK(config.get_stealth_mode());\n\n    config.set_cloud_logged_in(true);\n    CHECK_FALSE(config.get_stealth_mode());\n}',
         'TEST_CASE("APslicer starts offline and stays offline after signing in", "[AppConfig]") {\n    // APslicer : pas de cloud d Orca, le mode hors ligne est enregistré comme un choix de l utilisateur\n    AppConfig config;\n    CHECK(config.get_stealth_mode());\n\n    config.set_cloud_logged_in(true);\n    CHECK(config.get_stealth_mode());\n}'),
    ])

    # Recherche dans les réglages : la zone de recherche s'ouvre à côté de la loupe, le choix du préréglage reste visible
    patch('src/slic3r/GUI/Tab.cpp', [
        ("""         Freeze();
         if (m_presets_choice)
             m_presets_choice->Hide();

         m_btn_save_preset->Hide();
         m_btn_delete_preset->Hide(); // ORCA: fixes delete preset button visible while search box focused
         m_undo_btn->Hide();          // ORCA: fixes revert preset button visible while search box focused
         m_btn_search->Hide();
""", """         Freeze();
         // APslicer : le préréglage et ses boutons restent à leur place ; la recherche prend la place de la loupe
         m_btn_search->Hide();
"""),
        ("""         Freeze();
        if (m_presets_choice) m_presets_choice->Show();

        m_btn_save_preset->Show();
        m_btn_delete_preset->Show(); // ORCA: fixes delete preset button visible while search box focused
        m_undo_btn->Show();          // ORCA: fixes revert preset button visible while search box focused
        m_btn_search->Show();
""", """         Freeze();
        m_btn_search->Show(); // APslicer : rien d autre n a été caché
"""),
    ])

    # Assistant, étape « Ton imprimante est-elle modifiée ? » (guide/aps) : textes, réception des choix, application
    patch('src/slic3r/GUI/WebGuideDialog.cpp', [
        (re.compile(r'(        \{"all_vendors", _u8L\("All brands"\)\},\n)(?!        \{"aps_mods_title")'),
         r'\1        {"aps_mods_title", _u8L("Is your printer modified?")},\n'
         r'        {"aps_mods_help", _u8L("For example another extruder, Klipper firmware, a levelling probe or another nozzle. APslicer then adapts the settings.")},\n'
         r'        {"aps_mods_no", _u8L("No, it is original")},\n'
         r'        {"aps_mods_yes", _u8L("Yes, it is modified")},\n'
         r'        {"aps_extruder", _u8L("Extruder")},\n'
         r'        {"aps_extruder_help", _u8L("Direct drive: the motor sits on the print head. Bowden: the motor is on the frame and pushes the filament through a tube.")},\n'
         r'        {"aps_original", _u8L("Original (unchanged)")},\n'
         r'        {"aps_firmware", _u8L("Firmware")},\n'
         r'        {"aps_firmware_help", _u8L("The program inside the printer\'s board. Klipper also needs a small computer (Raspberry Pi, Sonic Pad…).")},\n'
         r'        {"aps_probe", _u8L("Levelling probe")},\n'
         r'        {"aps_probe_help", _u8L("A probe (BLTouch, CR Touch…) measures the bed before each print.")},\n'
         r'        {"aps_added", _u8L("Added")},\n'
         r'        {"aps_nozzle", _u8L("Nozzle diameter")},\n'
         r'        {"aps_nozzle_help", _u8L("Layer heights follow the nozzle: from 25 % to 75 % of its diameter.")},\n'
         r'        // TRN %s are the step number and the number of steps\n'
         r'        {"aps_step", _u8L("Step %s of %s")},\n'),
        (re.compile(r'\A(?![\s\S]*strCmd == "apslicer_mods")([\s\S]*?)(        else if \(strCmd == "save_stealth_mode"\) \{\n)'),
         r'\1        else if (strCmd == "apslicer_mods") { // APslicer : choix de l étape « imprimante modifiée », appliqués après l assistant\n'
         r'            wxGetApp().app_config->set("apslicer_mods_pending", j["data"].dump());\n'
         r'        }\n\2'),
    ])
    patch('src/slic3r/GUI/GUI_App.cpp', [
        ("""        if (start_page != StartPage::SP_FILAMENTS)
            CallAfter([this]() {
                MessageDialog q(mainframe, _L("Is your printer modified (other extruder, Klipper firmware, levelling probe, other nozzle…)?"),
                                _L("My printer is modified"), wxYES_NO | wxICON_QUESTION);
                if (q.ShowModal() == wxID_YES) {
                    ApslicerModsDialog d(mainframe);
                    d.ShowModal();
                }
            });
""", """        // les réponses viennent de la dernière étape de l assistant (guide/aps)
        if (const std::string choix = app_config->get("apslicer_mods_pending"); !choix.empty()) {
            app_config->set("apslicer_mods_pending", "");
            CallAfter([this, choix]() {
                try {
                    const nlohmann::json c = nlohmann::json::parse(choix);
                    if (c.value("modifiee", 0) == 1)
                        {
                        ApslicerMods m;
                        m.extruder = c.value("extruder", 0); m.hotend = c.value("hotend", 0); m.firmware = c.value("firmware", 0);
                        m.macros = c.value("macros", 0); m.motion = c.value("motion", 0); m.probe = c.value("probe", 0); m.nozzle = c.value("nozzle", 0);
                        m.extruder_txt = c.value("extruder_txt", std::string()); m.hotend_txt = c.value("hotend_txt", std::string());
                        m.firmware_txt = c.value("firmware_txt", std::string()); m.macros_txt = c.value("macros_txt", std::string());
                        m.motion_txt = c.value("motion_txt", std::string()); m.probe_txt = c.value("probe_txt", std::string());
                        m.notes = c.value("notes", std::string());
                        ApslicerModsDialog::appliquer_choix(mainframe, m);
                    }
                } catch (...) {}
            });
        }
"""),
    ])

    # « Imprimante modifiée » plus complète (tête, macros Klipper, mécanique, « Autre » + précision, notes) : nouvelles chaînes
    patch('src/slic3r/GUI/WebGuideDialog.cpp', [
        (re.compile(r'(        \{"aps_step", _u8L\("Step %s of %s"\)\},\n)(?!        \{"aps_hotend")'),
         r'\1        {"aps_other", _u8L("Other")},\n'
         r'        {"aps_details", _u8L("Details or exact reference (optional, for \"Other\"):")},\n'
         r'        {"aps_hotend", _u8L("Hotend (print head)")},\n'
         r'        {"aps_hotend_help", _u8L("The part that melts the filament. A high-flow hotend can print faster; its limit is set in the filament settings.")},\n'
         r'        {"aps_hotend_std", _u8L("Standard (V6, MK8…)")},\n'
         r'        {"aps_hotend_hf", _u8L("High flow (Volcano, CHT, Rapido…)")},\n'
         r'        {"aps_macros", _u8L("Klipper start and end macros")},\n'
         r'        {"aps_macros_help", _u8L("Only for Klipper. Many profiles start with PRINT_START and end with PRINT_END. If your printer.cfg does not have these macros, the print cannot start: choose the universal start.")},\n'
         r'        {"aps_macros_keep", _u8L("Do not change")},\n'
         r'        {"aps_macros_have", _u8L("My printer.cfg has PRINT_START and PRINT_END")},\n'
         r'        {"aps_macros_universal", _u8L("I don\'t know / no macros: universal start")},\n'
         r'        {"aps_macros_other", _u8L("My macro has another name")},\n'
         r'        {"aps_motion", _u8L("Frame and motion")},\n'
         r'        {"aps_motion_help", _u8L("For example linear rails, or a reinforced frame (Anet A8 to AM8, aluminium extrusions). Noted in the printer\'s notes; speeds are not raised automatically.")},\n'
         r'        {"aps_rails", _u8L("Linear rails")},\n'
         r'        {"aps_frame", _u8L("Reinforced frame")},\n'
         r'        {"aps_rails_frame", _u8L("Linear rails and reinforced frame")},\n'
         r'        {"aps_probe_added", _u8L("Added (BLTouch, CR Touch…)")},\n'
         r'        {"aps_nozzle_help2", _u8L("Layer heights follow the nozzle: from 20 % to 75 % of its diameter.")},\n'
         r'        {"aps_notes_title", _u8L("Anything else?")},\n'
         r'        {"aps_notes_help", _u8L("Optional: other modifications or exact part references. They are saved in the printer\'s notes.")},\n'),
    ])
    patch('src/slic3r/GUI/GUI_App.cpp', [
        ('ApslicerModsDialog::appliquer_choix(mainframe, c.value("extruder", 0), c.value("firmware", 0), c.value("probe", 0), c.value("nozzle", 0));', '{\n                        ApslicerMods m;\n                        m.extruder = c.value("extruder", 0); m.hotend = c.value("hotend", 0); m.firmware = c.value("firmware", 0);\n                        m.macros = c.value("macros", 0); m.motion = c.value("motion", 0); m.probe = c.value("probe", 0); m.nozzle = c.value("nozzle", 0);\n                        m.extruder_txt = c.value("extruder_txt", std::string()); m.hotend_txt = c.value("hotend_txt", std::string());\n                        m.firmware_txt = c.value("firmware_txt", std::string()); m.macros_txt = c.value("macros_txt", std::string());\n                        m.motion_txt = c.value("motion_txt", std::string()); m.probe_txt = c.value("probe_txt", std::string());\n                        m.notes = c.value("notes", std::string());\n                        ApslicerModsDialog::appliquer_choix(mainframe, m);\n                    }'),
    ], required=False)

    # Plantage (journaux d'Antho du 12/12, Tab::OnActivate -> ConfigOptionsGroup::refresh sur une fenêtre détruite) :
    # en ouvrant « Réglages d'impression », la page réactivait l'onglet courant du panneau, qui pouvait être celui d'un
    # objet supprimé. On montre toujours les réglages globaux, et seulement une fois le changement de page terminé.
    patch('src/slic3r/GUI/MainFrame.cpp', [
        ('        if (m_last_selected_tab == "apslicer_print_settings" && m_param_panel != nullptr)\n            m_param_panel->OnActivate(); // APslicer\n',
         '        if (m_last_selected_tab == "apslicer_print_settings" && m_param_panel != nullptr)\n'
         '            CallAfter([this] { // APslicer : réglages globaux, une fois le changement de page terminé\n'
         '                if (m_param_panel == nullptr || m_tabpanel->GetSelectedPageName() != "apslicer_print_settings") return;\n'
         '                if (Tab* tp = wxGetApp().get_tab(Preset::TYPE_PRINT)) { m_param_panel->set_active_tab(tp); tp->restore_last_select_item(); }\n'
         '                m_param_panel->OnActivate();\n'
         '            });\n'),
    ])

    # Plantage (même journal) : tous les onglets d'un panneau de réglages dessinent dans la même zone. Quand l'un vide
    # cette zone, les fenêtres des autres sont détruites mais ces autres onglets gardaient leurs adresses, et les
    # rafraîchir plantait (Page::refresh -> OG_CustomCtrl détruit). On fait oublier ces fenêtres à tous les onglets
    # de la zone avant de la vider ; ils les reconstruisent quand on les rouvre.
    patch('src/slic3r/GUI/Tab.hpp', [
        (re.compile(r'(    virtual void    clear_pages\(\);\n)(?!    wxScrolledWindow\* page_view\(\))'),
         r'\1    wxScrolledWindow* page_view() const { return m_page_view; } // APslicer : zone où l onglet dessine ses pages\n'),
    ])
    patch('src/slic3r/GUI/ParamsPanel.cpp', [
        ('void ParamsPanel::clear_page()\n{\n    if (m_page_sizer)\n        m_page_sizer->Clear(true);\n}\n',
         'void ParamsPanel::clear_page()\n{\n'
         '    // APslicer : les onglets qui dessinent ici perdent leurs fenêtres avec la zone : ils les oublient d abord\n'
         '    // Appel imbriqué (un onglet qui s oublie appelle à nouveau cette fonction) : rien à détruire ici, l appel\n'
         '    // extérieur vide la zone une fois que tous les onglets ont oublié leurs fenêtres.\n'
         '    static bool en_cours = false;\n'
         '    if (en_cours) return;\n'
         '    en_cours = true;\n'
         '    for (wxPanel* w : {m_tab_print, m_tab_print_plate, m_tab_print_object, m_tab_print_part, m_tab_print_layer, m_tab_filament, m_tab_printer})\n'
         '        if (Tab* t = dynamic_cast<Tab*>(w); t != nullptr && t->page_view() == m_page_view)\n'
         '            t->clear_pages();\n'
         '    en_cours = false;\n'
         '    if (m_page_sizer)\n        m_page_sizer->Clear(true);\n}\n'),
    ])

    # imprimante dont les réglages n'ont qu'une source fragile : le dire tout de suite (point 12)
    patch('src/slic3r/GUI/Plater.cpp', [
        (re.compile(r'\A(?![\s\S]*APslicer : réglages à vérifier)([\s\S]*?    case Preset::TYPE_PRINTER:\n    \{\n        update_all_preset_comboboxes\(\);\n)'),
         r'\1        // APslicer : réglages à vérifier (une seule source fragile, voir les notes de l imprimante)\n'
         r'        if (const auto* notes = preset_bundle.printers.get_edited_preset().config.option<ConfigOptionString>("printer_notes");\n'
         r'            notes != nullptr && notes->value.find("aucune source de slicer") != std::string::npos)\n'
         r'            if (NotificationManager* notifications = wxGetApp().notification_manager(); notifications != nullptr)\n'
         r'                notifications->push_notification(NotificationType::CustomNotification, NotificationManager::NotificationLevel::WarningNotificationLevel,\n'
         r'                    _u8L("The settings of this printer come from a single source (firmware or web search). Check the bed size, the first layer and the retraction before a long print."));\n'),
    ])

    # sélection des imprimantes : une catégorie par marque (famille de l imprimante), « Toutes les marques »
    patch('src/slic3r/GUI/WebGuideDialog.cpp', [
        (re.compile(r'\A(?![\s\S]*APslicer : la marque de l imprimante)([\s\S]*?            OneModel\["vendor"\]    = strVendor;\n)'),
         r'\1            OneModel["family"]    = pm.value("family", std::string()); // APslicer : la marque de l imprimante, pour les catégories\n'),
        (re.compile(r'\A(?![\s\S]*"all_vendors")([\s\S]*?        \{"custom_vendor", _u8L_CONTEXT\("Custom", "Printer vendor"\)\},\n)'),
         r'\1        {"all_vendors", _u8L("All brands")},\n'),
    ])

    # Paramètres : le plateau peut prendre la couleur du 1er filament (imprimantes multicolores)
    patch('src/slic3r/GUI/Operations/PreferenceOps.cpp', [
        (re.compile(r'\A(?![\s\S]*apslicer_plate_follow_filament)([\s\S]*?    bg_colour\.restart_needed = true;\n)'),
         r'\1    t.checkbox("apslicer_plate_follow_filament", L("Plate takes the colour of the first filament"),\n'
         r'               {L("The plate in the 3D view takes the colour of the first filament. Useful with multicolour printers.")});\n'),
    ])
    patch('src/slic3r/GUI/Plater.cpp', [
        (re.compile(r'\A(?![\s\S]*APslicer : plateau à la couleur du filament)([\s\S]*?    switch \(preset_type\) \{\n    case Preset::TYPE_FILAMENT:\n    \{\n)'),
         r'\1        // APslicer : plateau à la couleur du filament (option des Paramètres)\n'
         r'        if (wxGetApp().app_config->get_bool("apslicer_plate_follow_filament"))\n'
         r'            if (const auto* cols = preset_bundle.project_config.option<ConfigOptionStrings>("filament_colour"); cols != nullptr && !cols->values.empty()) {\n'
         r'                const wxColour c(from_u8(cols->values.front()));\n'
         r'                if (c.IsOk()) {\n'
         r'                    const ColorRGBA rgba(c.Red() / 255.f, c.Green() / 255.f, c.Blue() / 255.f, 1.f);\n'
         r'                    Bed3D::DEFAULT_MODEL_COLOR      = rgba;\n'
         r'                    Bed3D::DEFAULT_MODEL_COLOR_DARK = rgba;\n'
         r'                }\n'
         r'            }\n'),
    ])
    patch('src/slic3r/GUI/Operations/InstallOps.cpp', [
        (re.compile(r'\A(?![\s\S]*APslicer : la marque de l imprimante)([\s\S]*?            entry\["vendor"\]          = vp\.id;\n)'),
         r'\1            entry["family"]          = model.family; // APslicer : la marque de l imprimante, pour les catégories\n'),
    ])

    # pages web (accueil, assistant…) : la couleur choisie remplace le turquoise d origine
    patch('src/slic3r/GUI/Widgets/WebViewHostDialog.cpp', [
        (re.compile(r'\A(?![\s\S]*APslicer : couleur des pages web)([\s\S]*?    s \+= ":root\[data-orca-theme=\\"light\\"\]\{color-scheme:light;\}";\n)'),
         r'\1    // APslicer : couleur des pages web = couleur choisie (plus forte que global.css)\n'
         r'    s += std::string("html:root,html:root[data-orca-theme]{")\n'
         r'         + "--main-color:" + ::aptheme::shade(0) + ";--main-color-fixed:" + ::aptheme::shade(0) + ";"\n'
         r'         + "--main-color-hover:" + ::aptheme::shade(2) + ";--main-color-fixed-hover:" + ::aptheme::shade(2) + ";"\n'
         r'         + "--main-color-brightest:" + ::aptheme::shade(4) + ";}";\n'
         r'    s += std::string("html:root[data-orca-theme=\\"light\\"],html:root:not([data-orca-theme]){")\n'
         r'         + "--checked-bg:" + ::aptheme::shade(6) + ";--focus-bg:" + ::aptheme::shade(8) + ";}";\n'
         r'    s += std::string("html:root[data-orca-theme=\\"dark\\"]{--main-color:") + ::aptheme::shade(1) + ";}";\n'),
    ])

    # « Mon imprimante est modifiée » : bouton crayon à côté de la connexion
    patch('src/slic3r/GUI/Plater.cpp', [
        (re.compile(r'\A(?![\s\S]*#include "APslicerMods\.hpp")([\s\S]*?#include "APslicerQuick\.hpp"\n)'), r'\1#include "APslicerMods.hpp"\n'),
        (re.compile(r'\A(?![\s\S]*apsl_mods)([\s\S]*?            PhysicalPrinterDialog dlg\(this->GetParent\(\)\);\n            dlg\.ShowModal\(\);\n        \}\);\n)'),
         r'\1\n        // APslicer : « Mon imprimante est modifiée » (extrudeur, firmware, palpeur, buse)\n'
         r'        auto* apsl_mods = new ScalableButton(p->m_panel_printer_title, wxID_ANY, "edit");\n'
         r'        apsl_mods->SetToolTip(_L("My printer is modified"));\n'
         r'        apsl_mods->Bind(wxEVT_BUTTON, [this](wxCommandEvent&) {\n'
         r'            ApslicerModsDialog dlg(this->GetParent());\n'
         r'            dlg.ShowModal();\n'
         r'        });\n'),
        (re.compile(r'\A(?![\s\S]*h_sizer_title->Add\(apsl_mods)([\s\S]*?)(        h_sizer_title->Add\(p->m_printer_connect , 0)'),
         r'\1        h_sizer_title->Add(apsl_mods, 0, wxALIGN_CENTER | wxRIGHT, FromDIP(SidebarProps::WideSpacing())); // APslicer\n\2'),
    ])

    # après le choix de l imprimante : « Ton imprimante est-elle modifiée ? »
    patch('src/slic3r/GUI/GUI_App.cpp', [
        (re.compile(r'\A(?![\s\S]*#include "APslicerMods\.hpp")([\s\S]*?\n)(#include "GUI_App\.hpp"\n)'), r'\1\2#include "APslicerMods.hpp"\n'),
        (re.compile(r'\A(?![\s\S]*APslicer : imprimante modifiée)([\s\S]*?    if \(res\) \{\n        load_current_presets\(\);\n        update_publish_status\(\);\n        mainframe->refresh_plugin_tips\(\);\n)'),
         r'\1        // APslicer : imprimante modifiée ? (extrudeur, firmware, palpeur, buse)\n'
         r'        if (start_page != StartPage::SP_FILAMENTS)\n'
         r'            CallAfter([this]() {\n'
         r'                MessageDialog q(mainframe, _L("Is your printer modified (other extruder, Klipper firmware, levelling probe, other nozzle…)?"),\n'
         r'                                _L("My printer is modified"), wxYES_NO | wxICON_QUESTION);\n'
         r'                if (q.ShowModal() == wxID_YES) {\n'
         r'                    ApslicerModsDialog d(mainframe);\n'
         r'                    d.ShowModal();\n'
         r'                }\n'
         r'            });\n'),
    ])
