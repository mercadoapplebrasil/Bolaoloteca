"""Menu lateral (☰) igual ao da Lotérica da Avenida em todos os sites que ainda não tinham menu (10/12/2026).

O botão ☰ fica à direita no topo; abre a gaveta com as partes da página, os links de fora (WhatsApp, Instagram)
e uma linha de informação no pé. O item "Notificações" entra sozinho na gaveta (ntfcfg.py, entrada "menu").
Bloco entre <!--mnl--> e <!--/mnl-->, logo antes de <!--ntfcfg--> (a gaveta precisa existir quando o painel de notificações monta o item).
Cores: as mesmas do painel de notificações do site (SITES de ntfcfg.py).

Uso: python3 menu_lateral.py <index.html> <site> [--bloco-em <arquivo>]
     python3 menu_lateral.py --js <site>     imprime só o script (Mercado Apple: vai num arquivo, por causa do CSP)
"""
import sys, re, os, json, html, importlib.util

AQUI = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('ntfcfg', os.path.join(AQUI, 'ntfcfg.py'))
ntfcfg = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(ntfcfg)

WA = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 12a8 8 0 0 1-11.8 7L4 20l1.1-4A8 8 0 1 1 20 12z"/></svg>'
IG = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.3" cy="6.7" r=".6"/></svg>'

# onde: o ☰ entra no fim do elemento que contém este seletor (o lugar em que estava o sino)
SITES = {
    'folhinha': dict(nome='Folhinha do Brasil', icone='/favicon.svg', onde='.tools #bt-atualizar', classe='',
        itens=[('#novidades', 'Novidades'), ('#governo', 'Ministros'), ('#congresso', 'Congresso'), ('#stf', 'STF'), ('#numeros', 'Números'),
               ('#mercado', 'Dólar e bolsa'), ('#promessas', 'Promessas'), ('#caminho', 'Linha do tempo'), ('#todas', 'Todas as datas'), ('#outros', 'Outros sites')],
        info='As próximas datas do Brasil, contadas dia a dia.'),
    'bettrack': dict(nome='BetTrack', icone='/favicon.svg', onde='.tools #bt-atualizar', classe='',
        itens=[('#linha', 'Linha do tempo'), ('#mudou', 'O que mudou'), ('#agora', 'Em que pé está'), ('#cenarios', 'O que pode acontecer'),
               ('#lados', 'Os dois lados'), ('#numeros', 'Números'), ('#marcos', 'Todos os marcos'), ('#ajuda', 'Ajuda'), ('#outros', 'Outros sites')],
        info='A proibição das bets no Brasil, contada dia a dia.'),
    'tnv': dict(nome='Time no Vermelho', icone='/favicon.svg', onde='#tema', classe='btn icone',
        itens=[('#meu-time', 'Seu time'), ('#proibidos', 'Proibidos agora'), ('#mercado', 'Radar de mercado'), ('#dividas', 'Quanto cada clube deve'),
               ('#clubes', 'Todos os times'), ('#entenda', 'Entenda o transfer ban'), ('#outros', 'Outros sites')],
        info='Os clubes brasileiros proibidos de contratar, pela lista da Fifa.'),
    # páginas de cada clube do Time no Vermelho (geradas pelo gerar-paginas.mjs, que lê scripts/menu-clube.html)
    'tnv-clube': dict(nome='Time no Vermelho', icone='/favicon.svg', onde='#tema', classe='btn icone', cores='tnv',
        itens=[('/', 'Início'), ('/#meu-time', 'Seu time'), ('/#proibidos', 'Proibidos agora'), ('/#mercado', 'Radar de mercado'),
               ('/#dividas', 'Quanto cada clube deve'), ('/#clubes', 'Todos os times'), ('/#entenda', 'Entenda o transfer ban'),
               ('/#notificacoes', 'Notificações'), ('/sobre/', 'Sobre o site')],
        info='Os clubes brasileiros proibidos de contratar, pela lista da Fifa.'),
    # painel /adm da Lotérica: as abas do painel viram os itens do menu (lidas na hora); notificações da Lotérica
    'avenida-adm': dict(nome='Painel dos Bolões', icone='/logo.svg', onde='#sair', classe='ico', cores='avenida-adm',
        abas='nav[role=tablist] [role=tab]', itens=[],
        fora=[('/', 'Abrir o site da lotérica', '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/></svg>')],
        info='Lotérica da Avenida · Vilela &amp; Granhani'),
    'mercado': dict(nome='Mercado Apple', icone='/img/w/logo-96.png', onde='.topo .igTopo', classe='mnTopo',
        itens=[('#presentes', 'Presentes'), ('#produtos', 'Produtos'), ('#orcamento', 'Orçamento'), ('#duvidas', 'Dúvidas'), ('#loja', 'A loja')],
        fora=[('https://wa.me/5519998899974', 'WhatsApp', WA), ('https://www.instagram.com/mercadoapplebrasil', 'Instagram', IG)],
        info='Seg a sáb: 9h às 21h<br>Rua Duque de Caxias, 2032, Sala 3<br>Pirassununga/SP'),
    'mercadox': dict(nome='Mercado X', icone='/img/w/icon-192.png', onde='.topo .zap', classe='mnTopo', cores='mercadox',
        itens=[('#produtos', 'Produtos'), ('#orcamento', 'Orçamento'), ('#duvidas', 'Dúvidas'), ('#loja', 'A loja')],
        fora=[('https://wa.me/5519998899974', 'WhatsApp', WA), ('https://mercadoapplebrasil.com.br/', 'Procurando Apple? Mercado Apple',
              '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/></svg>')],
        info='Seg a sáb: 9h às 21h · Dom: 9h às 13h<br>Rua Duque de Caxias, 2032, Sala 3<br>Pirassununga/SP'),
    'rooster': dict(nome='Rooster Fighter Brasil', icone='/favicon.svg', onde='#refresh', classe='refresh',
        itens=[('#capa', 'Início'), ('#assistir', 'Onde assistir'), ('#continuar', 'Continuar no mangá'), ('#temporada-2', '2ª temporada'), ('#volumes', 'Volumes')],
        fora=[('https://www.instagram.com/roosterfighterbrasil/', 'Instagram', IG)],
        info='Guia de fã em português.'),
    'carnitas': dict(nome='Carnitas BBQ', icone='/img/logo-192.png', onde='#tema', classe='tbtn',
        itens=[('#inicio', 'Início'), ('#cardapio', 'Cardápio'), ('#preparo', 'Pronto em 15 minutos')],
        fora=[('https://wa.me/5519999059661', 'Pedir no WhatsApp', WA), ('https://www.instagram.com/carnitas.bbq/', 'Instagram', IG)],
        info='Carnes defumadas<br>Pirassununga/SP'),
    'jcled': dict(nome='JC LED', icone='/favicon.svg', onde='header.top .mini', classe='mnMini',
        itens=[('#anuncie', 'Anuncie no painel'), ('#onde', 'Onde fica'), ('#sites', 'Sites da JC Mídia')],
        info='Painel da Avenida, em Pirassununga/SP.<br>Aceso todo dia, das 6h à meia-noite.'),
}

