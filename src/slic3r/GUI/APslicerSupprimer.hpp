#pragma once

// APslicer : supprimer l'imprimante choisie, en un clic (corbeille du panneau Imprimante ou ligne
// « Supprimer cette imprimante » de sa liste).
//  - une imprimante à toi (copie, modifiée, importée) est supprimée pour de bon, après confirmation ;
//  - une imprimante du catalogue est enlevée de ta liste (on peut la remettre avec « Ajouter ou enlever
//    des imprimantes »), après confirmation ;
//  - s'il ne reste plus qu'elle, APslicer ouvre la liste des imprimantes pour en choisir une autre d'abord.
#include "GUI.hpp"
#include "GUI_App.hpp"
#include "MsgDialog.hpp"
#include "Tab.hpp"
#include "format.hpp"
#include "I18N.hpp"
#include "Operations/InstallOps.hpp"
#include "ConfigWizardTypes.hpp"
#include "MainFrame.hpp"
#include "libslic3r/AppConfig.hpp"
#include "libslic3r/Preset.hpp"
#include "libslic3r/PresetBundle.hpp"

#include <string>
#include <vector>

namespace Slic3r::GUI {

inline void apslicer_supprimer_imprimante()
{
    PresetBundle* bundle = wxGetApp().preset_bundle;
    if (bundle == nullptr) return;
    const Preset& pr = bundle->printers.get_selected_preset();
    if (pr.is_default) return;
    const wxString nom = from_u8(pr.label(false));

    if (!pr.is_system) {
        // la fenêtre de confirmation de l'onglet Imprimante fait le reste
        if (Tab* tab = wxGetApp().get_tab(Preset::TYPE_PRINTER)) tab->delete_preset();
        return;
    }
    if (pr.vendor == nullptr) return;
    const std::string modele  = pr.config.opt_string("printer_model");
    const std::string variant = pr.config.opt_string("printer_variant");
    const std::vector<Ops::ModelNozzles> enlever{{pr.vendor->id, modele, {variant}}};
    const Ops::InstallSet installe = Ops::installed_set();
    if (Ops::uninstall_refusal(installe, enlever)) {
        MessageDialog(wxGetApp().mainframe,
                      _L("This is your only printer. Add the new one first, then you can delete this one."),
                      _L("Delete this printer"), wxOK | wxICON_INFORMATION).ShowModal();
        wxGetApp().run_wizard(RunReason::RR_USER, StartPage::SP_PRINTERS);
        return;
    }
    // TRN %1% is a printer name.
    if (MessageDialog(wxGetApp().mainframe,
                      format_wxstr(_L("Delete the printer \"%1%\" from your list?\nYou can add it back at any time with \"Add or remove printers\"."), nom),
                      _L("Delete this printer"), wxYES_NO | wxICON_QUESTION).ShowModal() != wxID_YES)
        return;
    const auto fait = Ops::apply_install_set(Ops::changed_install_set(installe, {}, enlever), Ops::PresetChanges::Ask);
    if (!fait) return;
    wxGetApp().load_current_presets();
    wxGetApp().app_config->save();
}

} // namespace Slic3r::GUI
