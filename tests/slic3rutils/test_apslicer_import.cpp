// APslicer : import des profils d'autres slicers (PrusaSlicer). On convertit un vrai paquet PrusaSlicer
// (impression, filament et imprimante d'une Prusa MK3) et on vérifie que chaque réglage produit est un
// vrai réglage APslicer, que sa valeur se relit, et que les réglages importants sont bien repris.
#include <catch2/catch_message.hpp>
#include <catch2/catch_test_macros.hpp>

#include "slic3r/GUI/APslicerImport.hpp"
#include "libslic3r/Config.hpp"
#include "libslic3r/PrintConfig.hpp"

#include <boost/filesystem.hpp>
#include <boost/nowide/fstream.hpp>
#include <nlohmann/json.hpp>

#include <set>
#include <string>
#include <vector>

using namespace Slic3r;
using namespace Slic3r::GUI;

TEST_CASE("a PrusaSlicer bundle converts to valid APslicer presets", "[APslicer][Import]")
{
    const std::string src = std::string(TEST_DATA_DIR) + "/apslicer/prusa_bundle.ini";
    const boost::filesystem::path out = boost::filesystem::temp_directory_path() / boost::filesystem::unique_path("apslicer_import_%%%%%%");
    ForeignImportReport report;
    const std::vector<std::string> files = convert_foreign_configs({src}, out.string(), "0.20mm Standard @MyKlipper", "Generic PLA @System",
                                                                   "MyKlipper 0.4 nozzle", report);
    INFO("converted " << report.converted << ", skipped " << report.skipped);
    REQUIRE(files.size() == 3);
    CHECK(report.converted >= 100);

    std::set<std::string> keys;
    for (const std::string& f : files) {
        boost::nowide::ifstream in(f);
        const nlohmann::json j = nlohmann::json::parse(in);
        for (auto it = j.begin(); it != j.end(); ++it) {
            const std::string k = it.key();
            if (k == "type" || k == "name" || k == "from" || k == "inherits" || k == "version") continue;
            INFO(f << " : " << k);
            const ConfigOptionDef* def = print_config_def.get(k);
            REQUIRE(def != nullptr);
            keys.insert(k);
            if (def->type == coString || def->type == coStrings)
                continue; // texte libre (G-code, notes) : toujours lisible
            // la valeur se relit comme le ferait APslicer en chargeant le préréglage
            DynamicPrintConfig cfg;
            ConfigSubstitutionContext ctx(ForwardCompatibilitySubstitutionRule::Disable);
            const std::string v = it.value().is_array() ? [&] {
                std::string s;
                for (const auto& x : it.value()) s += (s.empty() ? "" : ",") + (x.is_string() ? x.get<std::string>() : x.dump());
                return s;
            }() : (it.value().is_string() ? it.value().get<std::string>() : it.value().dump());
            CHECK_NOTHROW(cfg.set_deserialize(k, v, ctx));
        }
    }
    // les réglages qui comptent le plus pour une impression réussie
    for (const char* k : {"layer_height", "sparse_infill_density", "wall_loops", "nozzle_temperature", "hot_plate_temp",
                          "retraction_length", "nozzle_diameter", "printable_area", "printable_height", "filament_diameter"}) {
        INFO(k);
        CHECK(keys.count(k) == 1);
    }
    boost::filesystem::remove_all(out);
}

TEST_CASE("a Cura profile converts to valid APslicer presets", "[APslicer][Import]")
{
    // .curaprofile : archive ZIP avec la partie machine et la partie extrudeur, comme l'exporte Cura
    const std::string src = std::string(TEST_DATA_DIR) + "/apslicer/cura_profile.curaprofile";
    const boost::filesystem::path out = boost::filesystem::temp_directory_path() / boost::filesystem::unique_path("apslicer_cura_%%%%%%");
    ForeignImportReport report;
    const std::vector<std::string> files = convert_foreign_configs({src}, out.string(), "0.20mm Standard @MyKlipper", "Generic PLA @System",
                                                                   "MyKlipper 0.4 nozzle", report);
    INFO("converted " << report.converted << ", skipped " << report.skipped);
    REQUIRE(files.size() >= 2);
    CHECK(report.converted >= 40);

    std::set<std::string> keys;
    for (const std::string& f : files) {
        boost::nowide::ifstream in(f);
        const nlohmann::json j = nlohmann::json::parse(in);
        for (auto it = j.begin(); it != j.end(); ++it) {
            const std::string k = it.key();
            if (k == "type" || k == "name" || k == "from" || k == "inherits" || k == "version") continue;
            INFO(f << " : " << k << " = " << it.value().dump());
            const ConfigOptionDef* def = print_config_def.get(k);
            REQUIRE(def != nullptr);
            keys.insert(k);
            if (def->type == coString || def->type == coStrings) continue;
            DynamicPrintConfig cfg;
            ConfigSubstitutionContext ctx(ForwardCompatibilitySubstitutionRule::Disable);
            const std::string v = it.value().is_array() ? [&] {
                std::string s;
                for (const auto& x : it.value()) s += (s.empty() ? "" : ",") + (x.is_string() ? x.get<std::string>() : x.dump());
                return s;
            }() : (it.value().is_string() ? it.value().get<std::string>() : it.value().dump());
            CHECK_NOTHROW(cfg.set_deserialize(k, v, ctx));
        }
    }
    for (const char* k : {"layer_height", "sparse_infill_density", "wall_loops", "nozzle_temperature", "hot_plate_temp",
                          "retraction_length", "filament_diameter", "enable_support", "seam_position"}) {
        INFO(k);
        CHECK(keys.count(k) == 1);
    }
    boost::filesystem::remove_all(out);
}

