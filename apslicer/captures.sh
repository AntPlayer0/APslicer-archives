#!/usr/bin/env bash
# Vraies captures d'écran d'APslicer (Linux, écran virtuel Xvfb), pour montrer l'interface.
# Usage : captures.sh <AppRun> <dossier de sortie>
set -u
BIN="$1"; OUT="$2"; mkdir -p "$OUT"
M="python3 tools/mcp/orca_mcp.py"
D="$RUNNER_TEMP/datadir"; mkdir -p "$D"
BENCHY="$PWD/resources/handy_models/3DBenchy.drc"
shot() { $M screenshot "$OUT/$1.png" --target "${2:-main}" || echo "capture $1 ratée"; }

T0=$(date +%s)
$M launch --xvfb --bin "$BIN" --datadir "$D" -- || { cat "$D/mcp-launch.log" | tail -50; exit 1; }
echo "démarrage : $(( $(date +%s) - T0 )) s" > "$OUT/demarrage.txt"
$M call window_set '{"width":1600,"height":950}' || true
$M call app_wait '{"for":"idle"}' || true
shot 01_preparer_vide
$M tools > "$OUT/outils.txt" || true
$M call project_import "{\"paths\":[\"$BENCHY\"]}" --wait || true
$M call app_wait '{"for":"idle"}' || true
shot 02_preparer_benchy

# Chaque mode et chaque catégorie de réglages (vrais écrans du logiciel)
for mode in simple advanced expert; do
    $M call settings_set_mode "{\"mode\":\"$mode\"}" > /dev/null 2>&1 || true
    sleep 2; shot "10_mode_$mode"
done
$M call settings_set_mode '{"mode":"advanced"}' > /dev/null 2>&1 || true
$M call widget_list '{"target":"main","query":"▾","include_imgui":false,"include_web":false}' > "$OUT/menus.txt" 2>&1 || true
i=20
for cat in Infill Support Speed Advanced "Output options"; do
    ref=$(python3 - "$OUT/menus.txt" <<'PY'
import re, sys
for line in open(sys.argv[1], encoding='utf-8', errors='ignore'):
    if '▾' in line and 'Simple' not in line and 'Advanced' not in line and 'Expert' not in line:
        m = re.search(r'\b(ref|@)[=: ]*"?([A-Za-z0-9_:#.-]+)', line) or re.search(r'\[([A-Za-z0-9_:#.-]+)\]', line)
        if m:
            print(m.group(m.lastindex)); break
PY
)
    [ -n "$ref" ] || { echo "menu des catégories introuvable"; break; }
    $M call widget_click "{\"target\":\"$ref\",\"popup_item\":\"$cat\"}" > "$OUT/clic_$cat.json" 2>&1 || true
    sleep 2; shot "${i}_categorie_$cat"; i=$((i+1))
    $M call widget_list '{"target":"main","query":"▾","include_imgui":false,"include_web":false}' > "$OUT/menus.txt" 2>&1 || true
done

# Les pages façon PrusaSlicer : onglets du haut
for t in apslicer_print_settings:30_page_reglages_impression apslicer_filament:31_page_filaments apslicer_printer:32_page_imprimantes apslicer_models:33_page_modeles; do
    $M call view_set "{\"tab\":\"${t%%:*}\"}" > "$OUT/onglet_${t##*:}.json" 2>&1 || true
    sleep 3; shot "${t##*:}"
done
$M call view_set '{"tab":"prepare"}' > /dev/null 2>&1 || true

# Fenêtre de connexion de l'imprimante (Wi-Fi / câble)
$M call widget_list '{"target":"main","include_imgui":false,"include_web":false}' > "$OUT/arbre.txt" 2>&1 || true
ref=$(python3 - "$OUT/arbre.txt" <<'PY'
import re, sys
for line in open(sys.argv[1], encoding='utf-8', errors='ignore'):
    if re.search(r'button "(Connection|Connexion)"', line):
        m = re.search(r'\b(?:ref|@)[=: ]*"?([A-Za-z0-9_:#.-]+)', line) or re.search(r'\[([A-Za-z0-9_:#.-]+)\]', line)
        if m: print(m.group(1)); break
PY
)
if [ -n "$ref" ]; then
    $M call widget_click "{\"target\":\"$ref\"}" > "$OUT/clic_connexion.json" 2>&1 || true
    sleep 3; shot 05_connexion dialog
    $M call keyboard_press '{"keys":"Escape"}' > /dev/null 2>&1 || true
