"""Gera o kit de cada marca em /home/claude/marca/out/<pasta>/: SVG, PNG e o guia em PDF."""
import os, sys, shutil, html as H
from playwright.sync_api import sync_playwright
from marcas import MARCAS
from compor import logo_horizontal, logo_empilhado, simbolo, perfil

OUT = '/home/claude/marca/out'
DATA = '9 de dezembro de 2026'


def hex2rgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def lum(h):
    def c(v):
        v /= 255; return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = hex2rgb(h); return 0.2126 * c(r) + 0.7152 * c(g) + 0.0722 * c(b)


def tinta_sobre(h):
    return '#111111' if lum(h) > 0.4 else '#FFFFFF'


def png(pg, svg, w, h, destino, escala):
    pg.set_viewport_size({'width': max(1, round(w)), 'height': max(1, round(h))})
    pg.set_content(f'<html><body style="margin:0;background:transparent">'
                   f'<div style="width:{w}px;height:{h}px">{svg.replace("<svg ", "<svg style=\"display:block;width:100%;height:100%\" ", 1)}</div></body></html>')
    pg.screenshot(path=destino, omit_background=True, clip={'x': 0, 'y': 0, 'width': round(w), 'height': round(h)})


def guia_html(m, arquivos, svgs):
    fontes_css = ''
    for nome, pesos, uso, arq in m['fontes']:
        if arq:
            fontes_css += f"@font-face{{font-family:'G-{nome}';src:url('file://{arq}') format('woff2')}}\n"
    inter = '/tmp/fs2/node_modules/@fontsource/inter/files/inter-latin-{}-normal.woff2'
    for w in (400, 600, 800):
        fontes_css += f"@font-face{{font-family:'GInter';font-weight:{w};src:url('file://{inter.format(w)}') format('woff2')}}\n"
    disp = f"'G-{m['fontes'][0][0]}'" if m['fontes'][0][3] else "-apple-system,'GInter'"
    principal_escuro = m.get('principal') == 'escuro'
    cor_fundo_p = m['fundo_escuro'] if principal_escuro else '#FFFFFF'

    def bloco(svg, fundo, alt, classe=''):
        s = svg.replace('<svg ', f'<svg role="img" aria-label="{H.escape(alt)}" ', 1)
        return f'<div class="painel {classe}" style="background:{fundo}">{s}</div>'

    paleta = ''.join(
        f'<div class="cor"><div class="am" style="background:{hx};color:{tinta_sobre(hx)}">{hx}</div>'
        f'<b>{H.escape(n)}</b><span>RGB {", ".join(map(str, hex2rgb(hx)))}</span><span>{H.escape(u)}</span></div>'
        for n, hx, u in m['paleta'])
    tipos = ''.join(
        f'<div class="tipo"><div class="amostra" style="font-family:{("&#39;G-" + n + "&#39;") if a else "-apple-system,GInter"}">Aa Bb Cc 123</div>'
        f'<b>{H.escape(n)}</b><span>{H.escape(p)} · {H.escape(u)}</span></div>'
        for n, p, u, a in m['fontes'])
    usos = ''.join(f'<li>{H.escape(u)}</li>' for u in m['uso'])
    arqs = ''.join(f'<li>{H.escape(a)}</li>' for a in arquivos)

    if m.get('sem_logo'):
        topo = bloco(svgs['simbolo'], '#FFFFFF', 'Selo do ' + m['nome'], 'grande quadrado')
        linha2 = ''
    else:
        topo = bloco(svgs['principal'], cor_fundo_p, 'Logo do ' + m['nome'], 'grande')
        linha2 = (bloco(svgs['secundario'], '#FFFFFF' if principal_escuro else m['fundo_escuro'],
                        'Logo em fundo ' + ('claro' if principal_escuro else 'escuro'), 'meio')
                  + bloco(svgs['empilhado'], '#FFFFFF' if not principal_escuro else m['fundo_escuro'], 'Logo empilhado', 'meio pq'))
    simb = svgs['simbolo']
    tamanhos = ''.join(f'<div class="tam"><div style="width:{t}px;height:{t}px">{simb.replace("<svg ", "<svg style=\"width:100%;height:100%\" ", 1)}</div><span>{t} px</span></div>' for t in (96, 48, 32, 16))
    return f'''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><style>
{fontes_css}
@page{{size:A4;margin:0}}
*{{box-sizing:border-box}}
body{{margin:0;font-family:'GInter',sans-serif;color:#15171c;font-size:10.5pt;line-height:1.45}}
.pag{{width:210mm;height:297mm;padding:16mm 16mm 14mm;position:relative;page-break-after:always;overflow:hidden}}
.pag:last-child{{page-break-after:auto}}
.rot{{font-size:8.5pt;letter-spacing:.14em;text-transform:uppercase;color:#6b7080;font-weight:600}}
h1{{font-family:{disp};font-size:30pt;line-height:1.05;margin:2mm 0 1mm;font-weight:800}}
.dom{{color:#6b7080;margin:0 0 7mm}}
h2{{font-size:11pt;letter-spacing:.06em;text-transform:uppercase;margin:0 0 3mm;font-weight:800}}
.painel{{border-radius:5mm;display:flex;align-items:center;justify-content:center;border:1px solid #e3e5ea}}
.painel svg{{max-width:100%;height:auto;display:block}}
.grande{{height:78mm;padding:12mm 14mm}}
.grande svg{{max-height:54mm;width:auto}}
.quadrado svg{{max-height:62mm}}
.linha{{display:grid;grid-template-columns:1.25fr .75fr;gap:5mm;margin-top:5mm}}
.meio{{height:46mm;padding:8mm}}
.meio svg{{max-height:30mm;width:auto}}
.pq svg{{max-height:34mm}}
.simbs{{display:flex;align-items:flex-end;gap:7mm;margin-top:6mm;padding:6mm;border:1px solid #e3e5ea;border-radius:5mm}}
.tam{{display:flex;flex-direction:column;align-items:center;gap:2mm;font-size:8pt;color:#6b7080}}
.conc{{margin-top:6mm;font-size:11pt;max-width:165mm}}
.cores{{display:grid;grid-template-columns:repeat(4,1fr);gap:4mm}}
.cor{{display:flex;flex-direction:column;gap:.6mm;font-size:8.5pt;color:#4a4f5c}}
.cor b{{color:#15171c;font-size:9.5pt}}
.am{{height:19mm;border-radius:3mm;border:1px solid rgba(0,0,0,.08);display:flex;align-items:flex-end;padding:2mm 2.5mm;font-weight:700;font-size:9pt;margin-bottom:1.2mm}}
.tipos{{display:grid;grid-template-columns:repeat(3,1fr);gap:5mm}}
.tipo{{display:flex;flex-direction:column;gap:1mm;font-size:8.5pt;color:#4a4f5c}}
.tipo b{{font-size:10pt;color:#15171c}}
.amostra{{font-size:24pt;line-height:1.1;color:#15171c;padding-bottom:1mm;border-bottom:1px solid #e3e5ea;margin-bottom:1mm}}
.sec{{margin-top:8mm}}
ul{{margin:0;padding-left:5mm}} li{{margin:0 0 1.2mm}}
.duas{{display:grid;grid-template-columns:1fr 1fr;gap:8mm}}
.rod{{position:absolute;left:16mm;right:16mm;bottom:9mm;font-size:8pt;color:#8a8f9c;display:flex;justify-content:space-between}}
</style></head><body>
<section class="pag">
  <div class="rot">Identidade visual</div>
  <h1>{H.escape(m["nome"])}</h1>
  <p class="dom">{H.escape(m["dominio"])}</p>
  {topo}
  <div class="linha">{linha2}</div>
  <div class="simbs">{tamanhos}<div style="font-size:9pt;color:#4a4f5c;max-width:70mm">Símbolo nos tamanhos de ícone: Tela de Início, aba do navegador e favoritos.</div></div>
  <p class="conc">{H.escape(m["conceito"])}</p>
  <div class="rod"><span>{H.escape(m["nome"])} · identidade visual</span><span>1/2</span></div>
</section>
<section class="pag">
  <div class="rot">Identidade visual · {H.escape(m["nome"])}</div>
  <div class="sec"><h2>Cores</h2><div class="cores">{paleta}</div></div>
  <div class="sec"><h2>Tipografia</h2><div class="tipos">{tipos}</div></div>
  <div class="sec duas"><div><h2>Como usar</h2><ul>{usos}</ul></div><div><h2>Arquivos nesta pasta</h2><ul>{arqs}</ul></div></div>
  <div class="rod"><span>Atualizado em {DATA} · pasta SITES do Drive</span><span>2/2</span></div>
</section>
</body></html>'''


