#pragma once

// APslicer : « Mon imprimante est modifiée ». L'utilisateur dit ce qu'il a changé sur sa machine
// (extrudeur, tête, firmware, démarrage Klipper, mécanique, palpeur, buse), avec « Autre » + une précision
// libre à chaque question, et APslicer adapte les réglages puis les enregistre comme une nouvelle imprimante
// « … (modifiée) ». Règle : on ne change que ce qui est sûr (valeurs des profils d'origine des slicers pour
// des machines équivalentes : direct drive ≈ 0,8 mm de rétraction, bowden ≈ 5 mm ; hauteur de couche de
// 20 % à 75 % de la buse ; G-code de démarrage Klipper sans macro). Tête, mécanique et précisions libres sont
// notées dans les notes de l'imprimante, sans toucher aux vitesses : elles servent au partage de profils.
#include "GUI.hpp"
#include "GUI_App.hpp"
#include "MainFrame.hpp"
#include "format.hpp"
#include "GUI_Utils.hpp"
#include "I18N.hpp"
#include "MsgDialog.hpp"
#include "Tab.hpp"
#include "Widgets/RadioGroup.hpp"
#include "Widgets/DialogButtons.hpp"
#include "Widgets/Label.hpp"
#include "Widgets/TextInput.hpp"
#include "libslic3r/PresetBundle.hpp"
#include "libslic3r/PrintConfig.hpp"

#include <wx/panel.h>
#include <wx/simplebook.h>
#include <wx/sizer.h>
#include <wx/stattext.h>
#include <wx/textctrl.h>

#include <boost/algorithm/string/trim.hpp>

#include <algorithm>
#include <cctype>
#include <cmath>
#include <regex>
#include <string>
#include <vector>