fi


# Fenêtre « Mon imprimante est modifiée »
ref=$(grep -E 'button "My printer is modified"' "$OUT/arbre.txt" | grep -oE '\[w[0-9]+\]' | head -1 | tr -d '[]')
if [ -n "$ref" ]; then
    $M call widget_click "{\"target\":\"$ref\"}" > /dev/null 2>&1 || true
    sleep 3; shot 09_imprimante_modifiee dialog
    $M call keyboard_press '{"keys":"Escape"}' > /dev/null 2>&1 || true
fi

# Assistant de démarrage : choix de l'imprimante par marque
ref=$(grep -oE '\[m[0-9]+\] menu_item "Setup Wizard"' "$OUT/arbre.txt" | grep -oE 'm[0-9]+' | head -1)
if [ -n "$ref" ]; then
    $M call widget_click "{\"target\":\"$ref\"}" > "$OUT/clic_assistant.json" 2>&1 || true
    sleep 8; shot 06_assistant_1 dialog
    for etape in 2 3 4 5 6; do
        $M call widget_list '{"target":"dialog","include_imgui":false,"include_web":true}' > "$OUT/assistant_$etape.txt" 2>&1 || true
        r=$(grep -iE '"(Next|Suivant)"' "$OUT/assistant_$etape.txt" | grep -oE '\[[a-z]*[0-9]+\]' | head -1 | tr -d '[]')
        [ -n "$r" ] || break
        $M call widget_click "{\"target\":\"$r\"}" > /dev/null 2>&1 || true
        sleep 4; shot "06_assistant_$etape" dialog
    done
    $M call keyboard_press '{"keys":"Escape"}' > /dev/null 2>&1 || true
    $M call dialog_answer '{"answer":"close"}' > /dev/null 2>&1 || true
    sleep 2
fi
$M call preferences_set '{"values":{"apslicer_accent":"#7C3AED","apslicer_text_color":"#1E3A8A","apslicer_bg_color":"#FFF4E0"}}' > "$OUT/couleur.json" 2>&1 || true
$M call window_open '{"window":"preferences"}' || true
sleep 3; shot 03_preferences dialog
$M call preferences_get > "$OUT/preferences.json" || true
$M call window_list > "$OUT/fenetres.json" || true
$M stop || true

# 2e lancement : la couleur violette, le texte bleu foncé et le fond crème choisis doivent s'appliquer
$M launch --xvfb --bin "$BIN" --datadir "$D" -- || exit 0
$M call window_set '{"width":1600,"height":950}' || true
$M call project_import "{\"paths\":[\"$BENCHY\"]}" --wait || true
$M call app_wait '{"for":"idle"}' || true
shot 04_couleur_violette
$M stop || true

# 3e et 4e lancements : imprimantes APslicer avec leur plateau (vrai plateau de Cura, puis plateau à la forme de la machine)
n=7
for imp in "3DTech Semi-Professional@0.4" "Anet A8@0.4"; do
    Dn="$RUNNER_TEMP/datadir$n"; mkdir -p "$Dn"
    $M launch --xvfb --bin "$BIN" --datadir "$Dn" --vendor APslicer --printer "$imp" -- > "$OUT/lancement_$n.txt" 2>&1 && {
        $M call window_set '{"width":1600,"height":950}' || true
        $M call app_wait '{"for":"idle"}' || true
        $M call view_set '{"tab":"prepare"}' > /dev/null 2>&1 || true
        sleep 4; shot "0${n}_plateau"
        $M stop || true
    }
    n=$((n+1))
done
ls -la "$OUT"
