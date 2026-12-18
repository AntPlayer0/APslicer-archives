"""APslicer 2 : confort des fenêtres et de la recherche.
- toutes les fenêtres à barre de titre peuvent être agrandies et redimensionnées (assistant, Paramètres,
  réglages du filament ou de l'imprimante, créer une imprimante…) ;
- la case de recherche des réglages est toujours affichée : on clique dedans, la liste s'ouvre,
  sans passer par la loupe (la case ne disparaît plus, donc rien ne bouge ni ne se recalcule) ;
- la liste de recherche se détache de la case quand elle se ferme (avant, chaque ouverture en ajoutait une)."""
import re

FR = {
    "Follow APslicer and its creator AntPlayer:": "Suivre APslicer et son créateur AntPlayer :",
    "Model downloaded": "Modèle téléchargé",
    "\"%1%\" is ready. What do you want to do?": "« %1% » est prêt. Que veux-tu faire ?",
    "Open in APslicer": "Ouvrir dans APslicer",
    "Save on my PC": "Enregistrer sur mon PC",
    "Both": "Les deux",
    "Remember my choice (can be changed at the top of the Models tab)": "Retenir mon choix (modifiable en haut de l'onglet Modèles)",
    "After a download:": "Après un téléchargement :",
    "Ask me": "Me demander",
    "Save the model": "Enregistrer le modèle",
    "Could not save the file: %1%": "Impossible d'enregistrer le fichier : %1%",
    "More options": "Plus d'options",
    "Background around the plate": "Fond autour du plateau",
    "Colour of the 3D view around the plate. Leave empty to follow the background colour.": "Couleur de la vue 3D autour du plateau. Laisse vide pour suivre la couleur de fond.",
    "Add or remove printers": "Ajouter ou enlever des imprimantes",
    "This is your only printer. Add the new one first, then you can delete this one.": "C'est ta seule imprimante. Ajoute d'abord la nouvelle, ensuite tu pourras supprimer celle-ci.",
    "Delete the printer \"%1%\" from your list?\nYou can add it back at any time with \"Add or remove printers\".": "Supprimer l'imprimante « %1% » de ta liste ?\nTu pourras la remettre quand tu veux avec « Ajouter ou enlever des imprimantes ».",
    "APslicer is based on %1%, a free and open-source slicer. Thanks to its authors and contributors.": "APslicer est basé sur %1%, un slicer libre et gratuit. Merci à ses auteurs et contributeurs.",
    "Delete this printer": "Supprimer cette imprimante",
    "In the Prepare tab, click the Wi-Fi icon next to your printer.": "Dans l'onglet Préparer, clique sur l'icône Wi-Fi à côté de ton imprimante.",
    "Enter the printer's IP address: Wi-Fi, cable (RJ45), or both. APslicer uses whichever answers.": "Entre l'adresse IP de l'imprimante : Wi-Fi, câble (RJ45), ou les deux. APslicer utilise celle qui répond.",
    "The IP address is shown on the printer's screen, in its network or Wi-Fi settings.": "L'adresse IP s'affiche sur l'écran de l'imprimante, dans ses réglages réseau ou Wi-Fi.",
    "Click OK: this Device tab then shows your printer.": "Clique sur OK : cet onglet Appareil affiche alors ton imprimante.",
}