#include "slic3r/GUI/APslicerReparent.hpp"

TEST_CASE("settings from Creality Print attach to the closest APslicer preset", "[APslicer][Import]")
{
    using Slic3r::GUI::apimport::meilleur_parent;
    // vrais noms des préréglages système Creality K1 Max livrés avec APslicer
    const std::vector<std::string> process = {
        "0.08mm SuperDetail @Creality K1Max (0.4 nozzle)", "0.12mm Fine @Creality K1Max (0.4 nozzle)",
        "0.16mm Optimal @Creality K1Max (0.4 nozzle)",     "0.20mm Standard @Creality K1Max (0.4 nozzle)",
        "0.24mm Draft @Creality K1Max (0.4 nozzle)",       "0.24mm Optimal @Creality K1Max (0.6 nozzle)",
        "0.30mm Standard @Creality K1Max (0.6 nozzle)",    "0.32mm Optimal @Creality K1Max (0.8 nozzle)"};
    // le nom écrit par Creality Print n'existe pas : même couche (0,24 mm) et même buse (0,4 mm)
    CHECK(meilleur_parent("0.24mm Standard @Creality K1 Max 0.4 nozzle", process, false) == "0.24mm Draft @Creality K1Max (0.4 nozzle)");
    CHECK(meilleur_parent("0.20mm Standard @Creality K1 Max 0.4 nozzle", process, false) == "0.20mm Standard @Creality K1Max (0.4 nozzle)");
    CHECK(meilleur_parent("0.30mm Standard @Creality K1 Max 0.6 nozzle", process, false) == "0.30mm Standard @Creality K1Max (0.6 nozzle)");

    const std::vector<std::string> filaments = {"Generic PETG @K1 Max_CFS-C-all", "Generic PLA @K1 Max_CFS-C-all",
                                                "Generic PLA-CF @K1 Max_CFS-C-all", "Generic PLA-Silk @K1 Max_CFS-C-all",
                                                "Creality Generic PLA @K1-all"};
    CHECK(meilleur_parent("Generic PLA @Creality K1 Max 0.4 nozzle", filaments, true) == "Generic PLA @K1 Max_CFS-C-all");

    // le fichier exporté par Creality Print : tous ses réglages sont de vrais réglages APslicer
    boost::nowide::ifstream in(std::string(TEST_DATA_DIR) + "/apslicer/creality_print_process.json");
    nlohmann::json j = nlohmann::json::parse(in);
    CHECK(Slic3r::GUI::apimport::traduire_cles(j) == 1); // tree_support_wall_count_tree (Creality) -> tree_support_wall_count
    CHECK(j.value("tree_support_wall_count", std::string()) == "2");
    int inconnus = 0;
    for (auto it = j.begin(); it != j.end(); ++it) {
        const std::string k = it.key();
        if (k == "base_id" || k == "from" || k == "inherits" || k == "is_custom_defined" || k == "name" || k == "version" ||
            k == "print_settings_id")
            continue;
        if (print_config_def.get(k) == nullptr) { INFO(k); ++inconnus; }
    }
    CHECK(inconnus == 0);
}

#include <miniz.h>
#include <boost/algorithm/string/predicate.hpp>

TEST_CASE("a settings ZIP from another slicer is unfolded into its JSON files", "[APslicer][Import]")
{
    namespace fs = boost::filesystem;
    const fs::path dir = fs::temp_directory_path() / fs::unique_path("apslicer_zip_%%%%%%");
    fs::create_directories(dir);
    const std::string zip_path = (dir / "creality_export.zip").string();
    {
        mz_zip_archive zip;
        mz_zip_zero_struct(&zip);
        REQUIRE(mz_zip_writer_init_file(&zip, zip_path.c_str(), 0));
        const std::string a = R"({"type":"process","name":"Mon reglage"})";
        const std::string b = "not a preset";
        REQUIRE(mz_zip_writer_add_mem(&zip, "process/Mon reglage.json", a.data(), a.size(), MZ_DEFAULT_COMPRESSION));
        REQUIRE(mz_zip_writer_add_mem(&zip, "readme.txt", b.data(), b.size(), MZ_DEFAULT_COMPRESSION));
        REQUIRE(mz_zip_writer_finalize_archive(&zip));
        mz_zip_writer_end(&zip);
    }
    const auto out = Slic3r::GUI::apimport::deplier_zips({zip_path, "autre.ini"}, (dir / "out").string());
    REQUIRE(out.size() == 2);
    CHECK(boost::algorithm::iends_with(out[0], "Mon reglage.json"));
    CHECK(fs::exists(out[0]));
    CHECK(out[1] == "autre.ini");
    fs::remove_all(dir);
}
