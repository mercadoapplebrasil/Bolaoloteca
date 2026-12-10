#!/usr/bin/env python3
"""Auditoria padrão dos sites estáticos (GitHub Pages) do Vila.

Uso:  python3 auditoria_sites.py [site ...] [--full] [--json arquivo]
Sem argumentos audita todos. Por padrão mostra só o que falta; --full mostra tudo.
"""
import os, re, sys, json, subprocess
from html.parser import HTMLParser

ROOT = os.environ.get('SITES_ROOT', '/home/claude')
SITES = {
    'bolaoloteca': ('bolaoloteca', 'bolaoloteca.com.br'),
    'lotoavenida': ('lotoavenida', 'lotoavenida.com.br'),
    'goldopeixe': ('goldopeixe', 'goldopeixe.com.br'),
    'carnitabbq': ('carnitabbq1', 'carnitabbq.com.br'),
    'mercadoapple': ('site-mercadoapple', 'mercadoapplebrasil.com.br'),
    'jcled': ('jcledmidia', 'jcledmidia.com.br'),
    'timenovermelho': ('timenovermelho', 'timenovermelho.com.br'),
    'folhinha': ('folhinhadobrasil', 'folhinhadobrasil.com.br'),
    'betrack': ('betrack', 'betrack.com.br'),
    'loterias24h': ('loterias24horas1', 'loterias24horas.com.br'),
}
SKIP = {'.git', 'node_modules', 'tools', 'scripts', 'fonte', 'dados', 'data', '.github', '_site', 'vendor', 'backup', 'bak'}


def load(p):
    try:
        return open(p, encoding='utf-8', errors='replace').read()
    except Exception:
        return ''


class P(HTMLParser):
    def __init__(s):
        super().__init__(convert_charrefs=True)
        s.metas = []; s.links = []; s.imgs = []; s.anchors = []; s.scripts = []; s.styles = []
        s.title = ''; s.html = {}; s.h1 = 0; s.main = False; s.header = False; s.footer = False
        s.els = []; s.stack = []; s.in_head = False; s.ld = 0; s.nav = False
    def handle_starttag(s, t, a):
        a = dict(a)
        if t == 'html': s.html = a
        elif t == 'head': s.in_head = True
        elif t == 'body': s.in_head = False
        elif t == 'meta': s.metas.append(a)
        elif t == 'link': s.links.append(a)
        elif t == 'img': s.imgs.append(a)
        elif t == 'h1': s.h1 += 1
        elif t == 'main': s.main = True
        elif t == 'header': s.header = True
        elif t == 'footer': s.footer = True
        elif t == 'nav': s.nav = True
        if t == 'a': s.anchors.append(a)
        if t in ('a', 'button', 'title', 'script', 'style'):
            s.stack.append([t, a, [], s.in_head])
    def handle_data(s, d):
        if s.stack: s.stack[-1][2].append(d)
    def handle_endtag(s, t):
        for i in range(len(s.stack) - 1, -1, -1):
            if s.stack[i][0] == t:
                tag, a, txt, head = s.stack.pop(i)
                txt = ''.join(txt)
                if tag == 'title': s.title = txt.strip()
                elif tag == 'script':
                    if a.get('type') == 'application/ld+json': s.ld += 1
                    s.scripts.append((a, txt, head))
                elif tag == 'style': s.styles.append(txt)
                else: s.els.append((tag, a, txt))
                break


def resolve(root, page_dir, ref, domain):
    if not ref: return None
    ref = ref.split('#')[0].split('?')[0]
    if ref.startswith('//') or ref.startswith('data:'): return None
    if re.match(r'^https?://', ref):
        m = re.match(r'^https?://(www\.)?' + re.escape(domain) + r'(/.*)?$', ref)
        if not m: return None
        ref = m.group(2) or '/'
    p = os.path.join(root, ref.lstrip('/')) if ref.startswith('/') else os.path.join(page_dir, ref)
    if p.endswith('/') or p == root: p = os.path.join(p, 'index.html')
    return os.path.normpath(p)


