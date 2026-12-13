"""APslicer : couture « la plus proche » (nearest) pour toutes les imprimantes de toutes les marques.
La couture alignée laisse une ligne bien visible ; la plus proche cache mieux la couture sur la plupart des pièces.
Chaque marque modifiée voit son numéro de version augmenter (sinon les ordinateurs déjà installés ne la recharge pas)."""
import json, os, re, sys

dest = sys.argv[1]
total = 0
for nom in sorted(os.listdir(dest)):
    dossier = os.path.join(dest, nom, 'process')
    if not os.path.isdir(dossier):
        continue
    change = 0
    for racine, _, fichiers in os.walk(dossier):
        for f in fichiers:
            if not f.endswith('.json'):
                continue
            p = os.path.join(racine, f)
            s = open(p, encoding='utf-8').read()
            n = re.sub(r'("seam_position"\s*:\s*)"aligned"', r'\1"nearest"', s)
            # réglage de base (sans parent) qui ne dit rien : la valeur par défaut serait « alignée »
            if '"seam_position"' not in n and '"inherits"' not in n and n.lstrip().startswith('{'):
                n = re.sub(r'\{\s*', '{\n    "seam_position": "nearest",\n    ', n, count=1)
            if n != s:
                open(p, 'w', encoding='utf-8', newline='').write(n)
                change += 1
    if change:
        vj = os.path.join(dest, nom + '.json')
        s = open(vj, encoding='utf-8').read()
        m = re.search(r'"version"\s*:\s*"(\d+)\.(\d+)\.(\d+)\.(\d+)"', s)
        if m:
            a, b, c, d = m.groups()
            s = s[:m.start()] + f'"version": "{a}.{b}.{c}.{int(d) + 1:0{len(d)}d}"' + s[m.end():]
            open(vj, 'w', encoding='utf-8', newline='').write(s)
        total += change
print(f'couture la plus proche : {total} réglage(s) modifié(s)')
