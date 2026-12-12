#pragma once

// APslicer : onglet « Modèles ». Les sites de modèles 3D gratuits s'ouvrent dans APslicer ; un fichier
// STL / 3MF / OBJ / STEP téléchargé arrive directement sur le plateau.
// Deux chemins, pour que tous les sites marchent :
//  1) un lien qui mène droit au fichier est intercepté et téléchargé par APslicer ;
//  2) un site qui télécharge à sa façon (connexion, bouton JavaScript) enregistre le fichier dans le dossier
//     Téléchargements : APslicer le repère tant que l'onglet est ouvert et l'importe.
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

#include <atomic>
#include <ctime>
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
            if (m_web && i >= 0 && i < int(sites().size())) WebView::LoadUrl(m_web, sites()[i].second);
        });
        if (m_web) {
            m_web->Bind(wxEVT_WEBVIEW_NAVIGATING, [this](wxWebViewEvent& e) {
                if (is_model_url(e.GetURL())) { e.Veto(); download(e.GetURL()); } else e.Skip();
            });
            m_web->Bind(wxEVT_WEBVIEW_NEWWINDOW, [this](wxWebViewEvent& e) {
                // Un lien « nouvel onglet » (clic sur un modèle) : on l'ouvre ici même. Sans Veto(), wxWidgets attend
                // qu'on crée une fenêtre pour la page et rien ne s'affiche.
                e.Veto();
                const wxString url = e.GetURL();
                if (url.IsEmpty() || m_web == nullptr) return;
                if (is_model_url(url)) download(url);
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
            {"MakerWorld", "https://makerworld.com/"},
        };
        return s;
    }

    static bool is_model_file(std::string name)
    {
        boost::to_lower(name);
        if (const auto q = name.find_first_of("?#"); q != std::string::npos) name.resize(q);
        for (const char* ext : {".stl", ".3mf", ".obj", ".step", ".stp"})
            if (boost::ends_with(name, ext)) return true;
        return false;
    }

    static bool is_model_url(const wxString& url) { return is_model_file(into_u8(url)); }

    void import_file(const std::string& path)
    {
        if (!m_imported.insert(path).second) return;
        wxGetApp().CallAfter([path]() {
            if (wxGetApp().mainframe == nullptr || wxGetApp().plater() == nullptr) return;
            wxGetApp().plater()->load_files(std::vector<boost::filesystem::path>{path});
            wxGetApp().mainframe->select_tab(wxString(TAB_ID_PREPARE));
        });
    }

    void download(const wxString& url)
    {
        std::string u = into_u8(url), name = u.substr(u.find_last_of('/') + 1);
        if (const auto q = name.find_first_of("?#"); q != std::string::npos) name.resize(q);
        const std::string dir = (boost::filesystem::path(data_dir()) / "apslicer_modeles").string();
        boost::system::error_code ec;
        boost::filesystem::create_directories(dir, ec);
        const std::string path = (boost::filesystem::path(dir) / name).string();
        auto alive = m_alive;
        Http::get(u)
            .size_limit(512 * 1024 * 1024)
            .on_complete([this, alive, path](std::string body, unsigned) {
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
        if (!IsShownOnScreen()) return;
        const boost::filesystem::path dir(into_u8(wxStandardPaths::Get().GetUserDir(wxStandardPaths::Dir_Downloads)));
        boost::system::error_code ec;
        if (!boost::filesystem::is_directory(dir, ec)) return;
        for (boost::filesystem::directory_iterator it(dir, ec), end; !ec && it != end; it.increment(ec)) {
            const boost::filesystem::path p = it->path();
            if (!is_model_file(p.filename().string())) continue;
            const std::time_t t = boost::filesystem::last_write_time(p, ec);
            if (!ec && t >= m_since) import_file(p.string());
        }
    }

    ::ComboBox*                        m_sites = nullptr;
    wxWebView*                         m_web   = nullptr;
    wxTimer                            m_timer;
    std::time_t                        m_since = 0;
    std::set<std::string>              m_imported;
    std::shared_ptr<std::atomic<bool>> m_alive = std::make_shared<std::atomic<bool>>(true);
};

} // namespace Slic3r::GUI
