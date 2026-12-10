#!/usr/bin/env python3
"""Aplica o padrão de cabeçalho dos sites Vila em páginas HTML, de forma idempotente.

Só ACRESCENTA o que falta, dentro de um bloco <!--padrao-->...<!--/padrao--> no fim do <head>:
  ícones (ico, svg, png 32, apple-touch), manifest, meta de app (iOS/Android), og:site_name, og:locale,
  og:image:alt, twitter:card/title/description/image, noindex quando pedido.
No <body>: link "Ir para o conteúdo" (e id="conteudo" no <main>).
Uso: padrao_site.py [site ...] [--dry]
"""
import os, re, sys, json

ROOT = os.environ.get('SITES_ROOT', '/home/claude')
SKIP_CSS = ('.pular{position:absolute;left:12px;top:-80px;z-index:99999;background:#fff;color:#111;padding:10px 16px;'
            'border-radius:10px;font:600 15px/1.2 system-ui,-apple-system,"Segoe UI",sans-serif;text-decoration:none;'
            'box-shadow:0 4px 18px rgba(0,0,0,.35)}.pular:focus{top:12px;outline:3px solid #1a73e8}')

# nome: og:site_name; apple: título na Tela de Início; alt: texto da imagem de compartilhamento
CFG = {
    'bolaoloteca': dict(dir='bolaoloteca', nome='Bolão Loteca', apple='Bolão Loteca', alt='Bolão Loteca: palpites e placar ao vivo da Loteria Esportiva', pages=['index.html']),
    'lotoavenida': dict(dir='lotoavenida', nome='Lotérica da Avenida', apple='Lotérica Avenida', alt='Lotérica da Avenida, em Pirassununga/SP', pages=['index.html', 'boloes/index.html']),
    'goldopeixe': dict(dir='goldopeixe', nome='Gol do Peixe', apple='Gol do Peixe', alt='Gol do Peixe: notícias, jogos e agenda do Santos', pages=['index.html']),
    'carnitabbq': dict(dir='carnitabbq1', nome='Carnitas BBQ', apple='Carnitas BBQ', alt='Carnitas BBQ: carnes defumadas em Pirassununga/SP', pages=['index.html']),
    'mercadoapple': dict(dir='site-mercadoapple', nome='Mercado Apple Brasil', apple='Mercado Apple', alt='Mercado Apple Brasil: iPhone, iPad, Mac e Apple Watch em Pirassununga', pages=['tools/index.src.html']),
    'jcled': dict(dir='jcledmidia', nome='JC LED', apple='JC LED', alt='JC LED, Painel da Avenida, Pirassununga/SP', pages=['index.html']),
    'timenovermelho': dict(dir='timenovermelho', nome='Time no Vermelho', apple='No Vermelho', alt='Time no Vermelho: os clubes brasileiros proibidos de registrar jogadores', pages=['index.html']),
    'folhinha': dict(dir='folhinhadobrasil', nome='Folhinha do Brasil', apple='Folhinha', alt='Folhinha do Brasil: as próximas datas do Brasil, contadas dia a dia', pages=['index.html']),
    'betrack': dict(dir='betrack', nome='BetTrack', apple='BetTrack', alt='BetTrack: há quantos dias o Brasil está sem bets legais', pages=['index.html']),
}


def attr(tag, name):
    m = re.search(r'\b' + re.escape(name) + r'\s*=\s*(?:"([^"]*)"|\'([^\']*)\')', tag, re.I)
    return (m.group(1) if m.group(1) is not None else m.group(2)) if m else None


def esc(s):
    return s.replace('&', '&amp;').replace('"', '&quot;')


