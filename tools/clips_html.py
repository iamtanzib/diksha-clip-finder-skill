"""Turn a clip doc (.md) into the clean HTML the editor pastes into Google Docs.

    python clips_html.py <clips.md> <out.html>                 every clip + bonus (review doc)
    python clips_html.py <clips.md> <out.html> --keep 2,3,4    only these clips, renumbered 1..n, no bonus (client doc)
    python clips_html.py selftest

Input layout (see references/clip-doc-example.md):
    # <Guest> Clips
    ## Clip N — "title"          (or: ## Bonus B1 — "title")
    **Type:** ... · **Length:** ~Xs
    | Start | End |  or  | Order | Start | End |
    **Transcript:**
    > lines

Output per clip: divider, heading, duration, a small fixed-width table, "Transcript" heading, paragraphs.
The table look was approved by the editor on 2026-12-05 (Shawn): fixed pt widths + nowrap stop Google Docs
from squashing cells. Don't change it without the editor asking.
"""
import html
import re
import sys

E = lambda s: html.escape(s, quote=False)
B = lambda s: re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', E(s))


def parse(md):
    title = re.search(r'^# (.+)$', md, re.M)
    title = re.sub(r'\*', '', title[1]).strip() if title else 'Clips'
    clips = []
    for sec in re.split(r'\n(?=## )', md):
        if not sec.startswith('## '):
            continue
        length = re.search(r'\*\*Length:\*\* ~?(\d+\s*s)', sec)
        rows = [r for r in re.findall(r'^\|(.+)\|\s*$', sec, re.M) if not re.match(r'^[-| :]+$', r)]
        if not (length and rows):
            continue  # not a clip section
        clips.append({
            'title': sec.split('\n', 1)[0][3:].strip(),
            'length': length[1].replace(' ', ''),
            'rows': [[c.strip() for c in r.split('|')] for r in rows],
            'quote': [l.lstrip('>').strip() for l in sec.split('\n') if l.startswith('>')],
        })
    return title, clips


def table(rows):
    ws = ['50' if c == 'Order' else '80' for c in rows[0]]
    cell = lambda tag, c, w, extra='': (
        f'<{tag} width="{w}" style="width:{w}pt;min-width:{w}pt;white-space:nowrap;text-align:left;{extra}'
        f'border:1px solid #000;padding:3pt 6pt">{E(c)}</{tag}>')
    tw = sum(int(w) for w in ws)
    head = ''.join(cell('th', c, w, 'background:#e8eefc;font-weight:bold;') for c, w in zip(rows[0], ws))
    body = ''.join('<tr>' + ''.join(cell('td', c, w) for c, w in zip(r, ws)) + '</tr>' for r in rows[1:])
    return (f'<table border="1" cellpadding="3" cellspacing="0" width="{tw}" '
            f'style="width:{tw}pt;border-collapse:collapse;margin-left:0"><tr>{head}</tr>{body}</table>')


def render(md, keep=None):
    title, clips = parse(md)
    main = [c for c in clips if c['title'].startswith('Clip ')]
    bonus = [c for c in clips if not c['title'].startswith('Clip ')]
    if keep:
        main = [dict(main[k - 1], title=re.sub(r'^Clip \d+', f'Clip {n}', main[k - 1]['title']))
                for n, k in enumerate(keep, 1)]
        bonus = []
    count = f'{len(main)} clips' + (f' + {len(bonus)} bonus' if bonus else '')
    o = [f'<h1>{E(title)}</h1>', f'<p>{count}. Times are mm:ss from the full episode.</p>']
    for i, c in enumerate(main + bonus):
        if bonus and i == len(main):
            o.append('<hr>\n<h1>Bonus Clips</h1>')
        o.append(f'<hr>\n<h2>{E(c["title"])}</h2>\n<p><b>Duration:</b> ~{c["length"]}</p>')
        o.append(table(c['rows']))
        o.append('<h3>Transcript</h3>' + ''.join(f'<p>{B(q)}</p>' for q in c['quote']))
    return ('<!DOCTYPE html>\n<html><head><meta charset="utf-8"><title>' + E(title) + '</title></head>\n'
            '<body style="font-family:Arial,sans-serif;max-width:900px;margin:24px auto;line-height:1.5">\n'
            + '\n'.join(o) + '\n</body></html>\n')


def selftest():
    md = ('# X Clips\n\n## Clip 1 — "a"\n**Type:** Straight · **Length:** ~40s\n\n| Start | End |\n|---|---|\n'
          '| 01:00.0 | 01:40.0 |\n\n**Transcript:**\n> hi\n\n## Clip 2 — "b"\n**Type:** Stitched (2 pieces) · '
          '**Length:** ~50s\n\n| Order | Start | End |\n|---|---|---|\n| A | 02:00.0 | 02:10.0 |\n| B | 03:00.0 | 03:40.0 |\n\n'
          '**Transcript:**\n> **A:** x\n> **B:** y\n\n## Bonus B1 — "c"\n**Type:** Straight · **Length:** ~30s\n\n'
          '| Start | End |\n|---|---|\n| 04:00.0 | 04:30.0 |\n\n**Transcript:**\n> z\n')
    full = render(md)
    assert full.count('<table') == 3 and '2 clips + 1 bonus' in full and 'Bonus Clips' in full
    assert '<b>A:</b> x' in full and '<li' not in full
    client = render(md, [2])
    assert client.count('<table') == 1 and 'Clip 1 — &quot;b&quot;' not in client and 'Clip 1 — "b"' in client
    assert '1 clips' in client and 'Bonus' not in client and '<th width="50"' in client
    print('selftest ok')


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['selftest']:
        selftest()
    elif len(a) in (2, 4) and (len(a) == 2 or a[2] == '--keep'):
        keep = [int(x) for x in a[3].split(',')] if len(a) == 4 else None
        open(a[1], 'w', encoding='utf-8').write(render(open(a[0], encoding='utf-8-sig').read(), keep))
        print('wrote', a[1])
    else:
        print(__doc__)
