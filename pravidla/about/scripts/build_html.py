import json, re, html

d = json.load(open('build/data.json', encoding='utf-8'))
en, cz = d['en'], d['cz']

def esc(t):
    t = html.escape(t, quote=False)
    t = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t)
    return t

# ---------- source fixes / corrections (kap. 12) ----------
for c in en['chapters']:
    for r in c['rules']:
        r['title'] = re.sub(r'\s+\d{1,2}$', '', r['title'])
        if r['n'] == '607' and r['title'].endswith('(901)'):
            r['title'] = r['title'][:-6].strip()
            r['points'][0]['rule'][-1] += ' (901)'
        for p in r['points']:
            p['rule'] = [t.replace('uses 66 a ', 'uses a ') for t in p['rule']]

KAP12 = 'Znění upraveno podle kap. 12 Opravy pravidel (22. 6. 2026).'
for g in cz['glossary']:
    if g['term'] == 'Středový bod':
        g['def'] = [g['def'][0] + ' Dále se z tohoto bodu začíná provádění trestného střílení.']
        g['note'] = KAP12
CZNOTES = {
    '301.2': 'První věta je v českém PDF vysázena jako výklad; v IFF znění je tato věta výkladem k 301.1. Pravidlem 301.2 je v obou zněních max. šest hráčů na hřišti.',
    '605.1': 'Signály: IFF uvádí (910), české znění (901, 910).',
    '605.2': 'Signály: IFF uvádí (908) – držení; české znění (910) je zřejmě tisková chyba.',
    '605.3': 'Signály: IFF uvádí (904, 913) – zřejmě tisková chyba v IFF; věcně odpovídá české (902, 911) – vysoká florbalka, vysoký kop.',
    '614.8': 'Signál: IFF uvádí (923), české znění signál neuvádí.',
    '614.10': 'Signál (923) uvádí jen české znění; IFF bez signálu.',
    '605.27': 'Pouze v českém znění – v IFF Rules 2026 tento bod není. V soutěžích ČF platí.',
}
for c in cz['chapters']:
    for r in c['rules']:
        for p in r['points']:
            if p['notes']:
                p['notes'] = [KAP12]
            if p['n'] == '401.3':
                p['interp'][0] = re.sub(r'^Trika jsou očíslována.*?číslicemi\.',
                    'Trika jsou očíslována různými celými čísly, jasně viditelnými arabskými číslicemi umístěnými uprostřed na zádech a na hrudi.',
                    p['interp'][0])
            if p['n'] in CZNOTES:
                p['notes'].append(CZNOTES[p['n']])
        if r['n'] == '613' and '(809)' in r['title']:
            r['note'] = 'Nadpis v českém znění uvádí signál 809 (= branka); správně 808 – vyloučení do konce utkání (shodně s IFF).'
        for i, t in enumerate(r['intro']):
            r['intro'][i] = t[:1].upper() + t[1:]

# ---------- CZ typography: no single-letter preposition at line end ----------
NB = re.compile(r'(?<![\w\u00a0])([vkszouaiVKSZOUAI]) ')
def nb(x):
    if isinstance(x, str): return NB.sub(lambda m: m.group(1) + '\u00a0', x)
    if isinstance(x, list): return [nb(i) for i in x]
    if isinstance(x, dict): return {k: (v if k in ('n', 'term') else nb(v)) for k, v in x.items()}
    return x
cz['chapters'] = nb(cz['chapters']); cz['front'] = nb(cz['front'])
cz['glossary'] = [dict(nb(g), term=g['term']) for g in cz['glossary']]

