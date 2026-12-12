"""Notificações em todos os sites (09/12 e 10/12/2026).

Põe a entrada "Notificações" em cada site e o painel (folha que sobe de baixo no celular) para:
- ligar as notificações neste aparelho, em qualquer momento;
- escolher os tipos que quer receber;
- desligar neste aparelho;
- explicar o que fazer quando não dá (iPhone fora da Tela de Início, bloqueadas nos Ajustes, navegador sem suporte).

Entrada:
- sites com menu (Bolão Loteca, Lotérica e Gol do Peixe): item "Notificações" no menu;
- os outros: botão com sino no topo, ao lado dos botões que o site já tem.

O cartão de ativação do topo (#ntf), onde existe, passa a respeitar quem desligou pelo painel.
Nos sites sem esse cartão, o bloco mantém a inscrição em dia sozinho (sync).
O bloco fica entre <!--ntfcfg--> e <!--/ntfcfg-->, antes de </body>; rodar de novo substitui o anterior.
O endereço com #notificacoes abre o painel direto.

Uso:
  python3 ntfcfg.py <arquivo.html> <site> [--bloco-em <arquivo>]   painel na página (e cópia do bloco, se pedir)
  python3 ntfcfg.py --sw <pasta do site> <site>                     cria sw.js e aviso.json (se ainda não houver)
Sites: """
import sys, re, json, os

URL_AV = "https://script.google.com/macros/s/AKfycbwTXmlf5700IKkkn9KEol27qTDa4AaQzSnj7fDVmZSCJBTBgXOPOsgkc29HC7PqpWewgQ/exec"
CHAVE_PUB = "BP3mwAw_Cx5-83M1JYOlnMAJ0fv8g3hyv7MVThqGEl4BeL98MdwdPLU9Um1q1laZitIfcnqsvvOGoZaqeN5eSPw"
SINO_PATH = '<path d="M6 8a6 6 0 1 1 12 0c0 7 3 8 3 8H3s3-1 3-8"/><path d="M10 20a2 2 0 0 0 4 0"/>'
SINO_ICONE = '<svg viewBox="0 0 24 24" aria-hidden="true">' + SINO_PATH + '</svg>'
TRACO = 'fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round'


def botao(antes, classe="", ident="ntfBt", html=SINO_ICONE, css=""):
    return dict(antes=antes, classe=classe, id=ident, html=html, css=css)


