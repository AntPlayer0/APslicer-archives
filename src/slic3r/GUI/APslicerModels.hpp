#pragma once

// APslicer : onglet « Modèles ». Les sites de modèles 3D gratuits s'ouvrent dans APslicer ; un fichier
// STL / 3MF / OBJ / STEP téléchargé arrive directement sur le plateau.
// Deux chemins, pour que tous les sites marchent :
//  1) un lien qui mène droit au fichier est intercepté et téléchargé par APslicer ;
//  2) un site qui télécharge à sa façon (connexion, bouton JavaScript) enregistre le fichier dans le dossier
//     Téléchargements : APslicer le repère tant que l'onglet est ouvert et l'importe ;
//  3) les boutons « Ouvrir dans PrusaSlicer / OrcaSlicer / Bambu Studio / Cura… » des sites ouvrent le modèle dans APslicer ;
//  4) un ZIP (Thingiverse, Cults3D…) est ouvert comme tel : APslicer propose les pièces qu'il contient ;
//  5) MakerWorld n'est plus proposé (il plante dans une fenêtre intégrée) ; un lien vers lui s'ouvre dans le navigateur et ce qu'on y
//     télécharge arrive quand même sur le plateau (le dossier Téléchargements est surveillé 30 minutes) ;
//  6) sous Windows, APslicer prend la main sur les téléchargements de la page (WebView2) : le fichier ne passe
//     plus par le dossier Téléchargements, il est enregistré par APslicer puis posé sur le plateau, avec la
//     connexion du site (fichiers réservés aux membres compris). Un ZIP est déballé : seules les pièces
//     (STL, 3MF, OBJ, STEP…) arrivent sur le plateau. Les liens « ouvrir dans un autre logiciel » ne lancent
//     jamais PrusaSlicer, Bambu Studio ou Creality Print, même s'ils sont installés.
//  7) après un téléchargement demandé dans l'onglet, une petite fenêtre propose (comme un navigateur) :
//     « Ouvrir dans APslicer », « Enregistrer sur mon PC » ou « Les deux ». Le choix peut être retenu ; il se
//     change dans la liste « Après un téléchargement » en haut de l'onglet (réglage apslicer_telechargement).
#include "GUI.hpp"
#include "GUI_App.hpp"
#include "MainFrame.hpp"
#include "Plater.hpp"
#include "I18N.hpp"
#include "GUI_Utils.hpp"
#include "Widgets/Button.hpp"
#include "Widgets/ComboBox.hpp"
#include "Widgets/Label.hpp"
#include "Widgets/LabeledCheckBox.hpp"
#include "Widgets/WebView.hpp"
#include "libslic3r/Utils.hpp"
#include "slic3r/Utils/Http.hpp"
#include "libslic3r/miniz_extension.hpp"

#include <boost/algorithm/string.hpp>
#include <boost/filesystem.hpp>
#include <boost/nowide/fstream.hpp>

#include <wx/filedlg.h>
#include <wx/panel.h>
#include <wx/stattext.h>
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

#ifdef _WIN32
#include <WebView2.h>
#include <wrl/event.h>
#endif

namespace Slic3r::GUI {

// Fenêtre « Modèle téléchargé » : ouvrir dans APslicer, enregistrer sur le PC, ou les deux
class ApslicerChoixTelechargement : public DPIDialog
{
public:
    enum Choix { Annuler = 0, Ouvrir, Enregistrer, LesDeux };