namespace Slic3r::GUI {

// Les réponses (0 = d'origine / ne rien changer ; le dernier choix de chaque question = « Autre »)
struct ApslicerMods
{
    int         extruder = 0, hotend = 0, firmware = 0, macros = 0, motion = 0, probe = 0, nozzle = 0;
    std::string extruder_txt, hotend_txt, firmware_txt, macros_txt, motion_txt, probe_txt, notes;
};

// Les questions, communes à la fenêtre et à l'assistant (resources/web/guide/aps/aps.js garde le même ordre)
struct ApslicerQuestion { wxString titre, aide; std::vector<wxString> choix; int ApslicerMods::*valeur; std::string ApslicerMods::*texte; };
inline std::vector<ApslicerQuestion> apslicer_questions()
{
    return {
        {_L("Extruder"), _L("Direct drive: the motor sits on the print head. Bowden: the motor is on the frame and pushes the filament through a tube."),
         {_L("Original (unchanged)"), _L("Direct Drive"), _L("Bowden"), _L("Other")}, &ApslicerMods::extruder, &ApslicerMods::extruder_txt},
        {_L("Hotend (print head)"), _L("The part that melts the filament. A high-flow hotend can print faster; its limit is set in the filament settings."),
         {_L("Original (unchanged)"), _L("Standard (V6, MK8…)"), _L("High flow (Volcano, CHT, Rapido…)"), _L("Other")}, &ApslicerMods::hotend, &ApslicerMods::hotend_txt},
        {_L("Firmware"), _L("The program inside the printer's board. Klipper also needs a small computer (Raspberry Pi, Sonic Pad…)."),
         {_L("Original (unchanged)"), "Klipper", "Marlin 2", "RepRapFirmware", _L("Other")}, &ApslicerMods::firmware, &ApslicerMods::firmware_txt},
        {_L("Klipper start and end macros"),
         _L("Only for Klipper. Many profiles start with PRINT_START and end with PRINT_END. If your printer.cfg does not have these macros, the print cannot start: choose the universal start."),
         {_L("Do not change"), _L("My printer.cfg has PRINT_START and PRINT_END"), _L("I don't know / no macros: universal start"), _L("My macro has another name")},
         &ApslicerMods::macros, &ApslicerMods::macros_txt},
        {_L("Frame and motion"), _L("For example linear rails, or a reinforced frame (Anet A8 to AM8, aluminium extrusions). Noted in the printer's notes; speeds are not raised automatically."),
         {_L("Original (unchanged)"), _L("Linear rails"), _L("Reinforced frame"), _L("Linear rails and reinforced frame"), _L("Other")}, &ApslicerMods::motion, &ApslicerMods::motion_txt},
        {_L("Levelling probe"), _L("A probe (BLTouch, CR Touch…) measures the bed before each print."),
         {_L("Original (unchanged)"), _L("Added (BLTouch, CR Touch…)"), _L("Other")}, &ApslicerMods::probe, &ApslicerMods::probe_txt},
        {_L("Nozzle diameter"), _L("Layer heights follow the nozzle: from 20 % to 75 % of its diameter."),
         {_L("Original (unchanged)"), "0.2", "0.25", "0.3", "0.4", "0.5", "0.6", "0.8", "1.0"}, &ApslicerMods::nozzle, nullptr},
    };
}

// « Autre » firmware : on reconnaît les noms courants, sinon on ne change rien
inline int apslicer_flavor_texte(std::string t)
{
    std::transform(t.begin(), t.end(), t.begin(), [](unsigned char c) { return char(std::tolower(c)); });
    auto a = [&](const char* m) { return t.find(m) != std::string::npos; };
    if (a("klipper") || a("mainsail") || a("fluidd") || a("moonraker") || a("sonic pad")) return gcfKlipper;
    if (a("reprap") || a("rrf") || a("duet")) return gcfRepRapFirmware;
    if (a("smoothie")) return gcfSmoothie;
    if (a("repetier")) return gcfRepetier;
    if (a("sailfish") || a("makerbot")) return gcfSailfish;
    if (a("marlin") || a("jyers") || a("mriscoc") || a("professional firmware") || a("th3d") || a("prusa")) return gcfMarlinFirmware;
    return -1;
}

class ApslicerModsDialog : public DPIDialog
{
public:
    // Un assistant en étapes : une question par page, « Retour » pour revenir, un résumé avant d'appliquer.
    explicit ApslicerModsDialog(wxWindow* parent)
        : DPIDialog(parent ? parent : static_cast<wxWindow*>(wxGetApp().mainframe), wxID_ANY, _L("My printer is modified"),
                    wxDefaultPosition, wxDefaultSize, wxCAPTION | wxCLOSE_BOX)
    {
        SetBackgroundColour(*wxWHITE);
        SetFont(Label::Body_14);
        auto* sizer = new wxBoxSizer(wxVERTICAL);

        auto* intro = new wxStaticText(this, wxID_ANY,
            _L("Tell APslicer what you changed on your printer. The settings adapt and are saved as a new printer, the original one is kept."));
        intro->Wrap(FromDIP(480));
        sizer->Add(intro, 0, wxALL, FromDIP(14));

        m_etape = new wxStaticText(this, wxID_ANY, wxEmptyString);
        m_etape->SetFont(Label::Body_12);
        m_etape->SetForegroundColour(wxColour(120, 120, 120));
        sizer->Add(m_etape, 0, wxLEFT | wxRIGHT, FromDIP(14));

        m_book = new wxSimplebook(this, wxID_ANY);
        m_book->SetBackgroundColour(*wxWHITE);
        for (const ApslicerQuestion& q : apslicer_questions()) {
            auto* p  = new wxPanel(m_book);
            p->SetBackgroundColour(*wxWHITE);
            auto* ps = new wxBoxSizer(wxVERTICAL);
            auto* t  = new wxStaticText(p, wxID_ANY, q.titre);
            t->SetFont(Label::Head_16);
            ps->Add(t, 0, wxBOTTOM, FromDIP(6));
            auto* a = new wxStaticText(p, wxID_ANY, q.aide);
            a->Wrap(FromDIP(480));
            ps->Add(a, 0, wxBOTTOM, FromDIP(10));
            auto* g = new RadioGroup(p, q.choix, wxVERTICAL);
            g->SetSelection(0);
            ps->Add(g, 0, wxEXPAND);
            TextInput* ti = nullptr;
            if (q.texte) {
                ps->Add(new wxStaticText(p, wxID_ANY, _L("Details or exact reference (optional, for \"Other\"):")), 0, wxTOP, FromDIP(10));
                ti = new TextInput(p, wxEmptyString, "", "", wxDefaultPosition, wxSize(FromDIP(460), -1));
                ps->Add(ti, 0, wxTOP, FromDIP(4));
            }
            p->SetSizer(ps);
            m_book->AddPage(p, q.titre);
            m_groupes.push_back(g);
            m_textes.push_back(ti);
        }
        { // notes libres
            auto* p  = new wxPanel(m_book);
            p->SetBackgroundColour(*wxWHITE);
            auto* ps = new wxBoxSizer(wxVERTICAL);
            auto* t  = new wxStaticText(p, wxID_ANY, _L("Anything else?"));
            t->SetFont(Label::Head_16);
            ps->Add(t, 0, wxBOTTOM, FromDIP(6));
            auto* a = new wxStaticText(p, wxID_ANY, _L("Optional: other modifications or exact part references. They are saved in the printer's notes."));
            a->Wrap(FromDIP(480));
            ps->Add(a, 0, wxBOTTOM, FromDIP(10));
            m_notes = new wxTextCtrl(p, wxID_ANY, wxEmptyString, wxDefaultPosition, wxSize(FromDIP(460), FromDIP(90)), wxTE_MULTILINE);
            ps->Add(m_notes, 0, wxEXPAND);
            p->SetSizer(ps);
            m_book->AddPage(p, _L("Anything else?"));
        }
        { // dernière page : le résumé
            auto* p  = new wxPanel(m_book);
            p->SetBackgroundColour(*wxWHITE);
            auto* ps = new wxBoxSizer(wxVERTICAL);
            auto* t  = new wxStaticText(p, wxID_ANY, _L("Summary"));
            t->SetFont(Label::Head_16);
            ps->Add(t, 0, wxBOTTOM, FromDIP(6));
            m_resume = new wxStaticText(p, wxID_ANY, wxEmptyString);
            ps->Add(m_resume, 0, wxEXPAND);
            p->SetSizer(ps);
            m_book->AddPage(p, _L("Summary"));
        }
        sizer->Add(m_book, 1, wxEXPAND | wxALL, FromDIP(14));

        m_btns = new DialogButtons(this, {"Return", "Next", "Apply", "Cancel"});
        m_btns->GetRETURN()->Bind(wxEVT_BUTTON, [this](wxCommandEvent&) { aller(m_book->GetSelection() - 1); });
        m_btns->GetNEXT()->Bind(wxEVT_BUTTON, [this](wxCommandEvent&) { aller(m_book->GetSelection() + 1); });
        m_btns->GetAPPLY()->Bind(wxEVT_BUTTON, [this](wxCommandEvent&) { appliquer_choix(this, lire()); EndModal(wxID_OK); });
        m_btns->GetCANCEL()->Bind(wxEVT_BUTTON, [this](wxCommandEvent&) { EndModal(wxID_CANCEL); });
        sizer->Add(m_btns, 0, wxEXPAND | wxTOP, FromDIP(8));

        SetSizer(sizer);
        aller(0);
        sizer->SetSizeHints(this);
        SetMinSize(wxSize(FromDIP(540), -1));
        Fit();
        CenterOnParent();
        wxGetApp().UpdateDlgDarkUI(this);
    }

protected:
    void on_dpi_changed(const wxRect&) override
    {
        GetSizer()->SetSizeHints(this);
        Refresh();
    }

private:
    ApslicerMods lire()
    {
        ApslicerMods m;
        const auto qs = apslicer_questions();
        for (size_t i = 0; i < qs.size() && i < m_groupes.size(); ++i) {
            m.*(qs[i].valeur) = m_groupes[i]->GetSelection();
            if (qs[i].texte && m_textes[i]) m.*(qs[i].texte) = into_u8(m_textes[i]->GetTextCtrl()->GetValue());
        }
        m.notes = into_u8(m_notes->GetValue());
        return m;
    }