ICONE_MENU = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>'
ICONE_X = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>'

# o ☰ veste a mesma roupa que o sino vestia; o resto do topo continua igual
BOTAO_CSS = {
    'tnv': '#mbtn svg{width:20px;height:20px}',
    'mercado': ('.mnTopo{display:inline-flex;align-items:center;justify-content:center;width:38px;height:38px;flex:none;padding:0;border-radius:999px;'
                'border:1.5px solid var(--linha);background:transparent;color:var(--texto);cursor:pointer;-webkit-tap-highlight-color:transparent}'
                '.topo .igTopo{margin-left:auto}.topo .igTopo+.mnTopo{margin-left:8px}html.app .topo .mnTopo{width:34px;height:34px}'
                '@media(min-width:860px){.topo .igTopo{margin-left:14px}}'
                '@media(max-width:430px){.topo .igTopo{display:none}.topo .igTopo~.zap{margin-left:auto}}'),  # no celular o Instagram fica dentro do menu
    'mercadox': ('.mnTopo{display:inline-flex;align-items:center;justify-content:center;width:38px;height:38px;flex:none;padding:0;border-radius:999px;'
                 'border:1.5px solid var(--linha);background:transparent;color:var(--texto);cursor:pointer;margin-left:8px;-webkit-tap-highlight-color:transparent}'
                 'html.app .topo .mnTopo{width:34px;height:34px}'),
    'rooster': '#mbtn{margin-left:8px;padding-left:11px;padding-right:11px}#mbtn .ic svg{width:18px;height:18px;display:block}#refresh{margin-left:auto}',
    'carnitas': '',
    'avenida-adm': '#mbtn.ico svg{width:18px;height:18px}',
    'jcled': ('.mnMini{display:inline-flex;align-items:center;justify-content:center;width:44px;min-height:44px;flex:none;padding:0;border-radius:999px;'
              'border:1.5px solid var(--line2);background:transparent;color:var(--ink);cursor:pointer;margin-left:10px;-webkit-tap-highlight-color:transparent}'
              '.mnMini:hover{border-color:var(--ink)}header.top .mini{margin-left:auto}'),
}
APERTO = {k: v.replace('.ntfTopo', '.mnTopo') for k, v in ntfcfg.APERTO.items()}

