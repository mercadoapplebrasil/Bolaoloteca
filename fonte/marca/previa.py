import sys, re
def fx(svg, estilo):
    return re.sub(r'^<svg ([^>]*?) width="[^"]*" height="[^"]*">', lambda m: '<svg style="'+estilo+'" '+m.group(1)+'>', svg)
from compor import logo_horizontal, logo_empilhado, simbolo, perfil
from marcas import MARCAS
from playwright.sync_api import sync_playwright
chaves = sys.argv[1:] or ['folhinha','bettrack','tnv','rooster']
html = ['<html><body style="margin:0;font-family:sans-serif;background:#ddd">']
for c in chaves:
    m = MARCAS[c]
    lc,_,_ = logo_horizontal(c,'claro'); le,_,_ = logo_horizontal(c,'escuro')
    ec,_,_ = logo_empilhado(c,'claro'); si,_,_ = simbolo(c,'claro'); pf,_,_ = perfil(c)
    html.append(f'''<div style="display:flex;gap:14px;align-items:center;padding:12px;border-bottom:2px solid #999">
    <div style="background:#fff;padding:14px;width:430px">{fx(lc,'width:100%;height:auto')}</div>
    <div style="background:{m['fundo_escuro']};padding:14px;width:430px">{fx(le,'width:100%;height:auto')}</div>
    <div style="background:#fff;padding:8px;width:170px">{fx(ec,'width:100%;height:auto')}</div>
    <div style="background:#fff;padding:8px;display:flex;gap:8px;align-items:flex-end">{fx(si,'width:96px;height:96px')}
      {fx(si,'width:32px;height:32px')}{fx(si,'width:16px;height:16px')}</div>
    <div style="width:120px;height:120px;border-radius:50%;overflow:hidden">{fx(pf,'width:120px;height:120px')}</div>
    </div>''')
html.append('</body></html>')
open('/tmp/previa.html','w').write(''.join(html))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':1460,'height':400})
    pg.goto('file:///tmp/previa.html'); pg.wait_for_timeout(300); pg.screenshot(path='/tmp/previa.png',full_page=True); b.close()
print('ok')