def appliquer(patch):
    appliquer_numero(patch)
    appliquer_preferences(patch)
    appliquer_suppression(patch)
    appliquer_apropos(patch)
    appliquer_suppression_liste(patch)
    appliquer_scene(patch)
    appliquer_couleurs_partout(patch)
    appliquer_identite(patch)
    patch('src/slic3r/GUI/GUI_Utils.hpp', [
        (": P(parent, id, title, pos, size, style, name)\n    {\n        int dpi = get_dpi_for_window(this);",
         ": P(parent, id, title, pos, size,\n"
         "            // APslicer : toute fenêtre à barre de titre se redimensionne et s'agrandit\n"
         "            (style & wxCAPTION) ? (style | wxRESIZE_BORDER | wxMAXIMIZE_BOX | wxSYSTEM_MENU) : style, name)\n"
         "    {\n        int dpi = get_dpi_for_window(this);"),
    ])

    patch('src/slic3r/GUI/Tab.hpp', [
        (re.compile(r'(    TextInput \*\t\t\t\tm_search_input \{nullptr\};\n)(?!    bool                    m_search_open)'),
         r'\1    bool                    m_search_open {false}; // APslicer : la liste de recherche est ouverte\n'),
    ])
    patch('src/slic3r/GUI/Tab.cpp', [
        ('        m_btn_search->Show(); // APslicer : rien d autre n a été caché\n        m_search_item->Hide();\n',
         '        // APslicer : la case de recherche reste affichée, on la vide\n'
         '        m_search_open = false;\n        m_search_input->GetTextCtrl()->ChangeValue(wxEmptyString);\n'),
        ('    m_search_item->Hide();\n    //m_btn_search->SetId(wxID_FIND_PROCESS);\n',
         '    m_btn_search->Hide(); // APslicer : la case de recherche est toujours affichée, la loupe ne sert plus\n'
         '    {\n'
         '        auto ouvrir = [this]() {\n'
         '            if (m_search_open || wxGetApp().plater() == nullptr || !m_search_item->IsShownOnScreen()) return;\n'
         '            m_search_open = true;\n'
         '            wxGetApp().plater()->search(false, m_type, m_top_panel->GetParent(), m_search_input, m_search_item);\n'
         '        };\n'
         '        m_search_input->GetTextCtrl()->Bind(wxEVT_LEFT_DOWN, [this, ouvrir](wxMouseEvent& e) { e.Skip(); CallAfter(ouvrir); });\n'
         '    }\n'
         '    //m_btn_search->SetId(wxID_FIND_PROCESS);\n'),
        ('         m_btn_search->Hide();\n         m_search_item->Show();\n',
         '         m_search_input->SetFocus(); // APslicer : la case ouvre la liste elle-même\n'),
        ('         wxGetApp().plater()->search(false, m_type, m_top_panel->GetParent(), m_search_input, m_btn_search);\n         Thaw();',
         '         Thaw();'),
        ('    m_top_sizer->Add(m_search_item      , 1, wxALIGN_CENTER_VERTICAL | wxLEFT, FromDIP(SidebarProps::ContentMargin()));',
         '    m_top_sizer->Add(m_search_item      , 2, wxALIGN_CENTER_VERTICAL | wxLEFT | wxRIGHT, FromDIP(SidebarProps::ContentMargin())); // APslicer : toujours affichée'),
        ('        m_top_sizer->Add(m_presets_choice, 1, wxLEFT | wxALIGN_CENTER_VERTICAL, FromDIP(SidebarProps::ElementSpacing()));',
         '        m_top_sizer->Add(m_presets_choice, 3, wxLEFT | wxALIGN_CENTER_VERTICAL, FromDIP(SidebarProps::ElementSpacing())); // APslicer : plus large que la recherche'),
    ])

    patch('src/slic3r/GUI/Search.hpp', [
        ('    OptionsSearcher *searcher{nullptr};\n\n    void OnInputText(wxCommandEvent &event);',
         '    OptionsSearcher *searcher{nullptr};\n    bool             m_mort{false}; // APslicer : déjà fermée\n\n    void OnInputText(wxCommandEvent &event);'),
    ])
    patch('src/slic3r/GUI/Search.cpp', [
        ('void SearchDialog::Die() \n{\n    PopupWindow::Dismiss();\n    wxCommandEvent event(wxCUSTOMEVT_EXIT_SEARCH);\n    wxPostEvent(search_line, event);\n}',
         'void SearchDialog::Die() \n{\n'
         '    if (m_mort) return; // APslicer : une seule fermeture\n    m_mort = true;\n'
         '    PopupWindow::Dismiss();\n'
         '    // APslicer : la case de recherche appartient à l\'onglet et reste affichée ; on la détache de cette liste\n'
         '    search_line->Unbind(wxEVT_TEXT, &SearchDialog::OnInputText, this);\n'
         '    search_line->Unbind(wxEVT_LEFT_UP, &SearchDialog::OnLeftUpInTextCtrl, this);\n'
         '    wxCommandEvent event(wxCUSTOMEVT_EXIT_SEARCH);\n    wxPostEvent(search_line, event);\n'
         '    CallAfter([this]() { Destroy(); });\n}'),
        ('        CallAfter([this] { m_search_item_tag->SetFocus(); });',
         '        // APslicer : la case de recherche reste affichée, le focus va au panneau\n'
         '        if (wxWindow* panneau = m_event_tag) panneau->SetFocus();'),
    ])


