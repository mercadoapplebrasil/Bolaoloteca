#!/usr/bin/env python3
"""Completa o manifest.webmanifest de cada site (padrão Vila): id, scope, lang, descrição, categorias,
cores do tema claro e ícones 'any' e 'maskable' separados. Mantém o que já existe. Uso: manifestos.py [site ...]"""
import os, sys, json

ROOT = os.environ.get('SITES_ROOT', '/home/claude')
# dir, nome, curto, descrição, cor da barra (theme), fundo da página (claro), categorias, pasta dos ícones
M = {
    'bolaoloteca': ('bolaoloteca', 'Bolão Loteca', 'Bolão Loteca', 'Bolão da Loteca (Loteria Esportiva) da Lotérica da Avenida: palpites, placar ao vivo e notificações.', '#0a0a0a', '#f4efe7', ['sports', 'entertainment'], ''),
    'lotoavenida': ('lotoavenida', 'Lotérica da Avenida', 'Lotérica Avenida', 'Lotérica da Avenida, em Pirassununga/SP: horário, bolões abertos e todas as loterias da Caixa.', '#163A8F', '#FBF6EC', ['lifestyle', 'finance'], ''),
    'goldopeixe': ('goldopeixe', 'Gol do Peixe', 'Gol do Peixe', 'Notícias, jogos e agenda do Santos, com fonte. Site de torcedor.', '#0b0c0b', '#f3f4f2', ['sports', 'news'], ''),
    'carnitabbq': ('carnitabbq1', 'Carnitas BBQ', 'Carnitas BBQ', 'Carnes defumadas em Pirassununga/SP, embaladas a vácuo. Peça pelo WhatsApp.', '#6b1616', '#efe9de', ['food', 'shopping'], ''),
    'mercadoapple': ('site-mercadoapple', 'Mercado Apple Brasil', 'Mercado Apple', None, '#ffffff', '#ffffff', ['shopping'], 'img/w/'),
    'jcled': ('jcledmidia', 'JC LED · Painel da Avenida', 'JC LED', 'O painel de LED da Lotérica da Avenida, em Pirassununga/SP. Anuncie a sua marca.', '#FFFFFF', '#FFFFFF', ['business'], ''),
    'timenovermelho': ('timenovermelho', 'Time no Vermelho', 'No Vermelho', None, '#c8102e', '#ffffff', ['sports', 'news'], ''),
    'folhinha': ('folhinhadobrasil', 'Folhinha do Brasil', 'Folhinha', 'As próximas datas do Brasil, contadas dia a dia: governo, Congresso e economia.', '#00843d', '#ffffff', ['news', 'politics'], ''),
    'betrack': ('betrack', 'BetTrack', 'BetTrack', 'Há quantos dias o Brasil está sem bets legais, o prazo da MP no Congresso e a linha do tempo.', '#16223f', '#f3f4f7', ['news'], ''),
}


def run(k):
    d, nome, curto, desc, theme, bg, cats, ip = M[k]
    path = os.path.join(ROOT, d, 'manifest.webmanifest')
    j = json.load(open(path, encoding='utf-8')) if os.path.exists(path) else {}
    j['name'] = j.get('name') or nome
    j['short_name'] = j.get('short_name') or curto
    if desc and not j.get('description'): j['description'] = desc
    j['lang'] = 'pt-BR'
    j.setdefault('id', '/')
    j.setdefault('start_url', '/')
    j.setdefault('scope', '/')
    j['display'] = 'standalone'
    j['background_color'] = bg
    j['theme_color'] = theme
    j['categories'] = cats
    icons = []
    seen_any = set()
    for i in j.get('icons', []):
        p = (i.get('purpose') or 'any')
        if i.get('sizes') == 'any': icons.append(i); continue
        if 'maskable' in p and 'any' in p: i = dict(i, purpose='any')
        if 'maskable' in (i.get('purpose') or ''): continue  # será refeito abaixo
        i = dict(i); i['purpose'] = 'any'; seen_any.add(i['sizes']); icons.append(i)
    base = ('/' + ip) if ip else '/'
    for sz in ('192x192', '512x512'):
        if sz not in seen_any:
            icons.append({'src': base + 'icon-%s.png' % sz.split('x')[0], 'sizes': sz, 'type': 'image/png', 'purpose': 'any'})
    if os.path.exists(os.path.join(ROOT, d, ip, 'icon-maskable-512.png')):
        icons.append({'src': base + 'icon-maskable-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'})
    j['icons'] = icons
    # ordem legível
    ordem = ['id', 'name', 'short_name', 'description', 'lang', 'start_url', 'scope', 'display', 'background_color', 'theme_color', 'categories', 'icons']
    out = {k2: j[k2] for k2 in ordem if k2 in j}
    out.update({k2: v for k2, v in j.items() if k2 not in out})
    json.dump(out, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=2); open(path, 'a').write('\n')
    return [(i['sizes'], i.get('purpose'), i['src']) for i in icons]


if __name__ == '__main__':
    for k in (sys.argv[1:] or list(M)):
        print(k, run(k))
