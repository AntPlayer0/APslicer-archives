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
        // APslicer couleurs : le nom sur une ligne, les pastilles en dessous (tout reste visible, même fenêtre étroite)
        auto* col = new wxBoxSizer(wxVERTICAL);
        col->Add(create_item_label(label, tooltip), 0, wxEXPAND);
        auto* row = new wxBoxSizer(wxHORIZONTAL);
        row->AddSpacer(FromDIP(DESIGN_LEFT_MARGIN) * 2);
        apslicer_colour_picker(m_parent, row, p.key);
        col->Add(row, 0, wxTOP | wxBOTTOM, FromDIP(4));
        return col;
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
    # les couleurs s'appliquent tout de suite : elles ne demandent plus de redémarrage
    patch('tests/slic3rutils/test_operations.cpp', [
        ('SETTING_USE_ENCRYPTED_TOKEN_FILE, "apslicer_accent", "apslicer_plate_color", "apslicer_text_color", "apslicer_bg_color"};',
         'SETTING_USE_ENCRYPTED_TOKEN_FILE};')])
    patch('src/slic3r/GUI/Preferences.cpp', [
        (re.compile(r'\A(?![\s\S]*#include "APslicerColours\.hpp")([\s\S]*?#include "Preferences\.hpp"\n)'), r'\1#include "APslicerColours.hpp"\n'),
        (ANCIEN, NOUVEAU),
    ])
    appliquer_direct(patch)
    patch('src/slic3r/GUI/Operations/PreferenceOps.cpp', [
        ('L("Main colour (#RRGGBB)")', 'L("Main colour")'),
        # appliquées tout de suite : plus de « (Redémarrage nécessaire) »
        ('    accent.note = L("(Requires restart)");\n    accent.restart_needed = true;\n', ''),
        ('    plate.note = L("(Requires restart)");\n    plate.restart_needed = true;\n', ''),
        ('    text_colour.note = L("(Requires restart)");\n    text_colour.restart_needed = true;\n', ''),
        ('    bg_colour.note = L("(Requires restart)");\n    bg_colour.restart_needed = true;\n', ''),
        ('L("Plate colour (#RRGGBB)")', 'L("Plate colour")'),
        ('L("Text colour (#RRGGBB)")', 'L("Text colour")'),
        ('L("Background colour (#RRGGBB)")', 'L("Background colour")'),
        (re.compile(r'\A[\s\S]*\Z'), lambda m: couleurs_dans_graphisme(m.group(0))),
    ])


AVANT = '''        PreferencesDialog dlg(mainframe);
        dlg.select_tab(tab, highlight_option);
        dlg.ShowModal();
'''
APRES_DLG = '''        // APslicer couleurs : on retient les couleurs avant, pour les appliquer tout de suite si elles changent
        const std::vector<std::string> apsl_cles = {"apslicer_accent", "apslicer_plate_color", "apslicer_text_color", "apslicer_bg_color"};
        std::vector<std::string> apsl_avant;
        for (const std::string& k : apsl_cles) apsl_avant.push_back(app_config->get(k));
        PreferencesDialog dlg(mainframe);
        dlg.select_tab(tab, highlight_option);
        dlg.ShowModal();
        for (size_t i = 0; i < apsl_cles.size(); ++i)
            apsl_couleurs_changees |= app_config->get(apsl_cles[i]) != apsl_avant[i];
'''
FIN = '''    if (need_recreate_gui)
        recreate_GUI(_L("Changing application language"));
}
'''
FIN_NOUVEAU = '''    if (need_recreate_gui)
        recreate_GUI(_L("Changing application language"));
    else if (apsl_couleurs_changees) { // APslicer couleurs : appliquées tout de suite, sans quitter le logiciel
        ::aptheme::set_accent(app_config->get("apslicer_accent").empty() ? std::string(::aptheme::default_hex()) : app_config->get("apslicer_accent"));
        auto iv = [](const char* h) { wxColour c(h); return ImVec4(c.Red() / 255.f, c.Green() / 255.f, c.Blue() / 255.f, 1.f); };
        ImGuiWrapper::COL_ORCA            = iv(::aptheme::shade(0));
        ImGuiWrapper::COL_ORCA_DARK       = iv(::aptheme::shade(1));
        ImGuiWrapper::COL_ORCA_HOVER      = iv(::aptheme::shade(3));
        ImGuiWrapper::COL_ORCA_HOVER_DARK = iv(::aptheme::shade(2));
        static const ColorRGBA plateau_origine = Bed3D::DEFAULT_MODEL_COLOR, plateau_origine_sombre = Bed3D::DEFAULT_MODEL_COLOR_DARK,
                               selection_origine = PartPlate::SELECT_COLOR;
        const wxColour pc(wxString::FromUTF8(app_config->get("apslicer_plate_color")));
        if (pc.IsOk() && !app_config->get("apslicer_plate_color").empty()) {
            const ColorRGBA rgba(pc.Red() / 255.f, pc.Green() / 255.f, pc.Blue() / 255.f, 1.f);
            Bed3D::DEFAULT_MODEL_COLOR = Bed3D::DEFAULT_MODEL_COLOR_DARK = PartPlate::SELECT_COLOR = rgba;
        } else {
            Bed3D::DEFAULT_MODEL_COLOR = plateau_origine; Bed3D::DEFAULT_MODEL_COLOR_DARK = plateau_origine_sombre; PartPlate::SELECT_COLOR = selection_origine;
        }
        init_label_colours();
        recreate_GUI(_L("Applying the colours"));
    }
}
'''


def appliquer_direct(patch):
    patch('src/slic3r/GUI/GUI_App.cpp', [
        (re.compile(r'(    bool need_recreate_gui = false;\n    std::string pending_language;\n)(?!    bool apsl_couleurs_changees)'),
         r'\1    bool apsl_couleurs_changees = false; // APslicer couleurs\n'),
        (re.compile(r'(?<!        for \(const std::string& k : apsl_cles\) apsl_avant\.push_back\(app_config->get\(k\)\);\n)' + re.escape(AVANT)),
         lambda m: APRES_DLG),
        (FIN, FIN_NOUVEAU),
    ])
