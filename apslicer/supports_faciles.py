"""APslicer : des supports qui tiennent bien la pièce et s'enlèvent facilement, pour toutes les marques.
Ce sont les supports réglés et validés par Antho sur sa Creality K1 Max (pont de 44 mm + débord, 07/12/2026) :
arbres organiques posés seulement sur le plateau, angle 40°, 0,8 mm d'écart sur les côtés, 0,2 mm dessus et
dessous, 2 couches d'interface espacées de 0,4 mm, branches de 4 mm qui s'élargissent vers le bas, pointes de
1,2 mm, 2 parois. Seule la forme des supports change : les vitesses restent celles de chaque imprimante.
Les supports restent désactivés par défaut (chacun les active quand la pièce en a besoin).
Quand la couche est plus épaisse que 0,2 mm (grosses buses), l'écart dessus/dessous prend l'épaisseur de la
couche, sinon le support se collerait à la pièce.
Chaque marque modifiée voit son numéro de version augmenter (sinon les ordinateurs déjà installés ne la
rechargent pas).
usage : supports_faciles.py <resources/profiles>"""
import json, os, re, sys

FORME = {
    'support_type': 'tree(auto)',
    'support_style': 'organic',
    'support_on_build_plate_only': '1',
    'support_remove_small_overhang': '1',
    'support_threshold_angle': '40',
    'support_object_xy_distance': '0.8',
    'support_top_z_distance': '0.2',
    'support_bottom_z_distance': '0.2',
    'support_interface_top_layers': '2',
    'support_interface_spacing': '0.4',
    'tree_support_branch_diameter_organic': '4',
    'tree_support_tip_diameter': '1.2',
    'tree_support_branch_angle_organic': '40',
    'tree_support_branch_diameter_angle': '8',
    'tree_support_wall_count': '2',
    'tree_support_auto_brim': '0',
}
ECART = ('support_top_z_distance', 'support_bottom_z_distance')

dest = sys.argv[1]
total = 0
for marque in sorted(os.listdir(dest)):
    dossier = os.path.join(dest, marque, 'process')
    if not os.path.isdir(dossier):
        continue
    fichiers = {}
    for racine, _, noms in os.walk(dossier):
        for f in noms:
            if f.endswith('.json'):
                p = os.path.join(racine, f)
                try:
                    fichiers[p] = json.load(open(p, encoding='utf-8'))
                except Exception:
                    pass
    par_nom = {d.get('name'): d for d in fichiers.values() if d.get('name')}

    def valeur(d, cle, n=0):
        while d is not None and n < 12:
            if cle in d:
                return d[cle]
            d = par_nom.get(d.get('inherits'))
            n += 1
        return None

    change = 0
    for p, d in fichiers.items():
        avant = json.dumps(d, sort_keys=True)
        racine = not d.get('inherits') or d.get('inherits') not in par_nom
        for cle, v in FORME.items():
            if cle in d or racine:
                d[cle] = v
        # couche épaisse : l'écart ne peut pas être plus petit que la couche
        if d.get('instantiation') == 'true':
            try:
                lh = float(valeur(d, 'layer_height') or 0)
            except (TypeError, ValueError):
                lh = 0
            if lh > 0.2:
                for cle in ECART:
                    d[cle] = f'{round(lh, 2):g}'
        if json.dumps(d, sort_keys=True) != avant:
            json.dump(d, open(p, 'w', encoding='utf-8', newline=''), ensure_ascii=False, indent=4)
            change += 1
    if change:
        vj = os.path.join(dest, marque + '.json')
        if os.path.exists(vj):
            s = open(vj, encoding='utf-8').read()
            m = re.search(r'"version"\s*:\s*"(\d+)\.(\d+)\.(\d+)\.(\d+)"', s)
            if m:
                a, b, c, n = m.groups()
                s = s[:m.start()] + f'"version": "{a}.{b}.{c}.{int(n) + 1:0{len(n)}d}"' + s[m.end():]
                open(vj, 'w', encoding='utf-8', newline='').write(s)
        total += change
print(f'supports faciles à enlever : {total} réglage(s) modifié(s)')
