#pragma once

// APslicer : onglet « Modèles ». Les sites de modèles 3D gratuits s'ouvrent dans APslicer ; un fichier
// STL / 3MF / OBJ / STEP téléchargé arrive directement sur le plateau.
// Deux chemins, pour que tous les sites marchent :
//  1) un lien qui mène droit au fichier est intercepté et téléchargé par APslicer ;
//  2) un site qui télécharge à sa façon (connexion, bouton JavaScript) enregistre le fichier dans le dossier
//     Téléchargements : APslicer le repère tant que l'onglet est ouvert et l'importe ;
//  3) les boutons « Ouvrir dans PrusaSlicer / OrcaSlicer / Bambu Studio / Cura… » des sites ouvrent le modèle dans APslicer ;
//  4) un ZIP (Thingiverse, Cults3D…) est ouvert comme tel : APslicer propose les pièces qu'il contient ;
//  5) MakerWorld refuse l'affichage intégré : il s'ouvre dans le navigateur de l'ordinateur et ce qu'on y
//     télécharge arrive quand même sur le plateau (le dossier Téléchargements est surveillé 30 minutes).
#include "GUI.hpp"
#include "GUI_App.hpp"
#include "MainFrame.hpp"
#include "Plater.hpp"
#include "I18N.hpp"
#include "Widgets/ComboBox.hpp"
#include "Widgets/WebView.hpp"
#include "libslic3r/Utils.hpp"
#include "slic3r/Utils/Http.hpp"

#include <boost/algorithm/string.hpp>
#include <boost/filesystem.hpp>
#include <boost/nowide/fstream.hpp>

#include <wx/panel.h>
#include <wx/sizer.h>
#include <wx/stdpaths.h>
#include <wx/timer.h>
#include <wx/webview.h>
#include <wx/uri.h>
#include <wx/utils.h>

#include <atomic>
#include <ctime>
#include <map>
#include <memory>
#include <set>
#include <string>
#include <vector>

namespace Slic3r::GUI {

class ModelsPanel : public wxPanel
{
public:
    explicit ModelsPanel(wxWindow* parent) : wxPanel(parent, wxID_ANY)
    {
        SetBackgroundColour(*wxWHITE);
        auto* sizer = new wxBoxSizer(wxVERTICAL);
        auto* bar   = new wxBoxSizer(wxHORIZONTAL);
        m_sites = new ::ComboBox(this, wxID_ANY, wxEmptyString, wxDefaultPosition, wxSize(FromDIP(220), -1), 0, nullptr, wxCB_READONLY);
        for (const auto& s : sites()) m_sites->Append(s.first);
        m_sites->SetSelection(0);
        bar->Add(m_sites, 0, wxALIGN_CENTER_VERTICAL | wxALL, FromDIP(6));
        sizer->Add(bar, 0, wxEXPAND);
        m_web = WebView::CreateWebView(this, sites().front().second);
        if (m_web) sizer->Add(m_web, 1, wxEXPAND);
        SetSizer(sizer);

        m_sites->Bind(wxEVT_COMBOBOX, [this](wxCommandEvent&) {
            const int i = m_sites->GetSelection();
            if (i < 0 || i >= int(sites().size())) return;
            if (sites()[i].first == "MakerWorld") {
                // MakerWorld ne s'affiche pas dans une fenêtre intégrée : navigateur de l'ordinateur + surveillance
                wxLaunchDefaultBrowser(sites()[i].second);
                m_externe_jusqua = std::time(nullptr) + 30 * 60;
                return;
            }
            if (m_web) WebView::LoadUrl(m_web, sites()[i].second);
        });
        if (m_web) {
            m_web->Bind(wxEVT_WEBVIEW_NAVIGATING, [this](wxWebViewEvent& e) {
                if (const wxString f = slicer_link_file(e.GetURL()); !f.IsEmpty()) { e.Veto(); download(f); }
                else if (is_model_url(e.GetURL())) { e.Veto(); download(e.GetURL()); }
                else if (e.GetURL().Lower().Contains("makerworld.com")) {
                    e.Veto(); // voir plus haut : MakerWorld passe par le navigateur de l'ordinateur
                    wxLaunchDefaultBrowser(e.GetURL());
                    m_externe_jusqua = std::time(nullptr) + 30 * 60;
                }
                else e.Skip();
            });
            m_web->Bind(wxEVT_WEBVIEW_NEWWINDOW, [this](wxWebViewEvent& e) {
                // Un lien « nouvel onglet » (clic sur un modèle) : on l'ouvre ici même. Sans Veto(), wxWidgets attend
                // qu'on crée une fenêtre pour la page et rien ne s'affiche.
                e.Veto();
                const wxString url = e.GetURL();
                if (url.IsEmpty() || m_web == nullptr) return;
                if (const wxString f = slicer_link_file(url); !f.IsEmpty()) download(f);
                else if (is_model_url(url)) download(url);
                else WebView::LoadUrl(m_web, url);
            });
        }
        // dossier Téléchargements : seuls les fichiers arrivés après l'ouverture de l'onglet sont importés
        m_since = std::time(nullptr);
        m_timer.SetOwner(this);
        Bind(wxEVT_TIMER, [this](wxTimerEvent&) { watch_downloads(); });
        m_timer.Start(2000);
    }

