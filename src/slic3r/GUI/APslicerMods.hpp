#pragma once

// APslicer : « Mon imprimante est modifiée ». L'utilisateur dit ce qu'il a changé sur sa machine
// (extrudeur, firmware, palpeur, buse) et APslicer adapte les réglages de l'imprimante, puis les
// enregistre comme une nouvelle imprimante « … (modifiée) ». Les valeurs viennent des profils
// d'origine des slicers pour des machines équivalentes (direct drive ≈ 0,8 mm de rétraction,
// bowden ≈ 5 mm), et la hauteur de couche suit la buse (25 % à 75 % de son diamètre).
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
#include "libslic3r/PresetBundle.hpp"
#include "libslic3r/PrintConfig.hpp"

#include <wx/panel.h>
#include <wx/simplebook.h>
#include <wx/sizer.h>
#include <wx/stattext.h>

#include <algorithm>
#include <cmath>
#include <regex>
#include <string>
#include <vector>

namespace Slic3r::GUI {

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
        auto page = [&](const wxString& titre, const wxString& aide, const std::vector<wxString>& choix) {
            auto* p  = new wxPanel(m_book);
            p->SetBackgroundColour(*wxWHITE);
            auto* ps = new wxBoxSizer(wxVERTICAL);
            auto* t  = new wxStaticText(p, wxID_ANY, titre);
            t->SetFont(Label::Head_16);
            ps->Add(t, 0, wxBOTTOM, FromDIP(6));
            auto* a = new wxStaticText(p, wxID_ANY, aide);
            a->Wrap(FromDIP(480));
            ps->Add(a, 0, wxBOTTOM, FromDIP(10));
            auto* g = new RadioGroup(p, choix, wxVERTICAL);
            g->SetSelection(0);
            ps->Add(g, 0, wxEXPAND);
            p->SetSizer(ps);
            m_book->AddPage(p, titre);
            return g;
        };
        m_extruder = page(_L("Extruder"), _L("Direct drive: the motor sits on the print head. Bowden: the motor is on the frame and pushes the filament through a tube."),
                          {_L("Original (unchanged)"), _L("Direct Drive"), _L("Bowden")});
        m_firmware = page(_L("Firmware"), _L("The program inside the printer's board. Klipper also needs a small computer (Raspberry Pi, Sonic Pad…)."),
                          {_L("Original (unchanged)"), "Klipper", "Marlin 2", "RepRapFirmware"});
        m_probe    = page(_L("Levelling probe"), _L("A probe (BLTouch, CR Touch…) measures the bed before each print."),
                          {_L("Original (unchanged)"), _L("Added")});
        m_nozzle   = page(_L("Nozzle diameter"), _L("Layer heights follow the nozzle: from 25 % to 75 % of its diameter."),
                          {_L("Original (unchanged)"), "0.2", "0.25", "0.3", "0.4", "0.5", "0.6", "0.8", "1.0"});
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
        m_btns->GetAPPLY()->Bind(wxEVT_BUTTON, [this](wxCommandEvent&) { appliquer(); EndModal(wxID_OK); });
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
        m_btns->GetAPPLY()->Enable(!changements().empty());
        Layout();
    }

    std::vector<wxString> changements()
    {
        std::vector<wxString> c;
        if (m_extruder->GetSelection() == 1) c.push_back(_L("Direct drive: retraction 0.8 mm at 40 mm/s."));
        if (m_extruder->GetSelection() == 2) c.push_back(_L("Bowden: retraction 5 mm at 45 mm/s."));
        if (m_firmware->GetSelection() > 0) c.push_back(_L("Firmware changed."));
        if (m_probe->GetSelection() == 1) c.push_back(_L("Automatic levelling added after homing."));
        if (m_nozzle->GetSelection() > 0) c.push_back(format_wxstr(_L("Nozzle diameter: %1% mm"), choix_buse()));
        return c;
    }

    wxString choix_buse()
    {
        static const char* buses[] = {"", "0.2", "0.25", "0.3", "0.4", "0.5", "0.6", "0.8", "1.0"};
        const int n = m_nozzle->GetSelection();
        return (n > 0 && n < 9) ? wxString(buses[n]) : wxString();
    }

    wxString texte_resume()
    {
        const std::vector<wxString> c = changements();
        if (c.empty()) return _L("Nothing changed: choose at least one modification, or press Cancel.");
        wxString t;
        for (const wxString& l : c) t += wxString::FromUTF8("\xe2\x80\xa2 ") + l + "\n";
        return t;
    }

    static void tout(DynamicPrintConfig& cfg, const char* cle, double v)
    {
        if (auto* o = cfg.option<ConfigOptionFloats>(cle))
            for (auto& x : o->values) x = v;
    }

    void appliquer()
    {
        appliquer_choix(this, m_extruder->GetSelection(), m_firmware->GetSelection(), m_probe->GetSelection(), m_nozzle->GetSelection());
    }