CSS = r'''<style>
#gaveta{__BASE__}
__ALT__
#mbtn svg{width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:2.2;stroke-linecap:round}
.mn-fundo{position:fixed;inset:0;background:rgba(0,0,0,.55);z-index:9990}
.mn-fundo[hidden],#gaveta[hidden]{display:none}
#gaveta{position:fixed;top:0;right:0;bottom:0;width:min(320px,86vw);box-sizing:border-box;margin:0;background:var(--mn-bg);color:var(--mn-tx);z-index:9991;
 padding:calc(18px + env(safe-area-inset-top,0px)) 20px calc(18px + env(safe-area-inset-bottom,0px));display:flex;flex-direction:column;gap:4px;overflow:auto;overscroll-behavior:contain;
 box-shadow:-10px 0 40px rgba(0,0,0,.3);font-family:system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;text-align:left;text-transform:none;letter-spacing:0}
#gaveta .mn-top{display:flex;align-items:center;gap:10px;margin-bottom:14px}
#gaveta .mn-top img{width:44px;height:44px;flex:none;border-radius:12px;background:#fff;object-fit:contain}
#gaveta .mn-top b{flex:1;font-size:20px;font-weight:800;line-height:1.15;color:inherit}
#gaveta #gx{width:48px;height:48px;flex:none;margin:0;padding:0;border:0;border-radius:12px;background:var(--mn-cx);color:var(--mn-tx);display:flex;align-items:center;justify-content:center;cursor:pointer}
#gaveta #gx svg{width:24px;height:24px;fill:none;stroke:currentColor;stroke-width:2.4;stroke-linecap:round}
#gaveta a{display:flex;align-items:center;gap:12px;min-height:56px;padding:0 14px;border-radius:12px;color:var(--mn-tx);font-weight:700;font-size:20px;line-height:1.2;text-decoration:none}
#gaveta a svg{width:22px;height:22px;flex:none;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
#gaveta a:hover,#gaveta a:focus-visible,#gaveta a[aria-current]{background:var(--mn-cx);color:var(--mn-ac)}
#gaveta a:focus-visible,#gaveta #gx:focus-visible,#mbtn:focus-visible{outline:3px solid #2f7bf5;outline-offset:2px}
#gaveta .ginfo{margin-top:auto;padding:16px 14px 6px;border-top:1px solid var(--mn-ln);color:var(--mn-mu);font-size:17px;line-height:1.5}
html.mn-trava,html.mn-trava body{overflow:hidden}
__EXTRA__
</style>
'''

JS = r'''(function(){var D=document,g=D.getElementById("gaveta"),f=D.getElementById("mnFundo"),x=D.getElementById("gx");if(!g||D.getElementById("mbtn"))return;
var ref=D.querySelector(__ONDE__);if(!ref)return;
var b=D.createElement("button");b.type="button";b.id="mbtn";if(__CLASSE__)b.className=__CLASSE__;b.title="Menu";
b.setAttribute("aria-label","Abrir menu");b.setAttribute("aria-expanded","false");b.setAttribute("aria-controls","gaveta");b.innerHTML=__HTML__;
ref.parentNode.appendChild(b);
var ABAS=__ABAS__;
if(ABAS){var topo=g.querySelector(".mn-top"),ult=topo;D.querySelectorAll(ABAS).forEach(function(ab){var a=D.createElement("a");a.href="#";a.setAttribute("data-aba","");a.textContent=ab.textContent.trim();
 a.addEventListener("click",function(e){e.preventDefault();ab.click();});ult.after(a);ult=a;});
 b.addEventListener("click",function(){var L=D.querySelectorAll(ABAS),M=g.querySelectorAll("a[data-aba]");L.forEach(function(ab,i){if(M[i]){if(ab.getAttribute("aria-selected")==="true")M[i].setAttribute("aria-current","page");else M[i].removeAttribute("aria-current");}});});}
var t=null;
function abre(){clearTimeout(t);g.hidden=false;f.hidden=false;b.setAttribute("aria-expanded","true");D.documentElement.classList.add("mn-trava");x.focus();}
function fecha(v){if(g.hidden)return;f.hidden=true;b.setAttribute("aria-expanded","false");D.documentElement.classList.remove("mn-trava");g.hidden=true;if(v!==false)b.focus();}
b.addEventListener("click",abre);x.addEventListener("click",function(){fecha();});f.addEventListener("click",function(){fecha();});
D.addEventListener("keydown",function(e){if(g.hidden)return;if(e.key==="Escape"){fecha();return;}
 if(e.key==="Tab"){var L=g.querySelectorAll("a,button"),p=L[0],u=L[L.length-1];if(e.shiftKey&&D.activeElement===p){e.preventDefault();u.focus();}else if(!e.shiftKey&&D.activeElement===u){e.preventDefault();p.focus();}}});
g.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest("a");if(a&&!a.hasAttribute("data-ntf"))fecha(false);});
})();'''


