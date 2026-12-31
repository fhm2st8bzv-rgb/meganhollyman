"""Turns the words in content/ and the design in theme/ into the finished site in _site/.
Run: python build.py   (GitHub runs it by itself after every save.)"""
import datetime, hashlib, html, json, os, re, shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, '_site')
DOMAIN = 'https://meganhollyman.com'
PAGES = [
    dict(k='cu', url='/', name='Culture', ground='#3a0b20', ink='#fff0ea', title='Megan Hollyman: culture writing'),
    dict(k='ai', url='/ai-and-work/', name='AI & work', ground='#fff4ed', ink='#3b1c16', title='AI & work | Megan Hollyman'),
    dict(k='bb', url='/b2b-and-commercial/', name='b2b & commercial', ground='#eaf4fb', ink='#1d2b42', title='b2b & commercial | Megan Hollyman'),
    dict(k='ab', url='/about/', name='About', ground='#ffffff', ink='#1f2d75', title='About Megan Hollyman, journalist'),
]
WORLD = {p['name']: i for i, p in enumerate(PAGES[:3])}
SOLID = {  # the button on each page
    'cu': "align-self: flex-start; background: #240613; color: #fff0ea; min-height: 46px; padding: 0 22px; font: 400 20px 'EB Garamond', Georgia, serif",
    'ai': "align-self: flex-start; background: #3b1c16; color: #fff4ed; min-height: 46px; padding: 0 22px; font: 500 17px 'IBM Plex Mono', ui-monospace, monospace",
    'bb': 'align-self: flex-start; background: #24509a; color: #fdfeff; border-radius: 2px; min-height: 46px; padding: 0 22px; font: 500 17px Figtree, sans-serif',
}
FRAME = {  # where an uploaded picture sits
    'cu': 'flex: 1 1 360px; min-width: 0; min-height: 380px; position: relative; overflow: hidden',
    'text': 'flex: 1 1 400px; min-width: 0; min-height: 420px; position: relative; overflow: hidden',
    'video': 'flex: 1.35 1 480px; min-width: 0; min-height: 340px; position: relative; overflow: hidden',
    'bb': 'flex: 1 1 320px; min-width: 0; min-height: 340px; position: relative; overflow: hidden',
}
WATCH = ('<span style="position: absolute; left: 0; bottom: 0; background: #ffb98e; color: #3b1c16; display: flex; align-items: center; gap: 10px; padding: 14px 22px 14px 16px; font: 600 18px \'IBM Plex Mono\', ui-monospace, monospace">'
         '<svg aria-hidden="true" width="24" height="24" viewBox="0 0 24 24" fill="#3b1c16"><path d="M7 4L20 12L7 20Z"/></svg>Watch</span>')
WATCH_B2B = WATCH.replace('#ffb98e', '#fdfeff').replace('#3b1c16', '#1b4488').replace("'IBM Plex Mono', ui-monospace, monospace", 'Figtree, sans-serif')
FILL = 'position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover'
problems = []


def read(path):
    with open(os.path.join(ROOT, path), encoding='utf-8') as f:
        return f.read()


def theme(name):
    return read(f'theme/{name}.html').strip()


def fill(name, /, **slots):
    return re.sub(r'\{\{(\w+)\}\}', lambda m: str(slots[m[1]]), theme(name))


def content(name):
    return json.loads(read(f'content/{name}.json')) or {}


def get(d, key):
    v = d.get(key)
    return v.strip() if isinstance(v, str) else (v or '')