# ---- numéro du plateau (« 01 ») à la couleur du premier filament ----
NUMERO = '''
// APslicer : le numéro du plateau (« 01 ») prend la couleur du premier filament ; un filament très sombre
// est éclairci pour rester lisible sur le plateau.
static std::string ap_couleur_numero_texte()
{
    if (wxGetApp().preset_bundle != nullptr)
        if (auto* c = wxGetApp().preset_bundle->project_config.option<ConfigOptionStrings>("filament_colour"); c != nullptr && !c->values.empty())
            return c->values.front();
    return std::string();
}

static wxColour ap_couleur_numero(const std::string& texte)
{
    wxColour c(from_u8(texte));
    if (!c.IsOk()) return ::aptheme::accent();
    if (0.299 * c.Red() + 0.587 * c.Green() + 0.114 * c.Blue() < 70.)
        c = c.ChangeLightness(170);
    return c;
}

static std::string g_ap_numero_couleur;

static void ap_generer_numeros(GLTexture* textures)
{
    g_ap_numero_couleur = ap_couleur_numero_texte();
    const wxColour couleur = ap_couleur_numero(g_ap_numero_couleur);
    auto l = Label::sysFont(int(wxGetApp().em_unit() * PARTPLATE_ICON_SIZE), true);
    for (int i = 0; i < MAX_PLATE_COUNT; i++) {
        textures[i].reset();
        const std::string texte = i < 9 ? std::string("0") + std::to_string(i + 1) : std::to_string(i + 1);
        textures[i].generate_from_text_string(texte, l, *wxBLACK, couleur);
    }
}

static void ap_numeros_a_jour(GLTexture* textures)
{
    if (ap_couleur_numero_texte() != g_ap_numero_couleur)
        ap_generer_numeros(textures);
}
'''


def appliquer_numero(patch):
    patch('src/slic3r/GUI/PartPlate.cpp', [
        (re.compile(r'\A(?![\s\S]*ap_couleur_numero_texte)([\s\S]*?namespace Slic3r \{\nnamespace GUI \{\n)'),
         lambda m: m.group(1) + NUMERO),
        ('\t\t\twxColour foreground = ::aptheme::accent(); // APslicer couleur\n\t\t\tif (!m_idx_textures[i].generate_from_text_string(file_name, *font, *wxBLACK, foreground)) {',
         '\t\t\twxColour foreground = ap_couleur_numero(ap_couleur_numero_texte()); // APslicer : couleur du premier filament\n'
         '\t\t\tg_ap_numero_couleur = ap_couleur_numero_texte();\n'
         '\t\t\tif (!m_idx_textures[i].generate_from_text_string(file_name, *font, *wxBLACK, foreground)) {'),
        (re.compile(r'(?<!suit la couleur du filament)(\n[ \t]*)(render_icon_texture\(m_plate_idx_icon, m_partplate_list->m_idx_textures\[m_plate_index\]\);)'),
         r'\1ap_numeros_a_jour(m_partplate_list->m_idx_textures); // APslicer : suit la couleur du filament\1\2'),
    ])


def appliquer_preferences(patch):
    # Paramètres : un bouton « Appliquer » en bas ; il ferme la fenêtre et applique tout de suite (couleurs comprises)
    patch('src/slic3r/GUI/Preferences.cpp', [
        ('    m_sizer_body->Add(m_parent, 1, wxEXPAND);\n\n    SetSizer(m_sizer_body);',
         '    m_sizer_body->Add(m_parent, 1, wxEXPAND);\n'
         '    { // APslicer : bouton Appliquer\n'
         '        auto* boutons = new DialogButtons(this, {"Apply"});\n'
         '        boutons->GetAPPLY()->Bind(wxEVT_BUTTON, [this](wxCommandEvent&) { EndModal(wxID_OK); });\n'
         '        m_sizer_body->Add(boutons, 0, wxEXPAND);\n'
         '    }\n\n    SetSizer(m_sizer_body);'),
        (re.compile(r'\A(?![\s\S]*#include "Widgets/DialogButtons\.hpp")([\s\S]*?#include "Preferences\.hpp"\n)'),
         lambda m: m.group(1) + '#include "Widgets/DialogButtons.hpp"\n'),
    ])


