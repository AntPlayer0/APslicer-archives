"""Une seule écriture par marque de filament (eSun / eSUN, Sunlu / SUNLU…).
Windows ne fait pas la différence entre majuscules et minuscules : deux dossiers « eSun » et « eSUN »
y deviennent un seul, des fichiers s'écrasent et les profils ne se chargent plus. On garde l'écriture
d'OrcaSlicer (sinon celle du dossier qui a le plus de filaments), on y déplace les autres et on renomme marque, nom et parent.
Si le filament existe déjà sous ce nom, le doublon est retiré.
usage : marques_filaments.py <resources/profiles>   (puis update-index / generate-id / check)"""
import collections, glob, json, os, re, sys

LIB = os.path.join(sys.argv[1], 'OrcaFilamentLibrary', 'filament')
groupes = collections.defaultdict(list)
for d in os.listdir(LIB):
    if os.path.isdir(os.path.join(LIB, d)):
        groupes[d.lower()].append(d)

def charge(p):
    return json.load(open(p, encoding='utf-8-sig'))

deplaces = retires = 0
for noms in groupes.values():
    if len(noms) < 2: continue
    # l'écriture d'OrcaSlicer d'abord (ses fichiers n'ont pas la mention APslicer), sinon la plus utilisée
    def poids(d):
        fs = glob.glob(os.path.join(LIB, d, '*.json'))
        return (-sum('APslicer' not in open(f, encoding='utf-8-sig').read() for f in fs), -len(fs), d)
    noms.sort(key=poids)
    garde = noms[0]
    existants = {charge(p)['name'].lower() for p in glob.glob(os.path.join(LIB, garde, '*.json'))}
    for autre in noms[1:]:
        rx = re.compile(r'^' + re.escape(autre) + r'(?=\s)', re.I)
        fichiers = glob.glob(os.path.join(LIB, autre, '*.json'))
        # nouveaux noms d'abord, pour savoir quels couples (@base / @System) sont des doublons
        nouveau = {}
        for p in fichiers:
            n = charge(p)['name']
            nouveau[n] = rx.sub(garde, n)
        for p in fichiers:
            j = charge(p)
            nn = nouveau[j['name']]
            parent = j.get('inherits')
            if nn.lower() in existants:
                os.remove(p); retires += 1
                continue
            j['name'] = nn
            if parent in nouveau: j['inherits'] = nouveau[parent]
            if j.get('filament_vendor'): j['filament_vendor'] = [garde if v.lower() == garde.lower() else v for v in j['filament_vendor']]
            os.remove(p)
            json.dump(j, open(os.path.join(LIB, garde, nn + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=4)
            existants.add(nn.lower()); deplaces += 1
        if not os.listdir(os.path.join(LIB, autre)): os.rmdir(os.path.join(LIB, autre))

# même nom à la casse près dans un dossier (« Support for PLA » / « Support For PLA ») : on garde celui d'OrcaSlicer
remplace = {}
for d in os.listdir(LIB):
    dd = os.path.join(LIB, d)
    if not os.path.isdir(dd): continue
    par_nom = collections.defaultdict(list)
    for p in glob.glob(os.path.join(dd, '*.json')):
        par_nom[charge(p)['name'].lower()].append(p)
    for chemins in par_nom.values():
        if len(chemins) < 2: continue
        chemins.sort(key=lambda p: ('APslicer' in open(p, encoding='utf-8-sig').read(), p))
        garde_nom = charge(chemins[0])['name']
        for p in chemins[1:]:
            remplace[charge(p)['name']] = garde_nom
            os.remove(p); retires += 1
if remplace:
    for p in glob.glob(os.path.join(LIB, '*', '*.json')):
        j = charge(p)
        if j.get('inherits') in remplace:
            j['inherits'] = remplace[j['inherits']]
            json.dump(j, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=4)

# un @System dont le @base a été retiré : on le rattache au @base qui existe sous le bon nom, sinon on le retire
noms_ok = {charge(p)['name'] for p in glob.glob(os.path.join(LIB, '*', '*.json'))}
for p in glob.glob(os.path.join(LIB, '*', '*.json')):
    j = charge(p); par = j.get('inherits')
    if par and par.endswith('@base') and par not in noms_ok:
        os.remove(p); retires += 1
print('marques de filaments : %d fichiers déplacés, %d doublons retirés' % (deplaces, retires))
