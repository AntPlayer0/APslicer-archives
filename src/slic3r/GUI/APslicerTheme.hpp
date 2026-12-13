#pragma once
// APslicer : couleur principale choisie par l'utilisateur (Préférences > Apparence).
// Toutes les teintes d'accent de l'interface (boutons, survols, icônes, vue 3D) viennent d'ici.
// La couleur est lue au démarrage (GUI_App) ; un changement s'applique au prochain lancement.

#include <algorithm>
#include <cstdio>
#include <string>

#include <wx/colour.h>
#include <wx/stattext.h>
#include <wx/window.h>

#include "libslic3r/Color.hpp"

namespace aptheme {

// Couleur par défaut d'APslicer.
inline const char* default_hex() { return "#E8590C"; }

// Augmente à chaque changement de couleurs : les caches d'icônes (BitmapCache) se vident alors d'eux-mêmes,
// pour que les cases à cocher, interrupteurs et icônes prennent la nouvelle couleur sans redémarrer.
inline int& generation()
{
    static int g = 0;
    return g;
}

struct Palette
{
    int         r = 232, g = 89, b = 12;
    std::string hex = "#E8590C";
    std::string shade[9]; // 0 accent, 1 foncé (mode sombre), 2 appuyé, 3 survol, 4..8 de plus en plus clair
};

inline std::string mix_hex(int r, int g, int b, int tr, int tg, int tb, double t)
{
    char buf[8];
    auto m = [t](int a, int c) { return std::clamp(int(a * (1.0 - t) + c * t + 0.5), 0, 255); };
    std::snprintf(buf, sizeof(buf), "#%02X%02X%02X", m(r, tr), m(g, tg), m(b, tb));
    return buf;
}

inline Palette& palette()
{
    static Palette p = [] {
        Palette q;
        q.shade[0] = q.hex;
        return q;
    }();
    return p;
}

// Choisit la couleur (format "#RRGGBB"). Une valeur invalide est ignorée.
inline void set_accent(const std::string& hex)
{
    unsigned r = 0, g = 0, b = 0;
    if (hex.size() != 7 || hex[0] != '#' || std::sscanf(hex.c_str() + 1, "%02x%02x%02x", &r, &g, &b) != 3)
        return;
    Palette& p = palette();
    p.r = int(r); p.g = int(g); p.b = int(b);
    p.hex = mix_hex(p.r, p.g, p.b, 0, 0, 0, 0.0);
    const double vers_noir[] = {0.0, 0.35, 0.15};
    for (int i = 0; i < 3; ++i) p.shade[i] = mix_hex(p.r, p.g, p.b, 0, 0, 0, vers_noir[i]);
    const double vers_blanc[] = {0.15, 0.30, 0.50, 0.70, 0.88, 0.94};
    for (int i = 0; i < 6; ++i) p.shade[3 + i] = mix_hex(p.r, p.g, p.b, 255, 255, 255, vers_blanc[i]);
    Slic3r::apslicer_accent_rgb()[0] = p.r / 255.f;
    Slic3r::apslicer_accent_rgb()[1] = p.g / 255.f;
    Slic3r::apslicer_accent_rgb()[2] = p.b / 255.f;
    ++generation();
}

inline const char* shade(int i)
{
    Palette& p = palette();
    if (p.shade[1].empty()) set_accent(p.hex);
    return p.shade[std::clamp(i, 0, 8)].c_str();
}

inline const char* accent_cstr() { return shade(0); }
inline wxColour     accent() { return wxColour(shade(0)); }
inline wxColour     colour(int i) { return wxColour(shade(i)); }
// Couleur i au format 0xRRGGBB (pour StateColor et les couleurs écrites en nombre)
inline unsigned long hexl(int i)
{
    unsigned r = 0, g = 0, b = 0;
    std::sscanf(shade(i) + 1, "%02x%02x%02x", &r, &g, &b);
    return (r << 16) | (g << 8) | b;
}
// Couleurs du texte et du fond choisies par l'utilisateur (Préférences > Apparence).
// Vide = couleurs d'origine. Elles remplacent les teintes de texte et de fond de fenêtre
// des deux modes (clair et sombre) partout où l'interface passe par StateColor.
struct UserColours
{
    bool     has_text = false, has_bg = false;
    wxColour text, bg;
};

inline UserColours& user_colours()
{
    static UserColours u;
    return u;
}

inline void set_user_colours(const std::string& text, const std::string& bg)
{
    auto ok = [](const std::string& h) { return h.size() == 7 && h[0] == '#' && wxColour(h).IsOk(); };
    UserColours& u = user_colours();
    u.has_text = ok(text);
    u.has_bg   = ok(bg);
    if (u.has_text) u.text = wxColour(text);
    if (u.has_bg) u.bg = wxColour(bg);
    // Fond choisi sans couleur de texte : le texte se règle tout seul pour rester lisible (clair sur fond sombre,
    // foncé sur fond clair).
    if (u.has_bg && !u.has_text) {
        const double lum = 0.299 * u.bg.Red() + 0.587 * u.bg.Green() + 0.114 * u.bg.Blue();
        u.has_text = true;
        u.text     = lum < 128. ? wxColour(0xE5, 0xE5, 0xE5) : wxColour(0x26, 0x2E, 0x30);
    }
    ++generation();
}

// Remplace une teinte de texte ou de fond d'origine (déjà passée en mode sombre si besoin) par celle de l'utilisateur.
// quoi : 0 = texte ou fond, 1 = fond seulement, 2 = texte seulement
inline wxColour user_colour_for(const wxColour& c, int quoi = 0)
{
    const UserColours& u = user_colours();
    if ((!u.has_text && !u.has_bg) || !c.IsOk() || c.Alpha() != wxALPHA_OPAQUE) return c;
    const unsigned long rgb = (unsigned long) (c.Red() << 16 | c.Green() << 8 | c.Blue());
    switch (rgb) {
    // fonds de fenêtre : clair, puis sombre
    case 0xFFFFFF: case 0xFEFFFF: case 0x2D2D31: case 0x242428:
        return u.has_bg && quoi != 2 ? u.bg : c;
    // fonds un peu plus foncés (bandeaux de titre, panneaux) : même teinte, à peine plus sombre
    case 0xF8F8F8: case 0xF4F4F4: case 0xF1F1F1: case 0xF0F0F0: case 0x36363C: case 0x36363B: case 0x36363D:
        return u.has_bg && quoi != 2 ? wxColour(mix_hex(u.bg.Red(), u.bg.Green(), u.bg.Blue(), 0, 0, 0, 0.04)) : c;
    // textes : clair, puis sombre
    case 0x363636: case 0x262E30: case 0x000000: case 0x323A3D: case 0x323A3C: case 0x303A3C:
    case 0xB2B3B5: case 0xEFEFF0: case 0xE5E5E4: case 0xE5E5E6: case 0xE5E5E5:
        return u.has_text && quoi != 1 ? u.text : c;
    default: return c;
    }
}

// Applique les couleurs du texte et du fond à une fenêtre et à tout ce qu'elle contient
// (pour les panneaux qui posent leurs couleurs eux-mêmes, sans passer par StateColor).
inline void recolour_tree(wxWindow* w)
{
    const UserColours& u = user_colours();
    if (w == nullptr || (!u.has_text && !u.has_bg)) return;
    const wxColour bg = user_colour_for(w->GetBackgroundColour(), 1);
    if (bg != w->GetBackgroundColour()) w->SetBackgroundColour(bg);
    // Texte : seulement s'il a été choisi exprès, ou pour un texte simple. Les boutons dessinés à la main
    // (bouton Découper…) prennent SetForegroundColour comme couleur de leur texte : on n'y touche pas.
    if (w->UseForegroundColour() || dynamic_cast<wxStaticText*>(w) != nullptr) {
        const wxColour fg = user_colour_for(w->GetForegroundColour(), 2);
        if (fg != w->GetForegroundColour()) w->SetForegroundColour(fg);
    }
    for (wxWindow* child : w->GetChildren())
        recolour_tree(child);
}

inline float        rf() { return palette().r / 255.f; }
inline float        gf() { return palette().g / 255.f; }
inline float        bf() { return palette().b / 255.f; }

} // namespace aptheme
