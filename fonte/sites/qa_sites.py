#!/usr/bin/env python3
"""QA dos sites: abre cada página local nos dois temas e em celular/computador.
Mede estouro de largura, erros de console, requisições locais que falharam e roda o axe-core (acessibilidade).
Uso: qa_sites.py [site ...] [--shots] [--out /tmp/qa.json] [--w 390,1440]
"""
import asyncio, sys, json, os, subprocess, time
from playwright.async_api import async_playwright

ROOT = os.environ.get('SITES_ROOT', '/home/claude')
AXE = os.environ.get('AXE_JS', '/home/claude/auditor/node_modules/axe-core/axe.min.js')
# chave de tema, valor claro, valor escuro, atributo
SITES = {
    'bolaoloteca': dict(dir='bolaoloteca', key='tema', dark='escuro', pages=['/', '/privacidade/', '/404.html']),
    'lotoavenida': dict(dir='lotoavenida', key='tema', dark='escuro', pages=['/', '/boloes/', '/privacidade/', '/404.html']),
    'goldopeixe': dict(dir='goldopeixe', key='peixe-tema', dark='dark', pages=['/', '/privacidade/', '/404.html']),
    'carnitabbq': dict(dir='carnitabbq1', key='carnitas-tema', dark='escuro', pages=['/', '/privacidade/', '/404.html']),
    'mercadoapple': dict(dir='site-mercadoapple', key='tema', dark='escuro', pages=['/', '/privacidade/', '/404.html']),
    'jcled': dict(dir='jcledmidia', key='tema', dark='escuro', pages=['/', '/privacidade/', '/404.html']),
    'timenovermelho': dict(dir='timenovermelho', key='tnv-tema', dark='escuro', pages=['/', '/santos/', '/sobre/', '/privacidade/', '/404.html']),
    'folhinha': dict(dir='folhinhadobrasil', key='folhinha-tema', dark='dark', pages=['/', '/privacidade/', '/404.html']),
    'rooster': dict(dir='roosterfighterbrasil', key='rooster-tema', dark='escuro', pages=['/', '/privacidade/', '/404.html']),
    'betrack': dict(dir='betrack', key='bettrack-tema', dark='dark', pages=['/', '/privacidade/', '/404.html']),
    'mercadox': dict(dir='mercadoxbrasil', key='tema', dark='escuro', pages=['/', '/privacidade/', '/404.html']),
}


async def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    shots = '--shots' in sys.argv
    out = '/tmp/qa.json'; widths = [390, 1440]
    if '--out' in sys.argv: out = sys.argv[sys.argv.index('--out') + 1]; args = [a for a in args if a != out]
    if '--w' in sys.argv:
        w = sys.argv[sys.argv.index('--w') + 1]; widths = [int(x) for x in w.split(',')]; args = [a for a in args if a != w]
    keys = args or list(SITES)
    procs = []; ports = {}
    for i, k in enumerate(keys):
        port = 8700 + i; ports[k] = port
        procs.append(subprocess.Popen(['python3', '-m', 'http.server', str(port), '--directory', os.path.join(ROOT, SITES[k]['dir'])], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
    time.sleep(1.5)
    axe_src = open(AXE).read()
    res = []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        for k in keys:
            c = SITES[k]
            for tema in ('claro', 'escuro'):
                for w in widths:
                    ctx = await b.new_context(viewport={'width': w, 'height': 844 if w < 800 else 900}, reduced_motion='reduce', color_scheme='dark' if False else 'light', device_scale_factor=1)
                    val = c['dark'] if tema == 'escuro' else None
                    if val:
                        await ctx.add_init_script("try{localStorage.setItem(%s,%s)}catch(e){}" % (json.dumps(c['key']), json.dumps(val)))
                    for pth in c['pages']:
                        pg = await ctx.new_page(); errs = []; fails = []
                        pg.on('pageerror', lambda e: errs.append(str(e)[:140]))
                        pg.on('console', lambda m: errs.append('console: ' + m.text[:120]) if m.type == 'error' else None)
                        pg.on('requestfailed', lambda r: fails.append(r.url[-70:]) if 'localhost' in r.url else None)
                        url = 'http://localhost:%d%s' % (ports[k], pth)
                        try:
                            await pg.goto(url, wait_until='load', timeout=15000)
                            await pg.wait_for_timeout(1200)
                        except Exception as e:
                            res.append(dict(site=k, page=pth, tema=tema, w=w, erro=str(e)[:100])); await pg.close(); continue
                        m = await pg.evaluate('''()=>{var d=document.documentElement;var bs=getComputedStyle(document.body);
                          var tc=document.querySelector('meta[name="theme-color"]');
                          return {sw:d.scrollWidth,iw:innerWidth,attr:d.getAttribute('data-theme')||d.getAttribute('data-tema'),bg:bs.backgroundColor,fg:bs.color,tc:tc&&tc.content,
                                  small:[...document.querySelectorAll('a,button,[role=button],input,select,summary')].filter(e=>{var r=e.getBoundingClientRect();var cs=getComputedStyle(e);return r.width>0&&r.height>0&&cs.visibility!=='hidden'&&(r.width<24||r.height<24)}).length}}''')
                        await pg.evaluate(axe_src)
                        ax = await pg.evaluate('''async()=>{const r=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21aa','best-practice']}});return r.violations.map(v=>({id:v.id,impact:v.impact,n:v.nodes.length,ex:(v.nodes[0]&&v.nodes[0].target.join(' ')).slice(0,70)}))}''')
                        if shots and pth == c['pages'][0]:
                            await pg.screenshot(path='/tmp/qa_%s_%s_%d.png' % (k, tema, w), full_page=False)
                        res.append(dict(site=k, page=pth, tema=tema, w=w, m=m, errs=errs[:4], fails=fails[:4], axe=ax))
                        await pg.close()
                    await ctx.close()
        await b.close()
    for pr in procs: pr.terminate()
    json.dump(res, open(out, 'w'), ensure_ascii=False, indent=1)
    # resumo
    for r in res:
        if 'erro' in r: print(r['site'], r['page'], r['tema'], r['w'], 'ERRO', r['erro']); continue
        m = r['m']; ov = m['sw'] > m['iw'] + 1
        ser = [a for a in r['axe'] if a['impact'] in ('serious', 'critical')]
        mod = [a for a in r['axe'] if a['impact'] == 'moderate']
        print('%-14s %-12s %-6s %4d  attr=%-7s bg=%-18s tc=%-8s overflow=%s peq=%d  grave:%s  mod:%s  erros:%d falhas:%d' % (
            r['site'], r['page'], r['tema'], r['w'], m['attr'], m['bg'], m['tc'], 'SIM' if ov else 'não', m['small'],
            ','.join('%s×%d' % (a['id'], a['n']) for a in ser) or '-', ','.join('%s×%d' % (a['id'], a['n']) for a in mod) or '-', len(r['errs']), len(r['fails'])))


asyncio.run(main())