SITES = {
    # ---------- com menu ----------
    "loteca": dict(app="Bolão Loteca", entrada="menu", sync=False,
        opc=[["inicio", "Bola rolando", "quando começa um jogo do bolão"], ["gol", "Gols", "cada gol dos jogos do bolão, na hora"],
             ["fim", "Fim de jogo e resumo", "placar final e os acertos do dia"], ["aviso", "Avisos do bolão", "bolão à venda e lembretes"]],
        base=dict(bg="#FFFFFF", tx="#1B1B1B", ln="#E4DDD2", mu="#6B6459", cx="#F6F2EC", ac="#D5261F", at="#FFFFFF", er="#B3261E"),
        alt=('html[data-tema="escuro"]', dict(bg="#1E1E1E", tx="#F6F2EC", ln="#3A3A3A", mu="#B9B2A7", cx="#2E2E2E", er="#FF8A80"))),
    "avenida": dict(app="Lotérica da Avenida", entrada="menu", sync=False,
        opc=[["sorteio", "Hora do sorteio", "quando o sorteio vai começar"], ["resultado", "Resultados", "os números sorteados"],
             ["aviso", "Bolões e avisos", "bolão novo e lembretes"]],
        base=dict(bg="#FFFFFF", tx="#14213D", ln="#D5DEF2", mu="#4F5D7A", cx="#EAF0FB", ac="#3D63D1", at="#FFFFFF", er="#B3261E"),
        alt=('html[data-tema="escuro"]', dict(bg="#17203A", tx="#E8ECF5", ln="#2B3757", mu="#A9B4CC", cx="#1D2A4D", er="#FF8A80"))),
    "santos": dict(app="Gol do Peixe", entrada="menu", sync=False,
        opc=[["noticia", "Notícias do Peixe", "o resumo das principais notícias"], ["jogo", "Dia de jogo", "início e placar final dos jogos do Santos"]],
        base=dict(bg="var(--card)", tx="var(--ink)", ln="var(--line)", mu="var(--muted)", cx="var(--bg)", ac="var(--ink)", at="var(--bg)", er="var(--loss)"),
        alt=None),
    # ---------- com sino no topo (10/12/2026) ----------
    "folhinha": dict(app="Folhinha do Brasil", sync=True,
        opc=[["novidade", "O que mudou", "datas, votações e promessas que mudaram"]],
        base=dict(bg="var(--bg)", tx="var(--ink)", ln="var(--line)", mu="var(--mute)", cx="var(--tint)", ac="var(--deep)", at="#FFFFFF", er="#B3261E"),
        alt=(':root[data-theme="dark"]', dict(er="#FF8A80")),
        entrada=botao(".tools #bt-atualizar", ident="bt-ntf")),
    "bettrack": dict(app="BetTrack", sync=True,
        opc=[["novidade", "O que mudou", "MP, Congresso, STF e números da proibição"]],
        base=dict(bg="var(--card)", tx="var(--ink)", ln="var(--line)", mu="var(--mute)", cx="var(--tint)", ac="var(--board)", at="#FFFFFF", er="var(--sig-txt)"),
        alt=None,
        entrada=botao(".tools #bt-atualizar", ident="bt-ntf")),
    "tnv": dict(app="Time no Vermelho", sync=True,
        opc=[["lista", "Lista da Fifa", "quando um clube entra, sai ou muda de punições no transfer ban"], ["anresf", "Anresf", "bloqueio novo, bloqueio que caiu e clube que entra na mira"], ["mercado", "Reforço em clube punido", "quando sai notícia de contratação em clube proibido de registrar"], ["semana", "Resumo da semana", "toda segunda: quantas punições e quem entrou ou saiu"]],
        base=dict(bg="var(--bg)", tx="var(--ink)", ln="var(--line)", mu="var(--mut)", cx="var(--soft)", ac="var(--red)", at="#FFFFFF", er="var(--red-txt)"),
        alt=None,
        entrada=botao("#tema", classe="btn icone", css="#ntfBt svg{%s}" % TRACO)),
    "mercado": dict(app="Mercado Apple", sync=True, js_arquivo="notificacoes.js",  # a página só aceita script de arquivo (CSP)
        opc=[["novidade", "Novidades da loja", "lançamentos e produtos que chegaram"]],
        base=dict(bg="var(--sup)", tx="var(--texto)", ln="var(--linha)", mu="var(--apoio)", cx="var(--sup2)", ac="var(--texto)", at="var(--preto)", er="#FF8A80"),
        alt=('html[data-tema="claro"]', dict(er="#B3261E")),
        entrada=botao(".topo .igTopo", classe="ntfTopo",
            css=(".ntfTopo{display:inline-flex;align-items:center;justify-content:center;width:38px;height:38px;flex:none;padding:0;border-radius:999px;"
                 "border:1.5px solid var(--linha);background:transparent;color:var(--texto);cursor:pointer;-webkit-tap-highlight-color:transparent}"
                 ".ntfTopo svg{width:19px;height:19px;%s}.topo .ntfTopo{margin-left:auto}.topo .ntfTopo+.igTopo{margin-left:8px}"
                 "html.app .topo .ntfTopo{width:34px;height:34px}@media(min-width:860px){.topo .ntfTopo{margin-left:14px}}" % TRACO))),
    "rooster": dict(app="Rooster Fighter Brasil", sync=True,
        opc=[["novidade", "Novidades da série", "2ª temporada, mangá e episódios novos"]],
        base=dict(bg="var(--card)", tx="var(--ink)", ln="#E3D3B4", mu="var(--muted)", cx="var(--paper)", ac="var(--red)", at="#FFFFFF", er="var(--red-d)"),
        alt=None,
        entrada=botao("#refresh", classe="refresh", html='<span class="ic">' + SINO_ICONE + '</span>',
            css="#ntfBt{margin-left:auto;margin-right:8px;padding-left:11px;padding-right:11px}#ntfBt .ic svg{width:17px;height:17px;display:block;%s}" % TRACO)),
    "carnitas": dict(app="Carnitas BBQ", sync=True,
        opc=[["novidade", "Novidades do Carnitas", "cardápio, dias de venda e avisos"]],
        base=dict(bg="var(--papel)", tx="var(--carvao)", ln="var(--papel-2)", mu="var(--cinza)", cx="var(--papel-2)", ac="var(--tinta)", at="var(--papel)", er="var(--tinta)"),
        alt=None,
        entrada=botao("#tema", classe="tbtn", css="#ntfBt svg{%s}" % TRACO)),
    "jcled": dict(app="JC LED", sync=True,
        opc=[["novidade", "Novidades do painel", "vagas para anunciar e avisos do painel"]],
        base=dict(bg="var(--card)", tx="var(--ink)", ln="var(--line)", mu="var(--mut)", cx="var(--bg2)", ac="var(--ink)", at="var(--bg)", er="var(--r)"),
        alt=None,
        entrada=botao("header.top .mini", classe="ntfMini",
            css=(".ntfMini{display:inline-flex;align-items:center;justify-content:center;width:44px;min-height:44px;flex:none;padding:0;border-radius:999px;"
                 "border:1.5px solid var(--line2);background:transparent;color:var(--ink);cursor:pointer;margin-left:auto;-webkit-tap-highlight-color:transparent}"
                 ".ntfMini:hover{border-color:var(--ink)}.ntfMini svg{width:20px;height:20px;%s}html.app header.top .ntfMini{margin-left:0}" % TRACO))),
}
# 10/12/2026 (madrugada): o sino saiu do topo; todos os sites ganharam o menu ☰ (menu_lateral.py) e "Notificações" fica dentro dele
for _k in ("folhinha", "bettrack", "tnv", "mercado", "rooster", "carnitas", "jcled"):
    SITES[_k]["entrada"] = "menu"
