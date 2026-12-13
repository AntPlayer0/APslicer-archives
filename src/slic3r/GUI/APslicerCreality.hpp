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

#include <boost/algorithm/string.hpp>
#include <boost/filesystem.hpp>

#include <wx/string.h>

namespace Slic3r::GUI {

inline wxString apslicer_url_appareil(const DynamicPrintConfig& cfg, const wxString& url)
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

} // namespace Slic3r::GUI
