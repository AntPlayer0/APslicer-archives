#pragma once

// APslicer : import de réglages faits dans un slicer de la même famille (Creality Print, Bambu Studio, OrcaSlicer…).
// Leur fichier .json dit de quel préréglage système il hérite (« inherits »), avec le nom de CE slicer, par exemple
// « 0.24mm Standard @Creality K1 Max 0.4 nozzle ». Si ce nom n'existe pas dans APslicer, l'import était refusé
// (« 0 configuration importée »). On rattache alors le réglage au préréglage système le plus proche parmi ceux de
// l'imprimante choisie : même hauteur de couche, même buse, même famille de filament. Tous les réglages du
// fichier sont gardés tels quels ; seul le parent change, et seulement quand l'original n'existe pas.
#include "libslic3r/Preset.hpp"
#include "libslic3r/PresetBundle.hpp"
#include "libslic3r/miniz_extension.hpp"

#include <boost/algorithm/string.hpp>
#include <boost/filesystem.hpp>
#include <boost/nowide/fstream.hpp>
#include <nlohmann/json.hpp>

#include <cctype>
#include <cmath>
#include <cstring>
#include <regex>
#include <string>
#include <vector>

namespace Slic3r::GUI::apimport {

inline std::string lettres(const std::string& s)
{
    std::string o;
    for (unsigned char c : s)
        if (std::isalnum(c)) o += char(std::tolower(c));
    return o;
}

inline double nombre(const std::string& s, const std::regex& rx)
{
    std::smatch m;
    if (std::regex_search(s, m, rx)) try { return std::stod(m[1].str()); } catch (...) {}
    return -1.;
}

// Note de ressemblance entre le parent voulu et un candidat (plus c'est haut, plus c'est proche).
inline int ressemblance(const std::string& voulu, const std::string& candidat, bool filament)
{
    static const std::regex couche(R"(^\s*(\d+(?:\.\d+)?)\s*mm)", std::regex::icase);
    static const std::regex buse(R"((\d+(?:\.\d+)?)\s*(?:mm\s*)?nozzle)", std::regex::icase);
    const auto avant = [](const std::string& n) { return n.substr(0, n.find('@')); };
    const auto apres = [](const std::string& n) { const size_t p = n.find('@'); return p == std::string::npos ? std::string() : n.substr(p + 1); };
    int note = 0;
    const double bv = nombre(voulu, buse), bc = nombre(candidat, buse);
    if (bv > 0 && bc > 0) note += std::abs(bv - bc) < 1e-6 ? 30 : -30;
    if (filament) {
        // « Generic PLA » … : le début du nom (marque + matière) compte le plus
        const std::string fv = lettres(avant(voulu)), fc = lettres(avant(candidat));
        if (fv == fc) note += 100;
        else if (!fc.empty() && (fv.find(fc) == 0 || fc.find(fv) == 0)) note += 60;
    } else {
        const double cv = nombre(voulu, couche), cc = nombre(candidat, couche);
        if (cv > 0 && cc > 0) note += std::abs(cv - cc) < 1e-6 ? 60 : (std::abs(cv - cc) <= 0.041 ? 25 : -std::lround(std::abs(cv - cc) * 100));
        for (const char* q : {"standard", "draft", "fine", "optimal", "detail", "strength", "speed", "quality"})
            if (lettres(avant(voulu)).find(q) != std::string::npos && lettres(avant(candidat)).find(q) != std::string::npos) note += 5;
    }
    // même imprimante écrite autrement (« K1 Max 0.4 nozzle » / « K1Max (0.4 nozzle) »)
    auto machine = [](std::string s) {
        s = std::regex_replace(s, std::regex(R"(\d+(?:\.\d+)?\s*(?:mm\s*)?nozzle)", std::regex::icase), "");
        std::string l = lettres(s);
        for (const char* mot : {"creality", "bambulab", "bbl"})
            if (const size_t p = l.find(mot); p != std::string::npos) l.erase(p, std::strlen(mot));
        return l;
    };
    const std::string mv = machine(apres(voulu)), mc = machine(apres(candidat));
    if (!mv.empty() && mv == mc) note += 20;
    else if (!mv.empty() && !mc.empty() && (mc.find(mv) != std::string::npos || mv.find(mc) != std::string::npos)) note += 10;
    return note;
}

inline std::string meilleur_parent(const std::string& voulu, const std::vector<std::string>& candidats, bool filament)
{
    std::string meilleur;
    int         note = -1000000;
    for (const std::string& c : candidats)
        if (const int n = ressemblance(voulu, c, filament); n > note) { note = n; meilleur = c; }
    return meilleur;
}

// Réglages propres à Creality Print qui ont un équivalent sous un autre nom dans APslicer.
inline int traduire_cles(nlohmann::json& j)
{
    static const std::vector<std::pair<std::string, std::string>> noms = {
        {"tree_support_wall_count_tree", "tree_support_wall_count"}, // Creality Print : parois des supports arbres
    };
    int n = 0;
    for (const auto& [ancien, nouveau] : noms)
        if (j.contains(ancien)) {
            if (!j.contains(nouveau)) j[nouveau] = j[ancien];
            j.erase(ancien);
            ++n;
        }
    return n;
}

// Pour chaque .json dont le parent n'existe pas : une copie dans `out_dir`, rattachée au préréglage système
// le plus proche compatible avec l'imprimante choisie. Renvoie la liste des fichiers à importer.
// Un ZIP qui n'est pas un paquet APslicer/Orca (sans bundle_structure.json), par exemple un export de
// Creality Print ou de Bambu Studio : ses réglages .json sont sortis du ZIP pour être rattachés comme les autres.
inline std::vector<std::string> deplier_zips(const std::vector<std::string>& files, const std::string& out_dir)
{
    std::vector<std::string> out;
    int                      n = 0;
    for (const std::string& f : files) {
        if (!boost::iends_with(f, ".zip")) { out.push_back(f); continue; }
        mz_zip_archive zip;
        mz_zip_zero_struct(&zip);
        if (!open_zip_reader(&zip, f)) { out.push_back(f); continue; }
        std::vector<std::string> extraits;
        bool                     paquet = false;
        const mz_uint            nb     = mz_zip_reader_get_num_files(&zip);
        for (mz_uint i = 0; i < nb && !paquet; ++i) {
            mz_zip_archive_file_stat st;
            if (!mz_zip_reader_file_stat(&zip, i, &st) || st.m_is_directory) continue;
            std::string nom = st.m_filename;
            if (boost::iends_with(nom, "bundle_structure.json")) { paquet = true; break; }
            if (!boost::iends_with(nom, ".json")) continue;
            nom = nom.substr(nom.find_last_of("/\\") + 1);
            boost::system::error_code ec;
            boost::filesystem::create_directories(out_dir, ec);
            const std::string dest = (boost::filesystem::path(out_dir) / ("zip" + std::to_string(n++) + "_" + nom)).string();
            if (mz_zip_reader_extract_to_file(&zip, i, dest.c_str(), 0)) extraits.push_back(dest);
        }
        close_zip_reader(&zip);
        if (paquet || extraits.empty()) out.push_back(f);
        else out.insert(out.end(), extraits.begin(), extraits.end());
    }
    return out;
}

inline std::vector<std::string> rattacher_parents(const std::vector<std::string>& files, const std::string& out_dir, PresetBundle& pb,
                                                  int& rattaches)
{
    std::vector<std::string> out;
    for (const std::string& f : files) {
        if (!boost::iends_with(f, ".json")) { out.push_back(f); continue; }
        nlohmann::json j;
        try {
            boost::nowide::ifstream in(f);
            j = nlohmann::json::parse(in);
        } catch (...) { out.push_back(f); continue; }
        if (!j.is_object() || !j.contains("inherits") || !j["inherits"].is_string() || j["inherits"].get<std::string>().empty()) {
            out.push_back(f);
            continue;
        }
        PresetCollection* col = nullptr;
        bool              filament = false;
        const std::string type = j.value("type", std::string());
        if (type == "filament" || j.contains("filament_settings_id") || j.contains("filament_type")) { col = &pb.filaments; filament = true; }
        else if (type == "machine" || type == "printer" || j.contains("printer_settings_id") || j.contains("printer_model")) col = &pb.printers;
        else if (type == "process" || j.contains("print_settings_id") || j.contains("layer_height") || j.contains("wall_loops")) col = &pb.prints;
        const std::string parent   = j["inherits"].get<std::string>();
        const bool        renommes = traduire_cles(j) > 0;
        bool              rattache = false;
        if (col != nullptr && col->find_preset(parent, false) == nullptr) {
            std::vector<std::string> candidats;
            for (const Preset& p : *col)
                if (p.is_system && p.is_visible && (col == &pb.printers || p.is_compatible)) candidats.push_back(p.name);
            if (const std::string choisi = meilleur_parent(parent, candidats, filament); !choisi.empty()) {
                j["inherits"] = choisi;
                j.erase("base_id"); // identifiant du parent d'origine, faux pour le nouveau parent
                rattache = true;
            }
        }
        if (!renommes && !rattache) { out.push_back(f); continue; }
        boost::filesystem::create_directories(out_dir);
        const std::string dest = (boost::filesystem::path(out_dir) / boost::filesystem::path(f).filename()).string();
        boost::nowide::ofstream o(dest);
        o << j.dump(4);
        out.push_back(dest);
        if (rattache) ++rattaches;
    }
    return out;
}

} // namespace Slic3r::GUI::apimport