SITES["mercado"]["icone"] = "/img/w/icon-192.png"
SITES["mercado"]["canais"] = ["mercado", "mercado-adm"]   # o sw.js da loja mostra também o aviso do painel
SITES["avenida"]["canais"] = ["avenida", "avenida-adm"]
# Mercado X (10/12/2026): mesmo modelo do Mercado Apple (CSP só aceita script de arquivo)
SITES["mercadox"] = dict(app="Mercado X", sync=True, js_arquivo="notificacoes.js", entrada="menu", icone="/img/w/icon-192.png",
    opc=[["novidade", "Novidades da loja", "lançamentos e produtos que chegaram"]],
    base=dict(bg="var(--sup)", tx="var(--texto)", ln="var(--linha)", mu="var(--apoio)", cx="var(--sup2)", ac="var(--texto)", at="var(--fundo)", er="#B3261E"),
    alt=('html[data-tema="escuro"]', dict(er="#FF8A80")))
# painéis /adm (10/12/2026): mesmo canal do site (mesmo endereço, mesmo sw.js); só muda a cor e a entrada
SITES["avenida-adm"] = dict(SITES["avenida"], app="Bolões", proprio=True, sync=False, entrada="menu",
    opc=[["painel", "Tarefas do dia", "às 8h, os sorteios com bolão e o lembrete da aba Hoje"]],
    base=dict(bg="var(--card)", tx="var(--tx)", ln="var(--line)", mu="var(--tx2)", cx="var(--az2)", ac="var(--az)", at="#FFFFFF", er="var(--vm)"), alt=None)
SITES["mercado-adm"] = dict(SITES["mercado"], app="Painel Loja", proprio=True, sync=False, entrada="menu", js_arquivo=None,
    opc=[["painel", "Tarefas do dia", "às 8h, o lembrete das tarefas da loja no painel"]],
    base=dict(bg="var(--color-panel)", tx="var(--color-fg)", ln="var(--color-border-line)", mu="var(--color-fg-muted)", cx="var(--color-border-line)", ac="var(--color-fg)", at="var(--color-bg)", er="var(--color-bad)"), alt=None)  # o Mercado Apple guarda os ícones em img/w/
__doc__ += ", ".join(SITES)

# topo apertado no celular depois do sino: ajustes só abaixo de 430px de largura (10/12/2026, medidos a 360, 390 e 414)
APERTO = {
    "bettrack": "@media(max-width:430px){.tools{gap:6px}.tools button{width:40px;height:40px}header.top h1.marca-h{font-size:28px}}",
    "tnv": "@media(max-width:430px){.top .wrap{gap:6px}.top .btn.icone,.top #atualizar{width:38px;min-height:38px}.top .brand b{font-size:19px}}@media(max-width:374px){.top .brand b{font-size:17px}}",
    "mercado": "@media(max-width:430px){.topo .mio{gap:8px}.topo .marca picture,.topo .marca img{flex:none}.topo .ntfTopo{width:34px;height:34px}.topo .bt.zap{padding-left:12px;padding-right:12px}}@media(max-width:374px){.topo .igTopo{display:none}}",
    "carnitas": "@media(max-width:430px){.topo .wrap{gap:8px}.topo .marca{font-size:18px!important;grid-template-columns:40px auto!important;column-gap:8px!important}.topo .marca img{width:40px!important;height:40px!important}.topo .marca small{display:none!important}.topo .topo-acoes{gap:6px}.topo .topo-acoes .btn.zap{font-size:13px!important;letter-spacing:.04em!important;padding-left:10px!important;padding-right:10px!important;min-width:0!important}}@media(max-width:374px){.topo .marca{font-size:16px!important}}",
}


def vars_css(c):
    return ";".join("--nd-%s:%s" % (k, v) for k, v in c.items())