def appliquer_suppression(patch):
    # Panneau Imprimante : une corbeille pour supprimer l'imprimante choisie. Une imprimante à toi (copie, modifiée…)
    # est supprimée après confirmation ; une imprimante du catalogue s'enlève depuis la liste des imprimantes.
    import os
    chemin = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src/slic3r/GUI/Plater.cpp')
    if 'apsl_suppr' in open(chemin, encoding='utf-8', errors='surrogateescape').read():
        return
    patch('src/slic3r/GUI/Plater.cpp', [
        ('        // ORCA use sync button on titlebar\n        p->m_printer_bbl_sync = new ScalableButton',
         '        // APslicer : supprimer l\'imprimante choisie\n'
         '        auto* apsl_suppr = new ScalableButton(p->m_panel_printer_title, wxID_ANY, "aps_trash");\n'
         '        apsl_suppr->SetToolTip(_L("Delete this printer"));\n'
         '        apsl_suppr->Bind(wxEVT_BUTTON, [](wxCommandEvent&) { wxGetApp().CallAfter([] { apslicer_supprimer_imprimante(); }); });\n\n'
         '        // ORCA use sync button on titlebar\n        p->m_printer_bbl_sync = new ScalableButton'),
        ('        h_sizer_title->Add(apsl_mods, 0, wxALIGN_CENTER | wxRIGHT, FromDIP(SidebarProps::WideSpacing())); // APslicer\n',
         '        h_sizer_title->Add(apsl_mods, 0, wxALIGN_CENTER | wxRIGHT, FromDIP(SidebarProps::WideSpacing())); // APslicer\n'
         '        h_sizer_title->Add(apsl_suppr, 0, wxALIGN_CENTER | wxRIGHT, FromDIP(SidebarProps::WideSpacing())); // APslicer\n'),
    ])


RESEAUX = """    { // APslicer : reseaux du createur
        auto* titre = new wxStaticText(this, wxID_ANY, _L("Follow APslicer and its creator AntPlayer:"));
        titre->SetFont(Label::Body_12);
        titre->SetForegroundColour(wxColour(107, 107, 107));
        text_sizer->Add(titre, 0, wxTOP, FromDIP(10));
        auto* liens = new wxHtmlWindow(this, wxID_ANY, wxDefaultPosition, wxSize(FromDIP(520), FromDIP(44)), wxHW_SCROLLBAR_NEVER);
        wxFont font = get_default_font(this);
        const int fs = font.GetPointSize() - 1;
        int tailles[] = {fs, fs, fs, fs, fs, fs, fs};
        liens->SetFonts(font.GetFaceName(), font.GetFaceName(), tailles);
        liens->SetBorders(2);
        const wxColour fond = GetBackgroundColour();
        const std::string fond_txt = encode_color(ColorRGB(fond.Red(), fond.Green(), fond.Blue()));
        liens->SetPage(from_u8("<html><body bgcolor=\\"" + fond_txt + "\\"><p>"
            "<a href=\\"https://discord.gg/GpDeFfbHCJ\\">Discord</a> &nbsp;·&nbsp; "
            "<a href=\\"https://www.youtube.com/@AntPlayer\\">YouTube</a> &nbsp;·&nbsp; "
            "<a href=\\"https://www.twitch.tv/antplayer0\\">Twitch</a> &nbsp;·&nbsp; "
            "<a href=\\"https://www.tiktok.com/@antplayer46\\">TikTok</a> &nbsp;·&nbsp; "
            "<a href=\\"https://www.instagram.com/_antplayer1_/\\">Instagram</a> &nbsp;·&nbsp; "
            "<a href=\\"https://github.com/AntPlayer0/APslicer\\">GitHub</a>"
            "</p></body></html>"));
        liens->Bind(wxEVT_HTML_LINK_CLICKED, &AboutDialog::onLinkClicked, this);
        text_sizer->Add(liens, 0, wxTOP, FromDIP(2));
    }
"""