    void aller(int n)
    {
        const int dernier = int(m_book->GetPageCount()) - 1;
        n = std::clamp(n, 0, dernier);
        if (n == dernier) m_resume->SetLabel(texte_resume());
        m_book->ChangeSelection(size_t(n));
        m_etape->SetLabel(format_wxstr(_L("Step %1% of %2%"), n + 1, dernier + 1));
        m_btns->GetRETURN()->Enable(n > 0);
        m_btns->GetNEXT()->Show(n < dernier);
        m_btns->GetAPPLY()->Show(n == dernier);
        m_btns->GetAPPLY()->Enable(!resume(lire(), nullptr).empty());
        Layout();
    }

    wxString texte_resume()
    {
        const wxString r = resume(lire(), nullptr);
        return r.empty() ? _L("Nothing changed: choose at least one modification, or press Cancel.") : r;
    }

    static void tout(DynamicPrintConfig& cfg, const char* cle, double v)
    {
        if (auto* o = cfg.option<ConfigOptionFloats>(cle))
            for (auto& x : o->values) x = v;
    }

    static wxString puce(const wxString& t) { return wxString::FromUTF8("\xe2\x80\xa2 ") + t + "\n"; }

public:
    // Ce que les choix vont changer. Avec cfg != nullptr, applique aussi les changements à cfg.
    static wxString resume(const ApslicerMods& m, DynamicPrintConfig* cfg)
    {
        static const char* buses[] = {"", "0.2", "0.25", "0.3", "0.4", "0.5", "0.6", "0.8", "1.0"};
        wxString    r;
        std::string notes; // ce qui part dans les notes de l'imprimante
        auto note = [&](const std::string& t) { if (!t.empty()) notes += "- " + t + "\n"; };
        const auto qs = apslicer_questions();
        auto choix = [&](size_t q, int i) { return (q < qs.size() && i >= 0 && i < int(qs[q].choix.size())) ? into_u8(qs[q].choix[i]) : std::string(); };

        // extrudeur
        if (m.extruder == 1 || m.extruder == 2) {
            const bool dd = m.extruder == 1;
            r += puce(dd ? _L("Direct drive: retraction 0.8 mm at 40 mm/s.") : _L("Bowden: retraction 5 mm at 45 mm/s."));
            if (cfg) {
                if (auto* o = cfg->option<ConfigOptionEnumsGeneric>("extruder_type"))
                    for (auto& x : o->values) x = dd ? etDirectDrive : etBowden;
                tout(*cfg, "retraction_length", dd ? 0.8 : 5.0);
                tout(*cfg, "retraction_speed", dd ? 40.0 : 45.0);
            }
        }
        if (m.extruder > 0) note(choix(0, m.extruder) + (m.extruder_txt.empty() ? "" : " : " + m.extruder_txt));
        // tête : notée seulement
        if (m.hotend > 0) {
            r += puce(_L("Hotend noted in the printer's notes."));
            note(choix(1, m.hotend) + (m.hotend_txt.empty() ? "" : " : " + m.hotend_txt));
        }
        // firmware
        int fl = m.firmware == 1 ? gcfKlipper : m.firmware == 2 ? gcfMarlinFirmware : m.firmware == 3 ? gcfRepRapFirmware :
                 m.firmware == 4 ? apslicer_flavor_texte(m.firmware_txt) : -1;
        if (fl >= 0) {
            r += puce(_L("Firmware changed."));
            if (cfg) cfg->set_key_value("gcode_flavor", new ConfigOptionEnum<GCodeFlavor>(GCodeFlavor(fl)));
        } else if (m.firmware == 4)
            r += puce(_L("Firmware not recognised: kept as it is, noted in the printer's notes."));
        if (m.firmware > 0) note(choix(2, m.firmware) + (m.firmware_txt.empty() ? "" : " : " + m.firmware_txt));
        // macros Klipper
        if (m.macros == 2) {
            r += puce(_L("Universal Klipper start and end G-code (no macro needed)."));
            if (cfg) {
                cfg->set_key_value("machine_start_gcode", new ConfigOptionString(
                    "; APslicer : demarrage universel Klipper (sans macro PRINT_START)\n"
                    "M140 S[bed_temperature_initial_layer_single]\n"
                    "M104 S150\n"
                    "G28\n"
                    "M190 S[bed_temperature_initial_layer_single]\n"
                    "M109 S[nozzle_temperature_initial_layer]\n"
                    "G90\nM83\nG92 E0\n"
                    "G1 Z5 F600\nG1 X10 Y10 F6000\nG1 Z0.3 F600\n"
                    "G1 X70 E9 F1200 ; ligne de purge\n"
                    "G1 X100 F6000\nG92 E0\n"));
                cfg->set_key_value("machine_end_gcode", new ConfigOptionString(
                    "; APslicer : fin universelle Klipper (sans macro PRINT_END)\n"
                    "M400\nG91\nG1 E-2 F2700\nG1 Z10 F600\nG90\n"
                    "M104 S0\nM140 S0\nM106 S0\nM84\n"));
            }
        } else if (m.macros == 3 && !m.macros_txt.empty()) {
            std::string debut = m.macros_txt, fin = m.macros_txt;
            boost::trim(debut);
            boost::trim(fin);
            if (const auto pos = fin.find("START"); pos != std::string::npos) fin.replace(pos, 5, "END");
            r += puce(format_wxstr(_L("Start macro renamed to %1%, end macro to %2%."), from_u8(debut), from_u8(fin)));
            if (cfg) {
                if (auto* sg = cfg->option<ConfigOptionString>("machine_start_gcode"))
                    sg->value = std::regex_replace(sg->value, std::regex(R"(\bPRINT_START\b)"), debut);
                if (auto* eg = cfg->option<ConfigOptionString>("machine_end_gcode"))
                    eg->value = std::regex_replace(eg->value, std::regex(R"(\bPRINT_END\b)"), fin);
            }
        }
        // mécanique : notée seulement
        if (m.motion > 0) {
            r += puce(_L("Frame and motion noted in the printer's notes (speeds unchanged)."));
            note(choix(4, m.motion) + (m.motion_txt.empty() ? "" : " : " + m.motion_txt));
        }
        // palpeur
        if (m.probe > 0) {
            note(choix(5, m.probe) + (m.probe_txt.empty() ? "" : " : " + m.probe_txt));
            const bool klipper = (fl == gcfKlipper) || (fl < 0 && cfg && cfg->option<ConfigOptionEnum<GCodeFlavor>>("gcode_flavor") &&
                                                       cfg->option<ConfigOptionEnum<GCodeFlavor>>("gcode_flavor")->value == gcfKlipper);
            if (m.macros != 2) { // le démarrage universel n'appelle pas de mesure : le palpeur s'ajoute après G28
                r += puce(_L("Automatic levelling added after homing."));
                if (cfg)
                    if (auto* sg = cfg->option<ConfigOptionString>("machine_start_gcode"); sg != nullptr &&
                        !std::regex_search(sg->value, std::regex(R"((^|\n)\s*(G29|M420|BED_MESH_CALIBRATE|G80))")) &&
                        std::regex_search(sg->value, std::regex(R"((^|\n)\s*G28)"))) {
                        const std::string niveau = klipper ? "BED_MESH_CALIBRATE ; APslicer : palpeur ajouté" : "G29 ; APslicer : palpeur ajouté";
                        sg->value = std::regex_replace(sg->value, std::regex(R"(((^|\n)\s*G28[^\n]*))"), "$1\n" + niveau,
                                                       std::regex_constants::format_first_only);
                    }
            }
        }
        // buse
        if (m.nozzle > 0 && m.nozzle < 9) {
            const double d    = std::stod(buses[m.nozzle]);
            const double haut = std::round(d * 0.75 * 100.) / 100.;
            const double bas  = std::max(0.04, std::round(d * 0.2 * 100.) / 100.);
            r += puce(format_wxstr(_L("Nozzle %1% mm: layer heights from %2% to %3% mm."), buses[m.nozzle], bas, haut));
            if (cfg) {
                tout(*cfg, "nozzle_diameter", d);
                tout(*cfg, "max_layer_height", haut);
                tout(*cfg, "min_layer_height", bas);
            }
        }
        if (!m.notes.empty()) {
            r += puce(_L("Your notes are saved with the printer."));
            note(m.notes);
        }
        if (cfg && !notes.empty())
            if (auto* pn = cfg->option<ConfigOptionString>("printer_notes")) {
                if (!pn->value.empty() && pn->value.back() != '\n') pn->value += "\n";
                pn->value += "APslicer - modifications :\n" + notes;
            }
        return r;
    }