CSS = r'''<style>
#ntfDlg{__BASE__}
__ALT__
#ntfDlg{box-sizing:border-box;width:100%;max-width:520px;max-height:min(88vh,720px);margin:auto auto 0;padding:0;border:0;border-radius:20px 20px 0 0;background:var(--nd-bg);color:var(--nd-tx);font:inherit;font-size:16px;line-height:1.45;overflow:auto;overscroll-behavior:contain;box-shadow:0 -10px 40px rgba(0,0,0,.35);text-align:left}
#ntfDlg[open]{animation:ndSobe .22s ease-out}
@keyframes ndSobe{from{transform:translateY(40px);opacity:.3}}
#ntfDlg::backdrop{background:rgba(0,0,0,.55)}
@media(min-width:700px){#ntfDlg{margin:auto;border-radius:20px}}
#ntfDlg *{box-sizing:border-box}
#ntfDlg .nd-in{padding:14px 18px calc(22px + env(safe-area-inset-bottom,0px))}
#ntfDlg .nd-top{display:flex;align-items:center;gap:12px}
#ntfDlg .nd-ic{width:40px;height:40px;flex:none;border-radius:50%;background:var(--nd-cx);color:var(--nd-ac);display:flex;align-items:center;justify-content:center}
#ntfDlg .nd-ic svg{width:22px;height:22px}
#ntfDlg h2{flex:1;margin:0;font:inherit;font-size:20px;font-weight:800;line-height:1.2;color:inherit;text-transform:none;letter-spacing:0}
#ntfDlg h2:focus{outline:none}
#ntfDlg .nd-x{width:44px;height:44px;flex:none;margin:0 -10px 0 0;padding:0;border:0;background:none;color:var(--nd-mu);border-radius:50%;display:flex;align-items:center;justify-content:center;cursor:pointer}
#ntfDlg .nd-x svg{width:20px;height:20px}
#ntfDlg p{margin:12px 0 0}
#ntfDlg .nd-st{display:flex;align-items:center;gap:9px;font-weight:700}
#ntfDlg .nd-st i{width:10px;height:10px;flex:none;border-radius:50%;background:var(--nd-mu)}
#ntfDlg .nd-st.on i{background:#1c9a4b}
#ntfDlg .nd-mu{color:var(--nd-mu);font-size:15px}
#ntfDlg ul.nd-l{list-style:none;margin:6px 0 0;padding:0}
#ntfDlg ul.nd-l li{padding:9px 0;border-bottom:1px solid var(--nd-ln)}
#ntfDlg b.nd-t{display:block;font-weight:700}
#ntfDlg small{display:block;margin-top:2px;font-size:14px;line-height:1.35;color:var(--nd-mu)}
#ntfDlg .nd-cta{display:flex;align-items:center;justify-content:center;width:100%;min-height:50px;margin-top:16px;border:0;border-radius:12px;background:var(--nd-ac);color:var(--nd-at);font:inherit;font-size:16px;font-weight:700;cursor:pointer}
#ntfDlg .nd-sec{display:flex;align-items:center;justify-content:center;width:100%;min-height:48px;margin-top:14px;padding:0 12px;border:1.5px solid var(--nd-ln);border-radius:12px;background:none;color:inherit;font:inherit;font-size:15px;font-weight:700;cursor:pointer}
#ntfDlg button:disabled{opacity:.65;cursor:default}
#ntfDlg .nd-op label{display:flex;align-items:center;justify-content:space-between;gap:14px;padding:12px 0;border-bottom:1px solid var(--nd-ln);cursor:pointer}
#ntfDlg .nd-op input{appearance:none;-webkit-appearance:none;flex:none;width:50px;height:30px;margin:0;border-radius:99px;background:rgba(128,128,128,.5);position:relative;cursor:pointer;transition:background .15s}
#ntfDlg .nd-op input::after{content:"";position:absolute;top:3px;left:3px;width:24px;height:24px;border-radius:50%;background:#fff;box-shadow:0 1px 3px rgba(0,0,0,.35);transition:transform .15s}
#ntfDlg .nd-op input:checked{background:#1c9a4b}
#ntfDlg .nd-op input:checked::after{transform:translateX(20px)}
#ntfDlg .nd-s{min-height:20px;margin-top:10px;font-size:14px;color:var(--nd-mu)}
#ntfDlg .nd-er{font-size:14px;color:var(--nd-er)}
#ntfDlg ol.nd-p{margin:10px 0 0;padding:0;list-style:none;counter-reset:p;font-size:15px;line-height:1.4}
#ntfDlg ol.nd-p li{counter-increment:p;display:flex;gap:10px;align-items:flex-start;padding:7px 0}
#ntfDlg ol.nd-p li::before{content:counter(p);flex:none;width:24px;height:24px;border-radius:50%;background:var(--nd-cx);color:inherit;font-weight:700;font-size:13px;display:flex;align-items:center;justify-content:center}
#ntfDlg ol.nd-p svg{width:17px;height:17px;vertical-align:-3px}
#ntfDlg button:focus-visible,#ntfDlg input:focus-visible{outline:3px solid #2f7bf5;outline-offset:2px}
html.nd-trava{overflow:hidden}
@media(prefers-reduced-motion:reduce){#ntfDlg[open]{animation:none}#ntfDlg .nd-op input,#ntfDlg .nd-op input::after{transition:none}}
__EXTRA__</style>
'''

