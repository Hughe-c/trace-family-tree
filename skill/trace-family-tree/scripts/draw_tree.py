#!/usr/bin/env python3
"""Draw an ancestor tree, with confidence scores, from a JSON file.

  python3 draw_tree.py tree.json --out "Family tree v1"

Writes <out>.svg, .png, .pdf and <out> evidence.md (every link, why it is graded
as it is, and what would settle it). Data format: references/tree-data.md.
Only the Python standard library is needed; the PNG and PDF use rsvg-convert,
Chrome/Chromium or CairoSVG, whichever is installed.
"""
import argparse, heapq, json, os, re, shutil, subprocess, sys, unicodedata
from xml.sax.saxutils import escape, quoteattr

LABELS = {
    'confirmed': 'Confirmed', 'likely': 'Likely', 'possible': 'Possible',
    'link': 'Link', 'line': 'Line', 'link_confirmed': 'Link confirmed',
    'key_confirmed': 'every link down rests on a record or family knowledge',
    'key_likely': 'whole line 50% or more', 'key_possible': 'whole line below 50%',
    'key_green': 'Solid green line to a dashed card: that link is confirmed, but one below it is not',
    'key_scores': 'Link = chance this is the right parent of the person below.   '
                  'Line = chance every link from here down is right.   Scores are judgements about the records, not measured odds.',
    'dates_unknown': 'Dates not known', 'living': 'Living', 'repeat': 'Also shown elsewhere on this tree',
    'sources': 'Sources',
    'generations': ['', 'Parents', 'Grandparents', 'Great-grandparents'],
    'generation_n': '{n}x great- grandparents',
    'parents_and_siblings': 'Parents, aunts and uncles',
}
COL = {'confirmed': ('#1b7f4b', '#eaf6ef', ''), 'likely': ('#b46a00', '#fff6e5', '12 7'),
       'possible': ('#7a4fa3', '#f5effa', '3 7')}
FONT = "'Noto Sans','Liberation Sans',Arial,'Noto Sans CJK SC','DejaVu Sans',sans-serif"
W, G, PAD = 280, 28, 14
LEFT = 290


def die(msg):
    sys.exit('Error: ' + msg)


# ---------- text ----------
def width(t, size, bold=False):
    """Estimated width in pixels: wide scripts count one em, combining marks nothing."""
    w = 0
    for c in t:
        if unicodedata.combining(c) or unicodedata.category(c) in ('Mn', 'Cf'):
            continue
        if unicodedata.east_asian_width(c) in 'WF':
            w += 1.0
        elif '\u0590' <= c <= '\u109f':     # Hebrew, Arabic, Indic, Thai and similar run wide
            w += 0.72
        elif c in ' .,:;\'’|ilIjtfr·()-':
            w += 0.32
        elif c.isupper() or c in 'mwMW%@':
            w += 0.74
        else:
            w += 0.56
    return w * size * (1.07 if bold else 1)


def wrap(t, size, limit, bold=False):
    if not t:
        return []
    words = t.split()
    out, cur = [], ''
    for word in words:
        trial = (cur + ' ' + word).strip()
        if width(trial, size, bold) <= limit:
            cur = trial
            continue
        if cur:
            out.append(cur)
        cur = ''
        for ch in word:                     # split a long word, or text with no spaces
            if width(cur + ch, size, bold) > limit:
                out.append(cur)
                cur = ch
            else:
                cur += ch
    if cur:
        out.append(cur)
    return out


def T(x, y, t, s, w=400, f='#1f2933', a='middle'):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{s}" font-weight="{w}" fill="{f}" '
            f'text-anchor="{a}">{escape(t)}</text>')


# ---------- data ----------
def link_chance(child_id, link, links, seen=()):
    """Confirmed = 1. 'given' names another parent this link depends on, so the
    dependence is multiplied in once instead of being forgotten."""
    if link['id'] in seen:
        die(f"'given' goes round in a circle under {child_id}")
    if link.get('status') == 'confirmed':
        c = 1.0
    else:
        c = link.get('chance')
        if c is None:
            die(f"{child_id} -> {link['id']}: an unconfirmed link needs a 'chance' from 1 to 99")
        if not 1 <= c <= 99:
            die(f"{child_id} -> {link['id']}: chance must be 1 to 99; use status 'confirmed' for certainty")
        c /= 100
    g = link.get('given')
    if g:
        other = [l for l in links if l['id'] == g]
        if not other:
            die(f"{child_id} -> {link['id']}: 'given' must name another parent of {child_id}")
        c *= link_chance(child_id, other[0], links, seen + (link['id'],))
    return c