def words(s):
    """*italic*, **bold**, ==highlight== and [link](https://...). Everything else shows as typed."""
    s = html.escape(s.strip(), quote=False)
    s = re.sub(r'\[([^\]]+)\]\((https?://[^\s)]+)\)', lambda m: f'<a class="text" href="{m[2].replace(chr(34), "%22")}" target="_blank" rel="noopener" style="color: inherit; text-underline-offset: 5px">{m[1]}</a>', s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong style="font-weight: 600">\1</strong>', s)
    s = re.sub(r'(?<![\w*])\*([^*\n]+)\*(?![\w*])', r'<em>\1</em>', s)
    s = re.sub(r'==(.+?)==', r'<span style="background: linear-gradient(transparent 10%, #ffc3a0 10% 92%, transparent 92%)">\1</span>', s)
    return s.replace('\n', '<br>')


def plain(s):
    return re.sub(r'\*+|==', '', re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', s)).strip()


def paras(s):
    return ''.join(f'<p style="margin: 0">{words(p)}</p>' for p in re.split(r'\n\s*\n', s.replace('\r', '')) if p.strip())


def safe(url, where):
    """Only ordinary web links and uploaded files get through."""
    if not url:
        return ''
    if re.match(r'(https?://|/(?!/))', url):
        return html.escape(url)
    if re.match(r'[\w-]+(\.[\w-]+)+(/|$)', url):
        return html.escape('https://' + url)
    problems.append(f'{where}: "{url}" is not a web link, so it was left out')
    return ''


def when(p):
    if get(p, 'date_shown'):
        return get(p, 'date_shown')
    try:
        d = datetime.date.fromisoformat(get(p, 'date')[:10])
        return f'{d.day} {d:%B %Y}'
    except ValueError:
        return ''


def joined(*bits):
    return html.escape(', '.join(b for b in bits if b))


def picture(p, frame, link='', player='', watch=False):
    img, art = safe(get(p, 'picture'), get(p, 'title')), os.path.basename(get(p, 'drawing'))
    if img:
        h = f'<div style="{FRAME[frame]}"><img class="pic" src="{img}" alt="{html.escape(get(p, "picture_description"))}" style="{FILL}"></div>'
    elif art and os.path.exists(os.path.join(ROOT, f'theme/drawings/{art}.html')):
        h = theme('drawings/' + art)
    elif watch and link:  # a video with no cover picture yet
        h = f'<div style="{FRAME[frame]}"><div style="position: absolute; inset: 0; background: {"#24509a" if frame == "bb" else "#5a2a20"}"></div></div>'
    else:
        return ''
    if img and get(p, 'picture_credit'):
        h = h[:-6] + f'<span class="credit">{words(get(p, "picture_credit"))}</span></div>'
    if watch and 'linkedin.com' in player:  # LinkedIn's player can start by itself, so it only loads once pressed
        i, j = h.index('>') + 1, h.rindex('</div>')
        if not img:
            h, i, j = '<div class="li"><div class="blank"></div></div>', 16, 41
        label = html.escape(plain(get(p, 'title')))
        return f'<div class="li"><a class="play" href="{html.escape(link)}" data-video="{html.escape(player)}" data-title="{label}" aria-label="Watch: {label}">{h[i:j]}{WATCH_B2B}</a></div>'
    if watch and link:  # the whole picture opens the video
        i, j = h.index('>') + 1, h.rindex('</div>')
        label = html.escape(plain(get(p, 'title')))
        play = f' data-video="{html.escape(player)}" data-title="{label}"' if player else ''
        if player and get(p, 'video_shape') != 'Wide':
            h, i, j = '<div class="tall">' + h[i:j] + '</div>', 18, 18 + j - i
        h = h[:i] + f'<a class="play" href="{html.escape(link)}"{play} aria-label="Watch: {label}" style="display: block; position: relative; height: 100%; min-height: 340px; overflow: hidden">{h[i:j]}{WATCH_B2B if frame == "bb" else WATCH}</a>' + h[j:]
    return h


def video(p):
    """Turns a Vimeo or YouTube link, or any embed code from those or LinkedIn, into a player that loads when pressed."""
    v = get(p, 'video')
    m = re.search(r'vimeo\.com/(?:video/)?(\d+)(?:/|\?h=|&(?:amp;)?h=)?([0-9a-f]{8,})?', v)
    if m:
        h = f'h={m[2]}&' if m[2] else ''
        return f'https://vimeo.com/{m[1]}' + (f'/{m[2]}' if m[2] else ''), f'https://player.vimeo.com/video/{m[1]}?{h}autoplay=1&dnt=1&title=0&byline=0&portrait=0'
    m = re.search(r'(?:youtu\.be/|youtube(?:-nocookie)?\.com/(?:watch\?v=|embed/|shorts/))([\w-]{11})', v)
    if m:
        return f'https://www.youtube.com/watch?v={m[1]}', f'https://www.youtube-nocookie.com/embed/{m[1]}?autoplay=1'
    m = re.search(r'linkedin\.com/(?:embed/)?feed/update/(urn:li:(?:share|ugcPost|activity):\d+)(\?[\w=&;-]+)?', v)
    if m:  # LinkedIn shows the whole post, video included
        return f'https://www.linkedin.com/feed/update/{m[1]}/', f'https://www.linkedin.com/embed/feed/update/{m[1]}' + (m[2] or '').replace('&amp;', '&')
    if v:
        problems.append(f'{get(p, "title")}: the video is not a Vimeo, YouTube or LinkedIn embed link, so it was left out')
    return '', ''


def onward(p, k, colour=''):
    """The way on to the rest: a fold-out if the full text is here, a link if it lives elsewhere."""
    out, full, url = '', get(p, 'full_text'), safe(get(p, 'link'), get(p, 'title'))
    if full:
        out += f'<details class="rest"><summary class="solid" style="{SOLID[k]}"><span>Read the rest</span><span>Show less</span></summary><div>{paras(full)}</div></details>'
    if url:
        label = html.escape(get(p, 'link_text') or (f'Read on at {get(p, "outlet")}' if get(p, 'outlet') and k == 'cu' else 'Read on'))
        out += (f'<a class="text" href="{url}" target="_blank" rel="noopener" style="color: {colour}; text-underline-offset: 5px; margin-top: auto">{label}</a>' if k == 'cu'
                else f'<a class="solid" href="{url}" target="_blank" rel="noopener" style="{SOLID[k]}; margin-top: auto">{label}</a>')
    return out


def ordered(pieces):
    """The order they sit in on the form: the first is the lead."""
    return [p for p in pieces or [] if get(p, 'title') and not p.get('hide')]


def newest(pieces):
    return sorted(ordered(pieces), key=lambda p: get(p, 'date'), reverse=True)


# ------------------------------------------------------------------ pages
culture, ai, b2b, about = (content(n) for n in ('culture', 'ai-and-work', 'b2b-and-commercial', 'about'))
foot = dict(footer=words(get(about, 'footer')), email=html.escape(get(about, 'email')), linkedin=safe(get(about, 'linkedin'), 'LinkedIn'))


def culture_page():
    ps = ordered(culture.get('pieces'))
    slots = lambda p, c: dict(type=words(get(p, 'type')), meta=joined(get(p, 'outlet'), when(p)), title=words(get(p, 'title')), body=paras(get(p, 'opening')), link=onward(p, 'cu', c))
    lead = fill('culture-lead', picture=picture(ps[0], 'cu'), **slots(ps[0], '#7a1136')) if ps else ''
    more = ''.join((theme(f'culture-swipe-{(i - 1) % 2}') if i else '') + fill('culture-item', gap='0', **slots(p, '#3a0b20')) for i, p in enumerate(ps[1:]))
    return fill('culture', bio=words(get(culture, 'bio')), lead=lead, more=fill('culture-more', items=more) if more else '', **foot)


def ai_page():
    out = ''
    for i, p in enumerate(ordered(ai.get('pieces'))):
        left = get(p, 'layout') == 'Picture on the left'
        page, player = video(p)
        url = page or safe(get(p, 'link'), get(p, 'title'))
        out += fill('ai-video' if left else 'ai-text', h='h2' if i else 'h1', type=words(get(p, 'type')), meta=joined(get(p, 'outlet'), when(p)),
                    title=words(get(p, 'title')), body=paras(get(p, 'opening')),
                    role=fill('role', role=words(get(p, 'my_role'))) if get(p, 'my_role') else '',
                    picture=picture(p, 'video' if left else 'text', url, player, left),
                    link=onward(dict(p, link='') if left else p, 'ai'))
    if get(ai, 'coming_soon'):
        out += fill('ai-soon', text=words(get(ai, 'coming_soon')))
    return fill('ai', bio=words(get(ai, 'bio')), pieces=out, **foot)


def b2b_page():
    ps = ordered(b2b.get('pieces'))
    slots = lambda p: dict(type=words(get(p, 'type')), title=words(get(p, 'title')), body=paras(get(p, 'opening')), link=onward(p, 'bb'))
    out, small = '', []
    for i, p in enumerate(ps):
        page, player = video(p)
        if page:  # videos get a full-width card, player first
            out += fill('b2b-video', h='h2' if i else 'h1', role=fill('role', role=words(get(p, 'my_role'))) if get(p, 'my_role') else '', picture=picture(p, 'bb', page, player, True), **slots(dict(p, link='')))
        elif i == 0:
            out += fill('b2b-lead', picture=picture(p, 'bb'), **slots(p))
        else:
            small.append(p)
    items = ''.join(fill('b2b-item', dot=('#c4304a', '#1d2b42', '#24509a')[i % 3], **slots(p)) for i, p in enumerate(small))
    soon = fill('b2b-soon', text=words(get(b2b, 'coming_soon'))) if get(b2b, 'coming_soon') else ''
    return fill('b2b', bio=words(get(b2b, 'bio')), lead=out, items=fill('b2b-items', items=items) if items else '', soon=soon, **foot)


def folio():
    """Every piece from the three worlds, plus the ones that belong to none, newest first."""
    stripes = json.loads(read('theme/stripes.json'))
    every = [dict(p, world=w) for w, c in (('Culture', culture), ('AI & work', ai), ('b2b & commercial', b2b)) for p in newest(c.get('pieces'))]
    every += [dict(p, world='') for p in newest(content('other-work').get('pieces'))]
    out = ''
    for p in newest(every):
        w, url = p['world'], safe(get(p, 'link'), get(p, 'title'))
        tag, attrs = 'div', ''
        if url and w in ('Culture', ''):
            tag, attrs = 'a', f' href="{url}" target="_blank" rel="noopener"'
        elif w:
            tag, attrs = 'a', f' href="{PAGES[WORLD[w]]["url"]}" data-go="{WORLD[w]}"'
        img = safe(get(p, 'thumbnail') or get(p, 'picture'), get(p, 'title'))
        pic = f'<img class="pic" src="{img}" alt="" style="{FILL}">' if img else ''
        out += (f'<li style="flex: 0 0 clamp(230px, 29%, 330px); min-width: 0; scroll-snap-align: start"><{tag} class="piece"{attrs} style="display: flex; flex-direction: column; gap: 10px; width: 100%; text-align: left; text-decoration: none">'
                f'<span style="display: block; position: relative; overflow: hidden; aspect-ratio: 3 / 2; background: #dbe3f8">{pic}{stripes.get(w, "")}</span>'
                f'<span style="display: block; font: 400 14px/1.4 \'Montserrat\', system-ui, sans-serif; color: #555b78">{joined(get(p, "type"), when(p))}</span>'
                f'<span class="name" style="display: block; font: 500 18px/1.3 \'Montserrat\', system-ui, sans-serif; letter-spacing: -.02em; color: #1f2d75">{html.escape(plain(get(p, "title")))}</span></{tag}></li>')
    return out


def about_page():
    c = ''
    if foot['email']:
        c += fill('about-contact', name='Email', url='mailto:' + foot['email'], shown=foot['email'])
    if get(about, 'phone'):
        n = re.sub(r'[^\d+]', '', get(about, 'phone'))
        c += fill('about-contact', name='Phone', url='tel:' + ('+44' + n[1:] if n.startswith('0') else n), shown=html.escape(get(about, 'phone')))
    if foot['linkedin']:
        c += fill('about-contact', name='LinkedIn', url=foot['linkedin'], shown=re.sub(r'^https?://(www\.)?', '', foot['linkedin']))
    slots = {}
    for i in range(3):
        h = about.get(f'help_{i + 1}') or {}
        slots.update({f'label{i}': words(get(h, 'label')), f'title{i}': words(get(h, 'title')), f'text{i}': words(get(h, 'text'))})
    return fill('about', hello=words(get(about, 'heading')), intro=paras(get(about, 'intro')), contacts=c, help_heading=words(get(about, 'help_heading')),
                work_heading=words(get(about, 'work_heading')), pieces=folio(), **slots, **foot)


def new_tab(h):
    """Every link that leaves the site opens in a new tab."""
    return re.sub(r'<a (?![^>]*target=)(?=[^>]*href="https?://)', '<a target="_blank" rel="noopener" ', h)


FACES = [culture_page(), ai_page(), b2b_page(), about_page()]
# an empty email or LinkedIn field takes its icon off the footer
FACES = [re.sub(r'<a class="icon" href="(mailto:)?"[^>]*>.*?</a>', '', f, flags=re.S) for f in FACES]
FACES = [new_tab(f) for f in FACES]
DESC = [plain(get(c, 'search_description')) for c in (culture, ai, b2b, about)]

# ------------------------------------------------------------------ files
shutil.rmtree(OUT, ignore_errors=True)
shutil.copytree(os.path.join(ROOT, 'static'), OUT)
try:  # shrink big uploads and strip hidden details, such as where a photo was taken
    from PIL import Image, ImageOps
    for folder, _, names in os.walk(os.path.join(OUT, 'img/uploads')):
        for name in names:
            if name.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')):
                path = os.path.join(folder, name)
                im = Image.open(path)
                kind = im.format
                im = ImageOps.exif_transpose(im).convert('RGB' if kind == 'JPEG' else 'RGBA')
                im.thumbnail((1800, 1800))
                clean = Image.new(im.mode, im.size)
                clean.paste(im)
                clean.save(path, kind, quality=84)
except ImportError:
    print('Pillow is not installed, so uploads were copied as they are')

css, js = read('theme/site.css'), read('theme/site.js')
facts = json.dumps([{k: p[k] for k in ('url', 'name', 'title', 'ground', 'ink')} for p in PAGES], ensure_ascii=False)
js = re.sub(r'const P=\[.*?\],\$=', lambda m: f'const P={facts},$=', js, count=1)
stamp = lambda t: hashlib.sha256(t.encode()).hexdigest()[:8]
CSS, JS = f'/site.{stamp(css)}.css', f'/site.{stamp(js)}.js'


def save(path, text):
    path = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)


def strip(i):
    p = PAGES[i]
    arrow = lambda j, w, d, c: (f'<a class="step {c}" href="{PAGES[j]["url"]}" data-go="{j}" aria-label="{w} page: {html.escape(PAGES[j]["name"])}">'
                                f'<svg aria-hidden="true" width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="{d}"/></svg></a>')
    dots = ''.join('<i class="on"></i>' if k == i else '<i></i>' for k in range(4))
    return (f'<div class="strip" role="navigation" aria-label="Turn the page" style="background:{p["ground"]};color:{p["ink"]}"><div>'
            f'{arrow((i + 3) % 4, "Previous", "M15 4L7 12L15 20", "back")}{arrow((i + 1) % 4, "Next", "M9 4L17 12L9 20", "on")}</div>'
            f'<div class="dots" aria-hidden="true">{dots}</div></div><p class="sr" id="say" role="status"></p>')


# phones: a menu button in the header, and the four pages named above the footer
BURGER = ('<button type="button" class="burger" aria-haspopup="dialog" aria-label="Menu"><svg aria-hidden="true" width="28" height="28" viewBox="0 0 28 28" '
          'fill="none" stroke="currentColor" stroke-width="2.25" stroke-linecap="round"><path d="M4 7.5H24M4 14H24M4 20.5H24"/></svg></button>')


def links(i):
    return ''.join(f'<a class="n{j}" href="{q["url"]}" data-go="{j}"{" aria-current=page" if i == j else ""}>{html.escape(q["name"])}</a>' for j, q in enumerate(PAGES))


def for_phones(i):
    face, n = re.subn(r'</nav>\s*</header>', lambda m: '</nav>' + BURGER + '</header>', FACES[i])
    face, k = re.subn(r'<footer\b[^>]*>', lambda m: m[0] + f'<nav class="where" aria-label="Where you are">{links(i)}</nav>', face)
    assert n == k == 1, PAGES[i]['name']
    return face


def extras(i):
    cross = '<svg aria-hidden="true" width="28" height="28" viewBox="0 0 28 28" fill="none" stroke="currentColor" stroke-width="2.25" stroke-linecap="round"><path d="M6 6L22 22M22 6L6 22"/></svg>'
    up = '<svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.25" stroke-linecap="round" stroke-linejoin="round"><path d="M5 14.5L12 7.5L19 14.5"/></svg>'
    return (f'<dialog id="menu" aria-label="Menu"><button type="button" class="shut" aria-label="Close menu">{cross}</button><nav>{links(i)}</nav></dialog>'
            f'<button type="button" class="up" aria-label="Back to top">{up}</button>')


save(CSS[1:], css)
save(JS[1:], js)
person = json.dumps({'@context': 'https://schema.org', '@type': 'Person', 'name': 'Megan Hollyman', 'jobTitle': 'Journalist', 'url': DOMAIN + '/', 'sameAs': [get(about, 'linkedin')]}).replace('<', '\\u003c')
for i, p in enumerate(PAGES):
    e, u = html.escape, DOMAIN + p['url']
    save((p['url'].strip('/') + '/index.html').lstrip('/'), f'''<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(p['title'])}</title>
<meta name="description" content="{e(DESC[i])}">
<meta name="author" content="Megan Hollyman">
<meta name="theme-color" content="{p['ground']}">
<link rel="canonical" href="{u}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<meta property="og:type" content="website"><meta property="og:site_name" content="Megan Hollyman"><meta property="og:title" content="{e(p['title'])}"><meta property="og:description" content="{e(DESC[i])}"><meta property="og:url" content="{u}"><meta property="og:image" content="{DOMAIN}/img/share-{p['k']}.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<script>document.documentElement.classList.add('js')</script>
<link rel="stylesheet" href="{CSS}">
<script type="application/ld+json">{person}</script>
</head>
<body style="background:{p['ground']}">
<div class="stage"><div class="cube"><main class="face" data-page="{i}" data-k="{p['k']}" tabindex="-1">{for_phones(i)}</main></div></div>
{strip(i)}
{extras(i)}
<script src="{JS}" defer></script>
</body>
</html>
''')
save('404.html', re.sub(r'/site\.\w+\.css', CSS, theme('404')))
save('robots.txt', f'User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n')
save('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{DOMAIN}{p["url"]}</loc></url>' for p in PAGES) + '</urlset>\n')
for x in problems:
    print('::warning::' + x)
print('Built', OUT)