public:
    // Applique les modifications choisies (0 = d'origine) à l'imprimante en cours et l'enregistre « … (modifiée) ».
    // Utilisé par cette fenêtre et par la dernière étape de l'assistant de configuration.
    static void appliquer_choix(wxWindow* parent, int e, int f, int probe, int n)
    {
        static const char* buses[] = {"", "0.2", "0.25", "0.3", "0.4", "0.5", "0.6", "0.8", "1.0"};
        PresetBundle&       bundle  = *wxGetApp().preset_bundle;
        Preset&             edited  = bundle.printers.get_edited_preset();
        DynamicPrintConfig& cfg     = edited.config;
        wxString            resume;

        if (e > 0) {
            const bool dd = e == 1;
            if (auto* o = cfg.option<ConfigOptionEnumsGeneric>("extruder_type"))
                for (auto& x : o->values) x = dd ? etDirectDrive : etBowden;
            tout(cfg, "retraction_length", dd ? 0.8 : 5.0);
            tout(cfg, "retraction_speed", dd ? 40.0 : 45.0);
            resume += dd ? _L("Direct drive: retraction 0.8 mm at 40 mm/s.") : _L("Bowden: retraction 5 mm at 45 mm/s.");
            resume += "\n";
        }
        if (f > 0) {
            const GCodeFlavor fl = f == 1 ? gcfKlipper : f == 2 ? gcfMarlinFirmware : gcfRepRapFirmware;
            cfg.set_key_value("gcode_flavor", new ConfigOptionEnum<GCodeFlavor>(fl));
            resume += _L("Firmware changed.") + "\n";
        }
        if (probe == 1) {
            if (auto* sg = cfg.option<ConfigOptionString>("machine_start_gcode"); sg != nullptr &&
                !std::regex_search(sg->value, std::regex(R"((^|\n)\s*(G29|M420|BED_MESH_CALIBRATE|G80))")) &&
                std::regex_search(sg->value, std::regex(R"((^|\n)\s*G28)"))) {
                const bool klipper = cfg.option<ConfigOptionEnum<GCodeFlavor>>("gcode_flavor") &&
                                     cfg.option<ConfigOptionEnum<GCodeFlavor>>("gcode_flavor")->value == gcfKlipper;
                const std::string niveau = klipper ? "BED_MESH_CALIBRATE ; APslicer : palpeur ajouté" : "G29 ; APslicer : palpeur ajouté";
                sg->value = std::regex_replace(sg->value, std::regex(R"(((^|\n)\s*G28[^\n]*))"), "$1\n" + niveau,
                                               std::regex_constants::format_first_only);
                resume += _L("Automatic levelling added after homing.") + "\n";
            }
        }
        if (n > 0 && n < 9) {
            const double d    = std::stod(buses[n]);
            const double haut = std::round(d * 0.75 * 100.) / 100.;
            const double bas  = std::max(0.04, std::round(d * 0.2 * 100.) / 100.);
            tout(cfg, "nozzle_diameter", d);
            tout(cfg, "max_layer_height", haut);
            tout(cfg, "min_layer_height", bas);
            resume += format_wxstr(_L("Nozzle %1% mm: layer heights from %2% to %3% mm."), buses[n], bas, haut) + "\n";
        }
        if (resume.empty()) return;

        Tab* tab = wxGetApp().get_tab(Preset::TYPE_PRINTER);
        if (tab == nullptr) return;
        tab->update_dirty();
        tab->reload_config();
        const std::string suffixe = " (modifi" "\xc3\xa9" "e)"; // « (modifiée) » en UTF-8
        const std::string nom     = edited.name.find(suffixe) == std::string::npos ? edited.name + suffixe : edited.name;
        tab->save_preset(nom);
        MessageDialog(parent, resume + "\n" + format_wxstr(_L("Saved as \"%1%\"."), from_u8(nom)), _L("My printer is modified"),
                      wxOK | wxICON_INFORMATION).ShowModal();
    }

private:
    RadioGroup*    m_extruder = nullptr;
    RadioGroup*    m_firmware = nullptr;
    RadioGroup*    m_probe    = nullptr;
    RadioGroup*    m_nozzle   = nullptr;
    wxSimplebook*  m_book     = nullptr;
    wxStaticText*  m_etape    = nullptr;
    wxStaticText*  m_resume   = nullptr;
    DialogButtons* m_btns     = nullptr;
};

} // namespace Slic3r::GUI