def appliquer_apropos(patch):
    # « À propos » : APslicer dit d'où il vient (le nom est passé en paramètre pour échapper au remplacement d'« Orca »)
    patch('src/slic3r/GUI/AboutDialog.cpp', [
        (re.compile(r'\A(?![\s\S]*APslicer : origine)([\s\S]*?)(    text_list\.push_back\(_L\("Open-source slicing stands)'),
         lambda m: m.group(1) + '    // APslicer : origine\n    text_list.push_back(format_wxstr(_L("APslicer is based on %1%, a free and open-source slicer. Thanks to its authors and contributors."), "OrcaSlicer"));\n' + m.group(2)),
        # les réseaux d'AntPlayer (créateur d'APslicer), cliquables, sous le texte
        (re.compile(r'\A(?![\s\S]*APslicer : reseaux)([\s\S]*?)(    text_sizer_horiz->Add\(text_sizer, 1, wxALL,0\);\n)'),
         lambda m: m.group(1) + RESEAUX + m.group(2)),
    ])


def appliquer_suppression_liste(patch):
    # la corbeille et la ligne de la liste font la même chose (APslicerSupprimer.hpp)
    patch('src/slic3r/GUI/Plater.cpp', [
        ("""        apsl_suppr->Bind(wxEVT_BUTTON, [](wxCommandEvent&) {
            const Preset& pr = wxGetApp().preset_bundle->printers.get_selected_preset();
            if (!pr.is_system && !pr.is_default) {
                if (Tab* tab = wxGetApp().get_tab(Preset::TYPE_PRINTER)) tab->delete_preset();
            } else
                wxGetApp().run_wizard(RunReason::RR_USER, StartPage::SP_PRINTERS);
        });
""", """        apsl_suppr->Bind(wxEVT_BUTTON, [](wxCommandEvent&) { wxGetApp().CallAfter([] { apslicer_supprimer_imprimante(); }); });
"""),
        (re.compile(r'\A(?![\s\S]*#include "APslicerSupprimer\.hpp")([\s\S]*?#include "Plater\.hpp"\n)'),
         lambda m: m.group(1) + '#include "APslicerSupprimer.hpp"\n'),
    ])
    patch('src/slic3r/GUI/PresetComboBoxes.hpp', [
        (re.compile(r'(        LABEL_ITEM_WIZARD_ADD_PRINTERS,\n)(?!        LABEL_ITEM_APSLICER_DELETE_PRINTER)'),
         r'\1        LABEL_ITEM_APSLICER_DELETE_PRINTER, // APslicer\n'),
    ])
    patch('src/slic3r/GUI/PresetComboBoxes.cpp', [
        ('            set_label_marker(Append(separator(L("Select/Remove printers (system presets)")), *bmp), LABEL_ITEM_WIZARD_PRINTERS);\n'
         '            set_label_marker(Append(separator(L("Create printer")), *bmp), LABEL_ITEM_WIZARD_ADD_PRINTERS);\n',
         '            set_label_marker(Append(separator(L("Add or remove printers")), *bmp), LABEL_ITEM_WIZARD_PRINTERS); // APslicer\n'
         '            set_label_marker(Append(separator(L("Create printer")), *bmp), LABEL_ITEM_WIZARD_ADD_PRINTERS);\n'
         '            set_label_marker(Append(separator(L("Delete this printer")), *bmp), LABEL_ITEM_APSLICER_DELETE_PRINTER); // APslicer\n'),
        ('        if (marker == LABEL_ITEM_MARKER || marker == LABEL_ITEM_DISABLED)\n            return;\n        //if (marker == LABEL_ITEM_WIZARD_PRINTERS)\n',
         '        if (marker == LABEL_ITEM_MARKER || marker == LABEL_ITEM_DISABLED)\n            return;\n'
         '        if (marker == LABEL_ITEM_APSLICER_DELETE_PRINTER) { // APslicer\n'
         '            wxTheApp->CallAfter([]() { apslicer_supprimer_imprimante(); });\n            return;\n        }\n'
         '        //if (marker == LABEL_ITEM_WIZARD_PRINTERS)\n'),
        (re.compile(r'\A(?![\s\S]*#include "APslicerSupprimer\.hpp")([\s\S]*?#include "PresetComboBoxes\.hpp"\n)'),
         lambda m: m.group(1) + '#include "APslicerSupprimer.hpp"\n'),
    ])


