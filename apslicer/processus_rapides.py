"""Profils d'impression « Rapide » pour les imprimantes CoreXY d'APslicer (machines rigides et légères),
qui deviennent leur profil par défaut. Les vitesses restent en dessous de celles des profils officiels
des CoreXY rapides (par exemple Creality K1 Max : parois 200-300 mm/s, accélération 10 000 mm/s²) :
ici parois 120-180 mm/s et accélérations 2 500-5 000 mm/s². Le débit maximal du filament limite
toujours la vitesse réelle, donc l'extrusion reste juste même sur une machine plus lente.
usage : processus_rapides.py <resources/profiles>"""
import glob, json, os, sys

PROF = sys.argv[1]
VD = os.path.join(PROF, 'APslicer')

VITESSES = {
    'outer_wall_speed': 120, 'inner_wall_speed': 180, 'sparse_infill_speed': 200, 'internal_solid_infill_speed': 180,
    'top_surface_speed': 100, 'gap_infill_speed': 100, 'support_speed': 120, 'support_interface_speed': 60,
    'bridge_speed': 50, 'travel_speed': 300,
    'default_acceleration': 4000, 'outer_wall_acceleration': 2500, 'inner_wall_acceleration': 4000,
    'top_surface_acceleration': 2500, 'travel_acceleration': 5000,
}
COUCHES = [('0.16mm Optimal Rapide', '0.16'), ('0.20mm Standard Rapide', '0.2'), ('0.24mm Draft Rapide', '0.24')]
CONDITION = 'printer_structure == "corexy" and nozzle_diameter[0] == 0.4'


def champ(d, k, n=0):
    if k in d or n > 8: return d.get(k)
    p = d.get('inherits')
    f = os.path.join(VD, 'machine', (p or '') + '.json')
    return champ(json.load(open(f, encoding='utf-8')), k, n + 1) if p and os.path.exists(f) else None


# Couture « la plus proche » pour toutes les imprimantes (comme Creality Print) : elle reste modifiable dans les réglages
fc = os.path.join(VD, 'process', 'fdm_process_apslicer_common.json')
commun = json.load(open(fc, encoding='utf-8'))
if commun.get('seam_position') != 'nearest':
    commun['seam_position'] = 'nearest'
    json.dump(commun, open(fc, 'w', encoding='utf-8'), ensure_ascii=False, indent=4)
modele = commun
largeur = len(modele.get('outer_wall_speed', ['0']))  # même nombre de valeurs que le profil commun (variantes de buse)
for nom, couche in COUCHES:
    d = {'type': 'process', 'name': f'{nom} @APslicer', 'inherits': 'fdm_process_apslicer_common', 'from': 'system',
         'instantiation': 'true', 'layer_height': couche, 'initial_layer_print_height': '0.2',
         'compatible_printers': [], 'compatible_printers_condition': CONDITION}
    for k, v in VITESSES.items():
        d[k] = [str(v)] * largeur if isinstance(modele.get(k), list) else str(v)
    fp = os.path.join(VD, 'process', f'{nom} @APslicer.json')
    if os.path.exists(fp):  # garder l'identifiant déjà donné
        ancien = json.load(open(fp, encoding='utf-8'))
        if ancien.get('setting_id'): d['setting_id'] = ancien['setting_id']
    json.dump(d, open(fp, 'w', encoding='utf-8'), ensure_ascii=False, indent=4)

n = 0
for f in glob.glob(os.path.join(VD, 'machine', '*.json')):
    d = json.load(open(f, encoding='utf-8'))
    if d.get('instantiation') != 'true': continue
    noz = champ(d, 'nozzle_diameter') or ['0.4']
    if champ(d, 'printer_structure') == 'corexy' and str(noz[0]) in ('0.4', '0.40'):
        if d.get('default_print_profile') != '0.20mm Standard Rapide @APslicer':
            d['default_print_profile'] = '0.20mm Standard Rapide @APslicer'
            json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=4)
        n += 1
print('profils Rapide :', len(COUCHES), '; imprimantes CoreXY qui les ont par défaut :', n)