def check_parents(pid, links, warn):
    for l in links:
        c = l.get('chance')
        if l.get('status') == 'unconfirmed' and c is not None and c % 5 and c not in (97, 99):
            warn.append(f"{pid} -> {l['id']}: use steps of 5 (or 97 and 99); {c} claims more precision than a judgement has")
    plain = [l for l in links if not l.get('type')]
    if len(plain) > 2:
        warn.append(f"{pid} has more than two parents with no 'type'. If some are rivals, keep the likeliest and "
                    "name the others in 'why'; if all are parents, say what kind each is")
    for role in {l['role'] for l in plain if l.get('role')}:
        same = [l for l in plain if l.get('role') == role]
        total = sum(100 if l.get('status') == 'confirmed' else l.get('chance') or 0 for l in same)
        if len(same) > 1 and total > 100 and any(l.get('status') != 'confirmed' for l in same):
            die(f"{pid} has {len(same)} candidates for {role} whose chances add up to {total}%. Rivals can't total more "
                "than 100: keep the likeliest, or give each a 'type' if they are all real parents")


def check_circles(P, root):
    state = {}

    def visit(pid, path):
        if state.get(pid) == 'done':
            return
        if state.get(pid) == 'open':
            die(f"{pid} is shown as their own ancestor, through {path[-1]}")
        state[pid] = 'open'
        for l in P[pid].get('parents', []):
            visit(l['id'], path + [pid])
        state[pid] = 'done'

    visit(root, [])


def load(path):
    with open(path, encoding='utf-8') as fh:
        d = json.load(fh)
    P = d.get('people') or die("no 'people' in the file")
    if d.get('root') not in P:
        die("'root' must be the id of someone in 'people'")
    warn = []
    for pid, p in P.items():
        if not p.get('name'):
            die(f'{pid} has no name')
        for l in p.get('parents', []) + p.get('siblings', []):
            if l.get('id') not in P:
                die(f"{pid} refers to '{l.get('id')}', who is not in 'people'")
            if l.get('status') not in ('confirmed', 'unconfirmed'):
                die(f"{pid} -> {l['id']}: status must be 'confirmed' or 'unconfirmed'")
            if not l.get('source'):
                warn.append(f"{pid} -> {l['id']}: no 'source' given")
            if l['status'] == 'unconfirmed' and not l.get('why'):
                warn.append(f"{pid} -> {l['id']}: unconfirmed, but no 'why'")
        check_parents(pid, p.get('parents', []), warn)
        ids = [l['id'] for l in p.get('parents', [])]
        if len(ids) != len(set(ids)):
            die(f'{pid} lists the same parent twice')
        if p.get('living') and p.get('dates') and not p.get('show_dates'):
            warn.append(f"{pid} is living: dates left off the tree (set 'show_dates' only if they agreed)")
    return d, P, warn


def build(P, root):
    """Turn the people into a drawable tree. The surest route is followed first (then the
    shortest), so an ancestor reached by two routes is drawn in full on the best-proven one,
    and everyone above them is scored by it. The other route gets a card with a note."""
    check_circles(P, root)
    top = dict(id=root, link=1.0, line=1.0, conf=True, gen=0, kids=[], path=(root,), rel=None)
    done, used, order = set(), {root}, 0
    queue = [(-1.0, 0, 0, top)]
    while queue:
        n = heapq.heappop(queue)[3]
        n['repeat'] = n['id'] in done
        if n['repeat']:
            continue
        done.add(n['id'])
        p = P[n['id']]
        links = p.get('parents', [])
        n['sibs'] = [s for s in p.get('siblings', [])]
        used.update(s['id'] for s in n['sibs'])
        for l in links:
            c = link_chance(n['id'], l, links)
            k = dict(id=l['id'], link=c, line=n['line'] * c, conf=l['status'] == 'confirmed' and c == 1,
                     gen=n['gen'] + 1, kids=[], path=n['path'] + (l['id'],), rel=l)
            used.add(l['id'])
            n['kids'].append(k)
            order += 1
            heapq.heappush(queue, (-round(k['line'], 9), k['gen'], order, k))
    return top, set(P) - used