def appliquer_scene(patch):
    # Couleurs : « Fond autour du plateau » (la zone grise de la vue 3D). Sans choix, elle suit la couleur de fond
    # de l'interface, adoucie vers le gris pour que le plateau et les pièces restent bien visibles.
    patch('src/slic3r/GUI/Operations/PreferenceOps.cpp', [
        (re.compile(r'(    bg_colour\.own_row = true;\n)(?!    // APslicer : fond de la vue 3D)'),
         r'\1    // APslicer : fond de la vue 3D\n'
         r'    Preference& scene_colour = t.text("apslicer_scene_color", L("Background around the plate"),\n'
         r'        {L("Colour of the 3D view around the plate. Leave empty to follow the background colour.")});\n'
         r'    scene_colour.own_row = true;\n'),
    ])
    patch('src/slic3r/GUI/Preferences.cpp', [
        ('p.key == "apslicer_plate_color" || p.key == "apslicer_accent") {',
         'p.key == "apslicer_plate_color" || p.key == "apslicer_accent" || p.key == "apslicer_scene_color") {'),
    ])
    patch('src/slic3r/GUI/APslicerColours.hpp', [
        (re.compile(r'\A(?![\s\S]*apslicer_scene_color)([\s\S]*?)(    if \(key == "apslicer_plate_color"\)\n)'),
         r'\1    if (key == "apslicer_scene_color") // APslicer : fond autour du plateau\n'
         r'        return {{"#E6E8EB", _L("Light grey")}, {"#D9DDE3", _L("Grey")}, {"#DCE6F2", _L("Blue")}, {"#4A4F57", _L("Dark grey")}, {"#2A2D33", _L("Black")}};\n'
         r'\2'),
    ])
    patch('src/slic3r/GUI/GUI_App.cpp', [
        ('const std::vector<std::string> apsl_cles = {"apslicer_accent", "apslicer_plate_color", "apslicer_text_color", "apslicer_bg_color"};',
         'const std::vector<std::string> apsl_cles = {"apslicer_accent", "apslicer_plate_color", "apslicer_text_color", "apslicer_bg_color", "apslicer_scene_color"};'),
    ])
    patch('src/slic3r/GUI/GLCanvas3D.cpp', [
        (re.compile(r'(    ColorRGBA background_color = m_is_dark \? DEFAULT_BG_LIGHT_COLOR_DARK : DEFAULT_BG_LIGHT_COLOR;\n)(?!    // APslicer : fond)'),
         lambda m: m.group(1) +
         '    // APslicer : fond autour du plateau choisi dans les Paramètres, sinon la couleur de fond adoucie\n'
         '    if (const AppConfig* ac = wxGetApp().app_config; ac != nullptr) {\n'
         '        const std::string scene = ac->get("apslicer_scene_color"), fond = ac->get("apslicer_bg_color");\n'
         '        const wxColour    c(wxString::FromUTF8(!scene.empty() ? scene : fond));\n'
         '        if (c.IsOk() && (!scene.empty() || !fond.empty())) {\n'
         '            ColorRGBA choisi(c.Red() / 255.f, c.Green() / 255.f, c.Blue() / 255.f, 1.f);\n'
         '            if (scene.empty()) // fond de l interface : mélangé au gris pour garder le contraste avec le plateau\n'
         '                for (int i = 0; i < 3; ++i) choisi[i] = 0.6f * choisi[i] + 0.4f * background_color[i];\n'
         '            background_color = choisi;\n'
         '        }\n'
         '    }\n'),
    ])


