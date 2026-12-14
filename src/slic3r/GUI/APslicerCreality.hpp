#pragma once

// APslicer : onglet « Appareil » des imprimantes Creality (hôte « Creality Print ») : au lieu de la seule page web
// de l'imprimante, une page APslicer avec la caméra en direct au-dessus et la page de l'imprimante en dessous
// (resources/web/orca/creality.html).
// La caméra des K1 / K2 passe en WebRTC. Le navigateur cache l'adresse de l'ordinateur sous un nom « …local »
// que l'imprimante ne sait pas lire : la vidéo partait alors vers nulle part. On donne donc à la page la vraie
// adresse de l'ordinateur sur le réseau de l'imprimante (comme le fait Creality Print).
#include "GUI.hpp"
#include "GUI_App.hpp"
#include "libslic3r/PrintConfig.hpp"
#include "libslic3r/Utils.hpp"
#include "slic3r/Utils/Http.hpp"
#include "slic3r/Utils/CrealityPrint.hpp"
#include "slic3r/Utils/PrintHost.hpp"
#include "libslic3r/PresetBundle.hpp"

#include <boost/algorithm/string.hpp>
#include <boost/filesystem.hpp>
#include <boost/property_tree/json_parser.hpp>
#include <boost/property_tree/ptree.hpp>

#include <set>
#include <sstream>
#include <vector>

#include <wx/string.h>

namespace Slic3r::GUI {

// Page de l'onglet Appareil pour une seule imprimante.
inline wxString apslicer_url_une_imprimante(const DynamicPrintConfig& cfg, const wxString& url)
{
    if (url.empty() || !cfg.has("host_type") || cfg.option<ConfigOptionEnum<PrintHostType>>("host_type")->value != htCrealityPrint)
        return url;
    std::string hote = cfg.opt_string("print_host");
    if (const auto pos = hote.find(';'); pos != std::string::npos) hote.resize(pos); // adresse Wi-Fi d'abord
    boost::trim(hote);
    if (hote.find("://") == std::string::npos) hote = "http://" + hote;
    const std::string ip = Http::get_host_from_url(hote);
    if (ip.empty()) return url;
    const std::string locale = apslicer_ip_locale_vers(ip);
    return file_url_from_path(boost::filesystem::path(resources_dir()) / "web/orca/creality.html") + "?ip=" + from_u8(ip) +
           (locale.empty() ? wxString() : "&local=" + from_u8(locale));
}

// « Mes imprimantes » : quand plusieurs imprimantes ont une adresse réseau (profils d'imprimante ou imprimantes
// physiques), l'onglet Appareil montre d'abord un panneau avec toutes les imprimantes. Un clic ouvre les contrôles
// et la caméra de celle choisie, un bouton « Retour » ramène au panneau, sans changer l'imprimante du plateau
// (resources/web/orca/mes_imprimantes.html).
inline wxString apslicer_url_appareil(const DynamicPrintConfig& cfg, const wxString& url)
{
    struct Imprimante { std::string nom, url, apercu; bool actuelle; };
    std::vector<Imprimante> liste;
    std::set<std::string>   hotes;
    auto ajouter = [&](const std::string& nom, DynamicPrintConfig c, bool actuelle) {
        if (!c.has("print_host") || !c.has("host_type")) return;
        std::string hote = c.opt_string("print_host");
        if (const auto pos = hote.find(';'); pos != std::string::npos) hote.resize(pos);
        boost::trim(hote);
        if (hote.empty() || !hotes.insert(hote).second) return;
        c.opt_string("print_host") = hote;
        const std::string web = PrintHost::get_print_host_webui(&c);
        if (web.empty()) return;
        const auto type = c.option<ConfigOptionEnum<PrintHostType>>("host_type")->value;
        std::string apercu; // image fixe de la caméra (Klipper / OctoPrint) ; les Creality K1/K2 n'en ont pas
        if (type != htCrealityPrint) {
            std::string base = web;
            while (!base.empty() && base.back() == '/') base.pop_back();
            apercu = base + "/webcam/?action=snapshot";
        }
        liste.push_back({nom, into_u8(apslicer_url_une_imprimante(c, from_u8(web))), apercu, actuelle});
    };

    // l'imprimante du plateau en premier
    PresetBundle* pb = wxGetApp().preset_bundle;
    if (pb) {
        const Preset& edite = pb->printers.get_edited_preset();
        ajouter(edite.label(false), cfg, true);
        for (const Preset& p : pb->printers) {
            if (p.is_default || !p.is_visible || &p == &pb->printers.get_selected_preset()) continue;
            ajouter(p.label(false), p.config, false);
        }
        for (const PhysicalPrinter& pp : pb->physical_printers)
            ajouter(pp.name, pp.config, false);
    }
    if (liste.size() < 2)
        return apslicer_url_une_imprimante(cfg, url);

    boost::property_tree::ptree arbre, tableau;
    for (const Imprimante& i : liste) {
        boost::property_tree::ptree e;
        e.put("nom", i.nom);
        e.put("url", i.url);
        e.put("apercu", i.apercu);
        e.put("actuelle", i.actuelle ? "1" : "0");
        tableau.push_back({"", e});
    }
    arbre.add_child("imprimantes", tableau);
    std::ostringstream json;
    boost::property_tree::write_json(json, arbre, false);
    return file_url_from_path(boost::filesystem::path(resources_dir()) / "web/orca/mes_imprimantes.html") + "#" +
           from_u8(Http::url_encode(json.str()));
}

} // namespace Slic3r::GUI