def grade(line):
    return 'confirmed' if line > 0.99999 else 'likely' if line > 0.499999 else 'possible'


def pct(x, line=False):
    n = min(99, max(1, round(x * 100)))
    if line and grade(x) == 'possible':
        n = min(n, 49)                       # never print 50% beside a label that means below 50%
    return f'{n}%'


# ---------- layout ----------
def split_sibs(n):
    s = n.get('sibs', [])
    left = [x for x in s if x.get('side') == 'left']
    return left, [x for x in s if x.get('side') != 'left']


def lay(n):
    a, b = split_sibs(n)
    own = (-W / 2 - len(a) * (W + G), W / 2 + len(b) * (W + G))
    if not n['kids']:
        n['dx'] = 0
        return [own]
    cs = [lay(k) for k in n['kids']]
    pos, merged = [0], list(cs[0])
    for c in cs[1:]:
        if n['gen'] == 0:                    # keep the two sides of the family fully apart
            d = max(q[1] for q in merged) - min(q[0] for q in c) + 110
        else:
            d = max(merged[i][1] - c[i][0] + (G if i == 0 else G + 24) for i in range(min(len(merged), len(c))))
        pos.append(d)
        for i, q in enumerate(c):
            q = (q[0] + d, q[1] + d)
            if i < len(merged):
                merged[i] = (min(merged[i][0], q[0]), max(merged[i][1], q[1]))
            else:
                merged.append(q)
    mid = (pos[0] + pos[-1]) / 2
    for k, x in zip(n['kids'], pos):
        k['dx'] = x - mid
    body = [(q[0] - mid, q[1] - mid) for q in merged]
    n['dx'] = 0
    return [own] + body


def place(n, x):
    n['x'] = x
    for k in n['kids']:
        place(k, x + k['dx'])


def flat(n):
    yield n
    for k in n['kids']:
        yield from flat(k)


# ---------- drawing ----------
def card_text(p, L, note=''):
    inner = W - 2 * PAD
    dates = p.get('dates', '')
    if p.get('living') and not p.get('show_dates'):
        dates = L['living']
    elif not dates:
        dates = L['dates_unknown']
    rows = [(t, 21, 700, '#1f2933') for t in wrap(p['name'], 21, inner, True)]
    rows += [(t, 18, 400, '#1f2933') for t in wrap(p.get('native_name', ''), 18, inner)]
    rows += [(t, 17, 600, '#52606d') for t in wrap(dates, 17, inner, True)]
    rows += [(t, 16, 400, '#3e4c59') for t in wrap(p.get('detail', ''), 16, inner)]
    rows += [(t, 15, 400, '#7b8794') for t in wrap(note, 15, inner)]
    return rows


def badge(n, L, lang=''):
    text = badge_text(n, L)
    return text if lang[:2] in ('tr', 'az') else text.upper()   # Turkish i has its own capital


def badge_text(n, L):
    g = grade(n['line'])
    if g == 'confirmed':
        return L['confirmed']
    if n['link'] > 0.99999:
        return f"{L['link_confirmed']} · {L['line']} {pct(n['line'], True)}"
    return f"{L[g]} · {L['link']} {pct(n['link'])} · {L['line']} {pct(n['line'], True)}"


