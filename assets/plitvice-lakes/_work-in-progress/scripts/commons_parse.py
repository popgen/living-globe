import re, html, urllib.parse
def parse(h):
    h = h.replace('&#95;', '_')
    subs = []
    for m in re.finditer(r'<div class="CategoryTreeItem">.*?<a href="/wiki/(Category:[^"]+)"[^>]*>([^<]+)</a>.*?<span[^>]*title="([^"]*)"', h, re.S):
        subs.append({'cat': html.unescape(urllib.parse.unquote(m.group(1))), 'info': html.unescape(m.group(3))})
    files = []
    for m in re.finditer(r'<li class="gallerybox".*?</li>', h, re.S):
        b = m.group(0)
        t = re.search(r'href="/wiki/File:([^"]+)"', b)
        if not t: continue
        title = html.unescape(urllib.parse.unquote(t.group(1))).replace('_', ' ')
        d = re.search(r'([\d,]+) × ([\d,]+); ([\d.,]+) (KB|MB|bytes)', b)
        files.append({'title': title, 'w': int(d.group(1).replace(',', '')) if d else None, 'h': int(d.group(2).replace(',', '')) if d else None,
                      'size': (d.group(3) + ' ' + d.group(4)) if d else None})
    nxt = re.search(r'href="(/w/index\.php\?title=[^"]*?filefrom=[^"]*)"[^>]*>next page', h)
    return subs, files, html.unescape(nxt.group(1)) if nxt else None

