import re, json, sys

REF = sys.argv[1] if len(sys.argv) > 1 else 'about/sources'
import os; os.makedirs('build', exist_ok=True)

def clean_lines(path):
    out = []
    in_front = False
    for i, l in enumerate(open(path, encoding='utf-8').read().split('\n')):
        if i == 0 and l.strip() == '---':
            in_front = True; continue
        if in_front:
            if l.strip() == '---': in_front = False
            continue
        if re.match(r'^\s*<!--.*-->\s*$', l):
            out.append('<<PAGE>>'); continue
        if l.strip() in ('glossary', 'chapter name', 'preface', 'conditions of the game'):
            continue
        out.append(l)
    return out

def parse(path, lang):
    L = clean_lines(path)
    doc = {'chapters': [], 'glossary': [], 'front': {}}
    chap = rule = point = None
    section = None  # 'front:<name>' / 'glossary' / 'rules'
    gterm = None
    pending_cont = False
    prev_kind = None

    def add_para(target_list, text, kind):
        nonlocal pending_cont
        text = re.sub(r'\s*continues …\s*$', '', text)
        if (pending_cont or (text[:1].islower() and kind == 'i')) and target_list:
            target_list[-1] = target_list[-1].rstrip() + ' ' + text.strip()
            pending_cont = False
        else:
            target_list.append(text.strip())

    for l in L:
        s = l.strip()
        if not s or s == '<<PAGE>>':
            continue
        if s in ('> continues …', '> continues ...', 'continues …'):
            pending_cont = True; continue
        m = re.match(r'^# (\d+)\.? (.+)$', s)
        if m and int(m.group(1)) <= 12:
            n = int(m.group(1))
            section = 'rules'
            chap = {'n': n, 'title': m.group(2).strip(), 'rules': []}
            doc['chapters'].append(chap); rule = point = None
            continue
        if s.startswith('# '):
            t = s[2:].strip()
            tl = t.lower()
            if tl in ('glossary', 'slovník pojmů'):
                section = 'glossary'
            elif tl in ('preface', 'předmluva'):
                section = 'front:preface'; doc['front']['preface'] = []
            elif tl in ('conditions of the game', 'podmínky hry'):
                section = 'front:conditions'; doc['front']['conditions'] = []
            elif section == 'rules' and chap and chap['n'] == 10:
                continue
            else:
                section = None
            continue
        if section is None:
            continue
        if section.startswith('front:'):
            if s.startswith('###') or s.startswith('Platná od') or s.startswith('V PDF'):
                section = None; continue
            add_para(doc['front'][section[6:]], s.lstrip('> ').strip(), 'p')
            continue
        if section == 'glossary':
            m = re.match(r'^\*\*(.+?)\*\*$', s)
            if m:
                gterm = {'term': re.sub(r'\s+\d+$', '', m.group(1)), 'def': []}
                doc['glossary'].append(gterm); continue
            if gterm is not None:
                t = s.lstrip('>').strip()
                if gterm['def'] and not re.search(r'[.:;)!?]$', gterm['def'][-1]):
                    gterm['def'][-1] += ' ' + t
                else:
                    add_para(gterm['def'], t, 'p')
            continue
        # rules
        m = re.match(r'^## (\d{3}) (.+)$', s)
        if m:
            rule = {'n': m.group(1), 'title': m.group(2).strip(), 'intro': [], 'points': []}
            chap['rules'].append(rule); point = None; pending_cont = False
            continue
        m = re.match(r'^### (.+)$', s)
        if m and rule is not None and rule['n'] == '610' and lang == 'en':
            rule['title'] += ' ' + m.group(1).strip(); continue
        if s.startswith('### '):
            continue
        m = re.match(r'^\*\*(\d{3}\.\d+)\*\*\s*(.*)$', s)
        if m and rule is not None:
            point = {'n': m.group(1), 'rule': [m.group(2).strip()], 'interp': [], 'notes': []}
            rule['points'].append(point); pending_cont = False
            continue
        if rule is None:
            continue
        if s.startswith('> ⚠️'):
            txt = s[1:].strip()
            (point['notes'] if point else rule['intro']).append(txt)
            continue
        if s.startswith('>'):
            txt = s[1:].strip()
            if point is not None:
                add_para(point['interp'], txt, 'i')
            else:
                add_para(rule['intro'], txt, 'i')
            continue
        if s.startswith('- **') or s.startswith('Slovní přepis'):
            continue
        # plain line
        if point is not None:
            if pending_cont:
                add_para(point['interp'] or point['rule'], s, 'i')
            elif point['interp']:
                point['interp'].append(s)
            else:
                point['rule'][-1] += ' ' + s
        else:
            add_para(rule['intro'], re.sub(r'^Gesto:\s*', '', s), 'i')
    # drop chapters > 9
    doc['chapters'] = [c for c in doc['chapters'] if c['n'] <= 9]
    return doc

en = parse(REF + '/iff-rules-2026.md', 'en')
cz = parse(REF + '/pravidla-florbalu-2026.md', 'cz')
json.dump({'en': en, 'cz': cz}, open('build/data.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for d, name in ((en, 'EN'), (cz, 'CZ')):
    nr = sum(len(c['rules']) for c in d['chapters'])
    npnt = sum(len(r['points']) for c in d['chapters'] for r in c['rules'])
    print(name, 'chapters', len(d['chapters']), 'rules', nr, 'points', npnt, 'gloss', len(d['glossary']), 'front', {k: len(v) for k, v in d['front'].items()})
