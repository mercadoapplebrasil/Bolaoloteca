#!/usr/bin/env python3
"""Coloca o /extras.js (sons, Compartilhar no menu, página sempre nova) em todos os sites.

Copia scripts/extras.js para a raiz de cada site e põe a tag antes do </body> das páginas da lista.
Folhinha e BetTrack: a tag entra pelo passo 16 do tools/aplicar-padrao.py (a rotina mantém).
Mercado Apple e Mercado X: a tag vai no tools/index.src.html e o build gera a página.
Time no Vermelho: também no scripts/menu-clube.html, que entra nas páginas dos clubes.
Rodar de novo não duplica (marca <!--xtr-->). Mudou o extras.js? Suba V para o aparelho baixar o novo.
"""
import os, shutil, subprocess, sys

BASE = '/home/claude'
V = '4'
TAG = '<!--xtr--><script src="/extras.js?v=%s" defer></script>' % V

SITES = {
    'folhinhadobrasil': dict(padrao=True),
    'betrack': dict(padrao=True),
    'timenovermelho': dict(paginas=['index.html', 'scripts/menu-clube.html'], depois=['node scripts/gerar-paginas.mjs']),
    'site-mercadoapple': dict(paginas=['tools/index.src.html'], depois=['python3 tools/build.py']),
    'mercadoxbrasil': dict(paginas=['tools/index.src.html'], depois=['python3 tools/build.py']),
    'roosterfighterbrasil': dict(paginas=['index.html']),
    'carnitabbq1': dict(paginas=['index.html']),
    'jcledmidia': dict(paginas=['index.html']),
    'goldopeixe': dict(paginas=['index.html']),
    'lotoavenida': dict(paginas=['index.html', 'boloes/index.html', 'acumulou/index.html']),
    'bolaoloteca': dict(paginas=['index.html']),
}

PASSO = '''    # 16) extras.js (10/12/2026): sons curtos, "Compartilhar o site" no menu e página sempre nova no web app
    add('</body>', %r + '\\n</body>', '/extras.js')
'''


def poe_tag(p):
    h = open(p, encoding='utf-8').read()
    if '/extras.js' in h:
        import re
        h2 = re.sub(r'<!--xtr--><script src="/extras\.js\?v=\w+" defer></script>', TAG, h)
        if h2 != h:
            open(p, 'w', encoding='utf-8').write(h2); return 'versão trocada'
        return 'já tinha'
    if p.endswith('menu-clube.html'):
        h = h.rstrip('\n') + '\n' + TAG + '\n'
    else:
        if h.count('</body>') != 1:
            return '</body> achado %d vezes' % h.count('</body>')
        h = h.replace('</body>', TAG + '\n</body>', 1)
    open(p, 'w', encoding='utf-8').write(h)
    return 'tag posta'


for site, c in SITES.items():
    if len(sys.argv) > 1 and site not in sys.argv[1:]:
        continue
    d = os.path.join(BASE, site)
    shutil.copy(os.path.join(BASE, 'scripts', 'extras.js'), os.path.join(d, 'extras.js'))
    msgs = []
    if c.get('padrao'):
        ap = os.path.join(d, 'tools', 'aplicar-padrao.py')
        s = open(ap, encoding='utf-8').read()
        if '16) extras.js' not in s:
            alvo = '    # 8) notificações (10/12/2026)'
            s = s.replace(alvo, PASSO % TAG + alvo, 1)
            open(ap, 'w', encoding='utf-8').write(s)
        import re
        s2 = re.sub(r'/extras\.js\?v=\w+', '/extras.js?v=' + V, open(ap, encoding='utf-8').read())
        open(ap, 'w', encoding='utf-8').write(s2)
        msgs.append('index.html: ' + poe_tag(os.path.join(d, 'index.html')))  # troca a versão se já tiver
        r = subprocess.run(['python3', 'tools/aplicar-padrao.py'], cwd=d, capture_output=True, text=True)
        msgs.append((r.stdout + r.stderr).strip())
    for p in c.get('paginas', []):
        msgs.append(p + ': ' + poe_tag(os.path.join(d, p)))
    for cmd in c.get('depois', []):
        r = subprocess.run(cmd, shell=True, cwd=d, capture_output=True, text=True)
        msgs.append(cmd + ': ' + ('ok' if r.returncode == 0 else 'ERRO ' + (r.stderr or r.stdout)[-300:]))
    print(site + ' →', ' | '.join(msgs))