BARRE_BAS = r'''        m_main_sizer->Add(m_tabpanel, 1, wxEXPAND | wxTOP, 0);
        { // APslicer : barre du bas. Dans Préparer : « Découper » (avec son menu) ; dans Aperçu : « Imprimer » (avec
          // son menu : exporter le G-code, envoyer…). Ce sont les mêmes boutons que ceux du haut, placés sous la vue.
            auto* bas     = new wxPanel(this);
            bas->SetBackgroundColour(StateColor::darkModeColorFor(wxColour("#F4F4F4")));
            auto* sz      = new wxBoxSizer(wxHORIZONTAL);
            auto* action  = new Button(bas, _L("Slice plate"));
            action->SetStyle(ButtonStyle::Confirm, ButtonType::Choice);
            auto* menu    = new Button(bas, wxString::FromUTF8("\xE2\x96\xBE")); // ▾
            menu->SetStyle(ButtonStyle::Confirm, ButtonType::Choice);
            menu->SetToolTip(_L("More options"));
            sz->AddStretchSpacer();
            sz->Add(action, 0, wxALIGN_CENTER_VERTICAL | wxTOP | wxBOTTOM, FromDIP(6));
            sz->Add(menu, 0, wxALIGN_CENTER_VERTICAL | wxLEFT | wxRIGHT, FromDIP(4));
            sz->AddSpacer(FromDIP(12));
            bas->SetSizer(sz);
            m_main_sizer->Add(bas, 0, wxEXPAND);
            auto dans_apercu = [this]() { return m_tabpanel->GetSelectedPageName() == TAB_ID_PREVIEW; };
            auto montrer = [this, bas]() {
                const wxString page = m_tabpanel->GetSelectedPageName();
                const bool     voir = page == TAB_ID_PREPARE || page == TAB_ID_PREVIEW;
                if (bas->IsShown() != voir) { bas->Show(voir); Layout(); }
            };
            action->Bind(wxEVT_BUTTON, [this, dans_apercu](wxCommandEvent&) {
                wxWindow* cible = dans_apercu() ? static_cast<wxWindow*>(m_print_btn) : static_cast<wxWindow*>(m_slice_btn);
                if (cible == nullptr || !cible->IsEnabled()) return;
                wxCommandEvent clic(wxEVT_BUTTON, cible->GetId());
                clic.SetEventObject(cible);
                cible->GetEventHandler()->ProcessEvent(clic);
            });
            menu->Bind(wxEVT_BUTTON, [this, dans_apercu](wxCommandEvent&) {
                wxWindow* cible = dans_apercu() ? static_cast<wxWindow*>(m_print_option_btn) : static_cast<wxWindow*>(m_slice_option_btn);
                if (cible == nullptr || !cible->IsEnabled()) return;
                wxCommandEvent clic(wxEVT_BUTTON, cible->GetId());
                clic.SetEventObject(cible);
                cible->GetEventHandler()->ProcessEvent(clic);
            });
            // même texte et même état que le bouton du haut
            bas->Bind(wxEVT_UPDATE_UI, [this, action, menu, dans_apercu, montrer](wxUpdateUIEvent&) {
                montrer();
                wxWindow* haut = dans_apercu() ? static_cast<wxWindow*>(m_print_btn) : static_cast<wxWindow*>(m_slice_btn);
                if (haut == nullptr) return;
                if (action->GetLabel() != haut->GetLabel()) { action->SetLabel(haut->GetLabel()); action->GetParent()->Layout(); }
                if (action->IsEnabled() != haut->IsEnabled()) { action->Enable(haut->IsEnabled()); menu->Enable(haut->IsEnabled()); }
            });
            m_tabpanel->Bind(wxEVT_NOTEBOOK_PAGE_CHANGED, [montrer](wxBookCtrlEvent& e) { e.Skip(); montrer(); });
            bas->Show(false);
        }
'''


def appliquer_barre_bas(patch):
    patch('src/slic3r/GUI/MainFrame.cpp', [
        (re.compile(r'        m_main_sizer->Add\(m_tabpanel, 1, wxEXPAND \| wxTOP, 0\);\n(?!        \{ // APslicer : barre du bas)'),
         lambda m: BARRE_BAS),
    ])


