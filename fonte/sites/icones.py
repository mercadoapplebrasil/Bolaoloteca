#!/usr/bin/env python3
"""Gera os ícones que faltam em cada site (padrão Vila): favicon.ico, icon-192/512, apple-touch, maskable.
Só cria o que não existe (use --force para refazer). Uso: icones.py [site ...] [--force]
"""
import os, re, sys, subprocess
from urllib.parse import unquote
from PIL import Image

ROOT = os.environ.get('SITES_ROOT', '/home/claude')
BETRACK_SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120"><defs><clipPath id="bt-c"><rect width="120" height="120" rx="26"/></clipPath></defs><g clip-path="url(#bt-c)"><rect width="120" height="120" fill="#FF7A33"/><g fill="#0D1528"><path d="M0 24 L24 35 L0 45Z"/><path d="M0 60 L20 68 L0 77Z"/><path d="M120 24 L96 35 L120 45Z"/><path d="M120 60 L100 68 L120 77Z"/><path d="M50 0 L60 24 L70 0Z"/><path d="M33 0 L40 15 L47 0Z"/><path d="M73 0 L80 15 L87 0Z"/></g><ellipse cx="45.5" cy="52" rx="8.6" ry="10.5" fill="#FFFFFF"/><ellipse cx="74.5" cy="52" rx="8.6" ry="10.5" fill="#FFFFFF"/><circle cx="47" cy="54.5" r="4.9" fill="#0D1528"/><circle cx="73" cy="54.5" r="4.9" fill="#0D1528"/><circle cx="48.6" cy="52.6" r="1.5" fill="#FFFFFF"/><circle cx="74.6" cy="52.6" r="1.5" fill="#FFFFFF"/><path d="M38 72 Q45.5 80 53 72 M67 72 Q74.5 80 82 72" stroke="#0D1528" stroke-width="4" fill="none" stroke-linecap="round"/><rect x="3" y="10" width="9" height="100" rx="4.5" fill="#16223F"/><rect x="4.5" y="13" width="2.4" height="94" rx="1.2" fill="#FFFFFF" opacity=".2"/><rect x="27" y="10" width="9" height="100" rx="4.5" fill="#16223F"/><rect x="28.5" y="13" width="2.4" height="94" rx="1.2" fill="#FFFFFF" opacity=".2"/><rect x="55.5" y="10" width="9" height="100" rx="4.5" fill="#16223F"/><rect x="57.0" y="13" width="2.4" height="94" rx="1.2" fill="#FFFFFF" opacity=".2"/><rect x="84" y="10" width="9" height="100" rx="4.5" fill="#16223F"/><rect x="85.5" y="13" width="2.4" height="94" rx="1.2" fill="#FFFFFF" opacity=".2"/><rect x="108" y="10" width="9" height="100" rx="4.5" fill="#16223F"/><rect x="109.5" y="13" width="2.4" height="94" rx="1.2" fill="#FFFFFF" opacity=".2"/><rect x="0" y="8" width="120" height="9" fill="#16223F"/><rect x="0" y="103" width="120" height="9" fill="#16223F"/></g></svg>'  # 12/12/2026: tigre atrás das grades (escolha do Vila)

# icondir: onde ficam os PNG de ícone (relativo à raiz do site). raster: maior PNG existente. svg: arquivo vetorial.
SITES = {
    'bolaoloteca': dict(raster='icon-512.png', icondir='', svg='favicon.svg'),
    'lotoavenida': dict(raster='icon-512.png', icondir='', svg='logo.svg'),
    'goldopeixe': dict(raster='icon-512.png', icondir=''),
    'carnitabbq1': dict(raster='img/logo.png', icondir='', basic_from=('img/logo-192.png', 'img/logo.png')),
    'site-mercadoapple': dict(raster='img/w/icon-512.png', icondir='img/w'),
    'jcledmidia': dict(raster='icon-512.png', icondir='', svg_extract='favicon.svg'),
    'timenovermelho': dict(raster='icon-512.png', icondir='', svg='favicon.svg'),
    'folhinhadobrasil': dict(icondir='', svg_extract='favicon.svg', from_svg=True, bg='#e9f6ed', glyph=0.86),
    'betrack': dict(icondir='', svg_new=BETRACK_SVG, svg_name='favicon.svg', from_svg=True, bg='#16223f', glyph=1.0),
}


def hex2rgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def render_svg(path, size):
    out = '/tmp/_ico_%d.png' % size
    subprocess.run(['rsvg-convert', '-w', str(size), '-h', str(size), path, '-o', out], check=True)
    return Image.open(out).convert('RGBA')


def edge_color(im):
    w, h = im.size
    for pt in ((4, 4), (w // 2, 4), (w - 5, 4)):
        r, g, b, a = im.getpixel(pt)
        if a > 200: return (r, g, b)
    return (255, 255, 255)


def compose(glyph, size, bg, scale):
    canvas = Image.new('RGBA', (size, size), tuple(bg) + (255,))
    g = glyph.resize((int(size * scale), int(size * scale)), Image.LANCZOS)
    canvas.alpha_composite(g, ((size - g.width) // 2, (size - g.height) // 2))
    return canvas


def save(im, path, force, log):
    if os.path.exists(path) and not force: return
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    if path.endswith('.ico'):
        base = im.resize((256, 256), Image.LANCZOS)
        base.save(path, sizes=[(16, 16), (32, 32), (48, 48)])
    else:
        im.save(path, optimize=True)
    log.append(os.path.relpath(path, ROOT))


def run(site, force=False):
    c = SITES[site]; root = os.path.join(ROOT, site); log = []
    P = lambda *a: os.path.join(root, *a)
    idir = c['icondir']
    # 1) vetor
    svg = None
    if c.get('svg'): svg = P(c['svg'])
    if c.get('svg_extract'):
        svg = P(c['svg_extract'])
        if not os.path.exists(svg) or force:
            html = open(P('index.html'), encoding='utf-8').read()
            m = re.search(r'<link rel="icon"[^>]*href="data:image/svg\+xml,([^"]+)"', html)
            if m:
                open(svg, 'w', encoding='utf-8').write(unquote(m.group(1))); log.append(os.path.relpath(svg, ROOT))
    if c.get('svg_new'):
        svg = P(c['svg_name'])
        if not os.path.exists(svg) or force:
            open(svg, 'w', encoding='utf-8').write(c['svg_new']); log.append(os.path.relpath(svg, ROOT))
    # 2) imagem-base 512
    if c.get('from_svg'):
        glyph = render_svg(svg, 1024)
        bg = hex2rgb(c['bg']); gs = c.get('glyph', 1.0)
        base = compose(glyph, 512, bg, gs) if gs < 1.0 else glyph.resize((512, 512), Image.LANCZOS)
        base_any = base
        apple = compose(glyph, 180, bg, gs) if gs < 1.0 else compose(glyph, 180, bg, 1.0)
    else:
        base = Image.open(P(c['raster'])).convert('RGBA')
        base_any = base
        apple = None
    # 3) arquivos
    if c.get('basic_from'):
        for out, src in (('icon-192.png', c['basic_from'][0]), ('icon-512.png', c['basic_from'][1])):
            save(Image.open(P(src)).convert('RGBA'), P(idir, out), force, log)
    if c.get('from_svg'):
        save(base_any.resize((192, 192), Image.LANCZOS), P(idir, 'icon-192.png'), force, log)
        save(base_any, P(idir, 'icon-512.png'), force, log)
        save(base_any.resize((32, 32), Image.LANCZOS), P(idir, 'favicon-32.png'), force, log)
        save(apple, P(idir, 'apple-touch-icon.png'), force, log)
    save(base_any, P('favicon.ico'), force, log)
    if not c.get('from_svg'):
        save(base_any.resize((32, 32), Image.LANCZOS), P(idir, 'favicon-32.png'), force, log)
        save(compose(base_any, 180, edge_color(base_any), 1.0), P(idir, 'apple-touch-icon.png'), force, log)
    # 4) maskable: ícone a 66% sobre fundo cheio da cor da borda
    bgc = edge_color(base_any) if not c.get('bg') else hex2rgb(c['bg'])
    mk = compose(base_any if not c.get('from_svg') else render_svg(svg, 1024), 512, bgc, 0.66 if not c.get('from_svg') else 0.62)
    save(mk, P(idir, 'icon-maskable-512.png'), force, log)
    return log


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    force = '--force' in sys.argv
    for s in (args or list(SITES)):
        print(s, run(s, force))