# ---------- glossary pairing EN -> CZ ----------
GMAP = {
 'Advantage':'Výhoda','Administrating authority':'Řídící orgán','Attacking team':'Útočící družstvo',
 'Bench penalty':'Vyloučení na trestnou lavici','Board':'Mantinel','Brutal':'Brutální','Careless':'Neopatrný',
 'Centre line':'Středová čára','Centre spot':'Středový bod','Delayed penalty':'Odložené vyloučení',
 'Delayed penalty shot':'Odložené trestné střílení','Defending team':'Bránící družstvo','Face-off':'Vhazování',
 'Face-off dot':'Bod pro vhazování','Field player':'Hráč v poli','Fixed situation':'Standardní situace',
 'Free-hit':'Volný úder','Goal crease':'Velké brankoviště','Goalkeeper':'Brankář','Goalkeeper area':'Malé brankoviště',
 'Goal line':'Branková čára','Goal cage':'Brána','Hit-in':'Rozehrání','Intentional':'Úmyslný',
 'International Floorball Federation (IFF)':'Mezinárodní florbalová federace (IFF)',
 'Imaginary extended goal line':'Prodloužená branková čára','Lying play':'Hra vleže','Major bench penalty':'Větší trest',
 'Match penalty':'Vyloučení do konce utkání','Match record':'Zápis o utkání','Match secretariat':'Zapisovatelský stolek',
 'Minor bench penalty':'Menší trest','National Association':'Národní asociace','Non-offending team':'Družstvo, které se neprovinilo',
 'Offence':'Přestupek','Offending team':'Družstvo, které se provinilo','Official':'Funkcionář','Overtime':'Prodloužení',
 'Penalise':'Potrestání','Penalty bench':'Trestná lavice','Penalty shot':'Trestné střílení','Play':'Hraní',
 'Personal penalty':'Osobní trest','Reckless':'Bezohledný','Referee':'Rozhodčí','Rink':'Hřiště','Secretariat':None,
 'Stick':'Florbalka','Substitution':'Střídání','Substitution zone':'Prostor pro střídání','Team captain':'Kapitán družstva',
 'Team staff':'Realizační tým','Time out':'Time-out','Unintentional':'Neúmyslný','Violent':'Násilný',
}
czg = {g['term']: g for g in cz['glossary']}
assert set(v for v in GMAP.values() if v) == set(czg), set(czg) ^ set(v for v in GMAP.values() if v)
for g in en['glossary']:
    assert g['term'] in GMAP, g['term']

# ---------- HTML ----------
H = []
a = H.append

def cz_index():
    idx = {}
    for c in cz['chapters']:
        idx['ch' + str(c['n'])] = c
        for r in c['rules']:
            idx[r['n']] = r
            for p in r['points']:
                idx[p['n']] = p
    return idx
CZ = cz_index()

def block(lang, rule_texts, interp, notes=()):
    out = [f'<div class="blk {lang}"><span class="lab">{lang.upper()}</span>']
    for t in rule_texts:
        out.append(f'<p class="r">{esc(t)}</p>')
    for t in interp:
        out.append(f'<p class="i">{esc(t)}</p>')
    for t in notes:
        out.append(f'<p class="note">Pozn.: {esc(t)}</p>')
    out.append('</div>')
    return ''.join(out)

# title page
a('<section class="title">')
a('<div class="t1">Floorball Rules 2026<br><span>Pravidla florbalu 2026</span></div>')
a('<div class="t2">Anglicko-český výukový přehled pravidel a jejich výkladu</div>')
a('<div class="t3">English–Czech study guide: Rules and Interpretations</div>')
a('<div class="src"><p><b>Zdroje</b></p>'
  '<p>EN – IFF <i>Rules of the Game 2026. Rules and Interpretations</i>, valid from 1st July 2026 (© International Floorball Federation).</p>'
  '<p>CZ – <i>Pravidla florbalu a jejich výklad, edice 2026</i>, Český florbal, platná od 1. 7. 2026, včetně kap. 12 Opravy pravidel (22. 6. 2026).</p></div>')