def padrao(site, rel, dry=False):
    c = CFG[site]; root = os.path.join(ROOT, c['dir']); path = os.path.join(root, rel)
    html = open(path, encoding='utf-8').read()
    # remove bloco antigo
    html = re.sub(r'<!--padrao-->.*?<!--/padrao-->\s*', '', html, flags=re.S)
    html = re.sub(r'<a class="pular"[^>]*>[^<]*</a>\s*', '', html)
    tem_skip = bool(re.search(r'<a[^>]*class="skip"', html))
    m = re.search(r'<head[^>]*>(.*?)</head>', html, re.S | re.I)
    head = m.group(1)
    if os.path.exists(os.path.join(root, 'favicon.svg')):
        novo = re.sub(r'<link rel="icon"[^>]*href="data:image/svg\+xml,[^"]*"[^>]*>\s*', '', html)
        if novo != html:
            html = novo; m = re.search(r'<head[^>]*>(.*?)</head>', html, re.S | re.I); head = m.group(1)
    metas = re.findall(r'<meta\s[^>]*>', head, re.I)
    links = re.findall(r'<link\s[^>]*>', head, re.I)
    M = {}
    for t in metas:
        k = (attr(t, 'name') or attr(t, 'property') or attr(t, 'http-equiv') or '').lower()
        if k and k not in M: M[k] = attr(t, 'content') or ''
    add = []
    fx = lambda p: os.path.exists(os.path.join(root, p))
    # ----- ícones
    def has_icon(pred):
        for t in links:
            r = (attr(t, 'rel') or '').lower(); h = attr(t, 'href') or ''
            if 'icon' in r.split() and pred(h, t): return True
        return False
    iconpath = lambda name: ('img/w/' + name) if c['dir'] == 'site-mercadoapple' and name != 'favicon.ico' else name
    if fx('favicon.ico') and not has_icon(lambda h, t: '.ico' in h.split('?')[0][-5:] or 'x-icon' in t):
        add.append('<link rel="icon" href="/favicon.ico" sizes="any">')
    if fx('favicon.svg') and not has_icon(lambda h, t: h.split('?')[0].endswith('.svg') and not h.startswith('data:')):
        add.append('<link rel="icon" type="image/svg+xml" href="/favicon.svg">')
    if fx(iconpath('favicon-32.png')) and not has_icon(lambda h, t: '32' in h and h.split('?')[0].endswith('.png')):
        add.append('<link rel="icon" type="image/png" sizes="32x32" href="/%s">' % iconpath('favicon-32.png'))
    if fx(iconpath('apple-touch-icon.png')) and not any('apple-touch-icon' in (attr(t, 'rel') or '') for t in links):
        add.append('<link rel="apple-touch-icon" sizes="180x180" href="/%s">' % iconpath('apple-touch-icon.png'))
    if fx('manifest.webmanifest') and not any('manifest' in (attr(t, 'rel') or '') for t in links):
        add.append('<link rel="manifest" href="/manifest.webmanifest">')
    # ----- app (iOS e Android)
    if 'apple-mobile-web-app-capable' not in M: add.append('<meta name="apple-mobile-web-app-capable" content="yes">')
    if 'mobile-web-app-capable' not in M: add.append('<meta name="mobile-web-app-capable" content="yes">')
    if 'apple-mobile-web-app-status-bar-style' not in M: add.append('<meta name="apple-mobile-web-app-status-bar-style" content="default">')
    if 'apple-mobile-web-app-title' not in M: add.append('<meta name="apple-mobile-web-app-title" content="%s">' % esc(c['apple']))
    # ----- compartilhamento
    if 'og:site_name' not in M: add.append('<meta property="og:site_name" content="%s">' % esc(c['nome']))
    if 'og:locale' not in M: add.append('<meta property="og:locale" content="pt_BR">')
    if 'og:image' in M and 'og:image:alt' not in M: add.append('<meta property="og:image:alt" content="%s">' % esc(c['alt']))
    if 'twitter:card' not in M: add.append('<meta name="twitter:card" content="summary_large_image">')
    ttl = re.search(r'<title>(.*?)</title>', head, re.S)
    if 'twitter:title' not in M and (M.get('og:title') or ttl): add.append('<meta name="twitter:title" content="%s">' % (esc(M['og:title']) if M.get('og:title') and '&amp;' not in M['og:title'] else (M.get('og:title') or ttl.group(1).strip().replace('"', '&quot;'))))
    if 'twitter:description' not in M and (M.get('og:description') or M.get('description')): add.append('<meta name="twitter:description" content="%s">' % (M.get('og:description') or M.get('description')))
    if 'twitter:image' not in M and M.get('og:image'): add.append('<meta name="twitter:image" content="%s">' % M['og:image'])
    # ----- css do link "pular"
    block = '<!--padrao-->\n' + '\n'.join(add) + ('\n' if add else '') + ('' if tem_skip else '<style id="padrao">' + SKIP_CSS + '</style>\n') + '<!--/padrao-->\n'
    html = html.replace('</head>', block + '</head>', 1)
    # ----- link pular + id no main
    alvo = 'conteudo'
    mm = re.search(r'<main\b([^>]*)>', html)
    if mm:
        idm = re.search(r'\bid\s*=\s*"([^"]*)"', mm.group(1))
        if idm: alvo = idm.group(1)
        else: html = html.replace(mm.group(0), '<main id="conteudo"%s>' % mm.group(1), 1)
    else:
        alvo = None
    if alvo and not tem_skip:
        html = re.sub(r'(<body\b[^>]*>)', r'\1\n<a class="pular" href="#%s">Ir para o conteúdo</a>' % alvo, html, count=1)
    if not dry: open(path, 'w', encoding='utf-8').write(html)
    return add, bool(alvo)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    dry = '--dry' in sys.argv
    for s in (args or list(CFG)):
        for rel in CFG[s]['pages']:
            add, skip = padrao(s, rel, dry)
            print('%s/%s: +%d tags; link pular=%s' % (s, rel, len(add), 'sim' if skip else 'NÃO (sem <main>)'))
            for a in add: print('    ', a[:150])