JS = r'''<script>/* Notificações: entrada no menu ou sino no topo, e painel para ligar, escolher os tipos e desligar, neste aparelho */(function(){
var SITE=__SITE__,APP=__APP__,OPC=__OPC__,URL_AV=__URL__,CHAVE=__CHAVE__,ENTRADA=__ENTRADA__,SYNC=__SYNC__,PROPRIO=__PROPRIO__,CH="ntf-off-"+SITE,SAI="ntf-sai-"+SITE,ON="ntf-on-"+SITE;
/* PROPRIO (painéis /adm): o canal divide a inscrição do aparelho com o site do mesmo endereço; liga e desliga só este canal, sem cancelar a inscrição */
var D=document,H=D.documentElement,T=null;
var SINO='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">__SINO__</svg>';
var XIS='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>';
var COMP='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 15V3M8 7l4-4 4 4M5 12v7a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-7"/></svg>';
function ls(k,v){try{if(v===undefined)return localStorage.getItem(k);if(v===null)localStorage.removeItem(k);else localStorage.setItem(k,v);}catch(e){}return null;}
function off(){try{var l=JSON.parse(ls(CH)||"[]");return Array.isArray(l)?l:[];}catch(e){return [];}}
var ios=/iPhone|iPad|iPod/.test(navigator.userAgent)||(navigator.platform==="MacIntel"&&navigator.maxTouchPoints>1);
var app=navigator.standalone===true||!!(window.matchMedia&&matchMedia("(display-mode: standalone)").matches);
var pode=("serviceWorker" in navigator)&&("PushManager" in window)&&("Notification" in window);
function chave(){var b=atob(CHAVE.replace(/-/g,"+").replace(/_/g,"/")),o=new Uint8Array(b.length);for(var i=0;i<b.length;i++)o[i]=b.charCodeAt(i);return o;}
function post(o){return fetch(URL_AV,{method:"POST",mode:"no-cors",body:JSON.stringify(o)});}
function insc(){return navigator.serviceWorker.getRegistration().then(function(r){return r?r.pushManager.getSubscription():null;}).catch(function(){return null;});}
function inscreve(){return navigator.serviceWorker.register("/sw.js").then(function(){return navigator.serviceWorker.ready;}).then(function(r){return r.pushManager.getSubscription().then(function(x){return x||r.pushManager.subscribe({userVisibleOnly:true,applicationServerKey:chave()});});});}
function el(t,c,x){var e=D.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e;}
function bt(c,x){var b=el("button",c,x);b.type="button";return b;}
function esc(x){return String(x).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c];});}

/* painel */
var dlg=el("dialog");dlg.id="ntfDlg";dlg.setAttribute("aria-labelledby","ntfDlgT");
dlg.innerHTML='<div class="nd-in"><div class="nd-top"><span class="nd-ic">'+SINO+'</span><h2 id="ntfDlgT" tabindex="-1" autofocus>Notificações</h2><button type="button" class="nd-x" aria-label="Fechar">'+XIS+'</button></div><div class="nd-c"></div></div>';
D.body.appendChild(dlg);
var C=dlg.querySelector(".nd-c");
function fecha(){if(dlg.close&&dlg.open)dlg.close();else{dlg.removeAttribute("open");H.classList.remove("nd-trava");}}
dlg.querySelector(".nd-x").addEventListener("click",fecha);
dlg.addEventListener("click",function(e){if(e.target===dlg)fecha();});
dlg.addEventListener("close",function(){H.classList.remove("nd-trava");if(location.hash==="#notificacoes"&&history.replaceState)history.replaceState(null,"",location.pathname+location.search);});
function st(x,on){var p=el("p","nd-st"+(on?" on":""));p.appendChild(el("i"));p.appendChild(D.createTextNode(x));return p;}

function pinta(e,sub,msg){clearTimeout(T);C.textContent="";var p,b;
 if(e==="ios"){
  C.appendChild(el("p",null,"No iPhone, as notificações chegam pelo app do site na Tela de Início. Leva 1 minuto:"));
  p=el("ol","nd-p");p.innerHTML='<li><span>No Safari, toque em <b>Compartilhar</b> '+COMP+'</span></li><li><span>Escolha <b>Adicionar à Tela de Início</b> e deixe <b>Abrir como app web</b> ligado</span></li><li><span>Abra o <b>'+esc(APP)+'</b> pelo ícone e volte em <b>'+(ENTRADA==="menu"?"Menu › Notificações":"Notificações (o sino no topo)")+'</b></span></li>';
  C.appendChild(p);return;}
 if(e==="nao"){C.appendChild(el("p",null,"Este navegador não recebe notificações. No iPhone, use o Safari e adicione o site à Tela de Início. No Android, use o Chrome."));return;}
 if(e==="bloq"){
  C.appendChild(st("Bloqueadas neste aparelho"));
  p=el("p","nd-mu");p.innerHTML=ios?'Para liberar, abra os <b>Ajustes</b> do iPhone, toque em <b>Notificações</b>, depois em <b>'+esc(APP)+'</b>, e ligue <b>Permitir Notificações</b>.':'Para liberar, toque no cadeado ao lado do endereço do site e permita as notificações.';
  C.appendChild(p);b=bt("nd-sec","Já liberei, conferir de novo");b.addEventListener("click",confere);C.appendChild(b);return;}
 if(e==="carr"){C.appendChild(el("p","nd-mu","Conferindo…"));return;}
 if(e==="off"){
  C.appendChild(st(msg||"Desligadas neste aparelho"));
  C.appendChild(el("p","nd-mu","Ligando, você recebe:"));
  var u=el("ul","nd-l");OPC.forEach(function(o){var li=el("li");li.appendChild(el("b","nd-t",o[1]));li.appendChild(el("small",null,o[2]));u.appendChild(li);});C.appendChild(u);
  b=bt("nd-cta","Ativar notificações");var er=el("p","nd-er");er.setAttribute("role","alert");er.hidden=true;
  b.addEventListener("click",function(){ativa(b,er);});C.appendChild(b);C.appendChild(er);return;}
 /* ligadas */
 C.appendChild(st(msg||"Ligadas neste aparelho",true));
 C.appendChild(el("p","nd-mu",OPC.length>1?"Escolha o que quer receber:":"Você recebe:"));
 var box=el("div","nd-op"),s=el("p","nd-s"),at=off();s.setAttribute("role","status");
 OPC.forEach(function(o){var lb=el("label"),tx=el("span"),i=el("input");tx.appendChild(el("b","nd-t",o[1]));tx.appendChild(el("small",null,o[2]));
  i.type="checkbox";i.setAttribute("role","switch");i.value=o[0];i.checked=at.indexOf(o[0])<0;i.addEventListener("change",function(){salva(sub,box,s);});
  lb.appendChild(tx);lb.appendChild(i);box.appendChild(lb);});
 C.appendChild(box);C.appendChild(s);
 b=bt("nd-sec","Desligar neste aparelho");b.addEventListener("click",function(){desliga(sub,b,s);});C.appendChild(b);}

function salva(sub,box,s){var l=[];Array.prototype.forEach.call(box.querySelectorAll("input"),function(i){if(!i.checked)l.push(i.value);});
 ls(CH,JSON.stringify(l));s.textContent="Salvando…";clearTimeout(T);
 T=setTimeout(function(){post({acao:"entra",site:SITE,endpoint:sub.endpoint,off:l}).then(function(){s.textContent=l.length===OPC.length?"Salvo. Com tudo desligado, você não recebe nada.":"Salvo neste aparelho.";},function(){s.textContent="Não deu para salvar agora. Confira a internet e tente de novo.";});},450);}
function ativa(b,er){b.disabled=true;b.textContent="Ativando…";er.hidden=true;
 Promise.resolve(Notification.requestPermission()).then(function(p){if(p!=="granted")throw p==="denied"?"neg":"pul";return inscreve();})
 .then(function(x){ls(SAI,null);return post({acao:"entra",site:SITE,endpoint:x.endpoint,off:off()}).then(function(){if(PROPRIO)ls(ON,"1");return x;});})
 .then(function(x){var c=D.getElementById("ntf");if(c)c.hidden=true;marca(true);pinta("on",x,"Pronto! Ligadas neste aparelho");})
 .catch(function(x){if(x==="neg"){pinta("bloq");return;}b.disabled=false;b.textContent="Ativar notificações";er.hidden=false;
  er.textContent=x==="pul"?"Toque em Ativar e escolha Permitir quando o aparelho perguntar.":"Não deu para ativar agora. Confira a internet e tente de novo.";});}
function desliga(sub,b,s){b.disabled=true;s.textContent="Desligando…";
 post({acao:"sai",site:SITE,endpoint:sub.endpoint}).catch(function(){}).then(function(){return PROPRIO?null:sub.unsubscribe();})
 .then(function(){ls(SAI,"1");if(PROPRIO)ls(ON,null);marca(false);pinta("off",null,"Pronto, desligadas neste aparelho");},function(){b.disabled=false;s.textContent="Não deu para desligar agora. Tente de novo.";});}
function confere(){if(ios&&!app)return pinta("ios");if(!pode)return pinta("nao");if(Notification.permission==="denied")return pinta("bloq");
 pinta("carr");insc().then(function(x){if(x&&(!PROPRIO||ls(ON)==="1")){ls(SAI,null);marca(true);pinta("on",x);}else{marca(false);pinta("off");}});}
function abre(){confere();H.classList.add("nd-trava");if(dlg.showModal){if(!dlg.open)dlg.showModal();}else dlg.setAttribute("open","");}
window.abreNotificacoes=abre;

/* entrada: item do menu ou sino no topo */
var IT=null;
function marca(on){if(IT&&IT.tagName==="BUTTON")IT.setAttribute("aria-label",on?"Notificações (ligadas)":"Notificações");}
function item(){
 if(ENTRADA!=="menu"){var ref=D.querySelector(ENTRADA.antes);if(!ref)return null;
  var b=bt(ENTRADA.classe||"");b.id=ENTRADA.id;b.title="Notificações";b.setAttribute("aria-label","Notificações");b.setAttribute("data-ntf","");b.innerHTML=ENTRADA.html;
  ref.parentNode.insertBefore(b,ref);return b;}
 var a=el("a");a.setAttribute("href","#notificacoes");a.setAttribute("data-ntf","");
 var gv=D.querySelector("#gaveta .gv-nav");
 if(gv){a.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true">__SINO__</svg><span><b>Notificações</b><small>Ligar, desligar e escolher o que receber</small></span>';
  gv.appendChild(el("p","gv-cat","Preferências"));gv.appendChild(a);return a;}
 var m=D.querySelector("nav#gaveta")||D.getElementById("menu");if(!m)return null;
 a.textContent="Notificações";var r=m.querySelector('a[target="_blank"]')||m.querySelector(".ginfo");m.insertBefore(a,r||null);
 if(m.id==="gaveta")a.addEventListener("click",function(){var x=D.getElementById("gx");if(x)x.click();});
 return a;}
IT=item();if(IT)IT.addEventListener("click",function(e){e.preventDefault();setTimeout(abre,60);});
var h0=location.hash;try{var nv=performance.getEntriesByType("navigation")[0];if(nv&&/#notificacoes$/.test(nv.name))h0="#notificacoes";}catch(e){}
if(h0==="#notificacoes")setTimeout(abre,300);

/* quem já ligou: mantém a inscrição em dia (o endereço do aparelho pode mudar) */
if(SYNC&&pode&&!(ios&&!app)&&Notification.permission==="granted"&&!ls(SAI))
 inscreve().then(function(x){marca(true);return post({acao:"entra",site:SITE,endpoint:x.endpoint});}).catch(function(){});
})();</script>
'''