def exportar(chave, pg):
    m = MARCAS[chave]; n = m['nome']
    d = os.path.join(OUT, m['pasta']); shutil.rmtree(d, ignore_errors=True)
    os.makedirs(os.path.join(d, 'Logo'))
    L = lambda nome: os.path.join(d, 'Logo', nome)
    arquivos = []; svgs = {}
    raster = m.get('raster')
    principal_escuro = m.get('principal') == 'escuro'

    sim_svg, sw, sh = simbolo(chave, 'escuro' if principal_escuro else 'claro')
    svgs['simbolo'] = sim_svg
    if not m.get('sem_logo'):
        lc, wc, hc = logo_horizontal(chave, 'claro'); le, we, he = logo_horizontal(chave, 'escuro')
        ep, wp, hp = logo_empilhado(chave, 'escuro' if principal_escuro else 'claro')
        svgs['principal'] = le if principal_escuro else lc
        svgs['secundario'] = lc if principal_escuro else le
        svgs['empilhado'] = ep
        k = 2400 / wc
        png(pg, lc, 2400, hc * k, L(f'{n} - logo.png'), 1); arquivos.append(f'{n} - logo.png')
        png(pg, le, 2400, he * k, L(f'{n} - logo para fundo escuro.png'), 1); arquivos.append(f'{n} - logo para fundo escuro.png')
        k2 = 1400 / wp
        png(pg, ep, 1400, hp * k2, L(f'{n} - logo empilhado.png'), 1); arquivos.append(f'{n} - logo empilhado.png')
        if not raster:
            for nome, s in ((f'{n} - logo.svg', lc), (f'{n} - logo para fundo escuro.svg', le), (f'{n} - logo empilhado.svg', ep)):
                open(L(nome), 'w', encoding='utf-8').write(s); arquivos.append(nome)
    if raster:
        orig = {'carnitas': '/home/claude/carnitabbq1/img/logo.png', 'mercado': '/home/claude/site-mercadoapple/img/w/icon-512.png'}[chave]
        shutil.copy(orig, L(f'{n} - logo oficial.png')); arquivos.append(f'{n} - logo oficial.png')
    else:
        png(pg, sim_svg, 1024, 1024 * sh / sw, L(f'{n} - símbolo.png'), 1); arquivos.append(f'{n} - símbolo.png')
        open(L(f'{n} - símbolo.svg'), 'w', encoding='utf-8').write(sim_svg); arquivos.append(f'{n} - símbolo.svg')
    pf, _, _ = perfil(chave)
    png(pg, pf, 1080, 1080, L(f'{n} - foto de perfil.png'), 1); arquivos.append(f'{n} - foto de perfil.png')

    guia = os.path.join(d, f'{n} - identidade visual.pdf')
    lista = [f'{n} - identidade visual.pdf (este guia)'] + ['Logo / ' + a for a in arquivos]
    pg.set_viewport_size({'width': 900, 'height': 1200})
    open('/tmp/guia.html', 'w', encoding='utf-8').write(guia_html(m, lista, svgs))
    pg.goto('file:///tmp/guia.html'); pg.wait_for_timeout(400)
    pg.pdf(path=guia, format='A4', print_background=True, margin={'top': '0', 'right': '0', 'bottom': '0', 'left': '0'})
    return d, arquivos


if __name__ == '__main__':
    chaves = sys.argv[1:] or list(MARCAS)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = b.new_page()
        for c in chaves:
            d, arqs = exportar(c, pg)
            print(c, '->', d, len(arqs), 'arquivos')
        b.close()