    ApslicerChoixTelechargement(wxWindow* parent, const wxString& nom)
        : DPIDialog(parent ? parent : static_cast<wxWindow*>(wxGetApp().mainframe), wxID_ANY, _L("Model downloaded"),
                    wxDefaultPosition, wxDefaultSize, wxCAPTION | wxCLOSE_BOX)
    {
        SetBackgroundColour(*wxWHITE);
        SetFont(Label::Body_14);
        auto* sizer = new wxBoxSizer(wxVERTICAL);
        auto* texte = new wxStaticText(this, wxID_ANY, format_wxstr(_L("\"%1%\" is ready. What do you want to do?"), nom));
        texte->Wrap(FromDIP(420));
        sizer->Add(texte, 0, wxALL, FromDIP(16));

        auto* boutons = new wxBoxSizer(wxHORIZONTAL);
        auto ajouter = [&](const wxString& t, Choix c, bool principal) {
            auto* b = new Button(this, t);
            b->SetStyle(principal ? ButtonStyle::Confirm : ButtonStyle::Regular, ButtonType::Choice);
            b->Bind(wxEVT_BUTTON, [this, c](wxCommandEvent&) { m_choix = c; EndModal(wxID_OK); });
            boutons->Add(b, 0, wxRIGHT, FromDIP(8));
            if (principal) b->SetFocus();
        };
        ajouter(_L("Open in APslicer"), Ouvrir, true);
        ajouter(_L("Save on my PC"), Enregistrer, false);
        ajouter(_L("Both"), LesDeux, false);
        sizer->Add(boutons, 0, wxLEFT | wxRIGHT, FromDIP(16));

        m_retenir = new LabeledCheckBox(this, _L("Remember my choice (can be changed at the top of the Models tab)"));
        sizer->Add(m_retenir, 0, wxALL, FromDIP(16));

        SetSizerAndFit(sizer);
        CenterOnParent();
        wxGetApp().UpdateDlgDarkUI(this);
    }

    Choix choix() const { return m_choix; }
    bool  retenir() const { return m_retenir && m_retenir->GetValue(); }

protected:
    void on_dpi_changed(const wxRect&) override
    {
        GetSizer()->SetSizeHints(this);
        Refresh();
    }

private:
    Choix            m_choix   = Annuler;
    LabeledCheckBox* m_retenir = nullptr;
};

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
        bar->AddStretchSpacer(1);
        bar->Add(new wxStaticText(this, wxID_ANY, _L("After a download:")), 0, wxALIGN_CENTER_VERTICAL | wxLEFT, FromDIP(6));
        m_mode = new ::ComboBox(this, wxID_ANY, wxEmptyString, wxDefaultPosition, wxSize(FromDIP(220), -1), 0, nullptr, wxCB_READONLY);
        m_mode->Append(_L("Ask me"));
        m_mode->Append(_L("Open in APslicer"));
        m_mode->Append(_L("Save on my PC"));
        m_mode->Append(_L("Both"));
        m_mode->SetSelection(mode_index(wxGetApp().app_config->get("apslicer_telechargement")));
        m_mode->Bind(wxEVT_COMBOBOX, [this](wxCommandEvent&) { enregistrer_mode(m_mode->GetSelection()); });
        bar->Add(m_mode, 0, wxALIGN_CENTER_VERTICAL | wxALL, FromDIP(6));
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
                if (!m_laisser.IsEmpty() && e.GetURL() == m_laisser) { m_laisser.clear(); e.Skip(); return; } // téléchargé par la page
                if (const wxString f = slicer_link_file(e.GetURL()); !f.IsEmpty()) { e.Veto(); download(f); }
                else if (est_lien_logiciel(e.GetURL())) e.Veto(); // jamais un autre logiciel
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
        Bind(wxEVT_TIMER, [this](wxTimerEvent&) { brancher_telechargements(); watch_downloads(); });
        m_timer.Start(2000);
    }

    ~ModelsPanel() override
    {
        *m_alive = false;
        m_timer.Stop();
    }

