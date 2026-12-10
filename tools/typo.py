"""typo.py [index.html]: house typography in visible text and in attributes people read
(placeholder, aria-label, alt, title, meta descriptions). Flags straight quotes, em dashes,
headings that end in a full stop, and runs of capitals. Script and style are skipped."""
import sys, re
from html.parser import HTMLParser
P = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
READ = {'placeholder', 'aria-label', 'alt', 'title'}
class H(HTMLParser):
    def __init__(s):
        super().__init__(convert_charrefs=True); s.skip = 0; s.out = []; s.h = None; s.htext = ''
    def handle_starttag(s, t, a):
        a = dict(a)
        if t in ('script', 'style'): s.skip += 1
        if t in ('h1', 'h2', 'h3', 'h4'): s.h = t; s.htext = ''
        for k in READ:
            if a.get(k): s.check(a[k], f'{t}[{k}]')
        if t == 'meta' and a.get('content') and a.get('name', a.get('property', '')).endswith('description'):
            s.check(a['content'], 'meta')
    def handle_endtag(s, t):
        if t in ('script', 'style'): s.skip -= 1
        if t == s.h:
            txt = s.htext.strip()
            if txt.endswith('.'): s.out.append((s.getpos()[0], 'heading ends in a full stop', txt))
            s.h = None
    def handle_data(s, d):
        if s.skip: return
        if s.h: s.htext += d
        s.check(d, 'text')
    def check(s, d, where):
        ln = s.getpos()[0]
        if '"' in d or re.search(r"\w'|'\w", d): s.out.append((ln, f'straight quote ({where})', d.strip()[:90]))
        if '—' in d: s.out.append((ln, f'em dash ({where})', d.strip()[:90]))
        if re.search(r'\b[A-Z]{4,}\b', d) and where == 'text' and not re.search(r'\b(CLUE|KPI|ASAP|LMS|CRM|HRBP|HRBPs|CFO|PDF|OKR|OKRs)\b', d):
            s.out.append((ln, 'caps run', d.strip()[:90]))
h = H(); h.feed(open(P, encoding='utf-8').read())
for o in h.out: print(*o, sep='  ')
print(len(h.out), 'issues')