def vars_css(c):
    m = {'bg': 'bg', 'tx': 'tx', 'ln': 'ln', 'mu': 'mu', 'cx': 'cx', 'ac': 'ac'}
    return ';'.join('--mn-%s:%s' % (m[k], v) for k, v in c.items() if k in m)


def script(site):
    c = SITES[site]
    h = ICONE_MENU if site != 'rooster' else '<span class="ic">' + ICONE_MENU + '</span>'
    return (JS.replace('__ONDE__', json.dumps(c['onde']))
              .replace('__CLASSE__', json.dumps(c['classe']))
              .replace('__ABAS__', json.dumps(c.get('abas', '')))
              .replace('__HTML__', json.dumps(h).replace('</', '<\\/')))


def bloco(site):
    c = SITES[site]; n = ntfcfg.SITES[c.get('cores', site)]
    alt = '' if not n.get('alt') else '%s #gaveta{%s}' % (n['alt'][0], vars_css(n['alt'][1]))
    extra = BOTAO_CSS.get(c.get('cores', site), '') + APERTO.get(c.get('cores', site), '').replace('.tools button', '.tools button,.tools #mbtn')
    css = CSS.replace('__BASE__', vars_css(n['base'])).replace('__ALT__', alt).replace('__EXTRA__', extra)
    links = '\n'.join('  <a href="%s">%s</a>' % (h, html.escape(t)) for h, t in c['itens'])
    fora = '\n'.join('  <a href="%s" target="_blank" rel="noopener">%s%s</a>' % (h, ic, html.escape(t)) for h, t, ic in c.get('fora', []))
    nav = ('<div class="mn-fundo" id="mnFundo" hidden></div>\n'
           '<nav id="gaveta" aria-label="Menu" hidden>\n'
           '  <div class="mn-top"><img src="%s" width="44" height="44" alt=""><b>%s</b>'
           '<button type="button" id="gx" aria-label="Fechar menu">%s</button></div>\n%s\n%s%s'
           '  <div class="ginfo">%s</div>\n</nav>\n') % (c['icone'], html.escape(c['nome']), ICONE_X, links, fora, '\n' if fora else '', c['info'])
    if n.get('js_arquivo'):
        js = '<script src="/menu.js"></script>\n'
    else:
        js = '<script>/* menu lateral (☰), igual ao da Lotérica da Avenida */' + script(site) + '</script>\n'
    return '<!--mnl-->\n' + css + nav + js + '<!--/mnl-->\n'


def aplicar(arq, site, salvar=None):
    s = open(arq, encoding='utf-8').read()
    b = bloco(site)
    if '<!--mnl-->' in s:
        s = re.sub(r'<!--mnl-->.*?<!--/mnl-->\n?', lambda m: b, s, count=1, flags=re.S)
    elif '<!--ntfcfg-->' in s:
        s = s.replace('<!--ntfcfg-->', b + '<!--ntfcfg-->', 1)
    else:
        s = s.replace('</body>', b + '</body>', 1)
    open(arq, 'w', encoding='utf-8').write(s)
    if salvar:
        open(salvar, 'w', encoding='utf-8').write(b)
    print('ok', arq, site)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == '--js':
        print('/* menu lateral (☰), igual ao da Lotérica da Avenida (gerado pelo menu_lateral.py) */\n' + script(a[1])); sys.exit(0)
    salvar = None
    if '--bloco-em' in a:
        i = a.index('--bloco-em'); salvar = a[i + 1]; del a[i:i + 2]
    aplicar(a[0], a[1], salvar)
