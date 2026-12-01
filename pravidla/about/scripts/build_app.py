import json, re, os

d = json.load(open('build/processed.json', encoding='utf-8'))
en, cz, gmap = d['en'], d['cz'], d['gmap']


CATS = [
    # id, rule with offences, rule with general regulation, consequence sign, key points
    ('vh',   '503', '502', '802', ['502.3', '502.4']),
    ('roz',  '505', '504', '803', ['504.1', '504.2', '504.3']),
    ('vu',   '507', '506', '803', ['506.1', '506.2', '506.3']),
    ('ts',   '510', '508', '805', ['508.2', '508.3']),
    ('m2',   '605', '604', '807', ['603.1', '603.2', '604.1', '603.6']),
    ('v4',   '607', '606', '807', ['606.1']),
    ('o10',  '610', '609', '807', ['609.1', '609.2', '608.2']),
    ('tt',   '612', '611', '808', ['611.1', '611.2']),
    ('tdku', '614', '613', '808', ['613.1', '613.2']),
    ('nb',   '703', None,  '810', []),
    ('br',   '702', '701', '809', []),
]
SUM = {
 'vh':  ('Na nejbližším bodě pro vhazování podle polohy míče; ostatní hráči 3 m od míče.', 'At the nearest face-off dot according to where the ball was; other players 3 m from the ball.'),
 'roz': ('Provádí družstvo, které se neprovinilo, 1,5 m od mantinelu; soupeř 3 m od míče.', 'Taken by the non-offending team 1.5 m from the board; opponents 3 m from the ball.'),
 'vu':  ('V místě přestupku, nikdy za prodlouženou brankovou čarou ani blíž než 3,5 m od malého brankoviště; soupeř 3 m.', 'Where the offence occurred, never behind the extended goal line or closer than 3.5 m to the goalkeeper area; opponents 3 m.'),
 'ts':  ('Z pomyslného bodu 5 m od středové čáry; ostatní hráči v prostorech pro střídání.', 'From an imaginary spot 5 m from the centre line; all other players in their substitution zones.'),
 'm2':  ('Jedno vyloučení na 2 min; hráč nesmí být nahrazen; branka soupeře trest zpravidla ruší.', 'One 2-minute bench penalty; the player is not replaced; an opposing goal usually terminates it.'),
 'v4':  ('Dvě navazující vyloučení (2 + 2 min), odslouží je hráč, který přestupek spáchal.', 'Two consecutive bench penalties (2 + 2 min) served by the offender.'),
 'o10': ('Jen ve spojení s menším trestem; postihuje jen hráče, branka jej neruší.', 'Only together with a minor bench penalty; affects only the player; a goal does not terminate it.'),
 'tt':  ('Jen s větším trestem; konec v utkání, bez dalších následků.', 'Only together with a major bench penalty; suspension for the rest of the match, no further punishment.'),
 'tdku':('Jen s větším trestem; zbytek utkání, následující utkání soutěže a případný další trest.', 'Only together with a major bench penalty; rest of the match, the following match in the competition and possible further punishment.'),
 'nb':  ('Branka se neuzná; podle příčiny volný úder, vyloučení nebo vhazování.', 'The goal is disallowed; play resumes according to the cause.'),
 'br':  ('Branka se uzná a potvrdí vhazováním na středovém bodě.', 'The goal is allowed and confirmed with a face-off at the centre spot.'),
}

def idx(doc):
    R, P = {}, {}
    for c in doc['chapters']:
        for r in c['rules']:
            R[r['n']] = (c, r)
            for p in r['points']:
                P[p['n']] = p
    return R, P
ER, EP = idx(en)
CR, CP = idx(cz)

def strip_sig(t):
    return re.sub(r'\s*\(\s*\d{3}(?:\s*,\s*\d{3})*\s*\)\s*$', '', t)
def sigs(texts):
    out = []
    for t in texts:
        for g in re.findall(r'\((\d{3}(?:\s*,\s*\d{3})*)\)', t):
            out += [x.strip() for x in g.split(',')]
    return out

catOf = {c[1]: c[0] for c in CATS}
chapters = []
for c in en['chapters']:
    cc = [x for x in cz['chapters'] if x['n'] == c['n']][0]
    chapters.append({'n': c['n'], 'en': c['title'].capitalize() if c['title'].isupper() else c['title'], 'cz': cc['title'].capitalize()})

