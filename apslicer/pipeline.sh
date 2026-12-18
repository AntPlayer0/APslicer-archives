#!/bin/bash
# APslicer : sources -> liste -> profils -> vérification officielle OrcaSlicer -> copie dans <profiles>.
# usage : pipeline.sh <dossier resources/profiles à compléter> [--sans-telechargement]
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
DEST="$(cd "$1" && pwd)"
export ANT_SRC="${ANT_SRC:-$HERE/_sources}"
export ANT_WORK="$HERE"
[ "${2:-}" = "--sans-telechargement" ] || bash "$HERE/recuperer_sources.sh"
O="$ANT_SRC/orca"
# 1) clés et variables connues d'OrcaSlicer (pour vérifier les G-codes)
grep -ohE 'this->add\("[a-z0-9_]+"|add_nullable\("[a-z0-9_]+"' "$O/src/libslic3r/PrintConfig.cpp" | grep -oE '"[a-z0-9_]+"' | tr -d '"' | sort -u > "$HERE/orca_keys.txt"
{ grep -ohE 'new_def\("[a-z0-9_]+"' "$O/src/libslic3r/PrintConfig.cpp"
  grep -ohE '\.set\("[a-z0-9_]+"|set_key_value\("[a-z0-9_]+"|\("[a-z0-9_]+", new ConfigOption' "$O"/src/libslic3r/GCode.cpp "$O"/src/libslic3r/Print.cpp "$O"/src/libslic3r/GCode/*.cpp 2>/dev/null
} | grep -oE '"[a-z0-9_]+"' | tr -d '"' | sort -u > "$HERE/orca_ph.txt"
python3 "$HERE/orca_options.py" "$O" "$HERE/orca_options.json"
# 2) liste des imprimantes + profils APslicer
cd "$HERE"
python3 extract.py && python3 merge.py && python3 build_tree.py
# 3) arbre de test = profils d'origine d'OrcaSlicer + APslicer + filaments
T="$HERE/tt/profiles"; rm -rf "$HERE/tt"; mkdir -p "$HERE/tt"; cp -r "$O/resources/profiles" "$T"
cp -r "$HERE/v2/tree/"* "$T/"
python3 build_filaments.py "$T"
TOOL="python3 $O/scripts/orca_profile_tool.py"
python3 "$HERE/processus_rapides.py" "$T"
[ -d "$ANT_SRC/spoolmandb" ] && python3 "$HERE/filaments_spoolman.py" "$T" "$ANT_SRC/spoolmandb"
# une seule écriture par marque (Windows confond eSun et eSUN)
python3 "$HERE/marques_filaments.py" "$T"
for c in normalize update-index generate-id fix-variant; do $TOOL $c --vendor APslicer --vendor OrcaFilamentLibrary --profiles "$T" > "$HERE/outil_$c.log" 2>&1 || true; done
$TOOL check --vendor APslicer --vendor OrcaFilamentLibrary --profiles "$T" > "$HERE/verification.log" 2>&1 || true
tail -4 "$HERE/verification.log"
grep -q "Files with errors   : 0" "$HERE/verification.log" || { echo "ERREUR : la vérification OrcaSlicer a trouvé des erreurs (voir verification.log)"; exit 1; }
# 4) ZIP à importer + catalogue
python3 build_zips.py "$T" "$HERE/v2/zips"
python3 build_catalogue.py "$HERE/catalogue" "$(date +%d/%m/%Y)"
# 5) copie dans le dépôt
rm -rf "$DEST/APslicer" "$DEST/OrcaFilamentLibrary"
cp -r "$T/APslicer" "$T/APslicer.json" "$T/OrcaFilamentLibrary" "$T/OrcaFilamentLibrary.json" "$DEST/"
# 6) une image pour chaque imprimante (photos rassemblées, sinon illustration originale) + vérification
python3 "$HERE/garde_fous.py" "$DEST"
[ -d "$ANT_SRC/cura_meshes" ] && python3 "$HERE/plateaux_cura.py" "$DEST" "$ANT_SRC/cura/resources/definitions" "$ANT_SRC/cura_meshes/resources/meshes" "$HERE/printers_raw.json"
python3 "$HERE/plateaux_generiques.py" "$DEST"
python3 "$HERE/couture_proche.py" "$DEST"   # couture la plus proche pour toutes les marques
python3 "$HERE/supports_faciles.py" "$DEST"  # supports arbres faciles à enlever (réglages validés par Antho) pour toutes les marques
python3 "$HERE/illustrations.py" "$DEST"
python3 "$HERE/verifier_imprimantes.py" "$DEST" "$HERE/printers_raw.json" "$HERE/rapport_verification.json"
echo "APslicer : profils copiés dans $DEST"