def img_size(p):
    try:
        from PIL import Image
        with Image.open(p) as im: return im.size
    except Exception:
        return None


def pages_of(root):
    out = []
    for d, ds, fs in os.walk(root):
        ds[:] = [x for x in ds if x not in SKIP and not x.startswith('.')]
        for f in fs:
            if f.endswith('.html') and not f.startswith('google'):
                out.append(os.path.join(d, f))
    return sorted(out)


def audit_page(root, path, domain):
    raw = load(path); pg = os.path.dirname(path)
    p = P()
    try: p.feed(raw)
    except Exception as e: pass
    M = {}
    for m in p.metas:
        k = (m.get('name') or m.get('property') or m.get('http-equiv') or '').lower()
        if k: M.setdefault(k, m.get('content', ''))
    L = {}
    for l in p.links:
        for r in (l.get('rel') or '').lower().split():
            L.setdefault(r, []).append(l)
    js = '\n'.join(t for a, t, h in p.scripts)
    css = '\n'.join(p.styles)
    for a, t, h in p.scripts:
        if a.get('src'):
            q = resolve(root, pg, a['src'], domain)
            if q and os.path.exists(q): js += '\n' + load(q)
    for l in p.links:
        if 'stylesheet' in (l.get('rel') or '').lower() and l.get('href'):
            q = resolve(root, pg, l['href'], domain)
            if q and os.path.exists(q): css += '\n' + load(q)
    r = {}
    r['lang'] = p.html.get('lang', '')
    r['viewport'] = 'viewport' in M
    r['title'] = p.title
    r['desc'] = M.get('description', '')
    r['canonical'] = bool(L.get('canonical'))
    r['robots_meta'] = M.get('robots', '')
    for k in ('og:title', 'og:description', 'og:image', 'og:url', 'og:type', 'og:site_name', 'og:locale'):
        r[k] = bool(M.get(k))
    r['tw_card'] = bool(M.get('twitter:card'))
    r['jsonld'] = p.ld > 0
    r['theme_color'] = bool(M.get('theme-color')) or any(l.get('name') == 'theme-color' for l in p.metas)
    r['theme_color_js'] = bool(re.search(r'theme-color', js))
    r['color_scheme'] = bool(re.search(r'color-scheme\s*:', css)) or 'color-scheme' in M
    r['apple_capable'] = bool(M.get('apple-mobile-web-app-capable') or M.get('mobile-web-app-capable'))
    r['apple_title'] = bool(M.get('apple-mobile-web-app-title'))
    r['icon_links'] = [(l.get('rel'), l.get('href'), l.get('sizes'), l.get('type')) for l in p.links if 'icon' in (l.get('rel') or '').lower()]
    r['manifest'] = (L.get('manifest') or [{}])[0].get('href')
    r['main'] = p.main; r['h1'] = p.h1
    r['skip'] = bool(re.search(r'class="(?:skip|pular)|href="#(?:main|conteudo|conteúdo)"|skip-link|pular para|ir para o conte', raw, re.I))
    r['focus_visible'] = ':focus-visible' in css
    r['reduced_motion'] = 'prefers-reduced-motion' in css
    imgs = p.imgs
    r['img_n'] = len(imgs)
    r['img_noalt'] = sum(1 for i in imgs if 'alt' not in i)
    r['img_nodim'] = sum(1 for i in imgs if not (i.get('width') and i.get('height')))
    r['img_nolazy'] = sum(1 for i in imgs[1:] if i.get('loading') != 'lazy')
    ext = [a for a in p.anchors if a.get('target') == '_blank']
    r['blank_norel'] = sum(1 for a in ext if 'noopener' not in (a.get('rel') or ''))
    r['mixed'] = len(re.findall(r'(?:src|href)=["\']http://(?!www\.w3\.org)', raw))
    # tema
    t_ui = re.search(r'(?:id|class|aria-label|title|name)\s*=\s*["\'][^"\']*(?:tema|theme|modo-?(?:claro|escuro)|escuro)', raw, re.I)
    r['theme_ui'] = bool(t_ui)
    r['theme_store'] = bool(re.search(r'localStorage', js)) and bool(re.search(r'tema|theme', js, re.I))
    r['theme_fouc'] = any(h and re.search(r'localStorage', t) and re.search(r'data-theme|setAttribute|classList|dataset', t) for a, t, h in p.scripts) or any(h and (a.get('src') or '').split('?')[0].endswith('tema.js') and 'defer' not in a and 'async' not in a for a, t, h in p.scripts)
    r['sys_pref_js'] = bool(re.search(r'prefers-color-scheme', js))
    r['sys_pref_css'] = bool(re.search(r'@media[^{]*prefers-color-scheme\s*:\s*dark', css))
    r['dark_def'] = bool(re.search(r'data-theme\s*=\s*["\']?(dark|escuro)|\.dark\b|\.escuro\b|color-scheme\s*:\s*dark|\[data-theme|data-tema', css))
    r['light_def'] = bool(re.search(r'data-theme\s*=\s*["\']?(light|claro)|\.light\b|\.claro\b|color-scheme\s*:\s*light', css))
    # funções
    labels = ' '.join((a.get('aria-label', '') + ' ' + a.get('title', '') + ' ' + a.get('id', '') + ' ' + txt) for tag, a, txt in p.els if tag == 'button' or tag == 'a')
    r['refresh_btn'] = bool(re.search(r'atualiz|refresh|reload|location\.reload', labels + js, re.I))
    r['sound'] = bool(re.search(r'AudioContext|<audio|\.mp3|toque pra tocar', raw + js, re.I))
    r['push'] = bool(re.search(r'PushManager|pushManager', js))
    r['sw'] = bool(re.search(r'serviceWorker\.register', js))
    r['gsc'] = bool(M.get('google-site-verification')) or any(f.startswith('google') and f.endswith('.html') for f in os.listdir(root))
    r['analytics'] = bool(re.search(r'googletagmanager|gtag\(|plausible|umami|clarity\.ms|fbq\(', raw + js))
    r['adsense'] = 'adsbygoogle' in raw
    r['ntfcfg'] = '<!--ntfcfg-->' in raw
    r['size_kb'] = round(len(raw.encode('utf-8', 'replace')) / 1024)
    r['csp'] = bool(M.get('content-security-policy'))
    r['ads_txt'] = os.path.exists(os.path.join(root, 'ads.txt'))
    r['_og_image'] = M.get('og:image', '')
    r['_og_url'] = M.get('og:url', '')
    return r