ANCORA_NTF = 'if(!sec||!URL_AVISOS) return;'
TRAVA_NTF = ' try{ if(localStorage.getItem("ntf-sai-"+SITE)) return; }catch(e){} /* desligou pelo menu: não religa sozinho */'

SW = '''/* __APP__: recebe a notificação e mostra. O texto vem do nosso script; se falhar, vale o aviso.json do site. */
self.addEventListener("install", function(){ self.skipWaiting(); });
self.addEventListener("activate", function(e){ e.waitUntil(self.clients.claim()); });
self.addEventListener("push", function(e){
  var local=function(){ return fetch("/aviso.json?t="+Date.now(), {cache:"no-store"}).then(function(r){ return r.json(); }); };
  /* o servidor devolve o aviso mais novo entre os canais deste endereço em que ESTE aparelho está inscrito (site e painel /adm) */
  e.waitUntil(self.registration.pushManager.getSubscription().then(function(s){ return fetch("__URL__?site="+__CANAIS__.join(",")+"&ep="+encodeURIComponent(s?s.endpoint:"")+"&t="+Date.now()); }).then(function(r){ return r.json(); }).then(function(a){ if(!a||!a.texto) throw 0; return a; }).catch(local).catch(function(){ return {}; }).then(function(a){
    return self.registration.showNotification(a.titulo || "__APP__", { body: a.texto || "Tem novidade no site.", icon: "__ICONE__", badge: "__ICONE__", tag: "__SITE__-"+(a.id||""), data: { url: a.url || "/" } });
  }));
});
self.addEventListener("notificationclick", function(e){ e.notification.close(); var u=(e.notification.data&&e.notification.data.url)||"/";
  e.waitUntil(self.clients.matchAll({type:"window",includeUncontrolled:true}).then(function(L){ for(var i=0;i<L.length;i++){ if("focus" in L[i]){ L[i].navigate&&L[i].navigate(u); return L[i].focus(); } } return self.clients.openWindow(u); }));
});
'''