    ~ModelsPanel() override
    {
        *m_alive = false;
        m_timer.Stop();
    }

private:
    static const std::vector<std::pair<wxString, wxString>>& sites()
    {
        static const std::vector<std::pair<wxString, wxString>> s{
            {"Printables", "https://www.printables.com/model"},
            {"Thingiverse", "https://www.thingiverse.com/"},
            {"Cults3D", "https://cults3d.com/fr/mod%C3%A8les-3d/gratuit"},
            {"MakerWorld", "https://makerworld.com/fr"}, // s'ouvre dans le navigateur
        };
        return s;
    }

    static bool is_model_file(std::string name)
    {
        boost::to_lower(name);
        if (const auto q = name.find_first_of("?#"); q != std::string::npos) name.resize(q);
        for (const char* ext : {".stl", ".3mf", ".obj", ".step", ".stp", ".zip", ".amf", ".drc", ".glb", ".gltf"})
            if (boost::ends_with(name, ext)) return true;
        return false;
    }

    static bool is_model_url(const wxString& url)
    {
        std::string u = into_u8(url);
        if (const auto q = u.find_first_of("?#"); q != std::string::npos) u.resize(q);
        return is_model_file(u);
    }

    // Lien « ouvrir dans un logiciel » : prusaslicer://open?file=…, orcaslicer://…, bambustudio://…, cura://…
    static wxString slicer_link_file(const wxString& url)
    {
        static const char* schemas[] = {"prusaslicer://", "orcaslicer://", "bambustudio://", "bambustudioopen://", "cura://",
                                        "crealityprint://", "creality://", "superslicer://", "apslicer://"};
        bool trouve = false;
        for (const char* sch : schemas)
            if (url.Lower().StartsWith(sch)) { trouve = true; break; }
        if (!trouve) return {};
        const int i = url.Find("file=");
        if (i == wxNOT_FOUND) return {};
        wxString f = url.Mid(i + 5);
        if (const int fin = f.Find('&'); fin != wxNOT_FOUND) f = f.Left(fin);
        f = wxURI::Unescape(f);
        return f.StartsWith("http") ? f : wxString();
    }

    void import_file(const std::string& path)
    {
        if (!m_imported.insert(path).second) return;
        wxGetApp().CallAfter([path]() {
            if (wxGetApp().mainframe == nullptr || wxGetApp().plater() == nullptr) return;
            wxGetApp().mainframe->select_tab(wxString(TAB_ID_PREPARE));
            wxArrayString fichiers;
            fichiers.Add(from_u8(path));
            wxGetApp().plater()->load_files(fichiers);
        });
    }

    void download(const wxString& url)
    {
        std::string u = into_u8(url);
        std::string base = u.substr(0, u.find_first_of("?#"));
        std::string name = base.substr(base.find_last_of('/') + 1);
        for (char& c : name)
            if (std::string("\\/:*?\"<>|").find(c) != std::string::npos) c = '_';
        if (name.empty() || name.size() > 120) name = "modele_" + std::to_string(std::time(nullptr));
        const std::string dir = (boost::filesystem::path(data_dir()) / "apslicer_modeles").string();
        boost::system::error_code ec;
        boost::filesystem::create_directories(dir, ec);
        const std::string path = (boost::filesystem::path(dir) / name).string();
        auto alive = m_alive;
        Http::get(u)
            .size_limit(512 * 1024 * 1024)
            .on_complete([this, alive, path0 = path](std::string body, unsigned) {
                if (body.size() < 16) return;
                std::string path = path0;
                if (!is_model_file(boost::filesystem::path(path).filename().string())) {
                    if (body.compare(0, 2, "PK") == 0)
                        path += body.find("3D/3dmodel.model") != std::string::npos ? ".3mf" : ".zip";
                    else if (body.compare(0, 1, "<") == 0)
                        return; // une page web, pas un modèle
                    else
                        path += ".stl";
                }
                {
                    boost::nowide::ofstream f(path, std::ios::binary);
                    f.write(body.data(), std::streamsize(body.size()));
                }
                wxGetApp().CallAfter([this, alive, path]() { if (*alive) import_file(path); });
            })
            .on_error([](std::string, std::string, unsigned) {})
            .perform();
    }

    void watch_downloads()
    {
        if (!IsShownOnScreen() && std::time(nullptr) > m_externe_jusqua) return;
        const boost::filesystem::path dir(into_u8(wxStandardPaths::Get().GetUserDir(wxStandardPaths::Dir_Downloads)));
        boost::system::error_code ec;
        if (!boost::filesystem::is_directory(dir, ec)) return;
        for (boost::filesystem::directory_iterator it(dir, ec), end; !ec && it != end; it.increment(ec)) {
            const boost::filesystem::path p = it->path();
            if (!is_model_file(p.filename().string())) continue;
            const std::time_t t = boost::filesystem::last_write_time(p, ec);
            if (ec || t < m_since) continue;
            // fichier encore en cours d'écriture : on attend qu'il ne bouge plus
            const auto taille = boost::filesystem::file_size(p, ec);
            if (ec || taille == 0) continue;
            if (m_tailles[p.string()] != taille) { m_tailles[p.string()] = taille; continue; }
            import_file(p.string());
        }
    }

    ::ComboBox*                        m_sites = nullptr;
    wxWebView*                         m_web   = nullptr;
    wxTimer                            m_timer;
    std::time_t                        m_since = 0;
    std::set<std::string>              m_imported;
    std::map<std::string, std::uintmax_t> m_tailles;
    std::time_t                        m_externe_jusqua = 0;
    std::shared_ptr<std::atomic<bool>> m_alive = std::make_shared<std::atomic<bool>>(true);
};

} // namespace Slic3r::GUI