def audit_site(key):
    d, domain = SITES[key]
    root = os.path.join(ROOT, d)
    if not os.path.isdir(root): return {'key': key, 'erro': 'sem clone local'}
    fx = lambda *a: os.path.exists(os.path.join(root, *a))
    pages = pages_of(root)
    out = {'key': key, 'domain': domain, 'dir': d, 'paginas': len(pages)}
    try:
        out['commit'] = subprocess.run(['git', '-C', root, 'log', '-1', '--format=%h %cr'], capture_output=True, text=True).stdout.strip()
    except Exception:
        out['commit'] = ''
    idx = os.path.join(root, 'index.html')
    ir = audit_page(root, idx, domain) if os.path.exists(idx) else {}
    out['index'] = ir
    # arquivos de raiz
    F = {}
    F['favicon.ico'] = fx('favicon.ico')
    F['favicon.svg'] = fx('favicon.svg') or any(fx(*x.split('/')) for x in ['icons/favicon.svg', 'img/favicon.svg', 'assets/favicon.svg'])
    icon_files = []
    for rel, href, sizes, typ in ir.get('icon_links', []):
        q = resolve(root, root, href or '', domain)
        icon_files.append((rel, href, sizes, typ, bool(q and os.path.exists(q)), img_size(q) if q and os.path.exists(q) and not (href or '').endswith(('.svg', '.ico')) else None))
    out['icon_links'] = icon_files
    F['icon_link_svg'] = any((h or '').split('?')[0].endswith('.svg') and ok for r_, h, s, t, ok, sz in icon_files)
    F['icon_link_png'] = any((h or '').split('?')[0].endswith('.png') and ok and 'apple' not in (r_ or '') for r_, h, s, t, ok, sz in icon_files)
    F['icon_link_ico'] = any((h or '').split('?')[0].endswith('.ico') and ok for r_, h, s, t, ok, sz in icon_files)
    F['apple_touch'] = any('apple-touch' in (r_ or '') and ok for r_, h, s, t, ok, sz in icon_files)
    # manifest
    mf = ir.get('manifest')
    F['manifest_link'] = bool(mf)
    mj = None
    if mf:
        q = resolve(root, root, mf, domain)
        if q and os.path.exists(q):
            try: mj = json.loads(load(q))
            except Exception: mj = None
    out['manifest'] = mj
    if mj:
        need = ['name', 'short_name', 'start_url', 'display', 'theme_color', 'background_color', 'icons']
        F['manifest_campos'] = all(mj.get(k) for k in need)
        sizes = {i.get('sizes') for i in mj.get('icons', [])}
        F['manifest_192_512'] = '192x192' in sizes and '512x512' in sizes
        F['manifest_maskable'] = any('maskable' in (i.get('purpose') or '') for i in mj.get('icons', []))
        F['manifest_icons_existem'] = all(os.path.exists(resolve(root, root, i.get('src', ''), domain) or '/nonexistent') for i in mj.get('icons', []))
    F['robots.txt'] = fx('robots.txt')
    F['sitemap.xml'] = fx('sitemap.xml')
    F['404.html'] = fx('404.html')
    F['CNAME'] = fx('CNAME') and load(os.path.join(root, 'CNAME')).strip().lower() == domain
    F['ROADMAP.md'] = fx('ROADMAP.md')
    F['README.md'] = fx('README.md')
    F['privacidade'] = fx('privacidade', 'index.html') or fx('privacidade.html')
    # og image
    og = ir.get('_og_image', '')
    q = resolve(root, root, og, domain) if og else None
    F['og_image_existe'] = bool(q and os.path.exists(q))
    sz = img_size(q) if q and os.path.exists(q) else None
    F['og_1200x630'] = sz == (1200, 630)
    out['og_size'] = sz
    # sitemap cobre as páginas
    if fx('sitemap.xml'):
        sm = load(os.path.join(root, 'sitemap.xml'))
        out['sitemap_urls'] = len(re.findall(r'<loc>', sm))
    out['files'] = F
    # páginas: contagem de faltas
    falt = {}
    keys = ['viewport', 'canonical', 'og:title', 'og:description', 'og:image', 'tw_card', 'jsonld', 'theme_color', 'main', 'focus_visible', 'reduced_motion', 'skip']
    for pth in pages:
        pr = audit_page(root, pth, domain)
        rel = os.path.relpath(pth, root)
        if rel.startswith(('adm/', 'novo/')): continue  # painéis e rascunhos: fora do padrão público
        ks = ['viewport', 'theme_color', 'focus_visible', 'reduced_motion'] if rel == '404.html' else keys
        for k in ks:
            if not pr.get(k): falt.setdefault(k, []).append(rel)
        if not pr.get('lang'): falt.setdefault('lang', []).append(rel)
        if not pr.get('desc'): falt.setdefault('desc', []).append(rel)
        if pr.get('h1') != 1: falt.setdefault('h1!=1', []).append(rel)
        for k in ('img_noalt',):
            if pr.get(k): falt.setdefault(k, []).append(rel)
        if pr.get('blank_norel'): falt.setdefault('blank_norel', []).append(rel)
        if pr.get('mixed'): falt.setdefault('mixed', []).append(rel)
    out['faltas_paginas'] = {k: v for k, v in falt.items()}
    return out