def appliquer_couleurs_partout(patch):
    # couleurs de texte et de fond appliquées tout de suite partout (pas seulement au prochain lancement)
    patch('src/slic3r/GUI/GUI_App.cpp', [
        (re.compile(r'(?<!APslicer : texte et fond tout de suite\n)(        init_label_colours\(\);\n        recreate_GUI\(_L\("Applying the colours"\)\);)'),
         lambda m: '        ::aptheme::set_user_colours(app_config->get("apslicer_text_color"), app_config->get("apslicer_bg_color"));\n'
                   '        // APslicer : texte et fond tout de suite\n' + m.group(1)),
    ])


ACCUEIL_JS = r'''
    // APslicer : la page d'accueil prend la couleur de fond et de texte choisies dans les Paramètres
    if (const auto& u = ::aptheme::user_colours(); u.has_bg || u.has_text) {
        const wxString bg = u.has_bg ? u.bg.GetAsString(wxC2S_HTML_SYNTAX) : wxString(), tx = u.has_text ? u.text.GetAsString(wxC2S_HTML_SYNTAX) : wxString();
        RunScript(wxString::Format(
            "(function(){var bg='%s',tx='%s';function f(){var s=document.getElementById('apsl-couleurs');"
            "if(!s){s=document.createElement('style');s.id='apsl-couleurs';document.head.appendChild(s);}"
            "s.textContent='html,body{'+(bg?'background:'+bg+' !important;':'')+(tx?'color:'+tx+' !important;':'')+'}';"
            "document.querySelectorAll('body *').forEach(function(e){var c=getComputedStyle(e);"
            "if(bg&&(c.backgroundColor==='rgb(255, 255, 255)'||c.backgroundColor==='rgb(45, 45, 49)'))e.style.backgroundColor=bg;"
            "if(tx&&(c.color==='rgb(0, 0, 0)'||c.color==='rgb(51, 51, 51)'||c.color==='rgb(54, 54, 54)'||c.color==='rgb(38, 46, 48)'||c.color==='rgb(239, 239, 240)'))e.style.color=tx;});}"
            "f();setTimeout(f,800);setTimeout(f,2500);})()", bg, tx));
    }
'''


def appliquer_identite(patch):
    # numéro de version affiché : celui d'APslicer (apslicer/VERSION), pas celui d'OrcaSlicer
    patch('src/slic3r/GUI/AboutDialog.cpp', [
        ('auto          version_string = std::string(SoftFever_VERSION);', 'auto          version_string = std::string(ANTSLICER_VERSION); // APslicer'),
    ])
    patch('src/slic3r/GUI/GUI_App.cpp', [
        ('    version_display = SoftFever_VERSION;\n', '    version_display = ANTSLICER_VERSION; // APslicer\n'),
    ])
    patch('src/slic3r/GUI/TroubleshootDialog.cpp', [
        ('new Label(this, wxString(SoftFever_VERSION), wxALIGN_CENTRE_HORIZONTAL);', 'new Label(this, wxString(ANTSLICER_VERSION), wxALIGN_CENTRE_HORIZONTAL); // APslicer'),
    ])
    # pas de liens vers le wiki d'Orca sur les noms des réglages (le nom reste, sans lien ni soulignement)
    patch('src/slic3r/GUI/OG_CustomCtrl.cpp', [
        ('    bool suppress_hyperlinks = false;\n', '    bool suppress_hyperlinks = true; // APslicer : pas de lien vers le wiki d Orca\n'),
        (re.compile(r'    if \(!is_focused \|\| og_line\.label_path\.empty\(\)\)'),
         '    if (true || !is_focused || og_line.label_path.empty()) // APslicer : pas de lien'),
    ])
    patch('src/slic3r/GUI/WebViewDialog.cpp', [
        (re.compile(r'(        RunScript\("SetCloudMode\(true\)"\);\n    UpdateState\(\);\n)(?!\n    // APslicer : la page d.accueil)'),
         lambda m: m.group(1) + ACCUEIL_JS),
        (re.compile(r'\A(?![\s\S]*#include "APslicerTheme\.hpp")([\s\S]*?#include "WebViewDialog\.hpp"\n)'),
         lambda m: m.group(1) + '#include "APslicerTheme.hpp"\n'),
    ])