a('<div class="howto"><p><b>Jak číst tento přehled</b></p>'
  '<p>Pořadí kapitol, pravidel a bodů odpovídá IFF Rules of the Game. U každého bodu je nejprve úplné anglické znění (<b>EN</b>), pod ním české znění (<b>CZ</b>, odsazeno se svislou linkou).</p>'
  '<p><b>Tučně</b> = znění pravidla (Rule) &nbsp;·&nbsp; obyčejné písmo = výklad (Interpretation / výklad).</p>'
  '<p>Čísla v závorkách na konci bodu, např. (912), jsou signály rozhodčích – viz kap. 8 a 9. Rozhoduje české znění; na odchylky mezi zněními upozorňují krátké poznámky.</p>'
  '<p>Vynechány jsou: obrazový nákres hřiště (kap. 10), dodatky ČFFV (kap. 11 – jen florbal vozíčkářů) a obrázky signálů. Opravy z kap. 12 jsou zapracovány přímo do textu.</p></div>')
a('<p class="stamp">Výukový materiál · Český florbal · prosinec 2026</p>')
a('</section>')

# contents
a('<section class="toc"><h1 class="plain">Contents · Obsah</h1><table>')
a('<tr><td class="tn"></td><td><a href="#vocab">Key terminology · Klíčová terminologie EN → CZ</a></td></tr>')
a('<tr><td class="tn"></td><td><a href="#preface">Preface · Předmluva</a></td></tr>')
a('<tr><td class="tn"></td><td><a href="#conditions">Conditions of the game · Podmínky hry</a></td></tr>')
a('<tr><td class="tn"></td><td><a href="#glossary">Glossary · Slovník pojmů</a></td></tr>')
for c in en['chapters']:
    cc = CZ['ch' + str(c['n'])]
    a(f'<tr class="tc"><td class="tn">{c["n"]}</td><td><a href="#ch{c["n"]}">{esc(c["title"].title() if c["title"].isupper() else c["title"])}</a> <span class="cz">· {esc(cc["title"].capitalize())}</span></td></tr>')
    if c['n'] <= 7:
        rr = ' · '.join(f'<a href="#r{r["n"]}">{r["n"]}</a>&nbsp;{esc(r["title"])}' for r in c['rules'])
        a(f'<tr><td></td><td class="tr">{rr}</td></tr>')
a('</table></section>')

# key terminology table
a('<section id="vocab"><h1 class="plain">Key terminology · Klíčová terminologie EN → CZ</h1>')
a('<p class="lead">Pojmy ze Slovníku pojmů (Glossary) v abecedním pořadí anglického znění. Plné definice jsou v oddílu Glossary · Slovník pojmů.</p>')
a('<table class="voc">')
rows = []
for g in sorted(en['glossary'], key=lambda g: g['term'].lower()):
    rows.append((g['term'], GMAP[g['term']] or '(zapisovatelský stolek – samostatné heslo v CZ chybí)'))
half = (len(rows) + 1) // 2
for i in range(half):
    l = rows[i]; r = rows[i + half] if i + half < len(rows) else ('', '')
    a(f'<tr><td class="e">{esc(l[0])}</td><td class="c">{esc(l[1])}</td><td class="gap"></td><td class="e">{esc(r[0])}</td><td class="c">{esc(r[1])}</td></tr>')
a('</table>')
a('<h3 class="sub">Consequence signs · Signály – následky</h3><table class="voc">')
def sign_rows(n):
    ce = [x for x in en['chapters'] if x['n'] == n][0]
    return [(r['n'], r['title'], CZ[r['n']]['title']) for r in ce['rules']]
for s in sign_rows(8):
    a(f'<tr><td class="sn">{s[0]}</td><td class="e">{esc(s[1])}</td><td class="c">{esc(s[2])}</td></tr>')
a('</table><h3 class="sub">Offence signs · Signály – přestupky</h3><table class="voc">')
for s in sign_rows(9):
    a(f'<tr><td class="sn">{s[0]}</td><td class="e">{esc(s[1])}</td><td class="c">{esc(s[2])}</td></tr>')