def draw(d, P, top):
    L = {**LABELS, **d.get('labels', {})}
    nodes = list(flat(top))
    notes = {}
    for n in nodes:
        bits = [n['rel']['type']] if n['rel'] and n['rel'].get('type') else []
        if n['repeat']:
            bits.append(L['repeat'])
        notes[id(n)] = '. '.join(bits)
    cards = []                               # person, grade, badge, x, gen, rows
    for n in nodes:
        cards.append((n, grade(n['line']), badge(n, L, d.get('lang', '')), 0, n['gen'], card_text(P[n['id']], L, notes[id(n)])))
        for s in n.get('sibs', []):
            line = n['line'] * (1 if s['status'] == 'confirmed' else link_chance(n['id'], s, [s]))
            sn = dict(link=line / n['line'], line=line)
            s['_card'] = (sn, grade(line), badge(sn, L, d.get('lang', '')), card_text(P[s['id']], L))
    allrows = [c[5] for c in cards] + [s['_card'][3] for n in nodes for s in n.get('sibs', [])]
    LH = lambda r: r[1] + 5
    H = max(sum(LH(r) for r in rows) for rows in allrows) + 58
    RH = H + 92
    cont = lay(top)
    depth = len(cont)
    x0 = LEFT - min(c[0] for c in cont)
    WID = x0 + max(c[1] for c in cont) + 50
    title = d.get('title', 'Family tree')
    # the header has to fit too
    WID = max(WID, 1500)
    shift = max(0, (LEFT - 50 + WID - 50) / 2 - (LEFT + x0 + max(c[1] for c in cont)) / 2) if len(nodes) < 4 else 0
    place(top, x0 + shift)
    head = []
    rtl = d.get('direction') == 'rtl'
    hx, anchor = (WID - 34, 'end') if rtl else (34, 'start')
    y = 40
    for t in wrap(title, 46, WID - 80, True):
        y += 38
        head.append(T(hx, y, t, 46, 700, a=anchor))
        y += 14
    lines = []
    if d.get('note'):
        lines += wrap(d['note'], 21, WID - 80)
    if d.get('sources'):
        lines += wrap(L['sources'] + ': ' + '; '.join(d['sources']), 21, WID - 80)
    for t in lines:
        y += 28
        head.append(T(hx, y, t, 21, 400, '#52606d', anchor))
    y += 26
    unconf = any(grade(n['line']) != 'confirmed' for n in nodes)
    x = 36
    for g in ('confirmed', 'likely', 'possible'):
        if g != 'confirmed' and not unconf:
            continue
        c, bg, da = COL[g]
        t = f"{L[g]}: {L['key_' + g]}"
        need = 72 + width(t, 20, True) + 46
        if x + need > WID and x > 36:
            x, y = 36, y + 46
        head.append(f'<rect x="{x}" y="{y}" width="54" height="32" rx="8" fill="{bg}" stroke="{c}" '
                    f'stroke-width="4" stroke-dasharray="{da}"/>' + T(x + 68, y + 23, t, 20, 600, a='start'))
        x += need
    y += 34
    if unconf:
        for t in wrap(L['key_green'] + '.   ' + L['key_scores'], 20, WID - 80):
            y += 28
            head.append(T(hx, y, t, 20, 600, a=anchor))
    TOP = y + 100
    HT = TOP + depth * RH - 60
    Y = lambda gen: TOP + (depth - 1 - gen) * RH
    bg, wires, boxes = [], [], []
    for gen in range(depth):
        if gen % 2 == 0:
            bg.append(f'<rect x="0" y="{Y(gen) - 46}" width="{WID:.0f}" height="{RH}" fill="#f3f5f7"/>')
        names = L['generations']
        t = names[gen] if gen < len(names) else L['generation_n'].format(n=gen - 2)
        if gen == 1 and 'generations' not in d.get('labels', {}) and any(n['gen'] == 1 and n.get('sibs') for n in nodes):
            t = L['parents_and_siblings']
        for i, s in enumerate(wrap(t, 21, 200, True)):
            bg.append(T(34, Y(gen) + H / 2 + i * 27, s, 21, 700, '#52606d', 'start'))

    def box(cx, gen, rows, g, lab):
        c, fill, da = COL[g]
        yy = Y(gen)
        boxes.append(f'<rect x="{cx - W / 2:.1f}" y="{yy}" width="{W}" height="{H}" rx="12" fill="{fill}" '
                     f'stroke="{c}" stroke-width="4" stroke-dasharray="{da}"/>')
        ty = yy + (H - 40 - sum(LH(r) for r in rows)) / 2 + 2
        for t, s, w, f in rows:
            ty += LH((t, s))
            boxes.append(T(cx, ty - 5, t, s, w, f))
        s = 15
        while width(lab, s, True) > W - 40 and s > 10:
            s -= 0.5
        bw = min(W - 16, width(lab, s, True) + 26)
        boxes.append(f'<rect x="{cx - bw / 2:.1f}" y="{yy + H - 36}" width="{bw:.1f}" height="26" rx="13" fill="{c}"/>'
                     + T(cx, yy + H - 18, lab, s, 700, '#fff'))

    def wire(path, g):
        c, _, da = COL[g]
        wires.append(f'<path d="{path}" stroke="{c}" stroke-width="4" fill="none" stroke-dasharray="{da}"/>')

    rank = {'confirmed': 0, 'likely': 1, 'possible': 2}
    for n, g, lab, _, gen, rows in cards:
        box(n['x'], gen, rows, g, lab)
        yy = Y(gen)
        my = yy - 48
        a, b = split_sibs(n)
        sx = [(n['x'] - (len(a) - i) * (W + G), s) for i, s in enumerate(a)]
        sx += [(n['x'] + (i + 1) * (W + G), s) for i, s in enumerate(b)]
        for cx, s in sx:
            sn, sg, sl, srows = s['_card']
            box(cx, gen, srows, sg, sl)
            wire(f"M{n['x']:.1f} {my}H{cx:.1f}V{yy}", 'confirmed' if s['status'] == 'confirmed' else sg)
        if sx and not n['kids']:
            wire(f"M{n['x']:.1f} {my}V{yy}", 'confirmed')
        if n['kids']:
            gs = []
            for k in n['kids']:
                kg = 'confirmed' if k['conf'] else grade(k['line'])
                gs.append(kg)
                wire(f"M{k['x']:.1f} {Y(gen + 1) + H}V{my}H{n['x']:.1f}", kg)
            wire(f"M{n['x']:.1f} {my}V{yy}", min(gs, key=rank.get))
    sides = []                               # headings such as "Mother's side", with a dotted divider
    for k in top['kids']:
        sub = list(flat(k))
        hi = max(q['gen'] for q in sub)
        lo = min(q['x'] - len(split_sibs(q)[0]) * (W + G) for q in sub) - W / 2
        ro = max(q['x'] + len(split_sibs(q)[1]) * (W + G) for q in sub) + W / 2
        sides.append((lo, ro))
        if k['rel'].get('branch'):
            boxes.append(T(lo, Y(hi) - 14, k['rel']['branch'], 40, 700, a='start'))
    if sum(bool(k['rel'].get('branch')) for k in top['kids']) > 1:
        for (_, ro), (lo, _) in zip(sides, sides[1:]):
            bg.append(f'<path d="M{(ro + lo) / 2:.1f} {TOP - 30}V{Y(1) + H}" stroke="#9aa5b1" '
                      'stroke-width="3" stroke-dasharray="4 10"/>')
    lang = f' xml:lang={quoteattr(d["lang"])}' if d.get('lang') else ''
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg"{lang} width="{WID:.0f}" height="{HT:.0f}" '
           f'viewBox="0 0 {WID:.0f} {HT:.0f}" font-family={quoteattr(d.get("font", FONT))}>'
           '<rect width="100%" height="100%" fill="#fff"/>' + ''.join(bg + wires + boxes + head) + '</svg>')
    return svg, round(WID), round(HT)


