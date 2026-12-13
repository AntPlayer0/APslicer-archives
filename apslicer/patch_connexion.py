"""APslicer 2 : fenêtre de connexion. L'adresse câble (RJ45) a aussi ses boutons « Parcourir… » (trouver
l'imprimante sur le réseau) et « Tester » ; un test qui échoue rappelle qu'une imprimante qui vient de
s'allumer peut mettre un moment à répondre."""
import re

FR = {
    "A printer that has just been switched on can take up to a minute to answer: wait a little, then click Refresh.": "Une imprimante qui vient de s'allumer peut mettre jusqu'à une minute à répondre : attends un peu, puis clique sur Actualiser.",
    "Tip: a printer that has just been switched on can take up to a minute to answer. Wait a little and test again. The computer and the printer must be on the same network (box or router); one can be on a cable and the other on Wi-Fi.":
        "Astuce : une imprimante qui vient de s'allumer peut mettre jusqu'à une minute à répondre. Attends un peu et teste encore. L'ordinateur et l'imprimante doivent être sur le même réseau (même box ou routeur) ; l'un peut être en câble et l'autre en Wi-Fi.",
    "Enter the cable (RJ45) IP address first.": "Entre d'abord l'adresse IP câble (RJ45).",
}

LIGNE2 = '''        m_optgroup->append_single_option_line(Option(def, "apslicer_host2"));
    }
'''

LIGNE2_BOUTONS = '''        Line ligne2 = m_optgroup->create_single_option_line(Option(def, "apslicer_host2"));
        // APslicer : mêmes boutons que pour l'adresse Wi-Fi, appliqués à l'adresse câble
        ligne2.append_widget([this, m_optgroup, create_sizer_with_btn](wxWindow* parent) {
            Button* parcourir = nullptr;
            auto*   sizer     = create_sizer_with_btn(parent, &parcourir, "printer_host_browser", _L("Browse") + " " + dots);
            parcourir->Bind(wxEVT_BUTTON, [this, m_optgroup](wxCommandEvent&) {
                wxString trouve;
                if (m_config->opt_enum<PrintHostType>("host_type") == htCrealityPrint) {
                    CrealityDiscoveryDialog dialog(this);
                    if (dialog.ShowModal() == wxID_OK && !dialog.selected_ip().empty())
                        trouve = wxString::FromUTF8("http://" + dialog.selected_ip());
                } else {
                    BonjourDialog dialog(this, Preset::printer_technology(*m_config));
                    if (dialog.show_and_lookup()) trouve = dialog.get_selected();
                }
                if (!trouve.IsEmpty()) {
                    m_optgroup->set_value("apslicer_host2", trouve, true);
                    if (Field* f = m_optgroup->get_field("apslicer_host2")) f->field_changed();
                }
            });
            return sizer;
        });
        ligne2.append_widget([this, create_sizer_with_btn](wxWindow* parent) {
            Button* tester = nullptr;
            auto*   sizer  = create_sizer_with_btn(parent, &tester, "printer_host_test", _L("Test"));
            tester->Bind(wxEVT_BUTTON, [this](wxCommandEvent&) {
                const std::string h   = m_config->opt_string("print_host");
                const size_t      pos = h.find(";");
                std::string       cable = pos == std::string::npos ? std::string() : h.substr(pos + 1);
                boost::trim(cable);
                if (cable.empty()) {
                    show_error(this, _L("Enter the cable (RJ45) IP address first."));
                    return;
                }
                DynamicPrintConfig copie = *m_config;
                copie.opt_string("print_host") = cable;
                std::unique_ptr<PrintHost> host(PrintHost::get_print_host(&copie));
                if (!host) {
                    show_error(this, _L("Could not get a valid Printer Host reference"));
                    return;
                }
                wxString msg;
                bool     ok;
                {
                    wxBusyCursor wait;
                    ok = host->test(msg);
                }
                if (ok)
                    show_info(this, host->get_test_ok_msg(), _L("Success!"));
                else
                    show_error(this, host->get_test_failed_msg(msg) + "\\n\\n" +
                                         _L("Tip: a printer that has just been switched on can take up to a minute to answer. Wait a little and test again. The computer and the printer must be on the same network (box or router); one can be on a cable and the other on Wi-Fi."));
            });
            return sizer;
        });
        m_optgroup->append_line(ligne2);
    }
'''


def appliquer(patch):
    appliquer_ip_locale(patch)
    appliquer_camera(patch)
    patch('src/slic3r/GUI/PhysicalPrinterDialog.cpp', [
        (LIGNE2, LIGNE2_BOUTONS),
        ('            else\n                show_error(this, host->get_test_failed_msg(msg));\n\n            update();',
         '            else\n                show_error(this, host->get_test_failed_msg(msg) + "\\n\\n" + // APslicer : astuce\n'
         '                                     _L("Tip: a printer that has just been switched on can take up to a minute to answer. Wait a little and test again. The computer and the printer must be on the same network (box or router); one can be on a cable and the other on Wi-Fi."));\n\n            update();'),
    ])

def appliquer_camera(patch):
    # onglet Appareil des Creality : caméra + page de l'imprimante (APslicerCreality.hpp)
    for fichier, entete in (('src/slic3r/GUI/Plater.cpp', 'Plater.hpp'), ('src/slic3r/GUI/MainFrame.cpp', 'MainFrame.hpp')):
        patch(fichier, [
            (re.compile(r'(\n[ \t]*)(wxString url = from_u8\(PrintHost::get_print_host_webui\(&cfg\)\);)(?!\n[ \t]*url = apslicer_url_appareil)'),
             r'\1\2\1url = apslicer_url_appareil(cfg, url); // APslicer : caméra Creality'),
            (re.compile(r'\A(?![\s\S]*#include "APslicerCreality\.hpp")([\s\S]*?#include "' + re.escape(entete) + r'"\n)'),
             lambda m: m.group(1) + '#include "APslicerCreality.hpp"\n'),
        ])


IP_LOCALE = '''
// APslicer : adresse de cet ordinateur vue depuis l'imprimante (caméra WebRTC des Creality K1 / K2). Aucun paquet
// n'est envoyé : on demande seulement au système quelle carte réseau il utiliserait pour joindre l'imprimante.
std::string apslicer_ip_locale_vers(const std::string& ip_imprimante)
{
    try {
        boost::asio::io_context      io;
        boost::asio::ip::udp::socket s(io);
        s.connect(boost::asio::ip::udp::endpoint(boost::asio::ip::make_address(ip_imprimante), 80));
        const std::string ip = s.local_endpoint().address().to_string();
        s.close();
        return ip;
    } catch (...) {
        return {};
    }
}

'''


def appliquer_ip_locale(patch):
    patch('src/slic3r/Utils/CrealityPrint.cpp', [
        (re.compile(r'\A(?![\s\S]*apslicer_ip_locale_vers)([\s\S]*?\nnamespace Slic3r \{\n)'),
         lambda m: m.group(1) + IP_LOCALE),
    ])
    patch('src/slic3r/Utils/CrealityPrint.hpp', [
        (re.compile(r'\A(?![\s\S]*apslicer_ip_locale_vers)([\s\S]*?\nnamespace Slic3r \{\n)'),
         lambda m: m.group(1) + '// APslicer : adresse de cet ordinateur vue depuis l imprimante (CrealityPrint.cpp)\nstd::string apslicer_ip_locale_vers(const std::string& ip_imprimante);\n'),
    ])