    // Applique les choix à l'imprimante en cours et l'enregistre « … (modifiée) ».
    // Utilisé par cette fenêtre et par la dernière étape de l'assistant de configuration.
    static void appliquer_choix(wxWindow* parent, const ApslicerMods& m)
    {
        PresetBundle&       bundle = *wxGetApp().preset_bundle;
        Preset&             edited = bundle.printers.get_edited_preset();
        DynamicPrintConfig& cfg    = edited.config;
        const wxString      r      = resume(m, &cfg);
        if (r.empty()) return;

        Tab* tab = wxGetApp().get_tab(Preset::TYPE_PRINTER);
        if (tab == nullptr) return;
        tab->update_dirty();
        tab->reload_config();
        const std::string suffixe = " (modifi" "\xc3\xa9" "e)"; // « (modifiée) » en UTF-8
        const std::string nom     = edited.name.find(suffixe) == std::string::npos ? edited.name + suffixe : edited.name;
        tab->save_preset(nom);
        MessageDialog(parent, r + "\n" + format_wxstr(_L("Saved as \"%1%\"."), from_u8(nom)), _L("My printer is modified"),
                      wxOK | wxICON_INFORMATION).ShowModal();
    }

private:
    std::vector<RadioGroup*> m_groupes;
    std::vector<TextInput*>  m_textes;
    wxTextCtrl*              m_notes  = nullptr;
    wxSimplebook*            m_book   = nullptr;
    wxStaticText*            m_etape  = nullptr;
    wxStaticText*            m_resume = nullptr;
    DialogButtons*           m_btns   = nullptr;
};

} // namespace Slic3r::GUI