def bloco(site, chave):
    cfg = SITES[site]
    ent = cfg['entrada']
    alt = '' if not cfg.get('alt') else '%s #ntfDlg{%s}' % (cfg['alt'][0], vars_css(cfg['alt'][1]))
    extra = '' if ent == 'menu' else ent.get('css', '') + APERTO.get(site, '') + '\n'
    css = CSS.replace('__BASE__', vars_css(cfg['base'])).replace('__ALT__', alt).replace('__EXTRA__', extra)
    ent_js = '"menu"' if ent == 'menu' else json.dumps(dict(antes=ent['antes'], classe=ent['classe'], id=ent['id'], html=ent['html']), ensure_ascii=False)
    js = (JS.replace('__SITE__', json.dumps(cfg.get('chave_site') or site))
            .replace('__APP__', json.dumps(cfg['app'], ensure_ascii=False))
            .replace('__OPC__', json.dumps(cfg['opc'], ensure_ascii=False))
            .replace('__URL__', json.dumps(URL_AV))
            .replace('__CHAVE__', json.dumps(chave))
            .replace('__ENTRADA__', ent_js.replace('</', '<\\/'))
            .replace('__SYNC__', 'true' if cfg['sync'] else 'false')
            .replace('__PROPRIO__', 'true' if cfg.get('proprio') else 'false')
            .replace('__SINO__', SINO_PATH))
    if cfg.get('js_arquivo'):
        corpo = js.split('>', 1)[1].rsplit('</script>', 1)[0]
        return '<!--ntfcfg-->\n' + css + '<script src="/%s"></script>\n<!--/ntfcfg-->\n' % cfg['js_arquivo'], corpo
    return '<!--ntfcfg-->\n' + css + js + '<!--/ntfcfg-->\n'