def mark(b): return '✓' if b else '✗'


def show(o, full=False):
    if 'erro' in o:
        print('===', o['key'], '—', o['erro']); return
    ir = o['index']; F = o['files']
    print('=== %s · %s · %d páginas · index %s KB · %s' % (o['key'], o['domain'], o['paginas'], ir.get('size_kb', '?'), o.get('commit', '')))
    OPC = ('favicon.svg', 'icon_link_svg', 'README.md')
    falta = [k for k, v in F.items() if not v and k not in OPC]
    print('  ARQUIVOS faltando:', ', '.join(falta) if falta else 'nenhum')
    ik = ['lang', 'viewport', 'title', 'desc', 'canonical', 'og:title', 'og:description', 'og:image', 'og:url', 'og:type', 'og:site_name', 'og:locale', 'tw_card', 'jsonld', 'theme_color', 'color_scheme', 'apple_capable', 'main', 'skip', 'focus_visible', 'reduced_motion', 'theme_ui', 'theme_store', 'theme_fouc', 'refresh_btn']
    print('  INDEX faltando:', ', '.join(k for k in ik if not ir.get(k)) or 'nenhum')
    print('  TEMA: ui=%s guarda=%s semflash=%s dark=%s light=%s sysJS=%s sysCSS=%s themeColorJS=%s' % tuple(mark(ir.get(k)) for k in ['theme_ui', 'theme_store', 'theme_fouc', 'dark_def', 'light_def', 'sys_pref_js', 'sys_pref_css', 'theme_color_js']))
    print('  FUNÇÕES: atualizar=%s som=%s push=%s sw=%s gsc=%s analytics=%s adsense=%s ntfcfg=%s csp=%s' % tuple(mark(ir.get(k)) for k in ['refresh_btn', 'sound', 'push', 'sw', 'gsc', 'analytics', 'adsense', 'ntfcfg', 'csp']))
    print('  IMG: %d (sem alt %d, sem dim %d, sem lazy %d) · h1=%s · blank sem rel=%s · mixed=%s' % (ir.get('img_n', 0), ir.get('img_noalt', 0), ir.get('img_nodim', 0), ir.get('img_nolazy', 0), ir.get('h1'), ir.get('blank_norel'), ir.get('mixed')))
    print('  ÍCONES:', '; '.join('%s %s %s %s' % (r_, h, s or '', ('ok' if ok else 'FALTA') + (str(sz) if sz else '')) for r_, h, s, t, ok, sz in o['icon_links']) or 'nenhum')
    if o.get('manifest'): print('  MANIFEST:', {k: o['manifest'].get(k) for k in ('name', 'short_name', 'display', 'theme_color', 'background_color')}, 'icons', [(i.get('sizes'), i.get('purpose')) for i in o['manifest'].get('icons', [])])
    if o.get('og_size'): print('  OG size', o['og_size'])
    if o.get('sitemap_urls') is not None: print('  sitemap urls', o['sitemap_urls'])
    fp = o['faltas_paginas']
    if fp:
        print('  PÁGINAS com falta:', '; '.join('%s: %d' % (k, len(v)) + (' (' + ', '.join(v[:3]) + ('…' if len(v) > 3 else '') + ')' if len(v) <= 6 or full else '') for k, v in fp.items()))


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    full = '--full' in sys.argv
    jf = None
    if '--json' in sys.argv:
        jf = sys.argv[sys.argv.index('--json') + 1]
        args = [a for a in args if a != jf]
    keys = args or list(SITES)
    res = []
    for k in keys:
        o = audit_site(k); res.append(o); show(o, full)
    if jf:
        json.dump(res, open(jf, 'w'), ensure_ascii=False, indent=1, default=str)