a('</table></section>')

# preface & conditions
for key, te, tc in (('preface', 'Preface', 'Předmluva'), ('conditions', 'Conditions of the game', 'Podmínky hry')):
    a(f'<section id="{key}" class="front"><h1 class="plain">{te} <span class="czh">· {tc}</span></h1>')
    a(f'<div class="blk en"><span class="lab">EN</span>' + ''.join(f'<p class="i">{esc(t)}</p>' for t in en['front'][key]) + '</div>')
    a(f'<div class="blk cz"><span class="lab">CZ</span>' + ''.join(f'<p class="i">{esc(t)}</p>' for t in cz['front'][key]) + '</div>')
    a('</section>')

# glossary
a('<section id="glossary"><h1 class="plain">Glossary <span class="czh">· Slovník pojmů</span></h1>')
for g in en['glossary']:
    ct = GMAP[g['term']]
    a('<div class="gl">')
    a(f'<div class="gt"><span class="e">{esc(g["term"])}</span> <span class="arrow">→</span> <span class="c">{esc(ct) if ct else "—"}</span></div>')
    a('<div class="blk en"><span class="lab">EN</span>' + ''.join(f'<p class="i">{esc(t)}</p>' for t in g['def']) + '</div>')
    if ct:
        cg = czg[ct]
        notes = [cg['note']] if cg.get('note') else []
        a(block('cz', [], cg['def'], notes))
    else:
        a('<div class="blk cz"><span class="lab">CZ</span><p class="note">České znění nemá samostatné heslo; odpovídá pojmu Zapisovatelský stolek.</p></div>')
    a('</div>')
a('</section>')

# chapters
for c in en['chapters']:
    cc = CZ['ch' + str(c['n'])]
    a(f'<section class="chap" id="ch{c["n"]}"><h1><span class="no">{c["n"]}</span> {esc(c["title"])}<br><span class="czh">{esc(cc["title"])}</span></h1>')
    for r in c['rules']:
        cr = CZ[r['n']]
        a(f'<div class="rule" id="r{r["n"]}"><h2><span class="no">{r["n"]}</span> {esc(r["title"])}<span class="czt">{esc(cr["title"])}</span></h2>')
        if cr.get('note'):
            a(f'<p class="note rn">Pozn.: {esc(cr["note"])}</p>')
        if r['intro'] or cr['intro']:
            a('<div class="pt">' + block('en', [], r['intro']) + block('cz', [], cr['intro']) + '</div>')
        en_pts = [p['n'] for p in r['points']]
        cz_pts = [p['n'] for p in cr['points']]
        order = en_pts + [n for n in cz_pts if n not in en_pts]
        for n in order:
            p = next((x for x in r['points'] if x['n'] == n), None)
            q = next((x for x in cr['points'] if x['n'] == n), None)
            ln = sum(len(t) for x in (p, q) if x for t in x['rule'] + x['interp'])
            a(f'<div class="pt{" keep" if ln < 1400 else ""}"><div class="pn">{n}</div>')
            if p:
                a(block('en', p['rule'], p['interp']))
            else:
                a('<div class="blk en"><span class="lab">EN</span><p class="note">Not included in the IFF Rules of the Game 2026.</p></div>')
            if q:
                a(block('cz', q['rule'], q['interp'], q['notes']))
            a('</div>')
        a('</div>')
    a('</section>')

CSS = open('about/scripts/style.css', encoding='utf-8').read()
doc = f'''<!DOCTYPE html><html lang="cs"><head><meta charset="utf-8"><title>Floorball Rules 2026 – EN/CZ study guide</title><style>{CSS}</style></head><body>{''.join(H)}</body></html>'''
open('build/guide.html', 'w', encoding='utf-8').write(doc)
print('ok', len(doc))

json.dump({'en': en, 'cz': cz, 'gmap': GMAP}, open('build/processed.json', 'w', encoding='utf-8'), ensure_ascii=False)