def pagina(arq, site, salvar=None):
    s = open(arq, encoding='utf-8').read()
    m = re.search(r'CHAVE="([A-Za-z0-9_-]{40,})"', s)
    chave = m.group(1) if m else CHAVE_PUB
    assert chave == CHAVE_PUB, 'chave pública diferente da do servidor'
    antes_bloco = s.split('<!--ntfcfg-->')[0]
    if ANCORA_NTF in antes_bloco and 'ntf-sai-' not in antes_bloco:
        assert s.count(ANCORA_NTF) == 1, 'âncora do cartão #ntf repetida'
        s = s.replace(ANCORA_NTF, ANCORA_NTF + TRAVA_NTF)
    s = re.sub(r'<!--ntfcfg-->.*?<!--/ntfcfg-->\n?', '', s, flags=re.S)
    b = bloco(site, chave)
    if isinstance(b, tuple):
        b, corpo = b
        raiz = os.path.dirname(os.path.abspath(arq))
        if os.path.basename(raiz) == 'tools':
            raiz = os.path.dirname(raiz)
        open(os.path.join(raiz, SITES[site]['js_arquivo']), 'w', encoding='utf-8').write(corpo.strip() + '\n')
    assert s.count('</body>') == 1
    open(arq, 'w', encoding='utf-8').write(s.replace('</body>', b + '</body>'))
    if salvar:
        open(salvar, 'w', encoding='utf-8').write(b)
    print('ok', arq, site)


def sw(pasta, site):
    cfg = SITES[site]
    p = os.path.join(pasta, 'sw.js')
    open(p, 'w', encoding='utf-8').write(SW.replace('__CANAIS__', json.dumps(cfg.get('canais', [site]))).replace('__ICONE__', cfg.get('icone', '/icon-192.png')).replace('__APP__', cfg['app']).replace('__URL__', URL_AV).replace('__SITE__', site))
    a = os.path.join(pasta, 'aviso.json')
    if not os.path.exists(a):
        open(a, 'w', encoding='utf-8').write(json.dumps({"id": "inicio", "titulo": cfg['app'], "texto": "", "url": "/", "tipo": cfg['opc'][0][0]}, ensure_ascii=False) + '\n')
    print('ok sw', pasta, site)


if __name__ == '__main__':
    if sys.argv[1] == '--sw':
        sw(sys.argv[2], sys.argv[3])
    else:
        salvar = sys.argv[sys.argv.index('--bloco-em') + 1] if '--bloco-em' in sys.argv else None
        pagina(sys.argv[1], sys.argv[2], salvar)