# ---------- evidence table ----------
def evidence(d, P, top):
    cell = lambda t: re.sub(r'\s+', ' ', str(t or '')).replace('|', '/')
    out = [f"# {d.get('title', 'Family tree')}: evidence for each link", '',
           'Link is the chance that this one relationship is right. Line is the chance that every link from '
           'this person down to the starting person is right. Scores are judgements, not measured odds.', '',
           '| Person | Shown as parent of | Link | Line | Source | Why not confirmed | What would settle it |',
           '|---|---|---|---|---|---|---|']
    for n in sorted(flat(top), key=lambda q: q['gen']):
        if not n['rel']:
            continue
        r = n['rel']
        dep = f" Depends on {P[r['given']]['name']} being right." if r.get('given') else ''
        out.append('| ' + ' | '.join(cell(v) for v in (
            P[n['id']]['name'], P[n['path'][-2]]['name'],
            'Confirmed' if n['conf'] else pct(n['link']), 'Confirmed' if grade(n['line']) == 'confirmed' else pct(n['line'], True),
            r.get('source') or 'NOT GIVEN', '' if n['conf'] else r.get('why', '') + dep, r.get('settle', ''))) + ' |')
    return '\n'.join(out) + '\n'


# ---------- output ----------
def export(svg, out, w, h):
    px = min(7950, w * 2)
    png, pdf = out + '.png', out + '.pdf'
    if shutil.which('rsvg-convert'):
        subprocess.run(['rsvg-convert', '-w', str(px), '-o', png, svg], check=True)
        zoom = min(1, 14000 / (max(w, h) * 0.75))   # PDF pages can't be wider than 14,400 points
        subprocess.run(['rsvg-convert', '-f', 'pdf', '-z', f'{zoom:.4f}', '-o', pdf, svg], check=True)
        return 'rsvg-convert', px
    chrome = next((c for c in ('google-chrome', 'chromium', 'chromium-browser', 'chrome',
                             '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome') if shutil.which(c)), None)
    if chrome:
        base = [chrome, '--headless', '--disable-gpu', '--hide-scrollbars']
        if getattr(os, 'geteuid', lambda: 1)() == 0:
            base.append('--no-sandbox')     # Chrome won't start as root otherwise, as in many containers
        url = 'file://' + os.path.abspath(svg)
        subprocess.run(base + [f'--window-size={w},{h}', f'--force-device-scale-factor={px / w:.3f}',
                               f'--screenshot={os.path.abspath(png)}', url], check=True, capture_output=True)
        page = out + '.print.html'
        with open(page, 'w', encoding='utf-8') as fh:
            fh.write(f'<style>@page{{size:{w}px {h}px;margin:0}}body{{margin:0}}svg{{display:block}}</style>'
                     + open(svg, encoding='utf-8').read())
        subprocess.run(base + ['--no-pdf-header-footer', f'--print-to-pdf={os.path.abspath(pdf)}',
                               'file://' + os.path.abspath(page)], check=True, capture_output=True)
        os.remove(page)
        return chrome, px
    try:
        import cairosvg
    except ImportError:
        return None, 0
    cairosvg.svg2png(url=svg, write_to=png, output_width=px)
    cairosvg.svg2pdf(url=svg, write_to=pdf)
    return 'CairoSVG (Latin, Greek and Cyrillic only: check other scripts by eye)', px


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('data')
    ap.add_argument('--out', default='Family tree v1')
    ap.add_argument('--check', action='store_true', help='check the data and print the scores without drawing')
    a = ap.parse_args()
    d, P, warn = load(a.data)
    top, unused = build(P, d['root'])
    for u in sorted(unused):
        warn.append(f'{u} is in the file but not connected to the tree')
    nodes = [n for n in flat(top) if n['rel']]
    count = {g: sum(grade(n['line']) == g for n in nodes) for g in COL}
    print(f"{len(nodes)} ancestors: " + ', '.join(f'{v} {k}' for k, v in count.items()))
    for n in nodes:
        if grade(n['line']) != 'confirmed':
            print(f"  {P[n['id']]['name']}: link {'confirmed' if n['conf'] else pct(n['link'])}, line {pct(n['line'], True)}")
    for w in warn:
        print('Warning:', w)
    if a.check:
        return
    svg, w, h = draw(d, P, top)
    with open(a.out + '.svg', 'w', encoding='utf-8') as fh:
        fh.write(svg)
    with open(a.out + ' evidence.md', 'w', encoding='utf-8') as fh:
        fh.write(evidence(d, P, top))
    how, px = export(a.out + '.svg', a.out, w, h)
    print(f'Drawn {w} x {h}' + (f'; PNG {px} px wide with {how}' if how else
          '; no PNG or PDF: install librsvg2-bin or cairosvg'))


if __name__ == '__main__':
    main()
