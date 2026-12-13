"""APslicer 2 : un fichier 3MF fait pour une AUTRE imprimante (Bambu Lab, Prusa…) ne remplace plus ton imprimante
ni tes réglages : APslicer ne charge que les pièces et garde ta configuration. Un 3MF de la même imprimante
s'ouvre comme avant (projet complet)."""
import re

FR = {
    'This project was made for another printer (%1%): only the parts were loaded, your printer and settings are kept.':
        'Ce projet a été fait pour une autre imprimante (%1%) : seules les pièces ont été chargées, ton imprimante et tes réglages sont gardés.',
}

AIDE = '''
// APslicer : imprimante pour laquelle un 3MF a été fait (vide si inconnue)
static std::string ap_imprimante_du_3mf(const fs::path& file)
{
    mz_zip_archive archive;
    mz_zip_zero_struct(&archive);
    if (!open_zip_reader(&archive, file.string())) return {};
    std::string modele;
    auto lire = [&archive](const char* nom) -> std::string {
        size_t taille = 0;
        void*  p      = mz_zip_reader_extract_file_to_heap(&archive, nom, &taille, 0);
        if (p == nullptr) return {};
        std::string s(static_cast<const char*>(p), taille);
        mz_free(p);
        return s;
    };
    try {
        const std::string json_txt = lire("Metadata/project_settings.config");
        if (!json_txt.empty()) {
            const auto j = nlohmann::json::parse(json_txt, nullptr, false);
            if (j.is_object() && j.contains("printer_model") && j["printer_model"].is_string())
                modele = j["printer_model"].get<std::string>();
        }
        if (modele.empty()) {
            std::istringstream ini(lire("Metadata/Slic3r_PE.config"));
            for (std::string ligne; std::getline(ini, ligne);)
                if (boost::algorithm::starts_with(ligne, "; printer_model = ")) { modele = ligne.substr(18); break; }
        }
    } catch (...) {}
    close_zip_reader(&archive);
    boost::algorithm::trim(modele);
    return modele;
}

'''


def appliquer(patch):
    patch('src/slic3r/GUI/Plater.cpp', [
        (re.compile(r'\A(?![\s\S]*ap_imprimante_du_3mf)([\s\S]*?)(static LoadType choose_3mf_load_type\(Plater& plater, const fs::path& file\)\n)'),
         lambda m: m.group(1) + AIDE.lstrip('\n') + m.group(2)),
        ('    if (is_geometry_only_3mf(file.string()))\n        return LoadType::LoadGeometry;\n    const std::string filename = encode_path(file.filename().string().c_str());',
         '    if (is_geometry_only_3mf(file.string()))\n        return LoadType::LoadGeometry;\n'
         '    // APslicer : un projet fait pour une autre imprimante ne remplace pas la tienne\n'
         '    if (const std::string autre = ap_imprimante_du_3mf(file); !autre.empty() && wxGetApp().preset_bundle != nullptr) {\n'
         '        const std::string mienne = wxGetApp().preset_bundle->printers.get_edited_preset().config.opt_string("printer_model");\n'
         '        if (!mienne.empty() && !boost::algorithm::iequals(autre, mienne)) {\n'
         '            plater.get_notification_manager()->push_notification(\n'
         '                format(_u8L("This project was made for another printer (%1%): only the parts were loaded, your printer and settings are kept."), autre));\n'
         '            return LoadType::LoadGeometry;\n'
         '        }\n'
         '    }\n'
         '    const std::string filename = encode_path(file.filename().string().c_str());'),
    ])