private:
    static const char* mode_cle(int i)
    {
        static const char* cles[] = {"demander", "ouvrir", "enregistrer", "les_deux"};
        return (i >= 0 && i < 4) ? cles[i] : cles[0];
    }
    static int mode_index(const std::string& v)
    {
        for (int i = 0; i < 4; ++i)
            if (v == mode_cle(i)) return i;
        return 0;
    }
    void enregistrer_mode(int i)
    {
        wxGetApp().app_config->set("apslicer_telechargement", mode_cle(i));
        wxGetApp().app_config->save();
        if (m_mode && m_mode->GetSelection() != i) m_mode->SetSelection(i);
    }

    // Un fichier téléchargé depuis l'onglet est arrivé : on l'ouvre, on l'enregistre, ou on demande
    void arrivee(const std::string& path)
    {
        int mode = mode_index(wxGetApp().app_config->get("apslicer_telechargement"));
        if (mode == 0) {
            ApslicerChoixTelechargement dlg(this, from_u8(boost::filesystem::path(path).filename().string()));
            if (dlg.ShowModal() != wxID_OK || dlg.choix() == ApslicerChoixTelechargement::Annuler) return;
            mode = int(dlg.choix());
            if (dlg.retenir()) enregistrer_mode(mode);
        }
        if (mode == 2 || mode == 3) {
            const wxString nom = from_u8(boost::filesystem::path(path).filename().string());
            wxFileDialog fd(this, _L("Save the model"), wxStandardPaths::Get().GetUserDir(wxStandardPaths::Dir_Downloads), nom,
                            wxString::Format("*%s", from_u8(boost::filesystem::path(path).extension().string())),
                            wxFD_SAVE | wxFD_OVERWRITE_PROMPT);
            if (fd.ShowModal() != wxID_OK) { if (mode == 2) return; }
            else {
                boost::system::error_code ec;
                boost::filesystem::copy_file(path, into_path(fd.GetPath()), boost::filesystem::copy_options::overwrite_existing, ec);
                // repéré comme déjà importé, pour que la surveillance du dossier Téléchargements ne l'ouvre pas une 2e fois
                m_imported.insert(into_path(fd.GetPath()).string());
                if (ec) show_error(this, format_wxstr(_L("Could not save the file: %1%"), from_u8(ec.message())));
            }
        }
        if (mode == 1 || mode == 3) import_file(path);
    }

    static const std::vector<std::pair<wxString, wxString>>& sites()
    {
        static const std::vector<std::pair<wxString, wxString>> s{
            {"Printables", "https://www.printables.com/model"},
            {"Thingiverse", "https://www.thingiverse.com/"},
            {"Cults3D", "https://cults3d.com/fr/mod%C3%A8les-3d/gratuit"},
            {"Creality Cloud", "https://www.crealitycloud.com/models"},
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

    // Lien « ouvrir dans un logiciel » : prusaslicer://open?file=…, orcaslicer://…, bambustudio://…, crealityprint://…
    // Toute adresse qui n'est pas une page web et qui contient l'adresse d'un fichier est prise par APslicer.
    static wxString slicer_link_file(const wxString& url)
    {
        const wxString bas = url.Lower();
        if (bas.StartsWith("http://") || bas.StartsWith("https://") || bas.StartsWith("about:") || bas.StartsWith("data:") ||
            bas.StartsWith("blob:") || bas.StartsWith("javascript:") || bas.StartsWith("mailto:") || !bas.Contains("://"))
            return {};
        wxString decode = wxURI::Unescape(url);
        for (int tour = 0; tour < 2 && decode.Contains("%3A"); ++tour) decode = wxURI::Unescape(decode);
        int i = decode.Find("https://");
        if (i == wxNOT_FOUND) i = decode.Find("http://");
        if (i == wxNOT_FOUND) return {};
        wxString f = decode.Mid(i);
        if (const int fin = f.Find('&'); fin != wxNOT_FOUND && !is_model_url(f)) f = f.Left(fin);
        return f;
    }

    static bool est_lien_logiciel(const wxString& url)
    {
        const wxString bas = url.Lower();
        for (const char* sch : {"prusaslicer:", "orcaslicer:", "bambustudio:", "bambustudioopen:", "cura:", "crealityprint:",
                                "creality:", "superslicer:", "apslicer:", "elegooslicer:", "anycubicslicer:", "flashprint:"})
            if (bas.StartsWith(sch)) return true;
        return false;
    }

    static bool est_piece(std::string nom)
    {
        boost::to_lower(nom);
        for (const char* ext : {".stl", ".3mf", ".obj", ".step", ".stp", ".amf", ".drc"})
            if (boost::ends_with(nom, ext)) return true;
        return false;
    }

    // Un ZIP (Thingiverse, Cults3D…) : on en sort les pièces, sans images ni notices
    static std::vector<std::string> deballer_zip(const std::string& zip_path)
    {
        std::vector<std::string> pieces;
        mz_zip_archive zip;
        mz_zip_zero_struct(&zip);
        if (!open_zip_reader(&zip, zip_path)) return pieces;
        const boost::filesystem::path dossier = boost::filesystem::path(zip_path).parent_path() /
                                                boost::filesystem::path(zip_path).stem();
        boost::system::error_code ec;
        boost::filesystem::create_directories(dossier, ec);
        const mz_uint nb = mz_zip_reader_get_num_files(&zip);
        for (mz_uint i = 0; i < nb && pieces.size() < 64; ++i) {
            mz_zip_archive_file_stat st;
            if (!mz_zip_reader_file_stat(&zip, i, &st) || st.m_is_directory) continue;
            std::string nom = st.m_filename;
            nom = nom.substr(nom.find_last_of("/\\") + 1);
            if (nom.empty() || nom[0] == '.' || !est_piece(nom)) continue;
            const std::string dest = (dossier / nom).string();
            if (mz_zip_reader_extract_to_file(&zip, i, dest.c_str(), 0)) pieces.push_back(dest);
        }
        close_zip_reader(&zip);
        return pieces;
    }

    // depuis_dossier : fichier repéré dans le dossier Téléchargements (importé une seule fois) ; sinon, un
    // téléchargement demandé : importé à chaque fois, même s'il porte le même nom qu'avant.
    void import_file(const std::string& path, bool depuis_dossier = false)
    {
        if (depuis_dossier && !m_imported.insert(path).second) return;
        std::vector<std::string> pieces;
        if (boost::iends_with(path, ".zip")) pieces = deballer_zip(path);
        else if (est_piece(path)) pieces.push_back(path);
        if (pieces.empty()) return;
        wxGetApp().CallAfter([pieces]() {
            if (wxGetApp().mainframe == nullptr || wxGetApp().plater() == nullptr) return;
            wxGetApp().mainframe->select_tab(wxString(TAB_ID_PREPARE));
            wxArrayString fichiers;
            for (const std::string& p : pieces) fichiers.Add(from_u8(p));
            // même chemin qu'un glisser-déposer : un 3MF d'une autre imprimante ne garde que les pièces
            wxGetApp().plater()->load_files(fichiers);
        });
    }

    static std::string dossier_modeles()
    {
        const std::string dir = (boost::filesystem::path(data_dir()) / "apslicer_modeles").string();
        boost::system::error_code ec;
        boost::filesystem::create_directories(dir, ec);
        return dir;
    }

    // Windows : les téléchargements de la page passent par APslicer (voir l'en-tête)
    void brancher_telechargements()
    {
#ifdef _WIN32
        if (m_branche || m_web == nullptr) return;
        auto* wv = static_cast<ICoreWebView2*>(m_web->GetNativeBackend());
        if (wv == nullptr) return;
        m_branche = true;
        auto alive = m_alive;
        ICoreWebView2_4* wv4 = nullptr;
        if (SUCCEEDED(wv->QueryInterface(IID_PPV_ARGS(&wv4))) && wv4 != nullptr) {
            EventRegistrationToken jeton;
            wv4->add_DownloadStarting(
                Microsoft::WRL::Callback<ICoreWebView2DownloadStartingEventHandler>(
                    [this, alive](ICoreWebView2*, ICoreWebView2DownloadStartingEventArgs* args) -> HRESULT {
                        if (!*alive || args == nullptr) return S_OK;
                        LPWSTR origine = nullptr;
                        std::wstring nom = L"modele";
                        if (SUCCEEDED(args->get_ResultFilePath(&origine)) && origine != nullptr) {
                            nom = boost::filesystem::path(origine).filename().wstring();
                            CoTaskMemFree(origine);
                        }
                        boost::filesystem::path dest = boost::filesystem::path(dossier_modeles()) / nom;
                        for (int n = 2; boost::filesystem::exists(dest) && n < 1000; ++n)
                            dest = boost::filesystem::path(dossier_modeles()) /
                                   (boost::filesystem::path(nom).stem().wstring() + L"_" + std::to_wstring(n) +
                                    boost::filesystem::path(nom).extension().wstring());
                        args->put_ResultFilePath(dest.wstring().c_str());
                        args->put_Handled(TRUE); // pas de fenêtre de téléchargement
                        ICoreWebView2DownloadOperation* op = nullptr;
                        if (SUCCEEDED(args->get_DownloadOperation(&op)) && op != nullptr) {
                            EventRegistrationToken jeton2;
                            const std::string chemin = dest.string();
                            op->add_StateChanged(
                                Microsoft::WRL::Callback<ICoreWebView2StateChangedEventHandler>(
                                    [this, alive, chemin](ICoreWebView2DownloadOperation* o, IUnknown*) -> HRESULT {
                                        COREWEBVIEW2_DOWNLOAD_STATE etat;
                                        if (o != nullptr && SUCCEEDED(o->get_State(&etat)) &&
                                            etat == COREWEBVIEW2_DOWNLOAD_STATE_COMPLETED && *alive)
                                            wxGetApp().CallAfter([this, alive, chemin]() { if (*alive) arrivee(chemin); });
                                        return S_OK;
                                    }).Get(),
                                &jeton2);
                            op->Release();
                        }
                        return S_OK;
                    }).Get(),
                &jeton);
            wv4->Release();
        }
        ICoreWebView2_18* wv18 = nullptr;
        if (SUCCEEDED(wv->QueryInterface(IID_PPV_ARGS(&wv18))) && wv18 != nullptr) {
            EventRegistrationToken jeton;
            wv18->add_LaunchingExternalUriScheme(
                Microsoft::WRL::Callback<ICoreWebView2LaunchingExternalUriSchemeEventHandler>(
                    [this, alive](ICoreWebView2*, ICoreWebView2LaunchingExternalUriSchemeEventArgs* args) -> HRESULT {
                        if (args == nullptr) return S_OK;
                        LPWSTR uri = nullptr;
                        if (FAILED(args->get_Uri(&uri)) || uri == nullptr) return S_OK;
                        const wxString url(uri);
                        CoTaskMemFree(uri);
                        const wxString f = slicer_link_file(url);
                        if (!f.IsEmpty() || est_lien_logiciel(url)) {
                            args->put_Cancel(TRUE); // jamais PrusaSlicer, Bambu Studio, Creality Print…
                            if (!f.IsEmpty() && *alive)
                                wxGetApp().CallAfter([this, alive, f]() { if (*alive) download(f); });
                        }
                        return S_OK;
                    }).Get(),
                &jeton);
            wv18->Release();
        }
#endif
    }

    void download(const wxString& url)
    {
        std::string u = into_u8(url);
        std::string base = u.substr(0, u.find_first_of("?#"));
        std::string name = base.substr(base.find_last_of('/') + 1);
        for (char& c : name)
            if (std::string("\\/:*?\"<>|").find(c) != std::string::npos) c = '_';
        if (name.empty() || name.size() > 120) name = "modele_" + std::to_string(std::time(nullptr));
        const std::string dir  = dossier_modeles();
        const std::string path = (boost::filesystem::path(dir) / name).string();
        auto alive = m_alive;
        Http::get(u)
            .size_limit(512 * 1024 * 1024)
            .on_complete([this, alive, u, path0 = path](std::string body, unsigned) {
                if (body.size() < 16) return;
                std::string path = path0;
                if (!is_model_file(boost::filesystem::path(path).filename().string())) {
                    if (body.compare(0, 2, "PK") == 0)
                        path += body.find("3D/3dmodel.model") != std::string::npos ? ".3mf" : ".zip";
                    else if (body.compare(0, 1, "<") == 0 || body.compare(0, 9, "<!DOCTYPE") == 0) {
                        // une page web (connexion demandée…) : la page télécharge elle-même
                        wxGetApp().CallAfter([this, alive, u]() {
                            if (*alive && m_web != nullptr && m_branche) { m_laisser = from_u8(u); WebView::LoadUrl(m_web, m_laisser); }
                        });
                        return;
                    }
                    else
                        path += ".stl";
                }
                {
                    boost::nowide::ofstream f(path, std::ios::binary);
                    f.write(body.data(), std::streamsize(body.size()));
                }
                wxGetApp().CallAfter([this, alive, path]() { if (*alive) arrivee(path); });
            })
            .on_error([this, alive, url](std::string, std::string, unsigned) {
                // le site demande d'être connecté : la page le télécharge elle-même (voir brancher_telechargements)
                wxGetApp().CallAfter([this, alive, url]() { if (*alive && m_web != nullptr && m_branche) { m_laisser = url; WebView::LoadUrl(m_web, url); } });
            })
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
            import_file(p.string(), true);
        }
    }

    ::ComboBox*                        m_sites = nullptr;
    ::ComboBox*                        m_mode  = nullptr;
    wxWebView*                         m_web   = nullptr;
    wxTimer                            m_timer;
    std::time_t                        m_since = 0;
    std::set<std::string>              m_imported;
    std::map<std::string, std::uintmax_t> m_tailles;
    std::time_t                        m_externe_jusqua = 0;
    bool                               m_branche = false;
    wxString                           m_laisser; // adresse que la page télécharge elle-même
    std::shared_ptr<std::atomic<bool>> m_alive = std::make_shared<std::atomic<bool>>(true);
};

} // namespace Slic3r::GUI