rules, points = [], []
for c in en['chapters']:
    if c['n'] > 7: continue
    for r in c['rules']:
        cr = CR[r['n']][1]
        rules.append({'n': r['n'], 'ch': c['n'], 'en': r['title'], 'cz': cr['title'], 'note': cr.get('note', '')})
        order = [p['n'] for p in r['points']] + [p['n'] for p in cr['points'] if p['n'] not in EP]
        for n in order:
            p, q = EP.get(n), CP.get(n)
            s = sorted(set(sigs(q['rule'] if q else p['rule'])))
            if n == '605.2': s = ['908']
            points.append({
                'n': n, 'r': r['n'], 'ch': c['n'], 'cat': catOf.get(r['n'], ''),
                'sig': s,
                'et': p['rule'] if p else [], 'ei': p['interp'] if p else [],
                'ct': q['rule'] if q else [], 'ci': q['interp'] if q else [],
                'nt': q['notes'] if q else [],
            })

cats = []
for cid, off, gen, sg, keys in CATS:
    t_en = ER[gen][1]['title'] if gen else ER[off][1]['title']
    t_cz = CR[gen][1]['title'] if gen else CR[off][1]['title']
    t_en = re.sub(r'\s*\(\d{3}\)$', '', t_en); t_cz = re.sub(r'\s*\(\d{3}\)$', '', t_cz)
    if cid == 'nb': t_en, t_cz = 'Incorrectly scored goal', 'Nesprávně vstřelená branka'
    if cid == 'br': t_en, t_cz = 'Correctly scored goal', 'Správně vstřelená branka'
    cats.append({'id': cid, 'off': off, 'gen': gen, 'sig': sg, 'en': t_en, 'cz': t_cz,
                 'ren': ER[off][1]['title'], 'rcz': CR[off][1]['title'],
                 'sen': SUM[cid][1], 'scz': SUM[cid][0],
                 'keys': [{'n': k, 'en': strip_sig(' '.join(EP[k]['rule'])), 'cz': strip_sig(' '.join(CP[k]['rule']))} for k in keys]})

signals = []
for chn in (8, 9):
    ce = [x for x in en['chapters'] if x['n'] == chn][0]
    for r in ce['rules']:
        cr = CR[r['n']][1]
        if chn == 9:
            refs = [p['n'] for p in points if r['n'] in p['sig']]
        else:
            refs = [x['n'] for x in rules if f"({r['n']})" in x['en']]
        signals.append({'n': r['n'], 'en': r['title'], 'cz': cr['title'], 'gen': ' '.join(r['intro']), 'gcz': ' '.join(cr['intro']), 'refs': refs})

czg = {g['term']: g for g in cz['glossary']}
glossary = []
for g in sorted(en['glossary'], key=lambda g: g['term'].lower()):
    t = gmap[g['term']]
    glossary.append({'en': g['term'], 'cz': t or '—', 'den': g['def'], 'dcz': czg[t]['def'] if t else ['České znění nemá samostatné heslo; odpovídá pojmu Zapisovatelský stolek.'], 'note': czg[t].get('note', '') if t else ''})

diffs = []
for p in points:
    for t in p['nt']:
        diffs.append({'n': p['n'], 't': t})
for r in rules:
    if r['note']:
        diffs.append({'n': r['n'], 't': r['note']})
diffs.append({'n': 'Slovník', 't': 'Heslo Středový bod: ' + glossary[[g['cz'] for g in glossary].index('Středový bod')]['note']})
def key(x):
    m = re.match(r'(\d+)\.?(\d*)', x['n'])
    return (int(m.group(1)), int(m.group(2) or 0)) if m else (0, 0)
diffs.sort(key=key)

out = {'chapters': chapters, 'rules': rules, 'points': points, 'cats': cats, 'signals': signals, 'glossary': glossary}
json.dump(out, open('rules.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(len(points), len(rules), len(signals), len(glossary), len(diffs), os.path.getsize('rules.json'))
from collections import Counter
print(Counter(p['cat'] for p in points))
print([(s['n'], len(s['refs'])) for s in signals])
for x in diffs: print(x)
