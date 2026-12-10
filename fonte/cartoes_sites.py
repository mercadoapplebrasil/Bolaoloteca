"""Cartão de site padrão (10/12/2026): o mesmo cartão em todo lugar em que um site indica outro.

Cartão: símbolo do site num quadrado branco, nome, uma linha do que é, domínio e seta; fundo na cor do site.
O bloco fica entre <!--sc--> e <!--/sc--> (estilo junto) e é igual em todos os sites.

Uso: python3 cartoes_sites.py <arquivo.html> <lugar> <site> [<site> ...] [--bloco-em <arquivo>]
  lugar: "sites"  troca o <div class="sites">…</div> da seção #outros (Folhinha e BetTrack)
         "antes-rodape"  cria a seção "Acompanhe também" antes do <footer (Time no Vermelho)
Sites: folhinha, bettrack, tnv
"""
import sys, re, os, base64, html

RAIZ = '/home/claude'
CARTOES = {
    'folhinha': dict(nome='Folhinha do Brasil', desc='As próximas datas do governo, do Congresso e da economia',
                     url='https://folhinhadobrasil.com.br/', icone='folhinhadobrasil/favicon.svg', fundo='#00702f', texto='#ffffff'),
    'bettrack': dict(nome='Bet<i>Track</i>', desc='A contagem para o fim das bets no Brasil',
                     url='https://betrack.com.br/', icone='betrack/favicon.svg', fundo='#16223f', texto='#f5f6f9'),
    'tnv': dict(nome='Time no Vermelho', desc='Os clubes brasileiros proibidos de contratar e as dívidas de cada um',
                url='https://timenovermelho.com.br/', icone='timenovermelho/favicon.svg', fundo='#c8102e', texto='#ffffff'),
}

CSS = '''<style>
.sc-lista{display:grid;grid-template-columns:minmax(0,1fr);gap:12px;margin:14px 0 0;padding:0}
@media(min-width:720px){.sc-lista{grid-template-columns:repeat(2,minmax(0,1fr))}}
a.sc{display:flex;align-items:center;gap:14px;padding:14px 16px;border-radius:18px;border:2px solid transparent;text-decoration:none;
 font-family:system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;line-height:1.35;text-align:left;text-transform:none;letter-spacing:0}
a.sc:hover,a.sc:focus-visible{border-color:#ffd23f;outline:none}
a.sc:focus-visible{box-shadow:0 0 0 3px #2f7bf5}
.sc-ic{flex:none;width:56px;height:56px;border-radius:14px;background:#fff;display:flex;align-items:center;justify-content:center;box-shadow:0 2px 8px rgba(0,0,0,.2)}
.sc-ic img{width:40px;height:40px;display:block}
.sc-tx{flex:1;min-width:0;display:flex;flex-direction:column;gap:2px}
a.sc .sc-tx b{font-size:19px;font-weight:800;line-height:1.2;color:inherit;font-family:inherit;text-transform:none}
a.sc .sc-tx b i{font-style:normal;color:#ff9a5c}
a.sc .sc-tx span{font-size:15px;color:inherit;opacity:.95}
a.sc .sc-tx small{font-size:13px;font-weight:700;color:inherit;opacity:.9}
.sc-seta{flex:none;font-size:22px;line-height:1;opacity:.9}
</style>
'''


def icone(caminho):
    dados = open(os.path.join(RAIZ, caminho), 'rb').read()
    return 'data:image/svg+xml;base64,' + base64.b64encode(dados).decode()


def cartao(k):
    c = CARTOES[k]
    dom = c['url'].split('//')[1].rstrip('/')
    return ('<a class="sc" href="%s" rel="noopener" style="background:%s;color:%s">'
            '<span class="sc-ic"><img src="%s" alt="" width="40" height="40"></span>'
            '<span class="sc-tx"><b>%s</b><span>%s</span><small>%s</small></span>'
            '<span class="sc-seta" aria-hidden="true">→</span></a>') % (
        c['url'], c['fundo'], c['texto'], icone(c['icone']), c['nome'], html.escape(c['desc']), dom)


def bloco(keys):
    return '<!--sc-->\n' + CSS + '<div class="sc-lista">\n' + '\n'.join(cartao(k) for k in keys) + '\n</div>\n<!--/sc-->'


def aplicar(arq, lugar, keys, salvar=None):
    s = open(arq, encoding='utf-8').read()
    b = bloco(keys)
    if '<!--sc-->' in s:
        s = re.sub(r'<!--sc-->.*?<!--/sc-->', lambda m: b, s, count=1, flags=re.S)
    elif lugar == 'sites':
        i = s.index('id="outros"')
        m = re.compile(r'<div class="sites">.*?</div>', re.S).search(s, i)
        assert m, 'cartões antigos não achados'
        s = s[:m.start()] + b + s[m.end():]
    elif lugar == 'antes-rodape':
        sec = ('<section id="outros" aria-labelledby="t-out" class="wrap" style="padding-bottom:28px">\n'
               '<h2 id="t-out">Acompanhe também</h2>\n<p style="margin:0;color:var(--mut)">Outros sites com a mesma ideia: o que está acontecendo, dia a dia.</p>\n'
               + b + '\n</section>\n')
        i = s.index('<footer')
        j = s.rfind('<style>', 0, i)
        pos = j if j > 0 and i - j < 1500 else i
        s = s[:pos] + sec + s[pos:]
    open(arq, 'w', encoding='utf-8').write(s)
    if salvar:
        open(salvar, 'w', encoding='utf-8').write(b)
    print('ok', arq, keys)


if __name__ == '__main__':
    a = sys.argv[1:]
    salvar = None
    if '--bloco-em' in a:
        i = a.index('--bloco-em'); salvar = a[i + 1]; del a[i:i + 2]
    aplicar(a[0], a[1], a[2:], salvar)
